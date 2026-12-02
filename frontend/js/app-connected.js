/**
 * PFMS Connected Frontend
 * Full integration with the FastAPI backend.
 */

let currentUser = null;
let catalog = null;
let charts = {};
let currentPeriod = "month";

// ---------- Boot ----------
(async function init() {
  if (!PFMS_API.isAuthenticated()) {
    location.href = "login.html";
    return;
  }

  try {
    currentUser = await PFMS_API.me();
    catalog = await PFMS_API.catalog();
    document.getElementById("app").style.display = "flex";
    renderUser();
    setupNav();
    setupPeriod();
    document.getElementById("btnAddTx").onclick = () => openTxModal();
    document.getElementById("txDate").value = new Date().toISOString().slice(0, 10);
    lucide.createIcons();
    await showPage("overview");
  } catch (err) {
    console.error(err);
    toast("Session expired. Please sign in again.");
    TokenStore.clear();
    setTimeout(() => (location.href = "login.html"), 1000);
  }
})();

// ---------- Helpers ----------
function money(n) {
  const v = Number(n) || 0;
  return "TZS " + v.toLocaleString("en-TZ", { maximumFractionDigits: 0 });
}

function toast(msg) {
  const el = document.createElement("div");
  el.className = "toast";
  el.textContent = msg;
  document.getElementById("toasts").appendChild(el);
  setTimeout(() => el.remove(), 3200);
}

function renderUser() {
  const name = currentUser.full_name || "User";
  document.getElementById("userName").textContent = name;
  document.getElementById("userEmail").textContent = currentUser.email;
  document.getElementById("userAvatar").textContent = name.split(" ").map(p => p[0]).join("").slice(0, 2).toUpperCase();
}

function setupNav() {
  document.querySelectorAll(".nav-item[data-page]").forEach(btn => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".nav-item").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      showPage(btn.dataset.page);
    });
  });
}

function setupPeriod() {
  document.getElementById("periodSelect").addEventListener("change", e => {
    currentPeriod = e.target.value;
    const active = document.querySelector(".page.active");
    if (active) showPage(active.id.replace("page-", ""));
  });
}

async function showPage(name) {
  document.querySelectorAll(".page").forEach(p => p.classList.remove("active"));
  const page = document.getElementById("page-" + name);
  if (page) page.classList.add("active");

  const titles = {
    overview: "Overview", transactions: "Transactions", budget: "Budget",
    savings: "Savings Goals", investments: "Investments", debts: "Debts & Loans",
    goals: "Financial Goals", analytics: "Budget vs Actual", reports: "Reports",
    settings: "Settings"
  };
  document.getElementById("pageTitle").textContent = titles[name] || name;

  try {
    if (name === "overview") await renderOverview();
    if (name === "transactions") await renderTransactions();
    if (name === "budget") await renderBudget();
    if (name === "savings") await renderSavings();
    if (name === "investments") await renderInvestments();
    if (name === "debts") await renderDebts();
    if (name === "goals") await renderGoals();
    if (name === "analytics") await renderVariance();
    if (name === "reports") await renderReports();
    if (name === "settings") renderSettings();
  } catch (err) {
    console.error(err);
    toast(err.message || "Failed to load data");
  }
  lucide.createIcons();
}

// ---------- Overview ----------
async function renderOverview() {
  const data = await PFMS_API.overview(currentPeriod);
  document.getElementById("overviewKpis").innerHTML = `
    <div class="kpi-card"><div class="kpi-label">Income</div><div class="kpi-value">${money(data.income)}</div>
      <div class="kpi-sub">${data.income_change_percent != null ? data.income_change_percent + "% vs previous" : ""}</div></div>
    <div class="kpi-card"><div class="kpi-label">Expenses</div><div class="kpi-value">${money(data.expenses)}</div>
      <div class="kpi-sub">${data.expense_change_percent != null ? data.expense_change_percent + "% vs previous" : ""}</div></div>
    <div class="kpi-card"><div class="kpi-label">Net</div><div class="kpi-value">${money(data.net)}</div>
      <div class="kpi-sub">Savings rate ${data.savings_rate_percent}%</div></div>
    <div class="kpi-card"><div class="kpi-label">Savings Balance</div><div class="kpi-value">${money(data.savings_balance)}</div></div>
    <div class="kpi-card"><div class="kpi-label">Investments</div><div class="kpi-value">${money(data.investment_value)}</div></div>
    <div class="kpi-card"><div class="kpi-label">Budget Used</div><div class="kpi-value">${data.budget_utilization_percent}%</div></div>
  `;

  document.getElementById("overviewInsights").innerHTML =
    (data.insights || []).map(t => `<div class="insight-item">${t}</div>`).join("") ||
    `<div class="empty">No insights yet. Add some transactions.</div>`;

  // Chart
  const ctx = document.getElementById("chartIE");
  if (charts.ie) charts.ie.destroy();
  charts.ie = new Chart(ctx, {
    type: "doughnut",
    data: {
      labels: ["Income", "Expenses"],
      datasets: [{ data: [Number(data.income) || 0, Number(data.expenses) || 0],
        backgroundColor: ["#10B981", "#EF4444"], borderWidth: 0 }]
    },
    options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { position: "bottom" } } }
  });
}

// ---------- Transactions ----------
async function renderTransactions() {
  const page = await PFMS_API.listTransactions({ period: currentPeriod, limit: 100 });
  const rows = page.items || [];
  const body = document.getElementById("txTableBody");
  if (!rows.length) {
    body.innerHTML = `<tr><td colspan="6" class="empty">No transactions yet.</td></tr>`;
    return;
  }
  body.innerHTML = rows.map(tx => `
    <tr>
      <td>${tx.occurred_on}</td>
      <td><strong>${escapeHtml(tx.title)}</strong></td>
      <td>${escapeHtml(tx.category_name)}</td>
      <td>${escapeHtml(tx.payment_method_name || "—")}</td>
      <td class="${tx.kind === "income" ? "amount-pos" : "amount-neg"}">
        ${tx.kind === "income" ? "+" : "−"}${money(tx.amount)}
      </td>
      <td><button class="btn btn-secondary" style="padding:4px 8px;font-size:12px" onclick="deleteTx('${tx.id}')">Delete</button></td>
    </tr>
  `).join("");
}

async function deleteTx(id) {
  if (!confirm("Delete this transaction?")) return;
  await PFMS_API.deleteTransaction(id);
  toast("Transaction deleted");
  await renderTransactions();
}

async function exportCSV() {
  try {
    const blob = await PFMS_API.exportTransactions();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url; a.download = "pfms-transactions.csv"; a.click();
    URL.revokeObjectURL(url);
  } catch (e) { toast(e.message); }
}

// ---------- Budget ----------
async function renderBudget() {
  const rows = await PFMS_API.listBudgets(currentPeriod);
  let totalB = 0, totalS = 0;
  rows.forEach(r => { totalB += Number(r.amount); totalS += Number(r.spent); });
  document.getElementById("budgetKpis").innerHTML = `
    <div class="kpi-card"><div class="kpi-label">Total Budget</div><div class="kpi-value">${money(totalB)}</div></div>
    <div class="kpi-card"><div class="kpi-label">Total Spent</div><div class="kpi-value">${money(totalS)}</div></div>
    <div class="kpi-card"><div class="kpi-label">Remaining</div><div class="kpi-value">${money(totalB - totalS)}</div></div>
  `;
  document.getElementById("budgetTableBody").innerHTML = rows.length ? rows.map(r => {
    const pct = Number(r.utilization_percent);
    const cls = pct >= 100 ? "over" : pct >= 80 ? "warn" : "";
    return `<tr>
      <td>${escapeHtml(r.category_name)}</td>
      <td>${money(r.amount)}</td>
      <td>${money(r.spent)}</td>
      <td>${money(r.remaining)}</td>
      <td style="min-width:120px">${pct}%
        <div class="progress-bar"><div class="progress-fill ${cls}" style="width:${Math.min(pct,100)}%"></div></div>
      </td>
    </tr>`;
  }).join("") : `<tr><td colspan="5" class="empty">No budgets set. Load demo data or create budgets via API.</td></tr>`;
}

// ---------- Savings ----------
async function renderSavings() {
  const goals = await PFMS_API.listSavings();
  const el = document.getElementById("savingsList");
  if (!goals.length) {
    el.innerHTML = `<div class="empty">No savings goals yet.</div>`;
    return;
  }
  el.innerHTML = goals.map(g => {
    const pct = Number(g.progress_percent);
    return `<div class="card"><div class="card-body">
      <div style="display:flex;justify-content:space-between;margin-bottom:8px">
        <strong>${escapeHtml(g.name)}</strong><span>${pct}%</span>
      </div>
      <div style="font-size:20px;font-weight:700;margin-bottom:4px">${money(g.current_amount)}</div>
      <div style="font-size:13px;color:var(--text-muted)">of ${money(g.target_amount)}</div>
      <div class="progress-bar"><div class="progress-fill" style="width:${Math.min(pct,100)}%"></div></div>
      ${g.deadline ? `<div style="font-size:12px;color:var(--text-muted);margin-top:8px">Deadline: ${g.deadline}</div>` : ""}
    </div></div>`;
  }).join("");
}

function openSavingsModal() {
  const name = prompt("Goal name:");
  if (!name) return;
  const target = prompt("Target amount (TZS):");
  if (!target) return;
  PFMS_API.createSavings({ name, target_amount: Number(target), current_amount: 0 })
    .then(() => { toast("Savings goal created"); renderSavings(); })
    .catch(e => toast(e.message));
}

// ---------- Investments ----------
async function renderInvestments() {
  const [list, port] = await Promise.all([PFMS_API.listInvestments(), PFMS_API.portfolio()]);
  document.getElementById("investKpis").innerHTML = `
    <div class="kpi-card"><div class="kpi-label">Invested</div><div class="kpi-value">${money(port.invested)}</div></div>
    <div class="kpi-card"><div class="kpi-label">Current Value</div><div class="kpi-value">${money(port.current_value)}</div></div>
    <div class="kpi-card"><div class="kpi-label">Gain / Loss</div><div class="kpi-value">${money(port.gain)}</div>
      <div class="kpi-sub">${port.return_percent}% return</div></div>
  `;
  document.getElementById("investTableBody").innerHTML = list.length ? list.map(i => `
    <tr>
      <td><strong>${escapeHtml(i.name)}</strong></td>
      <td>${escapeHtml(i.instrument_type)}</td>
      <td>${money(i.invested_amount)}</td>
      <td>${money(i.current_value)}</td>
      <td class="${Number(i.gain_amount) >= 0 ? "amount-pos" : "amount-neg"}">${money(i.gain_amount)} (${i.return_percent}%)</td>
    </tr>
  `).join("") : `<tr><td colspan="5" class="empty">No investments yet.</td></tr>`;
}

// ---------- Debts ----------
async function renderDebts() {
  const list = await PFMS_API.listDebts();
  const outstanding = list.reduce((s, d) => s + Number(d.outstanding_amount), 0);
  const monthly = list.reduce((s, d) => s + Number(d.monthly_payment), 0);
  document.getElementById("debtKpis").innerHTML = `
    <div class="kpi-card"><div class="kpi-label">Outstanding</div><div class="kpi-value">${money(outstanding)}</div></div>
    <div class="kpi-card"><div class="kpi-label">Monthly Payments</div><div class="kpi-value">${money(monthly)}</div></div>
    <div class="kpi-card"><div class="kpi-label">Active Debts</div><div class="kpi-value">${list.length}</div></div>
  `;
  document.getElementById("debtTableBody").innerHTML = list.length ? list.map(d => `
    <tr>
      <td><strong>${escapeHtml(d.name)}</strong></td>
      <td>${escapeHtml(d.creditor || "—")}</td>
      <td>${money(d.outstanding_amount)}</td>
      <td>${money(d.monthly_payment)}</td>
      <td>${d.progress_percent}%
        <div class="progress-bar"><div class="progress-fill" style="width:${Math.min(Number(d.progress_percent),100)}%"></div></div>
      </td>
    </tr>
  `).join("") : `<tr><td colspan="5" class="empty">No debts recorded.</td></tr>`;
}

// ---------- Goals ----------
async function renderGoals() {
  const list = await PFMS_API.listGoals();
  const el = document.getElementById("goalsList");
  if (!list.length) { el.innerHTML = `<div class="empty">No financial goals yet.</div>`; return; }
  el.innerHTML = list.map(g => `
    <div class="card"><div class="card-body">
      <strong>${escapeHtml(g.title)}</strong>
      <div style="font-size:20px;font-weight:700;margin:8px 0 4px">${money(g.current_amount)}</div>
      <div style="font-size:13px;color:var(--text-muted)">of ${money(g.target_amount)} · ${g.progress_percent}%</div>
      <div class="progress-bar"><div class="progress-fill" style="width:${Math.min(Number(g.progress_percent),100)}%"></div></div>
      ${g.deadline ? `<div style="font-size:12px;color:var(--text-muted);margin-top:8px">Deadline: ${g.deadline}</div>` : ""}
    </div></div>
  `).join("");
}

// ---------- Variance ----------
async function renderVariance() {
  const data = await PFMS_API.budgetVariance(currentPeriod);
  document.getElementById("varianceKpis").innerHTML = `
    <div class="kpi-card"><div class="kpi-label">Total Budget</div><div class="kpi-value">${money(data.total_budget)}</div></div>
    <div class="kpi-card"><div class="kpi-label">Total Actual</div><div class="kpi-value">${money(data.total_actual)}</div></div>
    <div class="kpi-card"><div class="kpi-label">Remaining</div><div class="kpi-value">${money(data.remaining)}</div></div>
    <div class="kpi-card"><div class="kpi-label">Utilization</div><div class="kpi-value">${data.utilization_percent}%</div></div>
  `;
  document.getElementById("varianceTableBody").innerHTML = (data.rows || []).map(r => {
    const badge = r.status === "over" ? "badge-red" : r.status === "watch" ? "badge-amber" : "badge-green";
    const label = r.status === "over" ? "Over" : r.status === "watch" ? "Watch" : "Under";
    return `<tr>
      <td>${escapeHtml(r.category)}</td>
      <td>${money(r.budget)}</td>
      <td>${money(r.actual)}</td>
      <td>${money(r.remaining)}</td>
      <td><span class="badge ${badge}">${label}</span></td>
    </tr>`;
  }).join("") || `<tr><td colspan="5" class="empty">No budget data.</td></tr>`;
}

// ---------- Reports ----------
async function renderReports() {
  const data = await PFMS_API.reports(currentPeriod);
  document.getElementById("reportKpis").innerHTML = `
    <div class="kpi-card"><div class="kpi-label">Income</div><div class="kpi-value">${money(data.income)}</div></div>
    <div class="kpi-card"><div class="kpi-label">Expenses</div><div class="kpi-value">${money(data.expenses)}</div></div>
    <div class="kpi-card"><div class="kpi-label">Net</div><div class="kpi-value">${money(data.net)}</div></div>
    <div class="kpi-card"><div class="kpi-label">Savings Rate</div><div class="kpi-value">${data.savings_rate_percent}%</div></div>
  `;
  document.getElementById("reportExpenses").innerHTML = (data.expense_by_category || []).slice(0, 8).map(c =>
    `<div style="display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid var(--border)">
      <span>${escapeHtml(c.category)}</span><strong>${money(c.amount)}</strong></div>`
  ).join("") || `<div class="empty">No data</div>`;
  document.getElementById("reportIncome").innerHTML = (data.income_by_category || []).slice(0, 8).map(c =>
    `<div style="display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid var(--border)">
      <span>${escapeHtml(c.category)}</span><strong>${money(c.amount)}</strong></div>`
  ).join("") || `<div class="empty">No data</div>`;
}

// ---------- Settings ----------
function renderSettings() {
  document.getElementById("settingsAccount").innerHTML = `
    <div style="margin-bottom:12px"><strong>Name:</strong> ${escapeHtml(currentUser.full_name)}</div>
    <div style="margin-bottom:12px"><strong>Email:</strong> ${escapeHtml(currentUser.email)}</div>
    <div style="margin-bottom:12px"><strong>Currency:</strong> ${escapeHtml(currentUser.currency || "TZS")}</div>
    <div><strong>Language:</strong> ${escapeHtml(currentUser.language || "en")}</div>
  `;
}

// ---------- Transaction Modal ----------
function openTxModal() {
  if (!catalog) return toast("Catalog not loaded");
  const kind = document.getElementById("txKind");
  const cat = document.getElementById("txCategory");
  const method = document.getElementById("txMethod");

  function fillCategories() {
    const k = kind.value;
    cat.innerHTML = catalog.categories
      .filter(c => c.kind === k)
      .map(c => `<option value="${c.id}">${escapeHtml(c.name)}</option>`).join("");
  }
  kind.onchange = fillCategories;
  fillCategories();
  method.innerHTML = catalog.payment_methods
    .map(m => `<option value="${m.id}">${escapeHtml(m.name)}</option>`).join("");

  document.getElementById("txTitle").value = "";
  document.getElementById("txAmount").value = "";
  document.getElementById("txNotes").value = "";
  document.getElementById("txDate").value = new Date().toISOString().slice(0, 10);
  document.getElementById("txModal").classList.add("open");
}

function closeModal(id) {
  document.getElementById(id).classList.remove("open");
}

async function saveTransaction() {
  const payload = {
    kind: document.getElementById("txKind").value,
    title: document.getElementById("txTitle").value.trim(),
    amount: Number(document.getElementById("txAmount").value),
    occurred_on: document.getElementById("txDate").value,
    category_id: document.getElementById("txCategory").value,
    payment_method_id: document.getElementById("txMethod").value || null,
    notes: document.getElementById("txNotes").value.trim() || null,
  };
  if (!payload.title || !payload.amount || !payload.occurred_on || !payload.category_id) {
    return toast("Please fill all required fields");
  }
  try {
    await PFMS_API.createTransaction(payload);
    closeModal("txModal");
    toast("Transaction saved");
    const active = document.querySelector(".page.active");
    if (active) await showPage(active.id.replace("page-", ""));
  } catch (e) {
    toast(e.message || "Failed to save");
  }
}

// ---------- Demo / Reset ----------
async function loadDemo() {
  if (!confirm("Load demo data? This will replace existing records.")) return;
  try {
    await PFMS_API.loadDemo(true);
    toast("Demo data loaded");
    await showPage("overview");
  } catch (e) { toast(e.message); }
}

async function resetData() {
  if (!confirm("Delete ALL financial records? This cannot be undone.")) return;
  try {
    await PFMS_API.resetWorkspace(true);
    toast("All data cleared");
    await showPage("overview");
  } catch (e) { toast(e.message); }
}

async function logout() {
  try { await PFMS_API.logout(); } catch {}
  TokenStore.clear();
  location.href = "login.html";
}

function escapeHtml(str) {
  return String(str || "").replace(/[&<>"']/g, s =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[s]);
}
