/**
 * PFMS API Client
 * Connects the frontend to the FastAPI backend.
 */

const API_BASE = localStorage.getItem("pfms_api_base") || "http://127.0.0.1:8000/api/v1";

const TokenStore = {
  get access() { return localStorage.getItem("pfms_access_token"); },
  get refresh() { return localStorage.getItem("pfms_refresh_token"); },
  set(tokens) {
    if (tokens.access_token) localStorage.setItem("pfms_access_token", tokens.access_token);
    if (tokens.refresh_token) localStorage.setItem("pfms_refresh_token", tokens.refresh_token);
  },
  clear() {
    localStorage.removeItem("pfms_access_token");
    localStorage.removeItem("pfms_refresh_token");
    localStorage.removeItem("pfms_user");
  }
};

async function apiRequest(path, options = {}) {
  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {}),
  };

  if (TokenStore.access) {
    headers["Authorization"] = `Bearer ${TokenStore.access}`;
  }

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (res.status === 401 && TokenStore.refresh) {
    // Try refresh once
    const refreshed = await tryRefresh();
    if (refreshed) {
      headers["Authorization"] = `Bearer ${TokenStore.access}`;
      const retry = await fetch(`${API_BASE}${path}`, { ...options, headers });
      return handleResponse(retry);
    }
    TokenStore.clear();
    window.location.href = "login.html";
    throw new Error("Session expired");
  }

  return handleResponse(res);
}

async function handleResponse(res) {
  if (res.status === 204) return null;
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const msg = data.detail || data.message || `Request failed (${res.status})`;
    throw new Error(typeof msg === "string" ? msg : JSON.stringify(msg));
  }
  return data;
}

async function tryRefresh() {
  try {
    const data = await fetch(`${API_BASE}/auth/refresh`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh_token: TokenStore.refresh }),
    }).then(r => r.json());
    if (data.access_token) {
      TokenStore.set(data);
      return true;
    }
  } catch {}
  return false;
}

// ---------- Auth ----------
const api = {
  async register(email, password, full_name) {
    const data = await apiRequest("/auth/register", {
      method: "POST",
      body: JSON.stringify({ email, password, full_name }),
    });
    TokenStore.set(data);
    return data;
  },

  async login(email, password) {
    const data = await apiRequest("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
    TokenStore.set(data);
    return data;
  },

  async logout() {
    if (TokenStore.refresh) {
      try {
        await apiRequest("/auth/logout", {
          method: "POST",
          body: JSON.stringify({ refresh_token: TokenStore.refresh }),
        });
      } catch {}
    }
    TokenStore.clear();
  },

  async me() {
    return apiRequest("/me");
  },

  async updateMe(payload) {
    return apiRequest("/me", { method: "PATCH", body: JSON.stringify(payload) });
  },

  // Catalog
  async catalog() {
    return apiRequest("/catalog");
  },

  // Transactions
  async listTransactions(params = {}) {
    const q = new URLSearchParams(params).toString();
    return apiRequest(`/transactions${q ? "?" + q : ""}`);
  },

  async createTransaction(payload) {
    return apiRequest("/transactions", { method: "POST", body: JSON.stringify(payload) });
  },

  async updateTransaction(id, payload) {
    return apiRequest(`/transactions/${id}`, { method: "PATCH", body: JSON.stringify(payload) });
  },

  async deleteTransaction(id) {
    return apiRequest(`/transactions/${id}`, { method: "DELETE" });
  },

  async exportTransactions() {
    const res = await fetch(`${API_BASE}/transactions/export`, {
      headers: { Authorization: `Bearer ${TokenStore.access}` },
    });
    return res.blob();
  },

  // Budgets
  async listBudgets(period = "month") {
    return apiRequest(`/budgets?period=${period}`);
  },

  async upsertBudget(payload) {
    return apiRequest("/budgets", { method: "PUT", body: JSON.stringify(payload) });
  },

  async deleteBudget(id) {
    return apiRequest(`/budgets/${id}`, { method: "DELETE" });
  },

  // Savings
  async listSavings() {
    return apiRequest("/savings-goals");
  },

  async createSavings(payload) {
    return apiRequest("/savings-goals", { method: "POST", body: JSON.stringify(payload) });
  },

  async contribute(goalId, payload) {
    return apiRequest(`/savings-goals/${goalId}/contributions`, {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  // Investments
  async listInvestments() {
    return apiRequest("/investments");
  },

  async createInvestment(payload) {
    return apiRequest("/investments", { method: "POST", body: JSON.stringify(payload) });
  },

  // Debts
  async listDebts() {
    return apiRequest("/debts");
  },

  async createDebt(payload) {
    return apiRequest("/debts", { method: "POST", body: JSON.stringify(payload) });
  },

  async repayDebt(id, payload) {
    return apiRequest(`/debts/${id}/repayments`, { method: "POST", body: JSON.stringify(payload) });
  },

  // Goals
  async listGoals() {
    return apiRequest("/goals");
  },

  async createGoal(payload) {
    return apiRequest("/goals", { method: "POST", body: JSON.stringify(payload) });
  },

  // Journal
  async listJournal() {
    return apiRequest("/journal");
  },

  async createJournal(payload) {
    return apiRequest("/journal", { method: "POST", body: JSON.stringify(payload) });
  },

  // Insights
  async overview(period = "month") {
    return apiRequest(`/insights/overview?period=${period}`);
  },

  async series(months = 6) {
    return apiRequest(`/insights/series?months=${months}`);
  },

  async budgetVariance(period = "month") {
    return apiRequest(`/insights/budget-variance?period=${period}`);
  },

  async portfolio() {
    return apiRequest("/insights/portfolio");
  },

  async calendar(year, month) {
    return apiRequest(`/insights/calendar?year=${year}&month=${month}`);
  },

  async reports(period = "month") {
    return apiRequest(`/insights/reports?period=${period}`);
  },

  async notifications() {
    return apiRequest("/notifications");
  },

  async search(q) {
    return apiRequest(`/search?q=${encodeURIComponent(q)}`);
  },

  async loadDemo(confirm = false) {
    return apiRequest(`/workspace/demo?confirm=${confirm}`, { method: "POST" });
  },

  async resetWorkspace(confirm = false) {
    return apiRequest(`/workspace?confirm=${confirm}`, { method: "DELETE" });
  },

  isAuthenticated() {
    return !!TokenStore.access;
  },
};

window.PFMS_API = api;
window.TokenStore = TokenStore;
