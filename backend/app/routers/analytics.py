"""
analytics.py — API routes for charts and financial reports.

GET /api/analytics/net-worth    → monthly net worth snapshots
GET /api/analytics/cashflow     → monthly income vs expenses
GET /api/analytics/categories   → spending by category for a date range
GET /api/analytics/accounts-summary → all account balances in NTD at today
"""
from datetime import date
from decimal import Decimal
from collections import defaultdict

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.account import Account, AccountType
from app.models.transaction import JournalEntry, JournalLine
from app.models.category import Category
from app.services.accounting import compute_account_balance_ntd

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/accounts-summary")
def accounts_summary(db: Session = Depends(get_db)):
    """
    Returns current NTD balance for every active account.
    Used by the Dashboard to show account balance cards.
    """
    accounts = (
        db.query(Account)
        .join(AccountType)
        .filter(Account.is_active == True)  # noqa: E712
        .order_by(Account.code)
        .all()
    )

    result = []
    for account in accounts:
        lines = (
            db.query(JournalLine)
            .join(JournalEntry)
            .filter(
                JournalLine.account_id == account.id,
                JournalEntry.is_voided == False,  # noqa: E712
            )
            .all()
        )
        balance_ntd = float(compute_account_balance_ntd(account.account_type.normal_balance, lines))
        result.append({
            "account_id": account.id,
            "code": account.code,
            "name": account.name,
            "currency": account.currency,
            "account_type": account.account_type.code,
            "balance_ntd": balance_ntd,
        })

    return result


@router.get("/net-worth")
def net_worth_history(
    months: int = Query(default=24, description="Number of months of history to return"),
    db: Session = Depends(get_db),
):
    """
    Monthly net worth = total assets (NTD) - total liabilities (NTD).
    Returns one data point per month for the chart.
    """
    # Get all journal lines joined to entries and accounts
    rows = (
        db.query(JournalLine, JournalEntry, Account, AccountType)
        .join(JournalEntry, JournalLine.journal_entry_id == JournalEntry.id)
        .join(Account, JournalLine.account_id == Account.id)
        .join(AccountType, Account.account_type_id == AccountType.id)
        .filter(JournalEntry.is_voided == False)  # noqa: E712
        .order_by(JournalEntry.entry_date)
        .all()
    )

    # Accumulate running balances by (year, month) and account type
    monthly: dict[tuple, dict] = defaultdict(lambda: {"assets_ntd": Decimal(0), "liabilities_ntd": Decimal(0)})

    # Running per-account balance to snapshot at month end
    account_balance: dict[int, Decimal] = defaultdict(Decimal)
    account_type_map: dict[int, str] = {}

    for line, entry, account, account_type in rows:
        account_type_map[account.id] = account_type.code
        normal_balance = account_type.normal_balance
        if normal_balance == "DEBIT":
            account_balance[account.id] += Decimal(str(line.debit_amount_ntd)) - Decimal(str(line.credit_amount_ntd))
        else:
            account_balance[account.id] += Decimal(str(line.credit_amount_ntd)) - Decimal(str(line.debit_amount_ntd))

        ym = (entry.entry_date.year, entry.entry_date.month)
        # Snapshot current totals at each month
        assets = sum(bal for acc_id, bal in account_balance.items() if account_type_map.get(acc_id) == "ASSET")
        liabilities = sum(bal for acc_id, bal in account_balance.items() if account_type_map.get(acc_id) == "LIABILITY")
        monthly[ym]["assets_ntd"] = assets
        monthly[ym]["liabilities_ntd"] = liabilities

    return [
        {
            "year": year,
            "month": month,
            "assets_ntd": float(data["assets_ntd"]),
            "liabilities_ntd": float(data["liabilities_ntd"]),
            "net_worth_ntd": float(data["assets_ntd"] - data["liabilities_ntd"]),
        }
        for (year, month), data in sorted(monthly.items())
    ][-months:]


@router.get("/cashflow")
def monthly_cashflow(
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    db: Session = Depends(get_db),
):
    """
    Monthly income vs expenses.
    Income = sum of credits to REVENUE accounts.
    Expenses = sum of debits to EXPENSE accounts.
    """
    query = (
        db.query(JournalLine, JournalEntry, AccountType)
        .join(JournalEntry, JournalLine.journal_entry_id == JournalEntry.id)
        .join(Account, JournalLine.account_id == Account.id)
        .join(AccountType, Account.account_type_id == AccountType.id)
        .filter(
            JournalEntry.is_voided == False,  # noqa: E712
            AccountType.code.in_(["REVENUE", "EXPENSE"]),
        )
    )
    if start_date:
        query = query.filter(JournalEntry.entry_date >= start_date)
    if end_date:
        query = query.filter(JournalEntry.entry_date <= end_date)

    monthly: dict[tuple, dict] = defaultdict(lambda: {"income_ntd": Decimal(0), "expenses_ntd": Decimal(0)})

    for line, entry, account_type in query.all():
        ym = (entry.entry_date.year, entry.entry_date.month)
        if account_type.code == "REVENUE":
            # Revenue increases with credits
            monthly[ym]["income_ntd"] += Decimal(str(line.credit_amount_ntd))
        elif account_type.code == "EXPENSE":
            # Expenses increase with debits
            monthly[ym]["expenses_ntd"] += Decimal(str(line.debit_amount_ntd))

    return [
        {
            "year": year,
            "month": month,
            "income_ntd": float(data["income_ntd"]),
            "expenses_ntd": float(data["expenses_ntd"]),
            "net_ntd": float(data["income_ntd"] - data["expenses_ntd"]),
        }
        for (year, month), data in sorted(monthly.items())
    ]


@router.get("/categories")
def category_spending(
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    db: Session = Depends(get_db),
):
    """Spending breakdown by category for a date range."""
    query = (
        db.query(JournalLine, JournalEntry, Category)
        .join(JournalEntry, JournalLine.journal_entry_id == JournalEntry.id)
        .join(Category, JournalLine.category_id == Category.id)
        .filter(
            JournalEntry.is_voided == False,  # noqa: E712
            JournalLine.debit_amount_ntd > 0,  # Only expense lines
        )
    )
    if start_date:
        query = query.filter(JournalEntry.entry_date >= start_date)
    if end_date:
        query = query.filter(JournalEntry.entry_date <= end_date)

    totals: dict[int, dict] = defaultdict(lambda: {"total_ntd": Decimal(0), "name": "", "color_hex": None})
    for line, entry, category in query.all():
        totals[category.id]["total_ntd"] += Decimal(str(line.debit_amount_ntd))
        totals[category.id]["name"] = category.name
        totals[category.id]["color_hex"] = category.color_hex

    return [
        {
            "category_id": cat_id,
            "name": data["name"],
            "color_hex": data["color_hex"],
            "total_ntd": float(data["total_ntd"]),
        }
        for cat_id, data in sorted(totals.items(), key=lambda x: x[1]["total_ntd"], reverse=True)
    ]
