# Double-Entry Accounting — A Plain-English Guide

This document explains the accounting concepts used in this app. You don't need a finance
background — just read through this once before entering your first transaction.

---

## The Core Idea

Every financial event involves at least **two accounts**. Money doesn't appear or disappear —
it moves from one place to another (or changes form).

When you pay rent:
- Your bank account goes DOWN (less cash)
- Your rent expense goes UP (you spent money on housing)

Both sides of that event are recorded. This is why it's called "double-entry."

---

## The Accounting Equation

Everything in accounting follows one fundamental rule:

```
Assets = Liabilities + Equity
```

- **Assets** — things you own: bank accounts, cash, investments, property
- **Liabilities** — things you owe: credit card balance, loans
- **Equity** — what's left over (your net worth): Assets minus Liabilities

This equation must always stay balanced. Every transaction you enter keeps it in balance.

---

## Debits and Credits

This is where most people get confused. "Debit" does NOT mean "money leaves."
"Credit" does NOT mean "money arrives." Those meanings come from your bank's perspective, not accounting's.

In double-entry accounting:
- **Debit** = the left side of a journal entry
- **Credit** = the right side of a journal entry

Each type of account has a "normal balance" — the side that makes it go UP:

| Account Type | Goes UP with | Goes DOWN with |
|---|---|---|
| Assets (bank, cash, property) | **Debit** | Credit |
| Expenses (rent, food, shopping) | **Debit** | Credit |
| Liabilities (credit card, loans) | Credit | **Debit** |
| Revenue (salary, returns) | Credit | **Debit** |
| Equity (net worth) | Credit | **Debit** |

The golden rule: **every journal entry must have equal total debits and total credits.**

---

## Real Examples from Your Finances

### Salary arrives in FEIB NTD account

```
DEBIT  FEIB NTD Checking  +85,000 NTD    ← asset goes UP (more cash)
CREDIT Salary Income       +85,000 NTD    ← revenue goes UP (income earned)

Total debits = Total credits = 85,000 ✓
```

### Pay rent from FEIB NTD account

```
DEBIT  Housing: Rent       +25,000 NTD    ← expense goes UP (cost incurred)
CREDIT FEIB NTD Checking   -25,000 NTD    ← asset goes DOWN (cash paid)

Total debits = Total credits = 25,000 ✓
```

### Credit card purchase (coffee + shopping)

```
DEBIT  Food: Coffee          +800 NTD     ← expense UP
DEBIT  Shopping            +2,400 NTD     ← expense UP
CREDIT FEIB Credit Card    -3,200 NTD     ← liability UP (you now owe more)

Total debits = Total credits = 3,200 ✓
```

### Pay off credit card bill

```
DEBIT  FEIB Credit Card    -3,200 NTD     ← liability DOWN (you owe less)
CREDIT FEIB NTD Checking   -3,200 NTD     ← asset DOWN (cash paid)

Total debits = Total credits = 3,200 ✓
```

### Buy land with family loan

```
DEBIT  Land - [Location]  +4,000,000 NTD  ← asset UP (you own land now)
CREDIT Family Loan        +4,000,000 NTD  ← liability UP (you owe family)

Total debits = Total credits = 4,000,000 ✓
Net worth impact = ZERO (asset and liability cancel out)
```

### Repay part of family loan

```
DEBIT  Family Loan           -50,000 NTD  ← liability DOWN (you owe less)
CREDIT FEIB NTD Checking     -50,000 NTD  ← asset DOWN (cash paid)

Total debits = Total credits = 50,000 ✓
Net worth improves by 50,000 (liability shrinks, asset shrinks equally — but equity rises)
```

---

## How the App Enforces This

When you create a transaction in the app, the form shows:

```
Total Debits:  25,000
Total Credits: 25,000
Difference:    0  ✓  BALANCED
```

If the difference is anything other than zero, the app won't let you save. This prevents
any accidental mistakes from corrupting your financial data.

---

## Your Chart of Accounts

See [chart-of-accounts.md](chart-of-accounts.md) for the full list of accounts in this app
and what each one represents.
