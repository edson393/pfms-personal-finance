import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from sqlalchemy.exc import OperationalError

from app.api.router import api_router
from app.core.config import settings
from app.core.database import SessionLocal, engine
from app.models import Base
from app.services.seeding import seed_exchange_rates

log = logging.getLogger("pfms")


def init_database() -> None:
    if settings.database_url.startswith("sqlite"):
        Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_exchange_rates(db)
    except OperationalError:
        db.rollback()
        log.warning("Database schema is not ready. Run: alembic upgrade head")
    finally:
        db.close()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_database()
    yield


app = FastAPI(
    title="PFMS API",
    version="1.0.0",
    summary="Personal Finance Management System",
    description="""
## PFMS — Personal Finance Management System

A modern, production-ready backend for personal finance management, designed with Tanzanian users in mind.

### Key Features
- **JWT Authentication** (Access + Refresh tokens)
- **Multi-user** with proper ownership isolation
- **Transactions** (Income & Expenses) + CSV export
- **Budgets** with variance analysis
- **Savings Goals** + contributions tracking
- **Investment Portfolio** + valuations
- **Debts & Loans** with repayments
- **Financial Goals** (with optional debt linking)
- **Financial Journal**
- **Insights**: Overview, Trends, Budget vs Actual, Portfolio, Calendar, Reports, Notifications, Search
- **Demo Data** (realistic Tanzanian household)

### Primary Currency
All amounts are stored in **Tanzanian Shillings (TZS)**.

### Documentation
- Interactive docs: `/docs`
- Alternative docs: `/redoc`
""",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    contact={
        "name": "PFMS Support",
        "url": "https://github.com/edson393/pfms-personal-finance",
    },
    license_info={
        "name": "MIT",
    },
)

# CORS: JWT is sent via Authorization header (not cookies).
# allow_credentials=True + origins="*" is rejected by browsers.
# Explicit localhost origins so PyCharm (63342) and Live Server work.
_cors_origins = settings.cors_origin_list
if _cors_origins == ["*"]:
    _cors_origins = [
        "http://localhost:63342",
        "http://127.0.0.1:63342",
        "http://localhost:5500",
        "http://127.0.0.1:5500",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "null",  # file:// opens
    ]

app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/health", tags=["System"], summary="Health Check")
def health() -> dict[str, str]:
    """Simple health endpoint used by load balancers and monitoring."""
    return {"status": "ok", "service": "PFMS API", "version": "1.0.0"}


@app.get("/", response_class=HTMLResponse, tags=["System"], include_in_schema=False)
def root():
    """Beautiful landing page for the API."""
    return """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>PFMS API</title>
  <style>
    :root {
      --bg: #0f172a;
      --card: #1e293b;
      --accent: #10b981;
      --text: #f8fafc;
      --muted: #94a3b8;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
      background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
      color: var(--text);
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 24px;
    }
    .card {
      background: var(--card);
      border-radius: 20px;
      padding: 48px 40px;
      max-width: 520px;
      width: 100%;
      box-shadow: 0 25px 50px -12px rgb(0 0 0 / 0.4);
      border: 1px solid rgba(255,255,255,0.06);
      text-align: center;
    }
    .logo {
      width: 64px;
      height: 64px;
      background: linear-gradient(135deg, #10b981, #059669);
      border-radius: 16px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 28px;
      font-weight: 700;
      margin: 0 auto 24px;
      color: white;
    }
    h1 {
      font-size: 28px;
      font-weight: 700;
      letter-spacing: -0.03em;
      margin-bottom: 8px;
    }
    .subtitle {
      color: var(--muted);
      font-size: 15px;
      margin-bottom: 32px;
      line-height: 1.5;
    }
    .links {
      display: flex;
      flex-direction: column;
      gap: 12px;
    }
    a {
      display: flex;
      align-items: center;
      justify-content: center;
      gap: 10px;
      padding: 14px 20px;
      border-radius: 12px;
      text-decoration: none;
      font-weight: 600;
      font-size: 15px;
      transition: all 0.2s;
    }
    .primary {
      background: var(--accent);
      color: white;
    }
    .primary:hover {
      background: #059669;
      transform: translateY(-1px);
    }
    .secondary {
      background: rgba(255,255,255,0.06);
      color: var(--text);
      border: 1px solid rgba(255,255,255,0.1);
    }
    .secondary:hover {
      background: rgba(255,255,255,0.1);
    }
    .footer {
      margin-top: 32px;
      font-size: 13px;
      color: var(--muted);
    }
  </style>
</head>
<body>
  <div class="card">
    <div class="logo">P</div>
    <h1>PFMS API</h1>
    <p class="subtitle">
      Personal Finance Management System<br />
      Production-ready backend · TZS first · JWT Auth
    </p>
    <div class="links">
      <a class="primary" href="/docs">Open Interactive Docs (Swagger)</a>
      <a class="secondary" href="/redoc">Open ReDoc Documentation</a>
      <a class="secondary" href="/health">Health Check</a>
    </div>
    <div class="footer">
      Version 1.0.0 · Built for real-world use in Tanzania
    </div>
  </div>
</body>
</html>
"""


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    log.exception("Unhandled error: %s", exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "An unexpected error occurred. Please try again later."},
    )
