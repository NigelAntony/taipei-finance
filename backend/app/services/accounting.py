"""
accounting.py — Core double-entry accounting validation.

This is the most important business logic file in the project.
It enforces the fundamental rule of double-entry accounting:
    SUM(all debit NTD amounts) == SUM(all credit NTD amounts)

This function is called by:
  1. The API when creating or updating a journal entry
  2. The Excel importer when processing historical transactions

If validation fails, an error is raised and nothing is written to the database.
"""
from decimal import Decimal, ROUND_HALF_UP
from typing import TypedDict

from fastapi import HTTPException


class LineInput(TypedDict):
    """Shape of one debit/credit line for validation purposes."""
    debit_amount_ntd: float | int
    credit_amount_ntd: float | int


def validate_journal_entry(lines: list[LineInput]) -> None:
    """
    Validate that a proposed journal entry balances.

    Args:
        lines: List of proposed journal lines, each with debit_amount_ntd and credit_amount_ntd.

    Raises:
        HTTPException 400 if:
          - Fewer than 2 lines are provided
          - Any line has both debit and credit non-zero
          - Any line has both debit and credit as zero
          - Total debits != total credits (off by more than 0.01 NTD to handle rounding)

    Examples:
        # Valid rent payment
        validate_journal_entry([
            {"debit_amount_ntd": 25000, "credit_amount_ntd": 0},  # Rent expense
            {"debit_amount_ntd": 0, "credit_amount_ntd": 25000},  # FEIB NTD
        ])

        # Invalid — doesn't balance
        validate_journal_entry([
            {"debit_amount_ntd": 25000, "credit_amount_ntd": 0},
            {"debit_amount_ntd": 0, "credit_amount_ntd": 20000},  # Missing 5,000!
        ])
        # → raises HTTPException(400, "Entry does not balance: debits=25000, credits=20000, difference=5000")
    """
    if len(lines) < 2:
        raise HTTPException(
            status_code=400,
            detail="A journal entry must have at least 2 lines (one debit, one credit).",
        )

    total_debit = Decimal("0")
    total_credit = Decimal("0")

    for i, line in enumerate(lines):
        dr = Decimal(str(line["debit_amount_ntd"]))
        cr = Decimal(str(line["credit_amount_ntd"]))

        # Each line must be either a debit OR a credit — never both, never neither
        if dr > 0 and cr > 0:
            raise HTTPException(
                status_code=400,
                detail=f"Line {i + 1} has both a debit and a credit amount. "
                       "Each line must be one or the other, not both.",
            )
        if dr == 0 and cr == 0:
            raise HTTPException(
                status_code=400,
                detail=f"Line {i + 1} has no debit or credit amount. "
                       "Every line must have a non-zero amount.",
            )
        if dr < 0 or cr < 0:
            raise HTTPException(
                status_code=400,
                detail=f"Line {i + 1} has a negative amount. "
                       "Amounts must always be positive — use the debit/credit columns to indicate direction.",
            )

        total_debit += dr
        total_credit += cr

    # Allow a tiny rounding tolerance (0.01 NTD) to account for floating-point arithmetic
    difference = abs(total_debit - total_credit)
    tolerance = Decimal("0.01")

    if difference > tolerance:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Entry does not balance. "
                f"Total debits: {total_debit:,.2f} NTD, "
                f"Total credits: {total_credit:,.2f} NTD, "
                f"Difference: {difference:,.2f} NTD. "
                "Adjust your amounts so debits equal credits."
            ),
        )


def compute_account_balance(account_normal_balance: str, lines: list) -> Decimal:
    """
    Compute the current balance of an account from its journal lines.

    The balance depends on the account type's "normal balance":
      - ASSET and EXPENSE accounts: balance = total debits - total credits
        (these accounts go UP when debited)
      - LIABILITY, EQUITY, REVENUE accounts: balance = total credits - total debits
        (these accounts go UP when credited)

    Args:
        account_normal_balance: "DEBIT" or "CREDIT" (from AccountType.normal_balance)
        lines: List of JournalLine objects for this account

    Returns:
        Decimal balance in the account's native currency (positive = normal, negative = overdraft)
    """
    total_debit = sum((Decimal(str(line.debit_amount)) for line in lines), Decimal("0"))
    total_credit = sum((Decimal(str(line.credit_amount)) for line in lines), Decimal("0"))

    if account_normal_balance == "DEBIT":
        # Assets and Expenses: debits increase the balance
        return (total_debit - total_credit).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    else:
        # Liabilities, Equity, Revenue: credits increase the balance
        return (total_credit - total_debit).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def compute_account_balance_ntd(account_normal_balance: str, lines: list) -> Decimal:
    """Same as compute_account_balance but uses the stored NTD equivalents."""
    total_debit = sum((Decimal(str(line.debit_amount_ntd)) for line in lines), Decimal("0"))
    total_credit = sum((Decimal(str(line.credit_amount_ntd)) for line in lines), Decimal("0"))

    if account_normal_balance == "DEBIT":
        return (total_debit - total_credit).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    else:
        return (total_credit - total_debit).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
