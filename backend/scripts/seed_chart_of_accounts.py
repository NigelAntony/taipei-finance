"""
seed_chart_of_accounts.py — Populate the database with the initial chart of accounts.

Run this ONCE after your first `alembic upgrade head`:
    python scripts/seed_chart_of_accounts.py

This script is safe to run multiple times — it checks for existing records
and skips them, so you won't get duplicate data.

What it seeds:
  1. AccountTypes — the 5 fundamental types (Asset, Liability, etc.)
  2. Accounts     — your actual financial accounts (FEIB, TD Ameritrade, etc.)
  3. Categories   — 3-level spending/income category hierarchy
"""
import sys
from pathlib import Path

# Add backend/ to path so we can import our app
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.database import SessionLocal
from app.models.account import AccountType, Account
from app.models.category import Category


def seed_account_types(db):
    """
    The 5 fundamental account types in double-entry accounting.
    'normal_balance' tells us which side (debit/credit) makes the account go UP.
    """
    types = [
        {"code": "ASSET",     "name": "Asset",     "normal_balance": "DEBIT"},
        {"code": "LIABILITY", "name": "Liability",  "normal_balance": "CREDIT"},
        {"code": "EQUITY",    "name": "Equity",     "normal_balance": "CREDIT"},
        {"code": "REVENUE",   "name": "Revenue",    "normal_balance": "CREDIT"},
        {"code": "EXPENSE",   "name": "Expense",    "normal_balance": "DEBIT"},
    ]
    created = 0
    for t in types:
        existing = db.query(AccountType).filter(AccountType.code == t["code"]).first()
        if not existing:
            db.add(AccountType(**t))
            created += 1
    db.commit()
    print(f"  Account types: {created} created, {len(types) - created} already existed")


def seed_accounts(db):
    """
    Your chart of accounts — mirroring the accounts in the Excel spreadsheet.
    Codes: 1xxx=Asset, 2xxx=Liability, 3xxx=Equity, 4xxx=Revenue, 5xxx=Expense
    """
    asset_type     = db.query(AccountType).filter(AccountType.code == "ASSET").first()
    liability_type = db.query(AccountType).filter(AccountType.code == "LIABILITY").first()
    equity_type    = db.query(AccountType).filter(AccountType.code == "EQUITY").first()
    revenue_type   = db.query(AccountType).filter(AccountType.code == "REVENUE").first()
    expense_type   = db.query(AccountType).filter(AccountType.code == "EXPENSE").first()

    accounts = [
        # ── ASSETS ────────────────────────────────────────────────────────────
        {
            "code": "1000", "name": "Assets", "account_type_id": asset_type.id,
            "currency": "NTD", "description": "All assets — things you own",
            "cash_flow_category": None, "display_order": 10,
        },
        {
            "code": "1100", "name": "FEIB NTD Checking", "account_type_id": asset_type.id,
            "currency": "NTD", "description": "Far Eastern International Bank — NTD account (A1 in spreadsheet)",
            "cash_flow_category": "OPERATING", "display_order": 11,
        },
        {
            "code": "1200", "name": "FEIB USD Checking", "account_type_id": asset_type.id,
            "currency": "USD", "description": "Far Eastern International Bank — USD account (A2 in spreadsheet)",
            "cash_flow_category": "OPERATING", "display_order": 12,
        },
        {
            "code": "1300", "name": "TD Ameritrade", "account_type_id": asset_type.id,
            "currency": "USD", "description": "Brokerage investment account (A3 in spreadsheet)",
            "cash_flow_category": "INVESTING", "display_order": 13,
        },
        {
            "code": "1400", "name": "Cash", "account_type_id": asset_type.id,
            "currency": "NTD", "description": "Physical cash on hand (A4 in spreadsheet)",
            "cash_flow_category": "OPERATING", "display_order": 14,
        },
        {
            "code": "1500", "name": "Land", "account_type_id": asset_type.id,
            "currency": "NTD", "description": "Land asset — recorded at purchase price, manually revalued",
            "cash_flow_category": "INVESTING", "display_order": 15,
        },

        # ── LIABILITIES ───────────────────────────────────────────────────────
        {
            "code": "2000", "name": "Liabilities", "account_type_id": liability_type.id,
            "currency": "NTD", "description": "All liabilities — things you owe",
            "cash_flow_category": None, "display_order": 20,
        },
        {
            "code": "2100", "name": "FEIB Credit Card", "account_type_id": liability_type.id,
            "currency": "NTD", "description": "Outstanding FEIB credit card balance (C1 in spreadsheet)",
            "cash_flow_category": "OPERATING", "display_order": 21,
        },
        {
            "code": "2200", "name": "Family Loan — Land", "account_type_id": liability_type.id,
            "currency": "NTD", "description": "Loan from family to purchase land — interest-free",
            "cash_flow_category": "FINANCING", "display_order": 22,
        },

        # ── EQUITY ────────────────────────────────────────────────────────────
        {
            "code": "3000", "name": "Equity", "account_type_id": equity_type.id,
            "currency": "NTD", "description": "Net worth = Assets − Liabilities",
            "cash_flow_category": None, "display_order": 30,
        },
        {
            "code": "3100", "name": "Opening Balance Equity", "account_type_id": equity_type.id,
            "currency": "NTD", "description": "Used during data migration to establish starting balances",
            "cash_flow_category": None, "display_order": 31,
        },

        # ── REVENUE ───────────────────────────────────────────────────────────
        {
            "code": "4000", "name": "Revenue", "account_type_id": revenue_type.id,
            "currency": "NTD", "description": "All income sources",
            "cash_flow_category": None, "display_order": 40,
        },
        {
            "code": "4100", "name": "Salary", "account_type_id": revenue_type.id,
            "currency": "NTD", "description": "Regular employment income",
            "cash_flow_category": "OPERATING", "display_order": 41,
        },
        {
            "code": "4200", "name": "Investment Returns", "account_type_id": revenue_type.id,
            "currency": "USD", "description": "Dividends and capital gains from TD Ameritrade",
            "cash_flow_category": "INVESTING", "display_order": 42,
        },
        {
            "code": "4300", "name": "Other Income", "account_type_id": revenue_type.id,
            "currency": "NTD", "description": "Rental income, side income, gifts received",
            "cash_flow_category": "OPERATING", "display_order": 43,
        },

        # ── EXPENSES ──────────────────────────────────────────────────────────
        {
            "code": "5000", "name": "Expenses", "account_type_id": expense_type.id,
            "currency": "NTD", "description": "All spending",
            "cash_flow_category": None, "display_order": 50,
        },
        {
            "code": "5100", "name": "Housing", "account_type_id": expense_type.id,
            "currency": "NTD", "description": "Rent, utilities, home-related",
            "cash_flow_category": "OPERATING", "display_order": 51,
        },
        {
            "code": "5110", "name": "Rent", "account_type_id": expense_type.id,
            "currency": "NTD", "description": "Monthly rent",
            "cash_flow_category": "OPERATING", "display_order": 52,
        },
        {
            "code": "5120", "name": "Utilities", "account_type_id": expense_type.id,
            "currency": "NTD", "description": "Electricity, water, internet, gas",
            "cash_flow_category": "OPERATING", "display_order": 53,
        },
        {
            "code": "5200", "name": "Food", "account_type_id": expense_type.id,
            "currency": "NTD", "description": "All food and drink spending",
            "cash_flow_category": "OPERATING", "display_order": 54,
        },
        {
            "code": "5210", "name": "Groceries", "account_type_id": expense_type.id,
            "currency": "NTD", "description": "Supermarket and fresh market shopping",
            "cash_flow_category": "OPERATING", "display_order": 55,
        },
        {
            "code": "5220", "name": "Dining Out", "account_type_id": expense_type.id,
            "currency": "NTD", "description": "Restaurants and takeaway",
            "cash_flow_category": "OPERATING", "display_order": 56,
        },
        {
            "code": "5230", "name": "Coffee", "account_type_id": expense_type.id,
            "currency": "NTD", "description": "Cafes and coffee shops",
            "cash_flow_category": "OPERATING", "display_order": 57,
        },
        {
            "code": "5300", "name": "Health", "account_type_id": expense_type.id,
            "currency": "NTD", "description": "Medical visits, pharmacy, gym",
            "cash_flow_category": "OPERATING", "display_order": 58,
        },
        {
            "code": "5400", "name": "Shopping", "account_type_id": expense_type.id,
            "currency": "NTD", "description": "Clothing, household items, online shopping",
            "cash_flow_category": "OPERATING", "display_order": 59,
        },
        {
            "code": "5500", "name": "Travel", "account_type_id": expense_type.id,
            "currency": "NTD", "description": "Flights, accommodation, transport",
            "cash_flow_category": "OPERATING", "display_order": 60,
        },
        {
            "code": "5600", "name": "Entertainment", "account_type_id": expense_type.id,
            "currency": "NTD", "description": "Events, streaming subscriptions, activities",
            "cash_flow_category": "OPERATING", "display_order": 61,
        },
    ]

    # Set parent_id relationships (after all accounts are inserted)
    parent_map = {
        "1100": "1000", "1200": "1000", "1300": "1000", "1400": "1000", "1500": "1000",
        "2100": "2000", "2200": "2000",
        "3100": "3000",
        "4100": "4000", "4200": "4000", "4300": "4000",
        "5100": "5000",
        "5110": "5100", "5120": "5100",
        "5200": "5000",
        "5210": "5200", "5220": "5200", "5230": "5200",
        "5300": "5000", "5400": "5000", "5500": "5000", "5600": "5000",
    }

    created = 0
    for acct in accounts:
        existing = db.query(Account).filter(Account.code == acct["code"]).first()
        if not existing:
            db.add(Account(**acct))
            created += 1
    db.commit()

    # Now set parent relationships
    for child_code, parent_code in parent_map.items():
        child = db.query(Account).filter(Account.code == child_code).first()
        parent = db.query(Account).filter(Account.code == parent_code).first()
        if child and parent and child.parent_id != parent.id:
            child.parent_id = parent.id
    db.commit()

    print(f"  Accounts: {created} created, {len(accounts) - created} already existed")


def seed_categories(db):
    """
    3-level spending category hierarchy, matching the structure in the Excel List sheet.
    Level 0 = Type, Level 1 = Category, Level 2 = Subcategory
    """
    categories = [
        # Level 0 — top-level groupings
        {"name": "Essential Expenses", "level": 0, "color_hex": "#3B82F6", "icon": "home"},
        {"name": "Discretionary",      "level": 0, "color_hex": "#8B5CF6", "icon": "star"},
        {"name": "Income",             "level": 0, "color_hex": "#10B981", "icon": "trending-up"},
        {"name": "Transfer",           "level": 0, "color_hex": "#6B7280", "icon": "arrow-left-right"},
        {"name": "Investment",         "level": 0, "color_hex": "#F59E0B", "icon": "bar-chart-2"},

        # Level 1 — under Essential Expenses
        {"name": "Housing",   "level": 1, "parent_name": "Essential Expenses", "color_hex": "#3B82F6", "icon": "home"},
        {"name": "Food",      "level": 1, "parent_name": "Essential Expenses", "color_hex": "#EF4444", "icon": "utensils"},
        {"name": "Health",    "level": 1, "parent_name": "Essential Expenses", "color_hex": "#10B981", "icon": "heart"},
        {"name": "Transport", "level": 1, "parent_name": "Essential Expenses", "color_hex": "#6366F1", "icon": "car"},

        # Level 1 — under Discretionary
        {"name": "Shopping",       "level": 1, "parent_name": "Discretionary", "color_hex": "#8B5CF6", "icon": "shopping-bag"},
        {"name": "Entertainment",  "level": 1, "parent_name": "Discretionary", "color_hex": "#EC4899", "icon": "music"},
        {"name": "Travel",         "level": 1, "parent_name": "Discretionary", "color_hex": "#14B8A6", "icon": "plane"},
        {"name": "Coffee",         "level": 1, "parent_name": "Discretionary", "color_hex": "#92400E", "icon": "coffee"},

        # Level 1 — under Income
        {"name": "Salary",          "level": 1, "parent_name": "Income", "color_hex": "#059669", "icon": "briefcase"},
        {"name": "Side Income",     "level": 1, "parent_name": "Income", "color_hex": "#065F46", "icon": "dollar-sign"},
        {"name": "Investment Income","level": 1, "parent_name": "Income", "color_hex": "#D97706", "icon": "trending-up"},

        # Level 2 — under Housing
        {"name": "Rent",      "level": 2, "parent_name": "Housing", "color_hex": "#3B82F6", "icon": "key"},
        {"name": "Utilities", "level": 2, "parent_name": "Housing", "color_hex": "#60A5FA", "icon": "zap"},

        # Level 2 — under Food
        {"name": "Groceries",  "level": 2, "parent_name": "Food", "color_hex": "#EF4444", "icon": "shopping-cart"},
        {"name": "Dining Out", "level": 2, "parent_name": "Food", "color_hex": "#F87171", "icon": "utensils"},
    ]

    created = 0
    # Two-pass: first create all level-0, then levels 1+
    for level in [0, 1, 2]:
        for cat in [c for c in categories if c["level"] == level]:
            existing = db.query(Category).filter(Category.name == cat["name"]).first()
            if existing:
                continue

            parent_id = None
            if "parent_name" in cat:
                parent = db.query(Category).filter(Category.name == cat["parent_name"]).first()
                if parent:
                    parent_id = parent.id

            db.add(Category(
                name=cat["name"],
                level=cat["level"],
                parent_id=parent_id,
                color_hex=cat.get("color_hex"),
                icon=cat.get("icon"),
            ))
            created += 1
        db.commit()

    total = len(categories)
    print(f"  Categories: {created} created, {total - created} already existed")


def main():
    print("Seeding chart of accounts...")
    db = SessionLocal()
    try:
        seed_account_types(db)
        seed_accounts(db)
        seed_categories(db)
        print("\n✓ Seed complete. Run the API server and check http://localhost:8000/api/accounts")
    finally:
        db.close()


if __name__ == "__main__":
    main()
