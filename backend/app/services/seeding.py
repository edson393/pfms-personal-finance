from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.constants import (
    DEFAULT_RATES,
    EXPENSE_CATEGORIES,
    INCOME_CATEGORIES,
    PAYMENT_METHODS,
)
from app.models import Category, ExchangeRate, PaymentMethod, User
from app.models.base import money


def seed_exchange_rates(db: Session) -> None:
    existing = db.get(ExchangeRate, "TZS")
    if existing is not None:
        return
    for code, per_unit in DEFAULT_RATES.items():
        db.add(ExchangeRate(currency=code, tzs_per_unit=money(per_unit)))
    db.commit()


def provision_user_catalog(db: Session, user: User) -> None:
    for name in INCOME_CATEGORIES:
        db.add(Category(user_id=user.id, name=name, kind="income", is_system=True))
    for name in EXPENSE_CATEGORIES:
        db.add(Category(user_id=user.id, name=name, kind="expense", is_system=True))
    for name in PAYMENT_METHODS:
        db.add(PaymentMethod(user_id=user.id, name=name, is_system=True))


def category_for(db: Session, user_id: str, kind: str, name: str) -> Category:
    category = db.scalar(
        select(Category).where(Category.user_id == user_id, Category.kind == kind, Category.name == name)
    )
    if category is None:
        raise LookupError(name)
    return category


def method_for(db: Session, user_id: str, name: str) -> PaymentMethod | None:
    if not name:
        return None
    return db.scalar(select(PaymentMethod).where(PaymentMethod.user_id == user_id, PaymentMethod.name == name))


def clear_financial_data(db: Session, user: User) -> None:
    db.expire(user, ["transactions", "budgets", "savings_goals", "investments", "debts", "goals", "journal_entries"])
    for collection in (
        list(user.transactions),
        list(user.budgets),
        list(user.goals),
        list(user.debts),
        list(user.investments),
        list(user.savings_goals),
        list(user.journal_entries),
    ):
        for record in collection:
            db.delete(record)
    db.flush()


def decimal(value: int | str) -> Decimal:
    return money(value)
