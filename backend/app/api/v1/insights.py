from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models import ExchangeRate, Transaction, User
from app.schemas.common import RateRead
from app.schemas.finance import (
    CalendarRead,
    HealthRead,
    NotificationRead,
    OverviewRead,
    PortfolioRead,
    ReportRead,
    SearchRead,
    SeriesPoint,
    VarianceReport,
)
from app.services.demo import load_demo
from app.services.insights import (
    budget_variance,
    calendar,
    health,
    notifications,
    overview,
    portfolio,
    reports,
    search,
    series,
)
from app.services.seeding import clear_financial_data

router = APIRouter(tags=["Insights"])


@router.get("/rates", response_model=list[RateRead])
def rates(db: Annotated[Session, Depends(get_db)]) -> list[ExchangeRate]:
    return list(db.scalars(select(ExchangeRate).order_by(ExchangeRate.currency)).all())


@router.get("/insights/overview", response_model=OverviewRead)
def insight_overview(
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    period: str = "month",
) -> OverviewRead:
    return overview(db, user.id, period)


@router.get("/insights/health", response_model=HealthRead)
def insight_health(
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> HealthRead:
    """Financial Health Score (0–100) with transparent factors."""
    return health(db, user.id)


@router.get("/insights/series", response_model=list[SeriesPoint])
def insight_series(
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    months: int = Query(default=6, ge=1, le=24),
) -> list[SeriesPoint]:
    return series(db, user.id, months)


@router.get("/insights/budget-variance", response_model=VarianceReport)
def insight_variance(
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    period: str = "month",
) -> VarianceReport:
    return budget_variance(db, user.id, period)


@router.get("/insights/portfolio", response_model=PortfolioRead)
def insight_portfolio(user: Annotated[User, Depends(get_current_user)], db: Annotated[Session, Depends(get_db)]) -> PortfolioRead:
    return portfolio(db, user.id)


@router.get("/insights/calendar", response_model=CalendarRead)
def insight_calendar(
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    year: int = Query(ge=2000, le=2100),
    month: int = Query(ge=1, le=12),
) -> CalendarRead:
    return calendar(db, user.id, year, month)


@router.get("/insights/reports", response_model=ReportRead)
def insight_reports(
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    period: str = "month",
) -> ReportRead:
    return reports(db, user.id, period)


@router.get("/notifications", response_model=list[NotificationRead])
def list_notifications(user: Annotated[User, Depends(get_current_user)], db: Annotated[Session, Depends(get_db)]) -> list[NotificationRead]:
    return notifications(db, user.id)


@router.get("/search", response_model=SearchRead)
def global_search(
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    q: str = Query(min_length=1, max_length=80),
) -> SearchRead:
    return search(db, user.id, q)


@router.post("/workspace/demo", status_code=204)
def load_demo_workspace(
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    confirm: bool = False,
) -> None:
    existing = db.scalar(select(func.count()).select_from(Transaction).where(Transaction.user_id == user.id))
    if existing and not confirm:
        raise HTTPException(status_code=409, detail="Pass confirm=true to replace existing records with the demo household")
    load_demo(db, user)


@router.delete("/workspace", status_code=204)
def reset_workspace(
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    confirm: bool = False,
) -> None:
    if not confirm:
        raise HTTPException(status_code=409, detail="Pass confirm=true to delete financial records")
    clear_financial_data(db, user)
    db.commit()
