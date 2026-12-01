# PFMS — Personal Finance Management System

**A complete, professional Personal Finance Management System** designed for real-world use in Tanzania and East Africa.

Bilingual (English / Kiswahili) · TZS-first · M-Pesa ready · Modern architecture

---

## Project Structure

```text
pfms-personal-finance/
├── frontend/                  # Beautiful SPA
│   ├── index.html             # Main application
│   ├── login.html             # Authentication page
│   ├── js/
│   │   ├── api.js             # Backend API client
│   │   ├── app.js             # Application logic
│   │   ├── data.js            # Demo data + localStorage fallback
│   │   └── i18n.js            # English / Kiswahili
│   └── css/
│       └── styles.css
├── backend/                   # Production FastAPI backend
│   ├── app/
│   │   ├── api/               # Routes
│   │   ├── core/              # Config, security, database
│   │   ├── models/            # SQLAlchemy models
│   │   ├── schemas/           # Pydantic schemas
│   │   └── services/          # Business logic
│   ├── Dockerfile
│   ├── pyproject.toml
│   └── .env.example
├── docker-compose.yml
└── README.md
```

---

## Quick Start (Recommended)

### 1. Start the Backend

```bash
cd backend
python -m venv .venv

# Windows PowerShell
.venv\Scripts\Activate.ps1

# Mac / Linux
source .venv/bin/activate

pip install -e ".[dev]"
cp .env.example .env

uvicorn app.main:app --reload --port 8000
```

Backend will be available at:
- http://localhost:8000          → Landing page
- http://localhost:8000/docs     → Interactive API docs

### 2. Open the Frontend

**Option A – Offline Demo (no backend needed)**  
Just open `frontend/index.html` in Chrome.

**Option B – Connected to Backend**  
1. Open `frontend/login.html` in Chrome
2. Create an account or sign in
3. The app will use the real API + database

---

## Features

### Frontend
- Modern dashboard with KPIs & charts
- Budget management with progress tracking
- Income & Expense tracking
- Savings goals + contributions
- Investment portfolio
- Debts & Loans with repayments
- Financial goals
- Budget vs Actual analytics
- Reports & Financial Journal
- Calendar view
- Full English ↔ Kiswahili support
- Currency switcher (TZS, USD, EUR, KES, GBP)

### Backend
- JWT Authentication (Access + Refresh tokens)
- Multi-user with ownership isolation
- Full CRUD for all entities
- Advanced insights engine
- CSV export
- Realistic Tanzanian demo data seeder
- SQLite (dev) / PostgreSQL ready

---

## Tech Stack

| Layer     | Technology                                      |
|-----------|-------------------------------------------------|
| Frontend  | HTML5, CSS3, Vanilla JS, Chart.js, Lucide      |
| Backend   | FastAPI, SQLAlchemy 2, Pydantic v2, JWT, bcrypt |
| Database  | SQLite (default) / PostgreSQL                   |
| Auth      | JWT Access + Refresh tokens                     |

---

## Docker (Optional)

```bash
docker compose up --build
```

API → http://localhost:8000  
Postgres → localhost:5432

---

## Development Notes

- All money is stored in **TZS** (Tanzanian Shillings)
- The frontend can work fully offline with localStorage demo data
- When logged in, the frontend uses the real backend API
- Demo data can be loaded via the API (`POST /api/v1/workspace/demo`)

---

**Built for real personal finance needs in Tanzania.**
