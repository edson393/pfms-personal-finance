/* ============================================================
   PFMS Data Layer — Sample data + LocalStorage
   ============================================================ */

const STORAGE_KEY = "pfms_data_v1";

const EXPENSE_CATEGORIES = [
  "Food & Groceries", "Rent & Housing", "Transportation", "Education",
  "Healthcare", "Utilities", "Internet & Communication", "Clothing",
  "Entertainment", "Family & Social", "Personal Care", "Business",
  "Subscriptions", "Other"
];

const INCOME_CATEGORIES = [
  "Salary", "Business Income", "Freelancing", "Allowance",
  "Rental Income", "Interest", "Dividends", "Capital Gains", "Gifts", "Other Income"
];

const PAYMENT_METHODS = ["M-Pesa", "Bank", "Cash", "Airtel Money", "Mixx by Yas", "HaloPesa", "Other"];

const INVESTMENT_TYPES = [
  "Shares / Stocks", "Bonds", "Treasury Bills", "Treasury Bonds",
  "Mutual Funds", "Unit Trusts", "Fixed Deposits", "Real Estate",
  "Cryptocurrency", "Business Investments", "Other"
];

// Approximate rates for display conversion (demo only)
const RATES = {
  TZS: 1,
  USD: 1 / 2650,
  EUR: 1 / 2850,
  KES: 1 / 20.5,
  GBP: 1 / 3350
};

function uid() {
  return Date.now().toString(36) + Math.random().toString(36).slice(2, 8);
}

function todayStr() {
  return new Date().toISOString().slice(0, 10);
}

function daysAgo(n) {
  const d = new Date();
  d.setDate(d.getDate() - n);
  return d.toISOString().slice(0, 10);
}

function generateDemoData() {
  const now = new Date();
  const year = now.getFullYear();
  const month = now.getMonth();

  // Income records
  const income = [
    { id: uid(), title: "Monthly Salary", amount: 2800000, date: daysAgo(5), category: "Salary", method: "Bank", notes: "November salary", type: "income" },
    { id: uid(), title: "Freelance Project", amount: 450000, date: daysAgo(12), category: "Freelancing", method: "M-Pesa", notes: "Website redesign", type: "income" },
    { id: uid(), title: "Rental Income - House", amount: 350000, date: daysAgo(3), category: "Rental Income", method: "Bank", notes: "", type: "income" },
    { id: uid(), title: "Side Business Sales", amount: 185000, date: daysAgo(8), category: "Business Income", method: "M-Pesa", notes: "", type: "income" },
    { id: uid(), title: "Dividend - CRDB", amount: 42000, date: daysAgo(20), category: "Dividends", method: "Bank", notes: "", type: "income" }
  ];

  // Expense records (spread across the month)
  const expense = [
    { id: uid(), title: "Supermarket - Shoppers", amount: 185000, date: daysAgo(1), category: "Food & Groceries", method: "M-Pesa", notes: "Weekly groceries", type: "expense" },
    { id: uid(), title: "House Rent", amount: 650000, date: daysAgo(4), category: "Rent & Housing", method: "Bank", notes: "November rent", type: "expense" },
    { id: uid(), title: "Fuel - Shell", amount: 85000, date: daysAgo(2), category: "Transportation", method: "Cash", notes: "", type: "expense" },
    { id: uid(), title: "School Fees - Term 1", amount: 420000, date: daysAgo(15), category: "Education", method: "Bank", notes: "", type: "expense" },
    { id: uid(), title: "Electricity Bill", amount: 78000, date: daysAgo(6), category: "Utilities", method: "M-Pesa", notes: "LUKU", type: "expense" },
    { id: uid(), title: "Internet - TTCL", amount: 65000, date: daysAgo(7), category: "Internet & Communication", method: "M-Pesa", notes: "", type: "expense" },
    { id: uid(), title: "Netflix + Spotify", amount: 28000, date: daysAgo(9), category: "Subscriptions", method: "Bank", notes: "", type: "expense" },
    { id: uid(), title: "Dinner - Restaurant", amount: 95000, date: daysAgo(3), category: "Entertainment", method: "M-Pesa", notes: "Family outing", type: "expense" },
    { id: uid(), title: "Pharmacy", amount: 45000, date: daysAgo(10), category: "Healthcare", method: "Cash", notes: "", type: "expense" },
    { id: uid(), title: "Clothes - Kariakoo", amount: 120000, date: daysAgo(14), category: "Clothing", method: "Cash", notes: "", type: "expense" },
    { id: uid(), title: "Daladala / Boda", amount: 35000, date: daysAgo(1), category: "Transportation", method: "Cash", notes: "Weekly transport", type: "expense" },
    { id: uid(), title: "Airtime & Data", amount: 25000, date: daysAgo(2), category: "Internet & Communication", method: "M-Pesa", notes: "", type: "expense" },
    { id: uid(), title: "Haircut & Care", amount: 30000, date: daysAgo(11), category: "Personal Care", method: "Cash", notes: "", type: "expense" },
    { id: uid(), title: "Contribution - Family Event", amount: 100000, date: daysAgo(18), category: "Family & Social", method: "M-Pesa", notes: "Wedding contribution", type: "expense" },
    { id: uid(), title: "Office Supplies", amount: 55000, date: daysAgo(13), category: "Business", method: "M-Pesa", notes: "", type: "expense" }
  ];

  // Budgets for current month
  const budgets = [
    { id: uid(), category: "Food & Groceries", amount: 400000, period: "month" },
    { id: uid(), category: "Rent & Housing", amount: 650000, period: "month" },
    { id: uid(), category: "Transportation", amount: 200000, period: "month" },
    { id: uid(), category: "Education", amount: 450000, period: "month" },
    { id: uid(), category: "Utilities", amount: 120000, period: "month" },
    { id: uid(), category: "Internet & Communication", amount: 100000, period: "month" },
    { id: uid(), category: "Entertainment", amount: 150000, period: "month" },
    { id: uid(), category: "Healthcare", amount: 80000, period: "month" },
    { id: uid(), category: "Clothing", amount: 100000, period: "month" },
    { id: uid(), category: "Subscriptions", amount: 40000, period: "month" },
    { id: uid(), category: "Family & Social", amount: 150000, period: "month" },
    { id: uid(), category: "Personal Care", amount: 50000, period: "month" },
    { id: uid(), category: "Business", amount: 100000, period: "month" }
  ];

  // Savings goals
  const savings = [
    { id: uid(), name: "Emergency Fund", target: 5000000, current: 3400000, deadline: `${year + 1}-06-30`, notes: "6 months of expenses" },
    { id: uid(), name: "New Laptop", target: 2200000, current: 1450000, deadline: `${year}-12-31`, notes: "MacBook for work" },
    { id: uid(), name: "Travel - Zanzibar", target: 1500000, current: 620000, deadline: `${year + 1}-03-15`, notes: "Family holiday" },
    { id: uid(), name: "Business Capital", target: 10000000, current: 2100000, deadline: `${year + 2}-01-01`, notes: "Side business expansion" }
  ];

  // Investments
  const investments = [
    { id: uid(), name: "CRDB Shares", type: "Shares / Stocks", invested: 1500000, current: 1780000, date: "2024-03-15", notes: "500 shares" },
    { id: uid(), name: "Treasury Bond 10Y", type: "Treasury Bonds", invested: 3000000, current: 3180000, date: "2023-08-01", notes: "10-year bond" },
    { id: uid(), name: "Unit Trust - UTT", type: "Unit Trusts", invested: 800000, current: 925000, date: "2024-01-20", notes: "" },
    { id: uid(), name: "Fixed Deposit - NMB", type: "Fixed Deposits", invested: 2000000, current: 2140000, date: "2025-06-01", notes: "12 months @ 7%" },
    { id: uid(), name: "BTC Holding", type: "Cryptocurrency", invested: 500000, current: 680000, date: "2024-11-10", notes: "Small allocation" }
  ];

  // Debts
  const debts = [
    { id: uid(), name: "Car Loan", creditor: "CRDB Bank", original: 12000000, outstanding: 7200000, rate: 14, monthly: 320000, dueDay: 5, type: "Bank loans" },
    { id: uid(), name: "Personal Loan", creditor: "NMB Bank", original: 3000000, outstanding: 1450000, rate: 18, monthly: 145000, dueDay: 15, type: "Personal loans" },
    { id: uid(), name: "Family Loan", creditor: "Uncle Hassan", original: 1500000, outstanding: 600000, rate: 0, monthly: 100000, dueDay: 1, type: "Family debts" }
  ];

  // Goals (financial goals beyond savings)
  const goals = [
    { id: uid(), title: "Build Emergency Fund of TZS 5M", target: 5000000, current: 3400000, deadline: `${year + 1}-06-30` },
    { id: uid(), title: "Pay off Personal Loan", target: 1450000, current: 0, deadline: `${year}-12-31`, linkedDebt: true },
    { id: uid(), title: "Invest TZS 1,000,000 more this year", target: 1000000, current: 450000, deadline: `${year}-12-31` },
    { id: uid(), title: "Start Side Business Fund", target: 5000000, current: 2100000, deadline: `${year + 1}-12-31` }
  ];

  // Journal
  const journal = [
    { id: uid(), date: daysAgo(2), text: "Spent more than expected on entertainment because of a family outing. Need to be more careful next weekend.", tags: ["expense", "entertainment"] },
    { id: uid(), date: daysAgo(7), text: "Managed to reduce transport costs by using public transport more often this week. Saved about TZS 25,000.", tags: ["transport", "savings"] },
    { id: uid(), date: daysAgo(15), text: "Salary received. Immediately transferred TZS 400,000 to emergency fund. Feeling good about consistency.", tags: ["income", "savings"] }
  ];

  return {
    income,
    expense,
    budgets,
    savings,
    investments,
    debts,
    goals,
    journal,
    isDemo: true,
    createdAt: new Date().toISOString()
  };
}

function loadData() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (raw) {
      return JSON.parse(raw);
    }
  } catch (e) {
    console.warn("Failed to load data", e);
  }
  const demo = generateDemoData();
  saveData(demo);
  return demo;
}

function saveData(data) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(data));
}

function resetToDemo() {
  const demo = generateDemoData();
  saveData(demo);
  return demo;
}

function clearAllData() {
  const empty = {
    income: [],
    expense: [],
    budgets: [],
    savings: [],
    investments: [],
    debts: [],
    goals: [],
    journal: [],
    isDemo: false,
    createdAt: new Date().toISOString()
  };
  saveData(empty);
  return empty;
}

// Currency helpers
let currentCurrency = localStorage.getItem("pfms_currency") || "TZS";

function setCurrency(c) {
  currentCurrency = c;
  localStorage.setItem("pfms_currency", c);
}

function formatMoney(amountInTZS) {
  const rate = RATES[currentCurrency] || 1;
  const converted = amountInTZS * rate;
  const symbols = { TZS: "TZS", USD: "$", EUR: "€", KES: "KES", GBP: "£" };
  const symbol = symbols[currentCurrency] || currentCurrency;
  const formatted = Math.round(converted).toLocaleString("en-US");
  return `${symbol} ${formatted}`;
}

function formatMoneyRaw(amountInTZS) {
  const rate = RATES[currentCurrency] || 1;
  return Math.round(amountInTZS * rate);
}
