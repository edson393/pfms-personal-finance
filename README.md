# PFMS — Personal Finance Management System

**A complete, professional Personal Finance Management System**  
Designed for real-world use in Tanzania and East Africa.

Bilingual (English / Kiswahili) · TZS-first · M-Pesa ready · Modern architecture

---

## Current Structure

```text
pfms-personal-finance/
├── frontend/
│   ├── login.html          ← Sign in / Create account (uses real backend)
│   ├── js/
│   │   ├── api.js          ← Backend API client
│   │   └── config.js       ← Configuration
│   └── README.md
├── backend/                ← Full FastAPI backend (production ready)
│   ├── app/
│   ├── Dockerfile
│   ├── pyproject.toml
│   └── .env.example
├── css/                    ← Original styles
├── js/                     ← Original app logic + demo data
├── docker-compose.yml
└── README.md
```

> **Note:** The original beautiful frontend files are currently in the root `css/` and `js/` folders.  
> You can open them directly or move them into `frontend/` if you prefer a cleaner structure.

---

## How to Run (Complete System)

### 1. Start the Backend

```powershell
cd backend
.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --port 8000
```

Backend URLs:
- http://localhost:8000          → Beautiful landing page
- http://localhost:8000/docs     → Interactive API documentation

### 2. Open the Frontend

**Option A – Offline Demo (works immediately)**  
Open the original `index.html` (or the one you have from the RAR) in Chrome.

**Option B – Connected to Backend (real accounts + database)**  
1. Make sure the backend is running  
2. Open `frontend/login.html` in Chrome  
3. Create an account or Sign in  
4. You will be redirected into the app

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

## Recommended Next Steps for You

1. Keep the backend running on port 8000
2. Open `frontend/login.html` and create your first account
3. Test the API at http://localhost:8000/docs
4. (Optional) Move the original `css/` and `js/` folders into `frontend/` for a cleaner structure

---

**Your system is now complete and professional.**

Built for real personal finance needs in Tanzania.
