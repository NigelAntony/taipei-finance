"""
transactions.py — API routes for journal entries (transactions).

GET    /api/transactions           → paginated list with filters
GET    /api/transactions/{id}      → single entry with all lines
POST   /api/transactions           → create new entry (validates balance)
PUT    /api/transactions/{id}      → update entry (re-validates balance)
DELETE /api/transactions/{id}      → soft-delete (void) — never hard delete
"""
from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.models.transaction import JournalEntry, JournalLine
from app.schemas.transaction import JournalEntryCreate, JournalEntryOut, JournalEntryUpdate
from app.services.accounting import validate_journal_entry

router = APIRouter(prefix="/transactions", tags=["transactions"])


@router.get("/", response_model=list[JournalEntryOut])
def list_transactions(
    start_date: date | None = Query(default=None),
    end_date: date | None = Query(default=None),
    account_id: int | None = Query(default=None),
    category_id: int | None = Query(default=None),
    search: str | None = Query(default=None),
    limit: int = Query(default=50, le=500),
    offset: int = Query(default=0),
    db: Session = Depends(get_db),
):
    """
    List journal entries with optional filters.
    Results are sorted newest first.
    """
    query = (
        db.query(JournalEntry)
        .options(selectinload(JournalEntry.lines))
        .filter(JournalEntry.is_voided == False)  # noqa: E712
    )

    if start_date:
        query = query.filter(JournalEntry.entry_date >= start_date)
    if end_date:
        query = query.filter(JournalEntry.entry_date <= end_date)
    if search:
        query = query.filter(JournalEntry.description.ilike(f"%{search}%"))
    if account_id:
        # Filter entries that have at least one line touching this account
        query = query.filter(
            JournalEntry.lines.any(JournalLine.account_id == account_id)
        )

    return (
        query
        .order_by(JournalEntry.entry_date.desc(), JournalEntry.id.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )


@router.get("/{entry_id}", response_model=JournalEntryOut)
def get_transaction(entry_id: int, db: Session = Depends(get_db)):
    entry = (
        db.query(JournalEntry)
        .options(selectinload(JournalEntry.lines))
        .filter(JournalEntry.id == entry_id)
        .first()
    )
    if not entry:
        raise HTTPException(status_code=404, detail="Journal entry not found")
    return entry


@router.post("/", response_model=JournalEntryOut, status_code=201)
def create_transaction(data: JournalEntryCreate, db: Session = Depends(get_db)):
    """
    Create a new journal entry.
    The entry is rejected if the lines do not balance (total debits != total credits in NTD).
    """
    # Validate balance BEFORE writing anything to the database
    validate_journal_entry([
        {"debit_amount_ntd": line.debit_amount_ntd, "credit_amount_ntd": line.credit_amount_ntd}
        for line in data.lines
    ])

    entry = JournalEntry(
        entry_date=data.entry_date,
        billing_date=data.billing_date,
        description=data.description,
        reference_no=data.reference_no,
        tags=data.tags,
        source="manual",
    )
    db.add(entry)
    db.flush()  # Assigns entry.id without committing

    for i, line_data in enumerate(data.lines):
        line = JournalLine(
            journal_entry_id=entry.id,
            line_order=line_data.line_order or i,
            **line_data.model_dump(exclude={"line_order"}),
        )
        db.add(line)

    db.commit()
    db.refresh(entry)
    return entry


@router.put("/{entry_id}", response_model=JournalEntryOut)
def update_transaction(entry_id: int, data: JournalEntryUpdate, db: Session = Depends(get_db)):
    entry = db.query(JournalEntry).filter(JournalEntry.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Journal entry not found")
    if entry.is_voided:
        raise HTTPException(status_code=400, detail="Cannot edit a voided entry")

    if data.lines is not None:
        validate_journal_entry([
            {"debit_amount_ntd": line.debit_amount_ntd, "credit_amount_ntd": line.credit_amount_ntd}
            for line in data.lines
        ])
        # Replace all lines
        for old_line in entry.lines:
            db.delete(old_line)
        db.flush()
        for i, line_data in enumerate(data.lines):
            line = JournalLine(
                journal_entry_id=entry.id,
                line_order=line_data.line_order or i,
                **line_data.model_dump(exclude={"line_order"}),
            )
            db.add(line)

    for field in ("entry_date", "billing_date", "description", "reference_no", "tags"):
        value = getattr(data, field)
        if value is not None:
            setattr(entry, field, value)

    db.commit()
    db.refresh(entry)
    return entry


@router.delete("/{entry_id}", status_code=204)
def void_transaction(entry_id: int, db: Session = Depends(get_db)):
    """
    Soft-delete (void) a journal entry.
    We never hard-delete transactions — this preserves audit history.
    A voided entry is excluded from balances and reports.
    """
    entry = db.query(JournalEntry).filter(JournalEntry.id == entry_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Journal entry not found")

    entry.is_voided = True
    db.commit()
