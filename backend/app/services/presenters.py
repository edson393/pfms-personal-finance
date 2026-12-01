from decimal import Decimal

from app.models import Debt, FinancialGoal, Investment, JournalEntry, SavingsGoal, Transaction
from app.models.base import money
from app.schemas.finance import (
    ContributionRead,
    DebtDetail,
    DebtRead,
    GoalRead,
    InvestmentDetail,
    InvestmentRead,
    JournalRead,
    RepaymentRead,
    SavingsGoalDetail,
    SavingsGoalRead,
    TransactionRead,
    ValuationRead,
)
from app.services.common import percent


def transaction_out(item: Transaction) -> TransactionRead:
    return TransactionRead(
        id=item.id,
        kind=item.kind,
        title=item.title,
        amount=item.amount,
        occurred_on=item.occurred_on,
        category_id=item.category_id,
        category_name=item.category.name,
        payment_method_id=item.payment_method_id,
        payment_method_name=item.payment_method.name if item.payment_method else None,
        notes=item.notes,
        created_at=item.created_at,
        updated_at=item.updated_at,
    )


def savings_out(item: SavingsGoal) -> SavingsGoalRead:
    return SavingsGoalRead(
        id=item.id,
        name=item.name,
        target_amount=item.target_amount,
        current_amount=item.current_amount,
        deadline=item.deadline,
        notes=item.notes,
        progress_percent=percent(item.current_amount, item.target_amount),
        created_at=item.created_at,
        updated_at=item.updated_at,
    )


def savings_detail(item: SavingsGoal) -> SavingsGoalDetail:
    base = savings_out(item)
    return SavingsGoalDetail(
        **base.model_dump(),
        contributions=[ContributionRead.model_validate(entry) for entry in item.contributions],
    )


def investment_out(item: Investment) -> InvestmentRead:
    gain = money(item.current_value - item.invested_amount)
    return InvestmentRead(
        id=item.id,
        name=item.name,
        instrument_type=item.instrument_type,
        invested_amount=item.invested_amount,
        current_value=item.current_value,
        acquired_on=item.acquired_on,
        notes=item.notes,
        gain_amount=gain,
        return_percent=percent(gain, item.invested_amount),
        created_at=item.created_at,
        updated_at=item.updated_at,
    )


def investment_detail(item: Investment) -> InvestmentDetail:
    base = investment_out(item)
    return InvestmentDetail(
        **base.model_dump(),
        valuations=[ValuationRead.model_validate(entry) for entry in item.valuations],
    )


def debt_out(item: Debt) -> DebtRead:
    paid = money(item.original_amount - item.outstanding_amount)
    return DebtRead(
        id=item.id,
        name=item.name,
        creditor=item.creditor,
        debt_type=item.debt_type,
        original_amount=item.original_amount,
        outstanding_amount=item.outstanding_amount,
        annual_rate=item.annual_rate,
        monthly_payment=item.monthly_payment,
        due_day=item.due_day,
        paid_amount=paid,
        progress_percent=percent(paid, item.original_amount),
        created_at=item.created_at,
        updated_at=item.updated_at,
    )


def debt_detail(item: Debt) -> DebtDetail:
    base = debt_out(item)
    return DebtDetail(**base.model_dump(), repayments=[RepaymentRead.model_validate(entry) for entry in item.repayments])


def goal_out(item: FinancialGoal) -> GoalRead:
    return GoalRead(
        id=item.id,
        title=item.title,
        target_amount=item.target_amount,
        current_amount=item.current_amount,
        deadline=item.deadline,
        linked_debt_id=item.linked_debt_id,
        progress_percent=percent(item.current_amount, item.target_amount),
        created_at=item.created_at,
        updated_at=item.updated_at,
    )


def journal_out(item: JournalEntry) -> JournalRead:
    return JournalRead.model_validate(item)


def sync_linked_goals(debt: Debt) -> None:
    paid = money(debt.original_amount - debt.outstanding_amount)
    for goal in debt.user.goals:
        if goal.linked_debt_id == debt.id:
            goal.current_amount = paid
