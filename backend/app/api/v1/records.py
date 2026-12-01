import csv
import io
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.core.database import get_db
from app.core.deps import get_current_user
from app.domain.constants import DEBT_TYPES, INVESTMENT_TYPES
from app.models import (
    Budget,
    Category,
    Debt,
    DebtRepayment,
    FinancialGoal,
    Investment,
    InvestmentValuation,
    JournalEntry,
    PaymentMethod,
    SavingsContribution,
    SavingsGoal,
    Transaction,
    User,
)
from app.models.base import money
from app.schemas.finance import (
    BudgetRead,
    BudgetUpsert,
    ContributionCreate,
    DebtCreate,
    DebtDetail,
    DebtRead,
    DebtUpdate,
    GoalCreate,
    GoalRead,
    GoalUpdate,
    InvestmentCreate,
    InvestmentDetail,
    InvestmentRead,
    InvestmentUpdate,
    JournalCreate,
    JournalRead,
    JournalUpdate,
    RepaymentCreate,
    SavingsGoalCreate,
    SavingsGoalDetail,
    SavingsGoalRead,
    SavingsGoalUpdate,
    TransactionCreate,
    TransactionPage,
    TransactionRead,
    TransactionUpdate,
    ValuationCreate,
)
from app.services.common import clean_text, owned, percent, period_bounds
from app.services.insights import category_spend
from app.services.presenters import (
    debt_detail,
    debt_out,
    goal_out,
    investment_detail,
    investment_out,
    journal_out,
    savings_detail,
    savings_out,
    sync_linked_goals,
    transaction_out,
)

router = APIRouter(tags=["Records"])


def _tags(values: list[str]) -> list[str]:
    cleaned: list[str] = []
    for value in values:
        item = value.strip().lower()[:30]
        if item and item not in cleaned:
            cleaned.append(item)
    if len(cleaned) > 10:
        raise HTTPException(status_code=422, detail="Use at most 10 tags")
    return cleaned


def _category(db: Session, user_id: str, category_id: str, kind: str) -> Category:
    category = owned(db, Category, category_id, user_id)
    if category.kind != kind:
        raise HTTPException(status_code=422, detail="Category does not match the transaction type")
    return category


def _method(db: Session, user_id: str, method_id: str | None) -> PaymentMethod | None:
    if method_id is None:
        return None
    return owned(db, PaymentMethod, method_id, user_id)


def _tx_query(user_id: str):
    return (
        select(Transaction)
        .where(Transaction.user_id == user_id)
        .options(joinedload(Transaction.category), joinedload(Transaction.payment_method))
    )


@router.get("/transactions", response_model=TransactionPage)
def list_transactions(
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    kind: str | None = None,
    category_id: str | None = None,
    q: str | None = None,
    period: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> TransactionPage:
    filters = [Transaction.user_id == user.id]
    if kind:
        if kind not in {"income", "expense"}:
            raise HTTPException(status_code=422, detail="Kind must be income or expense")
        filters.append(Transaction.kind == kind)
    if category_id:
        filters.append(Transaction.category_id == category_id)
    if q:
        like = f"%{q.strip()}%"
        filters.append(or_(Transaction.title.ilike(like), Transaction.notes.ilike(like)))
    if date_from or date_to:
        if date_from:
            filters.append(Transaction.occurred_on >= date_from)
        if date_to:
            filters.append(Transaction.occurred_on <= date_to)
    elif period:
        start, end = period_bounds(period)
        if start:
            filters.append(Transaction.occurred_on >= start)
        if end:
            filters.append(Transaction.occurred_on <= end)
    total = db.scalar(select(func.count()).select_from(Transaction).where(*filters))
    rows = db.scalars(
        _tx_query(user.id).where(*filters[1:]).order_by(Transaction.occurred_on.desc(), Transaction.created_at.desc()).offset(offset).limit(limit)
    ).all()
    return TransactionPage(items=[transaction_out(row) for row in rows], total=total or 0)


@router.get("/transactions/export")
def export_transactions(
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> Response:
    rows = db.scalars(_tx_query(user.id).order_by(Transaction.occurred_on.desc())).all()
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["Date", "Type", "Title", "Category", "Method", "Amount", "Notes"])
    for row in rows:
        writer.writerow([
            row.occurred_on.isoformat(),
            row.kind,
            row.title,
            row.category.name,
            row.payment_method.name if row.payment_method else "",
            f"{row.amount:.2f}",
            row.notes or "",
        ])
    filename = f"pfms-transactions-{date.today().isoformat()}.csv"
    return Response(
        content=buffer.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.post("/transactions", response_model=TransactionRead, status_code=201)
def create_transaction(
    body: TransactionCreate,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> TransactionRead:
    if body.kind not in {"income", "expense"}:
        raise HTTPException(status_code=422, detail="Kind must be income or expense")
    category = _category(db, user.id, body.category_id, body.kind)
    method = _method(db, user.id, body.payment_method_id)
    record = Transaction(
        user_id=user.id,
        kind=body.kind,
        title=body.title.strip(),
        amount=money(body.amount),
        occurred_on=body.occurred_on,
        category_id=category.id,
        payment_method_id=method.id if method else None,
        notes=clean_text(body.notes),
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    record.category = category
    record.payment_method = method
    return transaction_out(record)


@router.get("/transactions/{transaction_id}", response_model=TransactionRead)
def get_transaction(
    transaction_id: str,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> TransactionRead:
    record = db.scalar(_tx_query(user.id).where(Transaction.id == transaction_id))
    if record is None:
        raise HTTPException(status_code=404, detail="Not found")
    return transaction_out(record)


@router.patch("/transactions/{transaction_id}", response_model=TransactionRead)
def update_transaction(
    transaction_id: str,
    body: TransactionUpdate,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> TransactionRead:
    record = owned(db, Transaction, transaction_id, user.id)
    changes = body.model_dump(exclude_unset=True)
    kind = changes.get("kind", record.kind)
    if kind not in {"income", "expense"}:
        raise HTTPException(status_code=422, detail="Kind must be income or expense")
    category_id = changes.get("category_id", record.category_id)
    category = _category(db, user.id, category_id, kind)
    if "payment_method_id" in changes:
        method = _method(db, user.id, changes["payment_method_id"])
        record.payment_method_id = method.id if method else None
    record.kind = kind
    record.category_id = category.id
    if "title" in changes:
        record.title = changes["title"].strip()
    if "amount" in changes:
        record.amount = money(changes["amount"])
    if "occurred_on" in changes:
        record.occurred_on = changes["occurred_on"]
    if "notes" in changes:
        record.notes = clean_text(changes["notes"])
    db.commit()
    refreshed = db.scalar(_tx_query(user.id).where(Transaction.id == record.id))
    return transaction_out(refreshed)


@router.delete("/transactions/{transaction_id}", status_code=204)
def delete_transaction(
    transaction_id: str,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> None:
    db.delete(owned(db, Transaction, transaction_id, user.id))
    db.commit()


# ---------- Budgets ----------
@router.get("/budgets", response_model=list[BudgetRead])
def list_budgets(
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    period: str = "month",
) -> list[BudgetRead]:
    start, end = period_bounds(period)
    budgets = db.scalars(select(Budget).where(Budget.user_id == user.id).options(joinedload(Budget.category))).all()
    rows = []
    for budget in budgets:
        spent = category_spend(db, user.id, budget.category_id, start, end)
        rows.append(
            BudgetRead(
                id=budget.id,
                category_id=budget.category_id,
                category_name=budget.category.name,
                amount=budget.amount,
                period=budget.period,
                spent=spent,
                remaining=money(budget.amount - spent),
                utilization_percent=percent(spent, budget.amount),
            )
        )
    return sorted(rows, key=lambda row: row.category_name)


@router.put("/budgets", response_model=BudgetRead)
def upsert_budget(
    body: BudgetUpsert,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> BudgetRead:
    if body.period != "month":
        raise HTTPException(status_code=422, detail="Only monthly budgets are supported")
    category = _category(db, user.id, body.category_id, "expense")
    budget = db.scalar(select(Budget).where(Budget.user_id == user.id, Budget.category_id == category.id))
    if budget is None:
        budget = Budget(user_id=user.id, category_id=category.id, amount=money(body.amount), period="month")
        db.add(budget)
    else:
        budget.amount = money(body.amount)
    db.commit()
    db.refresh(budget)
    start, end = period_bounds("month")
    spent = category_spend(db, user.id, category.id, start, end)
    return BudgetRead(
        id=budget.id,
        category_id=category.id,
        category_name=category.name,
        amount=budget.amount,
        period=budget.period,
        spent=spent,
        remaining=money(budget.amount - spent),
        utilization_percent=percent(spent, budget.amount),
    )


@router.delete("/budgets/{budget_id}", status_code=204)
def delete_budget(
    budget_id: str,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> None:
    db.delete(owned(db, Budget, budget_id, user.id))
    db.commit()


# ---------- Savings ----------
@router.get("/savings-goals", response_model=list[SavingsGoalRead])
def list_savings(user: Annotated[User, Depends(get_current_user)], db: Annotated[Session, Depends(get_db)]) -> list[SavingsGoalRead]:
    rows = db.scalars(select(SavingsGoal).where(SavingsGoal.user_id == user.id).order_by(SavingsGoal.name)).all()
    return [savings_out(row) for row in rows]


@router.post("/savings-goals", response_model=SavingsGoalDetail, status_code=201)
def create_savings(
    body: SavingsGoalCreate,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> SavingsGoalDetail:
    goal = SavingsGoal(
        user_id=user.id,
        name=body.name.strip(),
        target_amount=money(body.target_amount),
        current_amount=money(body.current_amount),
        deadline=body.deadline,
        notes=clean_text(body.notes),
    )
    db.add(goal)
    db.flush()
    if body.current_amount > 0:
        db.add(SavingsContribution(goal_id=goal.id, amount=money(body.current_amount), occurred_on=date.today(), notes="Opening balance"))
    db.commit()
    db.refresh(goal)
    return savings_detail(goal)


@router.get("/savings-goals/{goal_id}", response_model=SavingsGoalDetail)
def get_savings(goal_id: str, user: Annotated[User, Depends(get_current_user)], db: Annotated[Session, Depends(get_db)]) -> SavingsGoalDetail:
    goal = owned(db, SavingsGoal, goal_id, user.id)
    _ = goal.contributions
    return savings_detail(goal)


@router.patch("/savings-goals/{goal_id}", response_model=SavingsGoalDetail)
def update_savings(
    goal_id: str,
    body: SavingsGoalUpdate,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> SavingsGoalDetail:
    goal = owned(db, SavingsGoal, goal_id, user.id)
    changes = body.model_dump(exclude_unset=True)
    if "name" in changes:
        goal.name = changes["name"].strip()
    if "target_amount" in changes:
        goal.target_amount = money(changes["target_amount"])
    if "deadline" in changes:
        goal.deadline = changes["deadline"]
    if "notes" in changes:
        goal.notes = clean_text(changes["notes"])
    db.commit()
    db.refresh(goal)
    return savings_detail(goal)


@router.delete("/savings-goals/{goal_id}", status_code=204)
def delete_savings(goal_id: str, user: Annotated[User, Depends(get_current_user)], db: Annotated[Session, Depends(get_db)]) -> None:
    db.delete(owned(db, SavingsGoal, goal_id, user.id))
    db.commit()


@router.post("/savings-goals/{goal_id}/contributions", response_model=SavingsGoalDetail, status_code=201)
def contribute(
    goal_id: str,
    body: ContributionCreate,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> SavingsGoalDetail:
    goal = owned(db, SavingsGoal, goal_id, user.id)
    db.add(
        SavingsContribution(
            goal_id=goal.id,
            amount=money(body.amount),
            occurred_on=body.occurred_on or date.today(),
            notes=clean_text(body.notes),
        )
    )
    goal.current_amount = money(goal.current_amount + body.amount)
    db.commit()
    db.refresh(goal)
    return savings_detail(goal)


# ---------- Investments ----------
@router.get("/investments", response_model=list[InvestmentRead])
def list_investments(user: Annotated[User, Depends(get_current_user)], db: Annotated[Session, Depends(get_db)]) -> list[InvestmentRead]:
    rows = db.scalars(select(Investment).where(Investment.user_id == user.id).order_by(Investment.name)).all()
    return [investment_out(row) for row in rows]


@router.post("/investments", response_model=InvestmentDetail, status_code=201)
def create_investment(
    body: InvestmentCreate,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> InvestmentDetail:
    if body.instrument_type not in INVESTMENT_TYPES:
        raise HTTPException(status_code=422, detail="Unknown investment type")
    current = body.current_value if body.current_value is not None else body.invested_amount
    acquired = body.acquired_on or date.today()
    holding = Investment(
        user_id=user.id,
        name=body.name.strip(),
        instrument_type=body.instrument_type,
        invested_amount=money(body.invested_amount),
        current_value=money(current),
        acquired_on=acquired,
        notes=clean_text(body.notes),
    )
    db.add(holding)
    db.flush()
    db.add(InvestmentValuation(investment_id=holding.id, market_value=money(current), valued_on=acquired))
    db.commit()
    db.refresh(holding)
    return investment_detail(holding)


@router.get("/investments/{investment_id}", response_model=InvestmentDetail)
def get_investment(investment_id: str, user: Annotated[User, Depends(get_current_user)], db: Annotated[Session, Depends(get_db)]) -> InvestmentDetail:
    holding = owned(db, Investment, investment_id, user.id)
    _ = holding.valuations
    return investment_detail(holding)


@router.patch("/investments/{investment_id}", response_model=InvestmentDetail)
def update_investment(
    investment_id: str,
    body: InvestmentUpdate,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> InvestmentDetail:
    holding = owned(db, Investment, investment_id, user.id)
    changes = body.model_dump(exclude_unset=True)
    if "instrument_type" in changes and changes["instrument_type"] not in INVESTMENT_TYPES:
        raise HTTPException(status_code=422, detail="Unknown investment type")
    if "name" in changes:
        holding.name = changes["name"].strip()
    if "instrument_type" in changes:
        holding.instrument_type = changes["instrument_type"]
    if "invested_amount" in changes:
        holding.invested_amount = money(changes["invested_amount"])
    if "acquired_on" in changes:
        holding.acquired_on = changes["acquired_on"]
    if "notes" in changes:
        holding.notes = clean_text(changes["notes"])
    db.commit()
    db.refresh(holding)
    return investment_detail(holding)


@router.post("/investments/{investment_id}/valuations", response_model=InvestmentDetail, status_code=201)
def value_investment(
    investment_id: str,
    body: ValuationCreate,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> InvestmentDetail:
    holding = owned(db, Investment, investment_id, user.id)
    valued_on = body.valued_on or date.today()
    db.add(InvestmentValuation(investment_id=holding.id, market_value=money(body.market_value), valued_on=valued_on, notes=clean_text(body.notes)))
    holding.current_value = money(body.market_value)
    db.commit()
    db.refresh(holding)
    return investment_detail(holding)


@router.delete("/investments/{investment_id}", status_code=204)
def delete_investment(investment_id: str, user: Annotated[User, Depends(get_current_user)], db: Annotated[Session, Depends(get_db)]) -> None:
    db.delete(owned(db, Investment, investment_id, user.id))
    db.commit()


# ---------- Debts ----------
@router.get("/debts", response_model=list[DebtRead])
def list_debts(user: Annotated[User, Depends(get_current_user)], db: Annotated[Session, Depends(get_db)]) -> list[DebtRead]:
    rows = db.scalars(select(Debt).where(Debt.user_id == user.id).order_by(Debt.name)).all()
    return [debt_out(row) for row in rows]


@router.post("/debts", response_model=DebtDetail, status_code=201)
def create_debt(
    body: DebtCreate,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> DebtDetail:
    if body.debt_type not in DEBT_TYPES:
        raise HTTPException(status_code=422, detail="Unknown debt type")
    outstanding = body.outstanding_amount if body.outstanding_amount is not None else body.original_amount
    if outstanding > body.original_amount:
        raise HTTPException(status_code=422, detail="Outstanding amount cannot exceed the original amount")
    debt = Debt(
        user_id=user.id,
        name=body.name.strip(),
        creditor=clean_text(body.creditor),
        debt_type=body.debt_type,
        original_amount=money(body.original_amount),
        outstanding_amount=money(outstanding),
        annual_rate=body.annual_rate,
        monthly_payment=money(body.monthly_payment),
        due_day=body.due_day,
    )
    db.add(debt)
    db.flush()
    paid = money(body.original_amount - outstanding)
    if paid > 0:
        db.add(DebtRepayment(debt_id=debt.id, amount=paid, occurred_on=date.today(), notes="Opening repaid balance"))
    db.commit()
    db.refresh(debt)
    return debt_detail(debt)


@router.get("/debts/{debt_id}", response_model=DebtDetail)
def get_debt(debt_id: str, user: Annotated[User, Depends(get_current_user)], db: Annotated[Session, Depends(get_db)]) -> DebtDetail:
    debt = owned(db, Debt, debt_id, user.id)
    _ = debt.repayments
    return debt_detail(debt)


@router.patch("/debts/{debt_id}", response_model=DebtDetail)
def update_debt(
    debt_id: str,
    body: DebtUpdate,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> DebtDetail:
    debt = owned(db, Debt, debt_id, user.id)
    changes = body.model_dump(exclude_unset=True)
    if "debt_type" in changes and changes["debt_type"] not in DEBT_TYPES:
        raise HTTPException(status_code=422, detail="Unknown debt type")
    if "name" in changes:
        debt.name = changes["name"].strip()
    if "creditor" in changes:
        debt.creditor = clean_text(changes["creditor"])
    if "debt_type" in changes:
        debt.debt_type = changes["debt_type"]
    if "annual_rate" in changes:
        debt.annual_rate = changes["annual_rate"]
    if "monthly_payment" in changes:
        debt.monthly_payment = money(changes["monthly_payment"])
    if "due_day" in changes:
        debt.due_day = changes["due_day"]
    if "outstanding_amount" in changes:
        updated = money(changes["outstanding_amount"])
        if updated > debt.original_amount:
            raise HTTPException(status_code=422, detail="Outstanding amount cannot exceed the original amount")
        delta = money(debt.outstanding_amount - updated)
        if delta != 0:
            db.add(DebtRepayment(debt_id=debt.id, amount=delta, occurred_on=date.today(), notes="Balance adjustment"))
            debt.outstanding_amount = updated
            sync_linked_goals(debt)
    db.commit()
    db.refresh(debt)
    return debt_detail(debt)


@router.post("/debts/{debt_id}/repayments", response_model=DebtDetail, status_code=201)
def repay_debt(
    debt_id: str,
    body: RepaymentCreate,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> DebtDetail:
    debt = owned(db, Debt, debt_id, user.id)
    amount = money(body.amount)
    if amount > debt.outstanding_amount:
        raise HTTPException(status_code=422, detail="Repayment exceeds the outstanding balance")
    db.add(DebtRepayment(debt_id=debt.id, amount=amount, occurred_on=body.occurred_on or date.today(), notes=clean_text(body.notes)))
    debt.outstanding_amount = money(debt.outstanding_amount - amount)
    sync_linked_goals(debt)
    db.commit()
    db.refresh(debt)
    return debt_detail(debt)


@router.delete("/debts/{debt_id}", status_code=204)
def delete_debt(debt_id: str, user: Annotated[User, Depends(get_current_user)], db: Annotated[Session, Depends(get_db)]) -> None:
    db.delete(owned(db, Debt, debt_id, user.id))
    db.commit()


# ---------- Goals ----------
@router.get("/goals", response_model=list[GoalRead])
def list_goals(user: Annotated[User, Depends(get_current_user)], db: Annotated[Session, Depends(get_db)]) -> list[GoalRead]:
    rows = db.scalars(select(FinancialGoal).where(FinancialGoal.user_id == user.id).order_by(FinancialGoal.deadline)).all()
    return [goal_out(row) for row in rows]


@router.post("/goals", response_model=GoalRead, status_code=201)
def create_goal(
    body: GoalCreate,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> GoalRead:
    if body.linked_debt_id:
        owned(db, Debt, body.linked_debt_id, user.id)
    goal = FinancialGoal(
        user_id=user.id,
        title=body.title.strip(),
        target_amount=money(body.target_amount),
        current_amount=money(body.current_amount),
        deadline=body.deadline,
        linked_debt_id=body.linked_debt_id,
    )
    db.add(goal)
    db.commit()
    db.refresh(goal)
    return goal_out(goal)


@router.patch("/goals/{goal_id}", response_model=GoalRead)
def update_goal(
    goal_id: str,
    body: GoalUpdate,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> GoalRead:
    goal = owned(db, FinancialGoal, goal_id, user.id)
    changes = body.model_dump(exclude_unset=True)
    if changes.get("linked_debt_id"):
        owned(db, Debt, changes["linked_debt_id"], user.id)
    if "title" in changes:
        goal.title = changes["title"].strip()
    if "target_amount" in changes:
        goal.target_amount = money(changes["target_amount"])
    if "current_amount" in changes:
        goal.current_amount = money(changes["current_amount"])
    if "deadline" in changes:
        goal.deadline = changes["deadline"]
    if "linked_debt_id" in changes:
        goal.linked_debt_id = changes["linked_debt_id"]
    db.commit()
    db.refresh(goal)
    return goal_out(goal)


@router.delete("/goals/{goal_id}", status_code=204)
def delete_goal(goal_id: str, user: Annotated[User, Depends(get_current_user)], db: Annotated[Session, Depends(get_db)]) -> None:
    db.delete(owned(db, FinancialGoal, goal_id, user.id))
    db.commit()


# ---------- Journal ----------
@router.get("/journal", response_model=list[JournalRead])
def list_journal(user: Annotated[User, Depends(get_current_user)], db: Annotated[Session, Depends(get_db)]) -> list[JournalRead]:
    rows = db.scalars(select(JournalEntry).where(JournalEntry.user_id == user.id).order_by(JournalEntry.entry_date.desc())).all()
    return [journal_out(row) for row in rows]


@router.post("/journal", response_model=JournalRead, status_code=201)
def create_journal(
    body: JournalCreate,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> JournalRead:
    entry = JournalEntry(user_id=user.id, entry_date=body.entry_date or date.today(), body=body.body.strip(), tags=_tags(body.tags))
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return journal_out(entry)


@router.patch("/journal/{entry_id}", response_model=JournalRead)
def update_journal(
    entry_id: str,
    body: JournalUpdate,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> JournalRead:
    entry = owned(db, JournalEntry, entry_id, user.id)
    changes = body.model_dump(exclude_unset=True)
    if "entry_date" in changes:
        entry.entry_date = changes["entry_date"]
    if "body" in changes:
        entry.body = changes["body"].strip()
    if "tags" in changes:
        entry.tags = _tags(changes["tags"])
    db.commit()
    db.refresh(entry)
    return journal_out(entry)


@router.delete("/journal/{entry_id}", status_code=204)
def delete_journal(entry_id: str, user: Annotated[User, Depends(get_current_user)], db: Annotated[Session, Depends(get_db)]) -> None:
    db.delete(owned(db, JournalEntry, entry_id, user.id))
    db.commit()
