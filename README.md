# Taipei Finance

A local personal finance web app built to replace a Google Sheets / Excel workflow.
Tracks NTD and USD accounts, investments, property, and a family loan using proper
double-entry accounting.

## Tech Stack

| Layer | Tool | Why |
|---|---|---|
| Backend | Python + FastAPI | Readable, fast, great for data |
| Database | SQLite | Local file, zero setup, private |
| ORM + Migrations | SQLAlchemy + Alembic | Industry standard |
| Frontend | React + Vite + TypeScript | Modern, huge community |
| UI | shadcn/ui + Tailwind CSS | Beautiful defaults |
| Charts | Recharts | React-native charting |

## Local Setup

### Prerequisites
- Python 3.11+
- Node.js 20+
- Git

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Create the database
alembic upgrade head

# Seed the chart of accounts
python scripts/seed_chart_of_accounts.py

# Start the API server
uvicorn app.main:app --reload
# → http://localhost:8000
# → http://localhost:8000/docs  (interactive API docs)
```

### Frontend

```bash
cd frontend
npm install
npm run dev
# → http://localhost:5173
```

## Learn As You Go

- [docs/accounting-primer.md](docs/accounting-primer.md) — What double-entry accounting means in plain English
- [docs/chart-of-accounts.md](docs/chart-of-accounts.md) — All accounts in this app and how they map to real-world accounts

## Git Workflow

Work happens in feature branches, merged to `main` only when stable:

```bash
git checkout -b feature/transaction-form
# ... make changes ...
git add specific-file.py
git commit -m "feat: add double-entry transaction form"
git checkout main
git merge feature/transaction-form
```

### Commit Message Format

```
feat: add a new feature
fix: correct a bug
docs: update documentation
chore: setup, config changes
refactor: restructure code without changing behaviour
```

## Privacy Note

The `.gitignore` excludes `*.db`, `*.xlsx`, and `backend/data/` — your actual financial
data never gets committed to the repository.
