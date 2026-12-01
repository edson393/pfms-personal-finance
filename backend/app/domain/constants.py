"""Catalog values taken from the PFMS prototype."""

EXPENSE_CATEGORIES = [
    "Food & Groceries",
    "Rent & Housing",
    "Transportation",
    "Education",
    "Healthcare",
    "Utilities",
    "Internet & Communication",
    "Clothing",
    "Entertainment",
    "Family & Social",
    "Personal Care",
    "Business",
    "Subscriptions",
    "Other",
]

INCOME_CATEGORIES = [
    "Salary",
    "Business Income",
    "Freelancing",
    "Allowance",
    "Rental Income",
    "Interest",
    "Dividends",
    "Capital Gains",
    "Gifts",
    "Other Income",
]

PAYMENT_METHODS = [
    "M-Pesa",
    "Bank",
    "Cash",
    "Airtel Money",
    "Mixx by Yas",
    "HaloPesa",
    "Other",
]

INVESTMENT_TYPES = [
    "Shares / Stocks",
    "Bonds",
    "Treasury Bills",
    "Treasury Bonds",
    "Mutual Funds",
    "Unit Trusts",
    "Fixed Deposits",
    "Real Estate",
    "Cryptocurrency",
    "Business Investments",
    "Other",
]

DEBT_TYPES = ["Bank loans", "Personal loans", "Family debts", "Other"]

CURRENCIES = ["TZS", "USD", "EUR", "KES", "GBP"]

# Tanzanian shillings per 1 unit of the display currency.
DEFAULT_RATES = {
    "TZS": "1",
    "USD": "2650",
    "EUR": "2850",
    "KES": "20.5",
    "GBP": "3350",
}

LANGUAGES = ["en", "sw"]
PERIODS = ["today", "week", "month", "year", "all"]
