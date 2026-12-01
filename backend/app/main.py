import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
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
    description=(
        "Backend for the PFMS prototype: income and expenses, budgets, savings, "
        "investments, debts, goals, journal, calendar, and reports. "
        "Amounts are stored in Tanzanian shillings (TZS)."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/health", tags=["System"])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/", tags=["System"])
def root() -> dict[str, str]:
    return {"name": "PFMS API", "docs": "/docs", "health": "/health"}
