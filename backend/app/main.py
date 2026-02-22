"""
main.py — FastAPI application entry point.

To run the server:
    uvicorn app.main:app --reload

Then open:
    http://localhost:8000/docs   ← Interactive API documentation (try every endpoint here!)
    http://localhost:8000/redoc  ← Alternative documentation view
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import accounts, transactions, analytics

app = FastAPI(
    title="Taipei Finance API",
    description="Personal finance tracker with double-entry accounting",
    version="0.1.0",
)

# ── CORS ──────────────────────────────────────────────────────────────────────
# Allows the React frontend (running on localhost:5173) to call this API.
# This is safe because we're only allowing localhost origins.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ────────────────────────────────────────────────────────────────────
app.include_router(accounts.router, prefix="/api")
app.include_router(transactions.router, prefix="/api")
app.include_router(analytics.router, prefix="/api")


@app.get("/")
def root():
    return {
        "message": "Taipei Finance API is running",
        "docs": "http://localhost:8000/docs",
    }


@app.get("/health")
def health():
    return {"status": "ok"}
