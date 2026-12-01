from datetime import date, timedelta
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import Select
from sqlalchemy.orm import Session

from app.models.base import money


def clean_text(value: str | None) -> str | None:
    if value is None:
        return None
    stripped = value.strip()
    return stripped or None


def percent(part: Decimal, whole: Decimal) -> Decimal:
    if whole == 0:
        return Decimal("0.0")
    return (part / whole * Decimal("100")).quantize(Decimal("0.1"))


def change_percent(current: Decimal, previous: Decimal) -> Decimal | None:
    if previous == 0:
        return None
    return ((current - previous) / previous * Decimal("100")).quantize(Decimal("0.1"))


def period_bounds(period: str, today: date | None = None) -> tuple[date | None, date | None]:
    today = today or date.today()
    if period == "all":
        return None, None
    if period == "today":
        return today, today
    if period == "week":
        start = today - timedelta(days=(today.weekday() + 1) % 7)
        return start, start + timedelta(days=6)
    if period == "month":
        start = today.replace(day=1)
        if today.month == 12:
            end = date(today.year, 12, 31)
        else:
            end = date(today.year, today.month + 1, 1) - timedelta(days=1)
        return start, end
    if period == "year":
        return date(today.year, 1, 1), date(today.year, 12, 31)
    raise HTTPException(status_code=422, detail="Unknown period")


def previous_period_bounds(period: str, today: date | None = None) -> tuple[date | None, date | None]:
    start, end = period_bounds(period, today)
    if start is None or end is None or period == "all":
        return None, None
    if period == "today":
        previous = start - timedelta(days=1)
        return previous, previous
    if period == "week":
        return start - timedelta(days=7), end - timedelta(days=7)
    if period == "month":
        prev_end = start - timedelta(days=1)
        return prev_end.replace(day=1), prev_end
    return date(start.year - 1, 1, 1), date(start.year - 1, 12, 31)


def apply_range(stmt: Select, column, start: date | None, end: date | None) -> Select:
    if start is not None:
        stmt = stmt.where(column >= start)
    if end is not None:
        stmt = stmt.where(column <= end)
    return stmt


def owned(db: Session, model, record_id: str, user_id: str):
    record = db.get(model, record_id)
    owner_id = getattr(record, "user_id", None) if record is not None else None
    if record is None or owner_id != user_id:
        raise HTTPException(status_code=404, detail="Not found")
    return record


def as_money(value) -> Decimal:
    return money(value or 0)
