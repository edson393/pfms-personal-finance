# PFMS Backend API

Professional FastAPI backend for the **Personal Finance Management System**.

## Features

- JWT Authentication (access + refresh tokens)
- Full multi-user support with ownership checks
- Transactions (income/expense) + CSV export
- Budgets with variance analysis
- Savings goals + contributions
- Investment portfolio + valuations
- Debts & repayments
- Financial goals (with optional debt linking)
- Financial journal
- Insights: overview, series, budget variance, portfolio, calendar, reports, notifications, search
- Demo data loader (Tanzanian context)
- Currency rates support

## Tech Stack

- **FastAPI** + Uvicorn
- **SQLAlchemy 2.0** (async-ready style)
- **Pydantic v2** + pydantic-settings
- **JWT** (PyJWT) + bcrypt
- **SQLite** (default) / PostgreSQL ready
- Alembic ready

## Quick Start

```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

cp .env.example .env
# Edit SECRET_KEY in .env

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open interactive docs: [http://localhost:8000/docs](http://localhost:8000/docs)

## Project Structure

```
backend/
├── app/
│   ├── api/              # Route modules
│   ├── core/             # Config, database, security, deps
│   ├── domain/           # Constants
│   ├── models/           # SQLAlchemy models
│   ├── schemas/          # Pydantic schemas
│   ├── services/         # Business logic
│   └── main.py
├── pyproject.toml
├── .env.example
└── README.md
```

## Key Endpoints

| Area | Prefix |
|------|--------|
| Auth | `/api/v1/auth/*` |
| Me | `/api/v1/me` |
| Catalog | `/api/v1/catalog` |
| Transactions | `/api/v1/transactions` |
| Budgets | `/api/v1/budgets` |
| Savings | `/api/v1/savings-goals` |
| Investments | `/api/v1/investments` |
| Debts | `/api/v1/debts` |
| Goals | `/api/v1/goals` |
| Journal | `/api/v1/journal` |
| Insights | `/api/v1/insights/*` |

## Production Notes

- Change `SECRET_KEY`
- Use PostgreSQL
- Set proper `CORS_ORIGINS`
- Run behind a reverse proxy (Nginx / Caddy)
- Enable HTTPS
