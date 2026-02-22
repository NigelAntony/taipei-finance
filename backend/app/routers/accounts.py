"""
accounts.py — API routes for chart-of-accounts management.

GET  /api/accounts        → list all accounts with current balances
GET  /api/accounts/{id}   → single account
POST /api/accounts        → create account
PUT  /api/accounts/{id}   → update account
"""
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.models.account import Account, AccountType
from app.models.transaction import JournalLine
from app.schemas.account import AccountCreate, AccountOut, AccountUpdate
from app.services.accounting import compute_account_balance, compute_account_balance_ntd

router = APIRouter(prefix="/accounts", tags=["accounts"])


def _add_balances(account: Account, db: Session) -> AccountOut:
    """Compute and attach current balances to an account response."""
    lines = (
        db.query(JournalLine)
        .filter(JournalLine.account_id == account.id)
        .all()
    )
    normal_balance = account.account_type.normal_balance
    balance_native = float(compute_account_balance(normal_balance, lines))
    balance_ntd = float(compute_account_balance_ntd(normal_balance, lines))

    out = AccountOut.model_validate(account)
    out.balance_native = balance_native
    out.balance_ntd = balance_ntd
    return out


@router.get("/", response_model=list[AccountOut])
def list_accounts(db: Session = Depends(get_db)):
    """Return all accounts with their computed current balances."""
    accounts = (
        db.query(Account)
        .options(selectinload(Account.account_type))
        .order_by(Account.code)
        .all()
    )
    return [_add_balances(a, db) for a in accounts]


@router.get("/{account_id}", response_model=AccountOut)
def get_account(account_id: int, db: Session = Depends(get_db)):
    account = (
        db.query(Account)
        .options(selectinload(Account.account_type))
        .filter(Account.id == account_id)
        .first()
    )
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    return _add_balances(account, db)


@router.post("/", response_model=AccountOut, status_code=201)
def create_account(data: AccountCreate, db: Session = Depends(get_db)):
    # Verify account type exists
    account_type = db.query(AccountType).filter(AccountType.id == data.account_type_id).first()
    if not account_type:
        raise HTTPException(status_code=400, detail="Invalid account_type_id")

    # Check code is unique
    existing = db.query(Account).filter(Account.code == data.code).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"Account code '{data.code}' already exists")

    account = Account(**data.model_dump())
    db.add(account)
    db.commit()
    db.refresh(account)
    return _add_balances(account, db)


@router.put("/{account_id}", response_model=AccountOut)
def update_account(account_id: int, data: AccountUpdate, db: Session = Depends(get_db)):
    account = db.query(Account).filter(Account.id == account_id).first()
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    for field, value in data.model_dump(exclude_none=True).items():
        setattr(account, field, value)

    db.commit()
    db.refresh(account)
    return _add_balances(account, db)
