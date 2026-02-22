"""
Pydantic schemas for accounts.

Pydantic schemas define the shape of data coming in (requests) and going out (responses).
They are separate from the SQLAlchemy models so that we control exactly what fields
are exposed via the API — keeping internal database details private where appropriate.
"""
from datetime import datetime
from pydantic import BaseModel, ConfigDict


class AccountTypeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    normal_balance: str


class AccountBase(BaseModel):
    code: str
    name: str
    currency: str = "NTD"
    description: str | None = None
    parent_id: int | None = None
    display_order: int = 0
    cash_flow_category: str | None = None


class AccountCreate(AccountBase):
    account_type_id: int


class AccountUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    is_active: bool | None = None
    display_order: int | None = None
    cash_flow_category: str | None = None


class AccountOut(AccountBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    account_type_id: int
    is_active: bool
    created_at: datetime
    account_type: AccountTypeOut
    # Computed fields added by the API — not stored in the DB
    balance_native: float | None = None   # balance in the account's own currency
    balance_ntd: float | None = None      # balance converted to NTD
