"""
account.py — Account and AccountType models.

The "Chart of Accounts" is the backbone of double-entry accounting.
Every debit or credit in the system must point to an account here.

Account types:
  ASSET      — things you own (bank accounts, cash, investments, property)
  LIABILITY  — things you owe (credit card balance, loans)
  EQUITY     — net worth (assets minus liabilities)
  REVENUE    — income sources (salary, investment returns)
  EXPENSE    — spending categories (rent, food, shopping)
"""
from datetime import datetime
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class AccountType(Base):
    """
    Lookup table for the five fundamental account types.
    Seeded once at startup — you never need to add rows here.
    """
    __tablename__ = "account_types"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    # "DEBIT" means the account goes UP when debited (Assets, Expenses)
    # "CREDIT" means the account goes UP when credited (Liabilities, Equity, Revenue)
    normal_balance: Mapped[str] = mapped_column(String(6), nullable=False)

    accounts: Mapped[list["Account"]] = relationship("Account", back_populates="account_type")

    def __repr__(self) -> str:
        return f"<AccountType {self.code}>"


class Account(Base):
    """
    A single account in the chart of accounts.
    Examples: "FEIB NTD Checking", "Housing: Rent", "Family Loan"

    Accounts can be nested: a parent account (e.g. "Housing") can have
    child accounts (e.g. "Rent", "Utilities"). Balances roll up to parents.
    """
    __tablename__ = "accounts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    # Numeric code like "1100" — first digit = account type (1=Asset, 2=Liability, etc.)
    code: Mapped[str] = mapped_column(String(10), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    account_type_id: Mapped[int] = mapped_column(ForeignKey("account_types.id"), nullable=False)
    # Native currency for this account: "NTD" or "USD"
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="NTD")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    description: Mapped[str | None] = mapped_column(String(500))
    # Parent account for grouping (e.g. account 5100 "Food" is parent of 5210 "Coffee")
    parent_id: Mapped[int | None] = mapped_column(ForeignKey("accounts.id"))
    display_order: Mapped[int] = mapped_column(Integer, default=0)
    # For Statement of Cash Flows classification
    cash_flow_category: Mapped[str | None] = mapped_column(
        String(20)
    )  # "OPERATING", "INVESTING", "FINANCING"
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    # Relationships
    account_type: Mapped["AccountType"] = relationship("AccountType", back_populates="accounts")
    parent: Mapped["Account | None"] = relationship("Account", remote_side="Account.id", foreign_keys=[parent_id])
    children: Mapped[list["Account"]] = relationship("Account", foreign_keys=[parent_id], back_populates="parent")
    journal_lines: Mapped[list["JournalLine"]] = relationship("JournalLine", back_populates="account")  # type: ignore[name-defined]

    def __repr__(self) -> str:
        return f"<Account {self.code} {self.name}>"
