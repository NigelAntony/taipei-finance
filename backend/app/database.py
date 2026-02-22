"""
database.py — SQLAlchemy engine and session setup.

SQLite stores all data in a single file: backend/data/finance.db
This file is gitignored so your financial data never leaves your machine.
"""
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# ── Database file location ─────────────────────────────────────────────────────
# Resolves to: backend/data/finance.db  (relative to this file's location)
DB_DIR = Path(__file__).resolve().parent.parent / "data"
DB_DIR.mkdir(exist_ok=True)
DATABASE_URL = f"sqlite:///{DB_DIR / 'finance.db'}"

# ── SQLAlchemy engine ──────────────────────────────────────────────────────────
# check_same_thread=False is required for SQLite when used with FastAPI's
# async request handling (multiple threads may access the same connection).
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=False,  # Set to True to print every SQL statement (useful for debugging)
)

# ── Session factory ────────────────────────────────────────────────────────────
# SessionLocal() creates a new database session for each request.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# ── Base class for all models ──────────────────────────────────────────────────
class Base(DeclarativeBase):
    pass


# ── Dependency for FastAPI routes ──────────────────────────────────────────────
def get_db():
    """
    FastAPI dependency that provides a database session per request.
    The session is automatically closed when the request finishes.

    Usage in a route:
        @router.get("/something")
        def read_something(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
