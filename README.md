# PFMS — Personal Finance Management System

**Premium Personal Finance Management System** built for real-world use in Tanzania and East Africa.

Fully bilingual (English / Kiswahili) • TZS-first • M-Pesa ready • Modern architecture

---

## Project Structure

```text
pfms-personal-finance/
├── frontend/                 # Beautiful vanilla JS SPA (localStorage prototype)
├── backend/                  # Production-ready FastAPI backend
│   ├── app/
│   │   ├── api/             # Route modules
│   │   ├── core/            # Config, DB, security, dependencies
│   │   ├── domain/          # Business constants
│   │   ├── models/          # SQLAlchemy models
│   │   ├── schemas/         # Pydantic schemas
│   │   └── services/        # Business logic
│   ├── pyproject.toml
│   ├── .env.example
│   └── README.md
├── docker-compose.yml        # (coming)
└── README.md
```

---

## Features

### Frontend (Prototype)
- Modern dashboard with KPIs & insights
- Budget tracking with progress bars
- Income & Expense management
- Savings goals + contributions
- Investment portfolio
- Debts & Loans with repayments
- Financial goals
- Budget vs Actual analytics
- Reports & Financial Journal
- Calendar view
- Full English ↔ Kiswahili
- Currency switcher (TZS, USD, EUR, KES, GBP)
- LocalStorage persistence + realistic demo data

### Backend (Production)
- JWT Authentication (access + refresh tokens)
- Multi-user with proper ownership checks
- Full CRUD for all entities
- Advanced insights (overview, variance, portfolio, calendar, notifications, search)
- CSV export
- Demo data seeder (Tanzanian household)
- Clean layered architecture
- SQLite (dev) / PostgreSQL ready

---

## Quick Start — Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

cp .env.example .env
# Important: change SECRET_KEY

uvicorn app.main:app --reload --port 8000
```

- API Docs: http://localhost:8000/docs
- Health: http://localhost:8000/health

---

## Quick Start — Frontend

Open `frontend/index.html` (or the original `index.html`) directly in Chrome.

---

## Tech Stack

| Layer      | Technology                          |
|------------|-------------------------------------|
| Frontend   | HTML5, CSS3, Vanilla JS, Chart.js, Lucide |
| Backend    | FastAPI, SQLAlchemy 2, Pydantic v2, JWT, bcrypt |
| Database   | SQLite (default) / PostgreSQL       |
| Auth       | JWT Access + Refresh tokens         |

---

## Roadmap

- [x] Professional backend structure
- [ ] Connect frontend to real API
- [ ] Docker + docker-compose
- [ ] Alembic migrations
- [ ] Unit & integration tests
- [ ] Production deployment guide

---

**Built with care for real personal finance needs in Tanzania.**
