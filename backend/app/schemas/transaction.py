"""Pydantic schemas for journal entries and lines."""
from datetime import date, datetime
from pydantic import BaseModel, ConfigDict


class JournalLineCreate(BaseModel):
    account_id: int
    debit_amount: float = 0
    credit_amount: float = 0
    # NTD equivalents — for NTD accounts these equal the native amounts
    # For USD accounts, provide the NTD conversion at today's rate
    debit_amount_ntd: float = 0
    credit_amount_ntd: float = 0
    exchange_rate_id: int | None = None
    category_id: int | None = None
    memo: str | None = None
    line_order: int = 0


class JournalLineOut(JournalLineCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    journal_entry_id: int


class JournalEntryCreate(BaseModel):
    entry_date: date
    billing_date: date | None = None
    description: str
    reference_no: str | None = None
    tags: str | None = None  # JSON string: '["travel"]'
    lines: list[JournalLineCreate]


class JournalEntryUpdate(BaseModel):
    entry_date: date | None = None
    billing_date: date | None = None
    description: str | None = None
    reference_no: str | None = None
    tags: str | None = None
    lines: list[JournalLineCreate] | None = None


class JournalEntryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    entry_date: date
    billing_date: date | None
    description: str
    reference_no: str | None
    is_reconciled: bool
    is_voided: bool
    tags: str | None
    source: str
    created_at: datetime
    lines: list[JournalLineOut]
