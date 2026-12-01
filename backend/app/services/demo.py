"""Sample household copied from the PFMS prototype, dated relative to today."""

from datetime import date, timedelta

from sqlalchemy.orm import Session

from app.models import (
    Budget,
    Debt,
    DebtRepayment,
    FinancialGoal,
    Investment,
    InvestmentValuation,
    JournalEntry,
    SavingsContribution,
    SavingsGoal,
    Transaction,
    User,
)
from app.services.seeding import category_for, clear_financial_data, decimal, method_for


def _ago(days: int) -> date:
    return date.today() - timedelta(days=days)


def load_demo(db: Session, user: User) -> None:
    clear_financial_data(db, user)
    uid = user.id

    def income(title, amount, days, category, method, notes=""):
        db.add(
            Transaction(
                user_id=uid,
                kind="income",
                title=title,
                amount=decimal(amount),
                occurred_on=_ago(days),
                category_id=category_for(db, uid, "income", category).id,
                payment_method_id=method_for(db, uid, method).id,
                notes=notes or None,
            )
        )

    def expense(title, amount, days, category, method, notes=""):
        db.add(
            Transaction(
                user_id=uid,
                kind="expense",
                title=title,
                amount=decimal(amount),
                occurred_on=_ago(days),
                category_id=category_for(db, uid, "expense", category).id,
                payment_method_id=method_for(db, uid, method).id,
                notes=notes or None,
            )
        )

    income("Monthly Salary", 2_800_000, 5, "Salary", "Bank", "November salary")
    income("Freelance Project", 450_000, 12, "Freelancing", "M-Pesa", "Website redesign")
    income("Rental Income - House", 350_000, 3, "Rental Income", "Bank")
    income("Side Business Sales", 185_000, 8, "Business Income", "M-Pesa")
    income("Dividend - CRDB", 42_000, 20, "Dividends", "Bank")

    expense("Supermarket - Shoppers", 185_000, 1, "Food & Groceries", "M-Pesa", "Weekly groceries")
    expense("House Rent", 650_000, 4, "Rent & Housing", "Bank", "November rent")
    expense("Fuel - Shell", 85_000, 2, "Transportation", "Cash")
    expense("School Fees - Term 1", 420_000, 15, "Education", "Bank")
    expense("Electricity Bill", 78_000, 6, "Utilities", "M-Pesa", "LUKU")
    expense("Internet - TTCL", 65_000, 7, "Internet & Communication", "M-Pesa")
    expense("Netflix + Spotify", 28_000, 9, "Subscriptions", "Bank")
    expense("Dinner - Restaurant", 95_000, 3, "Entertainment", "M-Pesa", "Family outing")
    expense("Pharmacy", 45_000, 10, "Healthcare", "Cash")
    expense("Clothes - Kariakoo", 120_000, 14, "Clothing", "Cash")
    expense("Daladala / Boda", 35_000, 1, "Transportation", "Cash", "Weekly transport")
    expense("Airtime & Data", 25_000, 2, "Internet & Communication", "M-Pesa")
    expense("Haircut & Care", 30_000, 11, "Personal Care", "Cash")
    expense("Contribution - Family Event", 100_000, 18, "Family & Social", "M-Pesa", "Wedding contribution")
    expense("Office Supplies", 55_000, 13, "Business", "M-Pesa")

    budgets = {
        "Food & Groceries": 400_000,
        "Rent & Housing": 650_000,
        "Transportation": 200_000,
        "Education": 450_000,
        "Utilities": 120_000,
        "Internet & Communication": 100_000,
        "Entertainment": 150_000,
        "Healthcare": 80_000,
        "Clothing": 100_000,
        "Subscriptions": 40_000,
        "Family & Social": 150_000,
        "Personal Care": 50_000,
        "Business": 100_000,
    }
    for name, amount in budgets.items():
        db.add(
            Budget(
                user_id=uid,
                category_id=category_for(db, uid, "expense", name).id,
                amount=decimal(amount),
                period="month",
            )
        )

    year = date.today().year
    savings = [
        ("Emergency Fund", 5_000_000, 3_400_000, date(year + 1, 6, 30), "6 months of expenses"),
        ("New Laptop", 2_200_000, 1_450_000, date(year, 12, 31), "MacBook for work"),
        ("Travel - Zanzibar", 1_500_000, 620_000, date(year + 1, 3, 15), "Family holiday"),
        ("Business Capital", 10_000_000, 2_100_000, date(year + 2, 1, 1), "Side business expansion"),
    ]
    for name, target, current, deadline, notes in savings:
        goal = SavingsGoal(
            user_id=uid,
            name=name,
            target_amount=decimal(target),
            current_amount=decimal(current),
            deadline=deadline,
            notes=notes,
        )
        db.add(goal)
        db.flush()
        db.add(
            SavingsContribution(
                goal_id=goal.id,
                amount=decimal(current),
                occurred_on=_ago(30),
                notes="Opening balance",
            )
        )

    holdings = [
        ("CRDB Shares", "Shares / Stocks", 1_500_000, 1_780_000, date(2024, 3, 15), "500 shares"),
        ("Treasury Bond 10Y", "Treasury Bonds", 3_000_000, 3_180_000, date(2023, 8, 1), "10-year bond"),
        ("Unit Trust - UTT", "Unit Trusts", 800_000, 925_000, date(2024, 1, 20), None),
        ("Fixed Deposit - NMB", "Fixed Deposits", 2_000_000, 2_140_000, date(2025, 6, 1), "12 months @ 7%"),
        ("BTC Holding", "Cryptocurrency", 500_000, 680_000, date(2024, 11, 10), "Small allocation"),
    ]
    for name, instrument, invested, current, acquired, notes in holdings:
        holding = Investment(
            user_id=uid,
            name=name,
            instrument_type=instrument,
            invested_amount=decimal(invested),
            current_value=decimal(current),
            acquired_on=acquired,
            notes=notes,
        )
        db.add(holding)
        db.flush()
        db.add(InvestmentValuation(investment_id=holding.id, market_value=decimal(current), valued_on=date.today()))

    car = Debt(
        user_id=uid,
        name="Car Loan",
        creditor="CRDB Bank",
        debt_type="Bank loans",
        original_amount=decimal(12_000_000),
        outstanding_amount=decimal(7_200_000),
        annual_rate=decimal(14),
        monthly_payment=decimal(320_000),
        due_day=5,
    )
    personal = Debt(
        user_id=uid,
        name="Personal Loan",
        creditor="NMB Bank",
        debt_type="Personal loans",
        original_amount=decimal(3_000_000),
        outstanding_amount=decimal(1_450_000),
        annual_rate=decimal(18),
        monthly_payment=decimal(145_000),
        due_day=15,
    )
    family = Debt(
        user_id=uid,
        name="Family Loan",
        creditor="Uncle Hassan",
        debt_type="Family debts",
        original_amount=decimal(1_500_000),
        outstanding_amount=decimal(600_000),
        annual_rate=decimal(0),
        monthly_payment=decimal(100_000),
        due_day=1,
    )
    db.add_all([car, personal, family])
    db.flush()
    for debt, paid in ((car, 4_800_000), (personal, 1_550_000), (family, 900_000)):
        db.add(
            DebtRepayment(
                debt_id=debt.id,
                amount=decimal(paid),
                occurred_on=_ago(40),
                notes="Balance already repaid before import",
            )
        )

    db.add(FinancialGoal(user_id=uid, title="Build Emergency Fund of TZS 5M", target_amount=decimal(5_000_000), current_amount=decimal(3_400_000), deadline=date(year + 1, 6, 30)))
    db.add(FinancialGoal(user_id=uid, title="Pay off Personal Loan", target_amount=decimal(1_450_000), current_amount=decimal(0), deadline=date(year, 12, 31), linked_debt_id=personal.id))
    db.add(FinancialGoal(user_id=uid, title="Invest TZS 1,000,000 more this year", target_amount=decimal(1_000_000), current_amount=decimal(450_000), deadline=date(year, 12, 31)))
    db.add(FinancialGoal(user_id=uid, title="Start Side Business Fund", target_amount=decimal(5_000_000), current_amount=decimal(2_100_000), deadline=date(year + 1, 12, 31)))

    journal = [
        (_ago(2), "Spent more than expected on entertainment because of a family outing. Need to be more careful next weekend.", ["expense", "entertainment"]),
        (_ago(7), "Managed to reduce transport costs by using public transport more often this week. Saved about TZS 25,000.", ["transport", "savings"]),
        (_ago(15), "Salary received. Immediately transferred TZS 400,000 to emergency fund. Feeling good about consistency.", ["income", "savings"]),
    ]
    for entry_date, body, tags in journal:
        db.add(JournalEntry(user_id=uid, entry_date=entry_date, body=body, tags=tags))

    db.commit()
