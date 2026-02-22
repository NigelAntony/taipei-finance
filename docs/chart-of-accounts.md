# Chart of Accounts

Every account in the system has a numeric code. The first digit tells you the type:

| Code Range | Type | Normal Balance |
|---|---|---|
| 1xxx | Assets | Debit |
| 2xxx | Liabilities | Credit |
| 3xxx | Equity | Credit |
| 4xxx | Revenue (Income) | Credit |
| 5xxx | Expenses | Debit |

---

## Assets (1xxx)

| Code | Account | Currency | Description |
|---|---|---|---|
| 1100 | FEIB NTD Checking | NTD | Main NTD bank account (A1 in spreadsheet) |
| 1200 | FEIB USD Checking | USD | USD bank account — shows both USD and NTD equivalent (A2) |
| 1300 | TD Ameritrade | USD | Brokerage investment account (A3) |
| 1400 | Cash | NTD | Physical cash on hand (A4) |
| 1500 | Land | NTD | Land asset — added at purchase price, manually revalued |

## Liabilities (2xxx)

| Code | Account | Currency | Description |
|---|---|---|---|
| 2100 | FEIB Credit Card | NTD | Outstanding credit card balance (C1) |
| 2200 | Family Loan — Land | NTD | Loan from family to purchase land |

## Equity (3xxx)

| Code | Account | Currency | Description |
|---|---|---|---|
| 3100 | Opening Balance Equity | NTD | Used during data import to establish starting balances |

## Revenue / Income (4xxx)

| Code | Account | Currency | Description |
|---|---|---|---|
| 4100 | Salary | NTD | Regular employment income |
| 4200 | Investment Returns | USD | Dividends, gains from TD Ameritrade |
| 4300 | Other Income | NTD | Rental income, side income, transfers in |

## Expenses (5xxx)

| Code | Account | Currency | Description |
|---|---|---|---|
| 5100 | Housing | NTD | Parent category |
| 5110 |   Rent | NTD | Monthly rent payments |
| 5120 |   Utilities | NTD | Electricity, water, internet |
| 5200 | Food | NTD | Parent category |
| 5210 |   Groceries | NTD | Supermarket shopping |
| 5220 |   Dining Out | NTD | Restaurants, takeaway |
| 5230 |   Coffee | NTD | Cafes, coffee shops |
| 5300 | Health | NTD | Medical, pharmacy, gym |
| 5400 | Shopping | NTD | Clothing, household items, online shopping |
| 5500 | Travel | NTD | Transport, flights, accommodation |
| 5600 | Entertainment | NTD | Events, subscriptions, activities |

---

## Adding New Accounts

To add a new account, use the Settings page in the app, or run a new Alembic migration.
Follow the coding pattern: use the next available code within the appropriate range.
