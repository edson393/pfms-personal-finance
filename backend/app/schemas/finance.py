from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, Field

from app.schemas.common import MoneyIn, MoneyNonNeg, ORMModel, SignedMoney


class TransactionCreate(BaseModel):
    kind: str
    title: str = Field(min_length=1, max_length=160)
    amount: MoneyIn
    occurred_on: date
    category_id: str
    payment_method_id: str | None = None
    notes: str | None = Field(default=None, max_length=2000)


class TransactionUpdate(BaseModel):
    kind: str | None = None
    title: str | None = Field(default=None, min_length=1, max_length=160)
    amount: MoneyIn | None = None
    occurred_on: date | None = None
    category_id: str | None = None
    payment_method_id: str | None = None
    notes: str | None = Field(default=None, max_length=2000)


class TransactionRead(ORMModel):
    id: str
    kind: str
    title: str
    amount: Decimal
    occurred_on: date
    category_id: str
    category_name: str
    payment_method_id: str | None
    payment_method_name: str | None
    notes: str | None
    created_at: datetime
    updated_at: datetime


class TransactionPage(BaseModel):
    items: list[TransactionRead]
    total: int


class BudgetUpsert(BaseModel):
    category_id: str
    amount: MoneyIn
    period: str = "month"


class BudgetRead(ORMModel):
    id: str
    category_id: str
    category_name: str
    amount: Decimal
    period: str
    spent: Decimal
    remaining: Decimal
    utilization_percent: Decimal


class ContributionCreate(BaseModel):
    amount: MoneyIn
    occurred_on: date | None = None
    notes: str | None = Field(default=None, max_length=500)


class ContributionRead(ORMModel):
    id: str
    amount: Decimal
    occurred_on: date
    notes: str | None
    created_at: datetime


class SavingsGoalCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    target_amount: MoneyIn
    current_amount: MoneyNonNeg = Decimal("0")
    deadline: date | None = None
    notes: str | None = Field(default=None, max_length=2000)


class SavingsGoalUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    target_amount: MoneyIn | None = None
    deadline: date | None = None
    notes: str | None = Field(default=None, max_length=2000)


class SavingsGoalRead(ORMModel):
    id: str
    name: str
    target_amount: Decimal
    current_amount: Decimal
    deadline: date | None
    notes: str | None
    progress_percent: Decimal
    created_at: datetime
    updated_at: datetime


class SavingsGoalDetail(SavingsGoalRead):
    contributions: list[ContributionRead]


class ValuationCreate(BaseModel):
    market_value: MoneyNonNeg
    valued_on: date | None = None
    notes: str | None = Field(default=None, max_length=500)


class ValuationRead(ORMModel):
    id: str
    market_value: Decimal
    valued_on: date
    notes: str | None
    created_at: datetime


class InvestmentCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    instrument_type: str
    invested_amount: MoneyIn
    current_value: MoneyNonNeg | None = None
    acquired_on: date | None = None
    notes: str | None = Field(default=None, max_length=2000)


class InvestmentUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    instrument_type: str | None = None
    invested_amount: MoneyIn | None = None
    acquired_on: date | None = None
    notes: str | None = Field(default=None, max_length=2000)


class InvestmentRead(ORMModel):
    id: str
    name: str
    instrument_type: str
    invested_amount: Decimal
    current_value: Decimal
    acquired_on: date
    notes: str | None
    gain_amount: Decimal
    return_percent: Decimal
    created_at: datetime
    updated_at: datetime


class InvestmentDetail(InvestmentRead):
    valuations: list[ValuationRead]


class RepaymentCreate(BaseModel):
    amount: MoneyIn
    occurred_on: date | None = None
    notes: str | None = Field(default=None, max_length=500)


class RepaymentRead(ORMModel):
    id: str
    amount: Decimal
    occurred_on: date
    notes: str | None
    created_at: datetime


class DebtCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    creditor: str | None = Field(default=None, max_length=120)
    debt_type: str = "Other"
    original_amount: MoneyIn
    outstanding_amount: MoneyNonNeg | None = None
    annual_rate: Decimal = Field(default=Decimal("0"), ge=0, le=100)
    monthly_payment: MoneyNonNeg = Decimal("0")
    due_day: int = Field(default=1, ge=1, le=28)


class DebtUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    creditor: str | None = Field(default=None, max_length=120)
    debt_type: str | None = None
    annual_rate: Decimal | None = Field(default=None, ge=0, le=100)
    monthly_payment: MoneyNonNeg | None = None
    due_day: int | None = Field(default=None, ge=1, le=28)
    outstanding_amount: MoneyNonNeg | None = None


class DebtRead(ORMModel):
    id: str
    name: str
    creditor: str | None
    debt_type: str
    original_amount: Decimal
    outstanding_amount: Decimal
    annual_rate: Decimal
    monthly_payment: Decimal
    due_day: int
    paid_amount: Decimal
    progress_percent: Decimal
    created_at: datetime
    updated_at: datetime


class DebtDetail(DebtRead):
    repayments: list[RepaymentRead]


class GoalCreate(BaseModel):
    title: str = Field(min_length=1, max_length=160)
    target_amount: MoneyIn
    current_amount: MoneyNonNeg = Decimal("0")
    deadline: date | None = None
    linked_debt_id: str | None = None


class GoalUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=160)
    target_amount: MoneyIn | None = None
    current_amount: MoneyNonNeg | None = None
    deadline: date | None = None
    linked_debt_id: str | None = None


class GoalRead(ORMModel):
    id: str
    title: str
    target_amount: Decimal
    current_amount: Decimal
    deadline: date | None
    linked_debt_id: str | None
    progress_percent: Decimal
    created_at: datetime
    updated_at: datetime


class JournalCreate(BaseModel):
    entry_date: date | None = None
    body: str = Field(min_length=1, max_length=5000)
    tags: list[str] = Field(default_factory=list, max_length=10)


class JournalUpdate(BaseModel):
    entry_date: date | None = None
    body: str | None = Field(default=None, min_length=1, max_length=5000)
    tags: list[str] | None = Field(default=None, max_length=10)


class JournalRead(ORMModel):
    id: str
    entry_date: date
    body: str
    tags: list[str]
    created_at: datetime
    updated_at: datetime


class SeriesPoint(BaseModel):
    label: str
    start: date
    income: Decimal
    expense: Decimal
    net: Decimal


class CategorySlice(BaseModel):
    category: str
    amount: Decimal


class OverviewRead(BaseModel):
    period: str
    start: date | None
    end: date | None
    income: Decimal
    expenses: Decimal
    net: Decimal
    savings_balance: Decimal
    investment_value: Decimal
    savings_rate_percent: Decimal
    income_change_percent: Decimal | None
    expense_change_percent: Decimal | None
    budget_utilization_percent: Decimal
    insights: list[str]
    # World-class additions
    net_worth: Decimal = Decimal("0")
    total_debt: Decimal = Decimal("0")
    debt_to_income_percent: Decimal = Decimal("0")
    emergency_months: Decimal = Decimal("0")
    health_score: int = 0
    health_label: str = "Getting started"
    mobile_money_spend: Decimal = Decimal("0")


class VarianceRow(BaseModel):
    category_id: str
    category: str
    budget: Decimal
    actual: Decimal
    remaining: SignedMoney
    utilization_percent: Decimal
    status: str


class VarianceReport(BaseModel):
    period: str
    total_budget: Decimal
    total_actual: Decimal
    remaining: SignedMoney
    utilization_percent: Decimal
    rows: list[VarianceRow]


class PortfolioSlice(BaseModel):
    instrument_type: str
    invested: Decimal
    current_value: Decimal
    gain: SignedMoney


class PortfolioRead(BaseModel):
    invested: Decimal
    current_value: Decimal
    gain: SignedMoney
    return_percent: Decimal
    by_type: list[PortfolioSlice]


class CalendarEvent(BaseModel):
    date: date
    type: str
    title: str
    amount: Decimal | None = None
    ref_id: str


class CalendarRead(BaseModel):
    year: int
    month: int
    events: list[CalendarEvent]


class ReportRead(BaseModel):
    period: str
    income: Decimal
    expenses: Decimal
    net: Decimal
    savings_rate_percent: Decimal
    income_by_category: list[CategorySlice]
    expense_by_category: list[CategorySlice]


class NotificationRead(BaseModel):
    code: str
    severity: str
    title: str
    body: str


class SearchRead(BaseModel):
    transactions: list[TransactionRead]
    savings_goals: list[SavingsGoalRead]
    investments: list[InvestmentRead]
    debts: list[DebtRead]
    goals: list[GoalRead]
    journal: list[JournalRead]


class HealthRead(BaseModel):
    score: int
    label: str
    net_worth: Decimal
    savings_rate_percent: Decimal
    debt_to_income_percent: Decimal
    emergency_months: Decimal
    budget_utilization_percent: Decimal
    factors: list[str]
