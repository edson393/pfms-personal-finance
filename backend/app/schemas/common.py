from datetime import date, datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, Field

MoneyIn = Annotated[Decimal, Field(gt=0, max_digits=18, decimal_places=2)]
MoneyNonNeg = Annotated[Decimal, Field(ge=0, max_digits=18, decimal_places=2)]
SignedMoney = Annotated[Decimal, Field(max_digits=18, decimal_places=2)]


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class Page(BaseModel):
    items: list
    total: int


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)
    full_name: str = Field(min_length=1, max_length=120)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=72)


class RefreshRequest(BaseModel):
    refresh_token: str = Field(min_length=20)


class UserRead(ORMModel):
    id: str
    email: EmailStr
    full_name: str
    currency: str
    language: str
    created_at: datetime


class UserUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=1, max_length=120)
    currency: str | None = None
    language: str | None = None


class CategoryRead(ORMModel):
    id: str
    name: str
    kind: str
    is_system: bool


class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    kind: str


class PaymentMethodRead(ORMModel):
    id: str
    name: str
    is_system: bool


class PaymentMethodCreate(BaseModel):
    name: str = Field(min_length=1, max_length=40)


class CatalogRead(BaseModel):
    categories: list[CategoryRead]
    payment_methods: list[PaymentMethodRead]
    investment_types: list[str]
    debt_types: list[str]
    currencies: list[str]
    languages: list[str]
    periods: list[str]


class RateRead(ORMModel):
    currency: str
    tzs_per_unit: Decimal
