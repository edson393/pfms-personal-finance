const I18N = {
  en: {
    "nav.main": "Main",
    "nav.wealth": "Wealth",
    "nav.insights": "Insights",
    "nav.overview": "Overview",
    "nav.budget": "Budget",
    "nav.income": "Income",
    "nav.expenses": "Expenses",
    "nav.transactions": "Transactions",
    "nav.savings": "Savings",
    "nav.investments": "Investments",
    "nav.debts": "Debts & Loans",
    "nav.goals": "Financial Goals",
    "nav.analytics": "Budget vs Actual",
    "nav.reports": "Reports",
    "nav.journal": "Financial Journal",
    "nav.calendar": "Calendar",
    "nav.settings": "Settings",
    "demo.label": "Demo data",
    "demo.text": "— Realistic sample data is loaded. You can clear it and add your own records.",
    "demo.clear": "Clear Demo Data",
    "search.placeholder": "Search transactions, goals...",
    "period.month": "This Month",
    "period.week": "This Week",
    "period.year": "This Year",
    "period.today": "Today",
    "btn.quickAdd": "Quick Add",
    "chart.incomeVsExpenses": "Income vs Expenses",
    "chart.expenseBreakdown": "Expense Breakdown",
    "chart.cashFlow": "Cash Flow Trend",
    "chart.budgetVsActual": "Budget vs Actual",
    "budget.title": "Budget Management",
    "budget.add": "New Budget",
    "income.title": "Income",
    "income.add": "Add Income",
    "income.list": "Income Records",
    "expenses.title": "Expenses",
    "expenses.add": "Add Expense",
    "expenses.list": "Expense Records",
    "transactions.title": "All Transactions",
    "savings.title": "Savings Goals",
    "savings.add": "New Savings Goal",
    "investments.title": "Investment Portfolio",
    "investments.add": "Add Investment",
    "debts.title": "Debts & Loans",
    "debts.add": "Add Debt",
    "goals.title": "Financial Goals",
    "goals.add": "New Goal",
    "analytics.title": "Budget vs Actual Analysis",
    "reports.title": "Reports & Analytics",
    "journal.title": "Financial Journal",
    "journal.add": "Add Entry",
    "calendar.title": "Financial Calendar",
    "settings.title": "Settings",
    "th.date": "Date",
    "th.title": "Title",
    "th.category": "Category",
    "th.method": "Method",
    "th.amount": "Amount",
    "th.type": "Type",
    "kpi.income": "Total Income",
    "kpi.expenses": "Total Expenses",
    "kpi.savings": "Total Savings",
    "kpi.investments": "Investments",
    "kpi.balance": "Net Cash Flow",
    "kpi.savingsRate": "Savings Rate"
  },
  sw: {
    "nav.main": "Kuu",
    "nav.wealth": "Utajiri",
    "nav.insights": "Uchambuzi",
    "nav.overview": "Muhtasari",
    "nav.budget": "Bajeti",
    "nav.income": "Mapato",
    "nav.expenses": "Matumizi",
    "nav.transactions": "Miamala",
    "nav.savings": "Akiba",
    "nav.investments": "Uwekezaji",
    "nav.debts": "Madeni",
    "nav.goals": "Malengo",
    "nav.analytics": "Bajeti vs Halisi",
    "nav.reports": "Ripoti",
    "nav.journal": "Jarida la Fedha",
    "nav.calendar": "Kalenda",
    "nav.settings": "Mipangilio",
    "demo.label": "Data ya majaribio",
    "demo.text": "— Data ya mfano imepakiwa. Unaweza kuifuta na kuongeza rekodi zako.",
    "demo.clear": "Futa Data ya Majaribio",
    "search.placeholder": "Tafuta miamala, malengo...",
    "period.month": "Mwezi Huu",
    "period.week": "Wiki Hii",
    "period.year": "Mwaka Huu",
    "period.today": "Leo",
    "btn.quickAdd": "Ongeza Haraka",
    "chart.incomeVsExpenses": "Mapato dhidi ya Matumizi",
    "chart.expenseBreakdown": "Mgawanyo wa Matumizi",
    "chart.cashFlow": "Mwenendo wa Fedha",
    "chart.budgetVsActual": "Bajeti vs Halisi",
    "budget.title": "Usimamizi wa Bajeti",
    "budget.add": "Bajeti Mpya",
    "income.title": "Mapato",
    "income.add": "Ongeza Mapato",
    "income.list": "Rekodi za Mapato",
    "expenses.title": "Matumizi",
    "expenses.add": "Ongeza Matumizi",
    "expenses.list": "Rekodi za Matumizi",
    "transactions.title": "Miamala Yote",
    "savings.title": "Malengo ya Akiba",
    "savings.add": "Lengo Jipya la Akiba",
    "investments.title": "Kikundi cha Uwekezaji",
    "investments.add": "Ongeza Uwekezaji",
    "debts.title": "Madeni na Mikopo",
    "debts.add": "Ongeza Deni",
    "goals.title": "Malengo ya Kifedha",
    "goals.add": "Lengo Jipya",
    "analytics.title": "Uchambuzi wa Bajeti vs Halisi",
    "reports.title": "Ripoti na Uchambuzi",
    "journal.title": "Jarida la Fedha",
    "journal.add": "Ongeza Ingizo",
    "calendar.title": "Kalenda ya Fedha",
    "settings.title": "Mipangilio",
    "th.date": "Tarehe",
    "th.title": "Kichwa",
    "th.category": "Kategoria",
    "th.method": "Njia",
    "th.amount": "Kiasi",
    "th.type": "Aina",
    "kpi.income": "Jumla ya Mapato",
    "kpi.expenses": "Jumla ya Matumizi",
    "kpi.savings": "Jumla ya Akiba",
    "kpi.investments": "Uwekezaji",
    "kpi.balance": "Mtiririko Halisi",
    "kpi.savingsRate": "Kiwango cha Akiba"
  }
};

let currentLang = localStorage.getItem("pfms_lang") || "en";

function t(key) {
  return (I18N[currentLang] && I18N[currentLang][key]) || I18N.en[key] || key;
}

function applyI18n() {
  document.querySelectorAll("[data-i18n]").forEach(el => {
    const key = el.getAttribute("data-i18n");
    el.textContent = t(key);
  });
  document.querySelectorAll("[data-i18n-placeholder]").forEach(el => {
    const key = el.getAttribute("data-i18n-placeholder");
    el.placeholder = t(key);
  });
  // Update page title if needed
  const active = document.querySelector(".nav-item.active");
  if (active) {
    const page = active.dataset.page;
    const titleMap = {
      overview: t("nav.overview"),
      budget: t("nav.budget"),
      income: t("nav.income"),
      expenses: t("nav.expenses"),
      transactions: t("nav.transactions"),
      savings: t("nav.savings"),
      investments: t("nav.investments"),
      debts: t("nav.debts"),
      goals: t("nav.goals"),
      analytics: t("nav.analytics"),
      reports: t("nav.reports"),
      journal: t("nav.journal"),
      calendar: t("nav.calendar"),
      settings: t("nav.settings")
    };
    document.getElementById("pageTitle").textContent = titleMap[page] || page;
  }
}

function setLanguage(lang) {
  currentLang = lang;
  localStorage.setItem("pfms_lang", lang);
  applyI18n();
}
