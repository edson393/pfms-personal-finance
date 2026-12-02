from calendar import monthrange
from datetime import date
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models import Budget, Category, Debt, FinancialGoal, Investment, JournalEntry, PaymentMethod, SavingsGoal, Transaction
from app.models.base import money
from app.schemas.finance import (
    CalendarEvent,
    CalendarRead,
    CategorySlice,
    HealthRead,
    NotificationRead,
    OverviewRead,
    PortfolioRead,
    PortfolioSlice,
    ReportRead,
    SearchRead,
    SeriesPoint,
    VarianceReport,
    VarianceRow,
)
from app.services.common import apply_range, as_money, change_percent, percent, period_bounds, previous_period_bounds
from app.services.presenters import debt_out, goal_out, investment_out, journal_out, savings_out, transaction_out


def _sum_kind(db: Session, user_id: str, kind: str, start: date | None, end: date | None) -> Decimal:
    stmt = select(func.coalesce(func.sum(Transaction.amount), 0)).where(
        Transaction.user_id == user_id, Transaction.kind == kind
    )
    stmt = apply_range(stmt, Transaction.occurred_on, start, end)
    return as_money(db.scalar(stmt))


def _slices(db: Session, user_id: str, kind: str, start: date | None, end: date | None) -> list[CategorySlice]:
    stmt = (
        select(Category.name, func.coalesce(func.sum(Transaction.amount), 0))
        .join(Transaction, Transaction.category_id == Category.id)
        .where(Transaction.user_id == user_id, Transaction.kind == kind)
        .group_by(Category.name)
        .order_by(func.sum(Transaction.amount).desc())
    )
    stmt = apply_range(stmt, Transaction.occurred_on, start, end)
    return [CategorySlice(category=name, amount=as_money(total)) for name, total in db.execute(stmt).all()]


def _mobile_money_spend(db: Session, user_id: str, start, end) -> Decimal:
    """Sum expenses paid via common Tanzanian mobile money methods."""
    mobile_names = ("M-Pesa", "Airtel Money", "Mixx by Yas", "HaloPesa", "Tigo Pesa")
    stmt = (
        select(func.coalesce(func.sum(Transaction.amount), 0))
        .join(PaymentMethod, Transaction.payment_method_id == PaymentMethod.id)
        .where(
            Transaction.user_id == user_id,
            Transaction.kind == "expense",
            PaymentMethod.name.in_(mobile_names),
        )
    )
    stmt = apply_range(stmt, Transaction.occurred_on, start, end)
    return as_money(db.scalar(stmt))


def _health_score(
    savings_rate: Decimal,
    emergency_months: Decimal,
    dti: Decimal,
    budget_util: Decimal,
) -> tuple[int, str, list[str]]:
    """Simple, transparent 0–100 financial health score."""
    score = 0
    factors: list[str] = []

    # Savings rate (max 30)
    if savings_rate >= 30:
        score += 30
        factors.append("Strong savings rate (≥30%)")
    elif savings_rate >= 20:
        score += 24
        factors.append("Good savings rate (≥20%)")
    elif savings_rate >= 10:
        score += 16
        factors.append("Moderate savings rate (≥10%)")
    elif savings_rate > 0:
        score += 8
        factors.append("You are saving something — keep going")
    else:
        factors.append("No positive savings this period")

    # Emergency fund (max 25)
    if emergency_months >= 6:
        score += 25
        factors.append("Emergency fund covers 6+ months")
    elif emergency_months >= 3:
        score += 18
        factors.append("Emergency fund covers 3–6 months")
    elif emergency_months >= 1:
        score += 10
        factors.append("Emergency fund covers at least 1 month")
    else:
        factors.append("Build an emergency fund (target 3–6 months of expenses)")

    # Debt-to-income (max 25) — lower is better
    if dti == 0:
        score += 25
        factors.append("No active debt burden")
    elif dti < 20:
        score += 22
        factors.append("Low debt-to-income (<20%)")
    elif dti < 36:
        score += 15
        factors.append("Manageable debt-to-income (<36%)")
    elif dti < 50:
        score += 8
        factors.append("Debt-to-income is elevated — prioritise repayments")
    else:
        factors.append("High debt-to-income (≥50%) — focus on reducing debt")

    # Budget adherence (max 20)
    if budget_util == 0:
        score += 10
        factors.append("Set budgets to track spending discipline")
    elif budget_util <= 80:
        score += 20
        factors.append("Spending well within budget")
    elif budget_util <= 100:
        score += 12
        factors.append("Close to budget limit — watch discretionary spend")
    else:
        factors.append("Over budget this period")

    score = max(0, min(100, score))
    if score >= 80:
        label = "Excellent"
    elif score >= 65:
        label = "Healthy"
    elif score >= 45:
        label = "Fair"
    elif score >= 25:
        label = "Needs attention"
    else:
        label = "Getting started"
    return score, label, factors


def overview(db: Session, user_id: str, period: str) -> OverviewRead:
    start, end = period_bounds(period)
    prev_start, prev_end = previous_period_bounds(period)
    income = _sum_kind(db, user_id, "income", start, end)
    expenses = _sum_kind(db, user_id, "expense", start, end)
    previous_income = _sum_kind(db, user_id, "income", prev_start, prev_end) if prev_start else Decimal("0")
    previous_expense = _sum_kind(db, user_id, "expense", prev_start, prev_end) if prev_start else Decimal("0")
    savings_balance = as_money(
        db.scalar(select(func.coalesce(func.sum(SavingsGoal.current_amount), 0)).where(SavingsGoal.user_id == user_id))
    )
    investment_value = as_money(
        db.scalar(select(func.coalesce(func.sum(Investment.current_value), 0)).where(Investment.user_id == user_id))
    )
    total_debt = as_money(
        db.scalar(
            select(func.coalesce(func.sum(Debt.outstanding_amount), 0)).where(
                Debt.user_id == user_id, Debt.outstanding_amount > 0
            )
        )
    )
    budget_total = as_money(
        db.scalar(select(func.coalesce(func.sum(Budget.amount), 0)).where(Budget.user_id == user_id))
    )
    rate = percent(income - expenses, income) if income else Decimal("0.0")
    utilization = percent(expenses, budget_total) if budget_total else Decimal("0.0")
    net_worth = money(savings_balance + investment_value - total_debt)

    # Debt-to-income uses monthly income approximation
    monthly_income = income if period == "month" else (income / Decimal("12") if period == "year" else income)
    if period == "week":
        monthly_income = income * Decimal("4")
    dti = percent(total_debt / Decimal("12") if total_debt else Decimal("0"), monthly_income) if monthly_income else Decimal("0")
    # Better DTI: monthly debt payments / monthly income
    monthly_debt_pay = as_money(
        db.scalar(
            select(func.coalesce(func.sum(Debt.monthly_payment), 0)).where(
                Debt.user_id == user_id, Debt.outstanding_amount > 0
            )
        )
    )
    dti = percent(monthly_debt_pay, monthly_income) if monthly_income else Decimal("0")

    # Emergency runway = savings / average monthly expenses
    avg_monthly_exp = expenses if period == "month" else (expenses / Decimal("12") if period == "year" and expenses else expenses)
    if period in ("week", "today"):
        avg_monthly_exp = expenses * (Decimal("30") if period == "today" else Decimal("4"))
    emergency_months = (savings_balance / avg_monthly_exp).quantize(Decimal("0.1")) if avg_monthly_exp else Decimal("0")

    mobile_spend = _mobile_money_spend(db, user_id, start, end)
    health_score, health_label, health_factors = _health_score(rate, emergency_months, dti, utilization)

    emergency = db.scalar(
        select(SavingsGoal).where(SavingsGoal.user_id == user_id, SavingsGoal.name.ilike("%emergency%"))
    )
    emergency_pct = percent(emergency.current_amount, emergency.target_amount) if emergency else Decimal("0.0")

    insights = [
        f"Financial health score: {health_score}/100 ({health_label}).",
        f"Net worth: {net_worth} TZS (savings + investments − debts).",
        f"You have spent {utilization}% of your monthly budget.",
        f"You saved {rate}% of your income this period.",
        f"Emergency fund covers ~{emergency_months} months of expenses."
        if avg_monthly_exp
        else "Add expenses to estimate emergency runway.",
        f"Emergency fund is {emergency_pct}% complete." if emergency else "Create an Emergency Fund goal (target 3–6 months of expenses).",
        f"Debt-to-income (monthly payments): {dti}%.",
        f"Mobile money spending this period: {mobile_spend} TZS." if mobile_spend else "No mobile money expenses recorded this period.",
    ]

    return OverviewRead(
        period=period,
        start=start,
        end=end,
        income=income,
        expenses=expenses,
        net=money(income - expenses),
        savings_balance=savings_balance,
        investment_value=investment_value,
        savings_rate_percent=rate,
        income_change_percent=change_percent(income, previous_income),
        expense_change_percent=change_percent(expenses, previous_expense),
        budget_utilization_percent=utilization,
        insights=insights,
        net_worth=net_worth,
        total_debt=total_debt,
        debt_to_income_percent=dti,
        emergency_months=emergency_months,
        health_score=health_score,
        health_label=health_label,
        mobile_money_spend=mobile_spend,
    )


def health(db: Session, user_id: str) -> HealthRead:
    data = overview(db, user_id, "month")
    _, _, factors = _health_score(
        data.savings_rate_percent,
        data.emergency_months,
        data.debt_to_income_percent,
        data.budget_utilization_percent,
    )
    return HealthRead(
        score=data.health_score,
        label=data.health_label,
        net_worth=data.net_worth,
        savings_rate_percent=data.savings_rate_percent,
        debt_to_income_percent=data.debt_to_income_percent,
        emergency_months=data.emergency_months,
        budget_utilization_percent=data.budget_utilization_percent,
        factors=factors,
    )


def series(db: Session, user_id: str, months: int) -> list[SeriesPoint]:
    today = date.today()
    points: list[SeriesPoint] = []
    for offset in range(1 - months, 1):
        index = today.month - 1 + offset
        year = today.year + index // 12
        month = index % 12 + 1
        start = date(year, month, 1)
        end = date(year, month, monthrange(year, month)[1])
        income = _sum_kind(db, user_id, "income", start, end)
        expense = _sum_kind(db, user_id, "expense", start, end)
        points.append(
            SeriesPoint(
                label=start.strftime("%b"),
                start=start,
                income=income,
                expense=expense,
                net=money(income - expense),
            )
        )
    return points


def category_spend(db: Session, user_id: str, category_id: str, start, end) -> Decimal:
    stmt = select(func.coalesce(func.sum(Transaction.amount), 0)).where(
        Transaction.user_id == user_id,
        Transaction.kind == "expense",
        Transaction.category_id == category_id,
    )
    return as_money(db.scalar(apply_range(stmt, Transaction.occurred_on, start, end)))


def budget_variance(db: Session, user_id: str, period: str) -> VarianceReport:
    start, end = period_bounds(period)
    budgets = db.scalars(
        select(Budget).where(Budget.user_id == user_id).options(joinedload(Budget.category))
    ).all()
    rows: list[VarianceRow] = []
    total_budget = Decimal("0")
    total_actual = Decimal("0")
    for budget in budgets:
        spent = category_spend(db, user_id, budget.category_id, start, end)
        remaining = money(budget.amount - spent)
        utilization = percent(spent, budget.amount)
        if spent > budget.amount:
            status = "over"
        elif utilization >= Decimal("80"):
            status = "watch"
        else:
            status = "under"
        rows.append(
            VarianceRow(
                category_id=budget.category_id,
                category=budget.category.name,
                budget=budget.amount,
                actual=spent,
                remaining=remaining,
                utilization_percent=utilization,
                status=status,
            )
        )
        total_budget += budget.amount
        total_actual += spent
    rows.sort(key=lambda row: row.category)
    return VarianceReport(
        period=period,
        total_budget=money(total_budget),
        total_actual=money(total_actual),
        remaining=money(total_budget - total_actual),
        utilization_percent=percent(total_actual, total_budget),
        rows=rows,
    )


def portfolio(db: Session, user_id: str) -> PortfolioRead:
    holdings = db.scalars(select(Investment).where(Investment.user_id == user_id)).all()
    grouped: dict[str, list[Decimal]] = {}
    invested = Decimal("0")
    current = Decimal("0")
    for holding in holdings:
        bucket = grouped.setdefault(holding.instrument_type, [Decimal("0"), Decimal("0")])
        bucket[0] += holding.invested_amount
        bucket[1] += holding.current_value
        invested += holding.invested_amount
        current += holding.current_value
    slices = [
        PortfolioSlice(
            instrument_type=name,
            invested=money(values[0]),
            current_value=money(values[1]),
            gain=money(values[1] - values[0]),
        )
        for name, values in sorted(grouped.items())
    ]
    return PortfolioRead(
        invested=money(invested),
        current_value=money(current),
        gain=money(current - invested),
        return_percent=percent(current - invested, invested),
        by_type=slices,
    )


def calendar(db: Session, user_id: str, year: int, month: int) -> CalendarRead:
    start = date(year, month, 1)
    end = date(year, month, monthrange(year, month)[1])
    events: list[CalendarEvent] = []
    transactions = db.scalars(
        select(Transaction)
        .where(Transaction.user_id == user_id, Transaction.occurred_on >= start, Transaction.occurred_on <= end)
        .options(joinedload(Transaction.category))
    ).all()
    for item in transactions:
        events.append(
            CalendarEvent(
                date=item.occurred_on,
                type=item.kind,
                title=item.title,
                amount=item.amount,
                ref_id=item.id,
            )
        )
    for goal in db.scalars(select(SavingsGoal).where(SavingsGoal.user_id == user_id)).all():
        if goal.deadline and start <= goal.deadline <= end:
            events.append(CalendarEvent(date=goal.deadline, type="savings_deadline", title=goal.name, amount=goal.target_amount, ref_id=goal.id))
    for goal in db.scalars(select(FinancialGoal).where(FinancialGoal.user_id == user_id)).all():
        if goal.deadline and start <= goal.deadline <= end:
            events.append(CalendarEvent(date=goal.deadline, type="goal_deadline", title=goal.title, amount=goal.target_amount, ref_id=goal.id))
    for debt in db.scalars(select(Debt).where(Debt.user_id == user_id, Debt.outstanding_amount > 0)).all():
        if debt.due_day <= end.day:
            events.append(
                CalendarEvent(
                    date=date(year, month, debt.due_day),
                    type="debt_due",
                    title=debt.name,
                    amount=debt.monthly_payment,
                    ref_id=debt.id,
                )
            )
    events.sort(key=lambda item: (item.date, item.type, item.title))
    return CalendarRead(year=year, month=month, events=events)


def reports(db: Session, user_id: str, period: str) -> ReportRead:
    start, end = period_bounds(period)
    income = _sum_kind(db, user_id, "income", start, end)
    expenses = _sum_kind(db, user_id, "expense", start, end)
    return ReportRead(
        period=period,
        income=income,
        expenses=expenses,
        net=money(income - expenses),
        savings_rate_percent=percent(income - expenses, income) if income else Decimal("0.0"),
        income_by_category=_slices(db, user_id, "income", start, end),
        expense_by_category=_slices(db, user_id, "expense", start, end),
    )


def notifications(db: Session, user_id: str) -> list[NotificationRead]:
    variance = budget_variance(db, user_id, "month")
    notes: list[NotificationRead] = []
    if variance.total_budget > 0 and variance.utilization_percent >= 100:
        notes.append(NotificationRead(code="budget.exceeded", severity="critical", title="Monthly budget exceeded", body=f"Spending is at {variance.utilization_percent}% of the monthly budget."))
    elif variance.total_budget > 0 and variance.utilization_percent >= 80:
        notes.append(NotificationRead(code="budget.watch", severity="warning", title="Budget nearly used", body=f"Spending is at {variance.utilization_percent}% of the monthly budget."))
    for row in variance.rows:
        if row.status == "over":
            notes.append(NotificationRead(code="budget.category", severity="warning", title=f"{row.category} is over budget", body=f"Spent {row.actual} against a budget of {row.budget}."))
    today = date.today()
    for debt in db.scalars(select(Debt).where(Debt.user_id == user_id, Debt.outstanding_amount > 0)).all():
        remaining = debt.due_day - today.day if today.day <= debt.due_day else (debt.due_day + 30 - today.day)
        if 0 <= remaining <= 7:
            notes.append(NotificationRead(code="debt.due", severity="info", title=f"{debt.name} is due", body=f"{debt.monthly_payment} is due in {remaining} day(s)."))
    return notes


def search(db: Session, user_id: str, query: str) -> SearchRead:
    like = f"%{query.strip()}%"
    transactions = db.scalars(
        select(Transaction)
        .where(Transaction.user_id == user_id, Transaction.title.ilike(like))
        .options(joinedload(Transaction.category), joinedload(Transaction.payment_method))
        .limit(20)
    ).all()
    savings = db.scalars(select(SavingsGoal).where(SavingsGoal.user_id == user_id, SavingsGoal.name.ilike(like)).limit(20)).all()
    investments = db.scalars(select(Investment).where(Investment.user_id == user_id, Investment.name.ilike(like)).limit(20)).all()
    debts = db.scalars(select(Debt).where(Debt.user_id == user_id, Debt.name.ilike(like)).limit(20)).all()
    goals = db.scalars(select(FinancialGoal).where(FinancialGoal.user_id == user_id, FinancialGoal.title.ilike(like)).limit(20)).all()
    journal = db.scalars(select(JournalEntry).where(JournalEntry.user_id == user_id, JournalEntry.body.ilike(like)).limit(20)).all()
    return SearchRead(
        transactions=[transaction_out(item) for item in transactions],
        savings_goals=[savings_out(item) for item in savings],
        investments=[investment_out(item) for item in investments],
        debts=[debt_out(item) for item in debts],
        goals=[goal_out(item) for item in goals],
        journal=[journal_out(item) for item in journal],
    )
