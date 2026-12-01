from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.domain.constants import CURRENCIES, DEBT_TYPES, INVESTMENT_TYPES, LANGUAGES, PERIODS
from app.models import Category, PaymentMethod, Transaction, User
from app.schemas.common import CatalogRead, CategoryCreate, CategoryRead, PaymentMethodCreate, PaymentMethodRead
from app.services.common import clean_text, owned

router = APIRouter(tags=["Catalog"])


@router.get("/catalog", response_model=CatalogRead)
def catalog(user: Annotated[User, Depends(get_current_user)], db: Annotated[Session, Depends(get_db)]) -> CatalogRead:
    categories = db.scalars(select(Category).where(Category.user_id == user.id).order_by(Category.kind, Category.name)).all()
    methods = db.scalars(select(PaymentMethod).where(PaymentMethod.user_id == user.id).order_by(PaymentMethod.name)).all()
    return CatalogRead(
        categories=[CategoryRead.model_validate(item) for item in categories],
        payment_methods=[PaymentMethodRead.model_validate(item) for item in methods],
        investment_types=INVESTMENT_TYPES,
        debt_types=DEBT_TYPES,
        currencies=CURRENCIES,
        languages=LANGUAGES,
        periods=PERIODS,
    )


@router.post("/categories", response_model=CategoryRead, status_code=201)
def create_category(
    body: CategoryCreate,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> Category:
    if body.kind not in {"income", "expense"}:
        raise HTTPException(status_code=422, detail="Kind must be income or expense")
    name = clean_text(body.name)
    if name is None:
        raise HTTPException(status_code=422, detail="Category name is required")
    exists = db.scalar(select(Category).where(Category.user_id == user.id, Category.kind == body.kind, Category.name == name))
    if exists:
        raise HTTPException(status_code=409, detail="That category already exists")
    category = Category(user_id=user.id, name=name, kind=body.kind, is_system=False)
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


@router.delete("/categories/{category_id}", status_code=204)
def delete_category(
    category_id: str,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> None:
    category = owned(db, Category, category_id, user.id)
    if category.is_system:
        raise HTTPException(status_code=409, detail="Built-in categories stay available")
    in_use = db.scalar(select(func.count()).select_from(Transaction).where(Transaction.category_id == category.id))
    if in_use:
        raise HTTPException(status_code=409, detail="Category is used by transactions")
    db.delete(category)
    db.commit()


@router.post("/payment-methods", response_model=PaymentMethodRead, status_code=201)
def create_method(
    body: PaymentMethodCreate,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> PaymentMethod:
    name = clean_text(body.name)
    if name is None:
        raise HTTPException(status_code=422, detail="Payment method name is required")
    exists = db.scalar(select(PaymentMethod).where(PaymentMethod.user_id == user.id, PaymentMethod.name == name))
    if exists:
        raise HTTPException(status_code=409, detail="That payment method already exists")
    method = PaymentMethod(user_id=user.id, name=name, is_system=False)
    db.add(method)
    db.commit()
    db.refresh(method)
    return method


@router.delete("/payment-methods/{method_id}", status_code=204)
def delete_method(
    method_id: str,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> None:
    method = owned(db, PaymentMethod, method_id, user.id)
    if method.is_system:
        raise HTTPException(status_code=409, detail="Built-in payment methods stay available")
    db.delete(method)
    db.commit()
