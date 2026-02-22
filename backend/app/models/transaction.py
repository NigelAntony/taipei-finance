"""
transaction.py — JournalEntry and JournalLine models.

This is the core of the double-entry accounting system.

Every financial event is a JournalEntry (the "header") with 2 or more
JournalLines (the individual debit/credit legs).

The golden rule, enforced by the accounting service before saving:
    SUM(debit_amount_ntd across all lines) == SUM(credit_amount_ntd across all lines)

Example — Paying rent (25,000 NTD):
    JournalEntry: date=2026-01-05, description="January 2026 Rent"
    JournalLine 1: account=Housing:Rent (5110), debit_amount=25000, credit_amount=0
    JournalLine 2: account=FEIB NTD (1100),    debit_amount=0,     credit_amount=25000
"""
from datetime import date, datetime
from sqlalchemy import (
    Boolean, Date, DateTime, ForeignKey, Integer, Numeric, String, Text, func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class JournalEntry(Base):
    """
    The transaction header. Stores the date, description, and metadata.
    The actual debits and credits live in the related JournalLine rows.
    """
    __tablename__ = "journal_entries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    # When the transaction occurred (the real-world date)
    entry_date: Mapped[date] = mapped_column(Date, nullable=False)
    # For credit cards: when the charge appeared on the statement
    billing_date: Mapped[date | None] = mapped_column(Date)
    description: Mapped[str] = mapped_column(String(500), nullable=False)
    # Optional reference number (bank transfer ID, cheque number, etc.)
    reference_no: Mapped[str | None] = mapped_column(String(100))
    # Has this been verified against a bank statement?
    is_reconciled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    # Soft delete: voided entries are kept for audit trail, never hard deleted
    is_voided: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    # JSON-encoded list of tags, e.g. '["travel", "work"]'
    tags: Mapped[str | None] = mapped_column(Text)
    # Source of this entry ("manual", "import", "import_excel")
    source: Mapped[str] = mapped_column(String(20), nullable=False, default="manual")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )

    # One journal entry has many journal lines (the individual debit/credit legs)
    lines: Mapped[list["JournalLine"]] = relationship(
        "JournalLine",
        back_populates="journal_entry",
        cascade="all, delete-orphan",  # deleting an entry deletes its lines
        order_by="JournalLine.line_order",
    )

    def __repr__(self) -> str:
        return f"<JournalEntry {self.id} {self.entry_date} '{self.description}'>"


class JournalLine(Base):
    """
    A single debit or credit leg within a journal entry.

    Rules:
    - Exactly one of debit_amount or credit_amount must be > 0 (the other must be 0)
    - debit_amount_ntd and credit_amount_ntd store the NTD equivalent AT THE TIME
      of the transaction. For NTD accounts, these equal the native amounts exactly.
      For USD accounts, they are: amount_usd * exchange_rate_on_that_day.
      Storing these here means historical accuracy is preserved even if rates change.
    """
    __tablename__ = "journal_lines"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    journal_entry_id: Mapped[int] = mapped_column(
        ForeignKey("journal_entries.id", ondelete="CASCADE"), nullable=False
    )
    account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"), nullable=False)

    # Native currency amounts (e.g. USD for USD accounts, NTD for NTD accounts)
    debit_amount: Mapped[float] = mapped_column(Numeric(15, 4), nullable=False, default=0)
    credit_amount: Mapped[float] = mapped_column(Numeric(15, 4), nullable=False, default=0)

    # NTD equivalents — used for cross-currency reporting and balance validation
    debit_amount_ntd: Mapped[float] = mapped_column(Numeric(15, 4), nullable=False, default=0)
    credit_amount_ntd: Mapped[float] = mapped_column(Numeric(15, 4), nullable=False, default=0)

    # The exchange rate used to compute the NTD equivalent (NULL for NTD-native accounts)
    exchange_rate_id: Mapped[int | None] = mapped_column(ForeignKey("exchange_rates.id"))

    # Optional category tag for expense/income analysis
    category_id: Mapped[int | None] = mapped_column(ForeignKey("categories.id"))

    # Per-line note (e.g. "January rent" on the rent expense line)
    memo: Mapped[str | None] = mapped_column(String(500))

    # Controls the display order within the journal entry
    line_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    # Relationships
    journal_entry: Mapped["JournalEntry"] = relationship("JournalEntry", back_populates="lines")
    account: Mapped["Account"] = relationship("Account", back_populates="journal_lines")  # type: ignore[name-defined]
    category: Mapped["Category | None"] = relationship("Category", back_populates="journal_lines")  # type: ignore[name-defined]
    exchange_rate: Mapped["ExchangeRate | None"] = relationship("ExchangeRate")  # type: ignore[name-defined]

    def __repr__(self) -> str:
        side = f"DR {self.debit_amount}" if self.debit_amount else f"CR {self.credit_amount}"
        return f"<JournalLine {self.id} acct={self.account_id} {side}>"
