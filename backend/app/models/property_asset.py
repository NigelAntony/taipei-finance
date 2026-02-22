"""
property_asset.py — Property (land) and Loan models.

When you buy land with a family loan, two things happen simultaneously:
  1. A new ASSET appears (the land)
  2. A new LIABILITY appears (the loan)

These are recorded as a journal entry:
  DEBIT  Land (Asset 1500)      4,000,000 NTD  ← you now own something
  CREDIT Family Loan (Liab 2200) 4,000,000 NTD  ← you now owe something

The PropertyAsset table stores metadata about the land (address, area, valuation).
The Loan table stores the loan terms (lender, amount, interest rate, due date).
"""
from datetime import date, datetime
from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class PropertyAsset(Base):
    """
    Metadata for a piece of real estate (land, apartment, etc.)
    The financial value is tracked via the linked Account (code 1500+).
    """
    __tablename__ = "property_assets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    # Links to the account that holds this property's book value (e.g. Account 1500)
    account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    address: Mapped[str | None] = mapped_column(Text)
    purchase_date: Mapped[date | None] = mapped_column(Date)
    purchase_price_ntd: Mapped[float | None] = mapped_column(Numeric(15, 2))
    # Manually updated market value estimate
    current_value_ntd: Mapped[float | None] = mapped_column(Numeric(15, 2))
    last_valued_at: Mapped[date | None] = mapped_column(Date)
    # Land area in square metres and 坪 (ping — traditional Taiwanese unit, 1 ping ≈ 3.3 sqm)
    area_sqm: Mapped[float | None] = mapped_column(Numeric(10, 2))
    area_ping: Mapped[float | None] = mapped_column(Numeric(10, 2))
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    account: Mapped["Account"] = relationship("Account")  # type: ignore[name-defined]
    loans: Mapped[list["Loan"]] = relationship("Loan", back_populates="property_asset")

    def __repr__(self) -> str:
        return f"<PropertyAsset {self.name}>"


class Loan(Base):
    """
    A loan used to finance an asset purchase (e.g. the family loan for land).
    Tracks the original terms and links to the liability account.
    """
    __tablename__ = "loans"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    # Links to the liability account (e.g. Account 2200 "Family Loan")
    account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"), nullable=False)
    # Optional link to the property this loan financed
    property_asset_id: Mapped[int | None] = mapped_column(ForeignKey("property_assets.id"))
    lender_name: Mapped[str] = mapped_column(String(200), nullable=False)
    principal_ntd: Mapped[float] = mapped_column(Numeric(15, 2), nullable=False)
    # Annual interest rate as a decimal (0.0 = interest-free, 0.035 = 3.5% p.a.)
    interest_rate: Mapped[float] = mapped_column(Numeric(6, 4), nullable=False, default=0)
    loan_date: Mapped[date] = mapped_column(Date, nullable=False)
    due_date: Mapped[date | None] = mapped_column(Date)
    # How often payments are made
    payment_frequency: Mapped[str] = mapped_column(String(20), nullable=False, default="monthly")
    notes: Mapped[str | None] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    account: Mapped["Account"] = relationship("Account")  # type: ignore[name-defined]
    property_asset: Mapped["PropertyAsset | None"] = relationship("PropertyAsset", back_populates="loans")
    payments: Mapped[list["LoanPayment"]] = relationship("LoanPayment", back_populates="loan")

    def __repr__(self) -> str:
        return f"<Loan {self.lender_name} {self.principal_ntd} NTD>"


class LoanPayment(Base):
    """
    Records each individual repayment against a loan.
    Each payment links to a JournalEntry that contains the actual double-entry:
      DEBIT  Family Loan (Liability)    — reduces what you owe
      CREDIT FEIB NTD Checking (Asset) — money leaves your bank
    """
    __tablename__ = "loan_payments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    loan_id: Mapped[int] = mapped_column(ForeignKey("loans.id"), nullable=False)
    # The journal entry that actually recorded the money movement
    journal_entry_id: Mapped[int] = mapped_column(ForeignKey("journal_entries.id"), nullable=False)
    payment_date: Mapped[date] = mapped_column(Date, nullable=False)
    principal_amount: Mapped[float] = mapped_column(Numeric(15, 2), nullable=False)
    interest_amount: Mapped[float] = mapped_column(Numeric(15, 2), nullable=False, default=0)
    notes: Mapped[str | None] = mapped_column(Text)

    loan: Mapped["Loan"] = relationship("Loan", back_populates="payments")
    journal_entry: Mapped["JournalEntry"] = relationship("JournalEntry")  # type: ignore[name-defined]

    def __repr__(self) -> str:
        return f"<LoanPayment {self.payment_date} {self.principal_amount} NTD>"
