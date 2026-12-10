/**
 * PFMS Connected Frontend
 * Full integration with FastAPI backend.
 * Dedicated Income & Expenses pages + professional date strip.
 */

let currentUser = null;
let catalog = null;
let charts = {};
let currentPeriod = "month";
let selectedDate = null;

function showBootError(title, detail) {
  const app = document.getElementById("app");
  if (app) app.style.display = "none";
  let box = document.getElementById("bootError");
  if (!box) {
    box = document.createElement("div");
    box.id = "bootError";
    box.style.cssText = "min-height:100vh;display:flex;align-items:center;justify-content:center;background:#0f172a;padding:24px;font-family:Inter,system-ui,sans-serif;";
    document.body.appendChild(box);
  }
  box.innerHTML = `
    <div style="background:#1e293b;border:1px solid rgba(255,255,255,0.08);border-radius:16px;padding:32px;max-width:480px;width:100%;color:#f8fafc;">
      <div style="width:48px;height:48px;border-radius:12px;background:linear-gradient(135deg,#10b981,#059669);display:flex;align-items:center;justify-content:center;font-weight:700;margin-bottom:16px;">P</div>
      <h1 style="font-size:20px;margin:0 0 8px;">${title}</h1>
      <p style="color:#94a3b8;font-size:14px;line-height:1.5;margin:0 0 20px;">${detail}</p>
      <ol style="color:#cbd5e1;font-size:13px;line-height:1.7;margin:0 0 20px;padding-left:18px;">
        <li>Open a terminal in the <code>backend</code> folder</li>
        <li>Activate venv and run:<br/><code style="background:#0f172a;padding:4px 8px;border-radius:6px;display:inline-block;margin-top:4px;">uvicorn app.main:app --reload --port 8000</code></li>
        <li>Open <a href="http://127.0.0.1:8000/health" style="color:#34d399;">http://127.0.0.1:8000/health</a> — it must say ok</li>
        <li>Then open <a href="login.html" style="color:#34d399;">login.html</a> again</li>
      </ol>
      <div style="display:flex;gap:10px;flex-wrap:wrap;">
        <a href="login.html" style="background:#10b981;color:white;text-decoration:none;padding:10px 16px;border-radius:10px;font-weight:600;font-size:14px;">Go to Login</a>
        <button onclick="location.reload()" style="background:transparent;border:1px solid rgba(255,255,255,0.15);color:#f8fafc;padding:10px 16px;border-radius:10px;font-weight:600;font-size:14px;cursor:pointer;">Retry</button>
      </div>
      <p style="color:#64748b;font-size:12px;margin-top:16px;">API: ${typeof API_BASE !== "undefined" ? API_BASE : "http://127.0.0.1:8000/api/v1"}</p>
    </div>`;
}

(async function init() {
  try {
    if (typeof PFMS_API === "undefined") {
      showBootError("Scripts failed to load", "api.js did not load. Check the js/ folder and refresh with Ctrl+F5.");
      return;
    }
    if (!PFMS_API.isAuthenticated()) {
      location.href = "login.html";
      return;
    }

    // Quick health check so we fail clearly if backend is down
    try {
      const healthUrl = (localStorage.getItem("pfms_api_base") || "http://127.0.0.1:8000/api/v1").replace(/\/api\/v1\/?$/, "") + "/health";
      const h = await fetch(healthUrl, { method: "GET" });
      if (!h.ok) throw new Error("Health check failed");
    } catch (e) {
      showBootError(
        "Backend is not running",
        "The dashboard cannot reach the API at port 8000. Start uvicorn, then click Retry."
      );
      return;
    }

    currentUser = await PFMS_API.me();
    catalog = await PFMS_API.catalog();
    const boot = document.getElementById("bootError");
    if (boot) boot.remove();
    document.getElementById("app").style.display = "flex";
    renderUser();
    setupNav();
    setupPeriod();
    renderDateStrip();
    const btn = document.getElementById("btnAddTx");
    if (btn) btn.onclick = () => openTxModal();
    const txDate = document.getElementById("txDate");
    if (txDate) txDate.value = new Date().toISOString().slice(0, 10);
    if (window.lucide) lucide.createIcons();
    await showPage("overview");
  } catch (err) {
    console.error(err);
    const msg = (err && err.message) ? err.message : String(err);
    if (/session|401|unauthorized|expired/i.test(msg)) {
      TokenStore.clear();
      showBootError("Session expired", "Please sign in again.");
      setTimeout(() => (location.href = "login.html"), 1500);
      return;
    }
    showBootError("Could not load your account", msg + " — Check that the backend is running and try again.");
  }
})();

function money(n) {
  return "TZS " + (Number(n) || 0).toLocaleString("en-TZ", { maximumFractionDigits: 0 });
}
function escapeHtml(s) {
  return String(s ?? "").replace(/&/g,"&").replace(/</g,"<").replace(/>/g,">").replace(/"/g,""");
}
function toast(msg) {
  const el = document.createElement("div");
  el.className = "toast";
  el.textContent = msg;
  const box = document.getElementById("toasts");
  if (box) box.appendChild(el);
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
  const sel = document.getElementById("periodSelect");
  if (!sel) return;
  sel.addEventListener("change", e => {
    currentPeriod = e.target.value;
    selectedDate = null;
    renderDateStrip();
    const active = document.querySelector(".page.active");
    if (active) showPage(active.id.replace("page-", ""));
  });
}
function renderDateStrip() {
  const host = document.getElementById("dateStrip");
  if (!host) return;
  const today = new Date(); today.setHours(0,0,0,0);
  const center = selectedDate ? new Date(selectedDate + "T00:00:00") : today;
  const start = new Date(center); start.setDate(center.getDate() - 3);
  const days = ["Sun","Mon","Tue","Wed","Thu","Fri","Sat"];
  const months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
  let html = `<button class="date-nav-btn" id="datePrev">‹</button>`;
  html += `<span class="date-month-label">${months[center.getMonth()]} ${center.getFullYear()}</span>`;
  for (let i = 0; i < 7; i++) {
    const d = new Date(start); d.setDate(start.getDate() + i);
    const iso = d.toISOString().slice(0, 10);
    const isToday = iso === today.toISOString().slice(0, 10);
    const isSelected = selectedDate === iso;
    const cls = ["date-pill"];
    if (isToday) cls.push("is-today");
    if (isSelected) cls.push("is-selected");
    html += `<button type="button" class="${cls.join(" ")}" data-date="${iso}"><span class="dow">${days[d.getDay()]}</span><span class="dom">${d.getDate()}</span></button>`;
  }
  html += `<button class="date-nav-btn" id="dateNext">›</button><button class="date-pill today-btn" id="dateToday">Today</button>`;
  host.innerHTML = html;
  host.querySelectorAll(".date-pill[data-date]").forEach(btn => {
    btn.addEventListener("click", () => {
      selectedDate = btn.dataset.date;
      currentPeriod = "custom";
      const sel = document.getElementById("periodSelect");
      if (sel) {
        if (![...sel.options].some(o => o.value === "custom")) {
          const opt = document.createElement("option"); opt.value = "custom"; opt.textContent = "Selected Day"; sel.appendChild(opt);
        }
        sel.value = "custom";
      }
      renderDateStrip();
      const active = document.querySelector(".page.active");
      if (active) showPage(active.id.replace("page-", ""));
    });
  });
  const prev = document.getElementById("datePrev");
  if (prev) prev.addEventListener("click", () => {
    const base = selectedDate ? new Date(selectedDate + "T00:00:00") : today;
    base.setDate(base.getDate() - 7);
    selectedDate = base.toISOString().slice(0, 10);
    renderDateStrip();
  });
  const next = document.getElementById("dateNext");
  if (next) next.addEventListener("click", () => {
    const base = selectedDate ? new Date(selectedDate + "T00:00:00") : today;
    base.setDate(base.getDate() + 7);
    selectedDate = base.toISOString().slice(0, 10);
    renderDateStrip();
  });
  const todayBtn = document.getElementById("dateToday");
  if (todayBtn) todayBtn.addEventListener("click", () => {
    selectedDate = null;
    currentPeriod = "month";
    const sel = document.getElementById("periodSelect");
    if (sel) sel.value = "month";
    renderDateStrip();
    const active = document.querySelector(".page.active");
    if (active) showPage(active.id.replace("page-", ""));
  });
}
function txParams(extra) {
  extra = extra || {};
  const params = Object.assign({ limit: 100 }, extra);
  if (selectedDate) { params.date_from = selectedDate; params.date_to = selectedDate; }
  else if (currentPeriod && currentPeriod !== "custom") params.period = currentPeriod;
  return params;
}
async function showPage(name) {
  document.querySelectorAll(".page").forEach(p => p.classList.remove("active"));
  const page = document.getElementById("page-" + name);
  if (page) page.classList.add("active");
  const titles = { overview:"Overview", income:"Income", expenses:"Expenses", transactions:"Transactions", budget:"Budget", savings:"Savings Goals", investments:"Investments", debts:"Debts & Loans", goals:"Financial Goals", analytics:"Budget vs Actual", reports:"Reports", settings:"Settings" };
  document.getElementById("pageTitle").textContent = titles[name] || name;
  try {
    if (name === "overview") await renderOverview();
    if (name === "income") await renderIncome();
    if (name === "expenses") await renderExpenses();
    if (name === "transactions") await renderTransactions();
    if (name === "budget") await renderBudget();
    if (name === "savings") await renderSavings();
    if (name === "investments") await renderInvestments();
    if (name === "debts") await renderDebts();
    if (name === "goals") await renderGoals();
    if (name === "analytics") await renderVariance();
    if (name === "reports") await renderReports();
    if (name === "settings") renderSettings();
  } catch (err) { console.error(err); toast(err.message || "Failed to load data"); }
  if (window.lucide) lucide.createIcons();
}
async function renderOverview() {
  const data = await PFMS_API.overview(currentPeriod === "custom" ? "month" : currentPeriod);
  document.getElementById("overviewKpis").innerHTML = `
    <div class="kpi-card"><div class="kpi-label">Income</div><div class="kpi-value">${money(data.income)}</div></div>
    <div class="kpi-card"><div class="kpi-label">Expenses</div><div class="kpi-value">${money(data.expenses)}</div></div>
    <div class="kpi-card"><div class="kpi-label">Net</div><div class="kpi-value">${money(data.net)}</div><div class="kpi-sub">Savings rate ${data.savings_rate_percent}%</div></div>
    <div class="kpi-card"><div class="kpi-label">Savings</div><div class="kpi-value">${money(data.savings_balance)}</div></div>
    <div class="kpi-card"><div class="kpi-label">Investments</div><div class="kpi-value">${money(data.investment_value)}</div></div>
    <div class="kpi-card"><div class="kpi-label">Budget Used</div><div class="kpi-value">${data.budget_utilization_percent}%</div></div>`;
  document.getElementById("overviewInsights").innerHTML = (data.insights || []).map(t => `<div class="insight-item">${escapeHtml(t)}</div>`).join("") || `<div class="empty">No insights yet.</div>`;
  const ctx = document.getElementById("chartIE");
  if (ctx && window.Chart) {
    if (charts.ie) charts.ie.destroy();
    charts.ie = new Chart(ctx, { type: "doughnut", data: { labels: ["Income","Expenses"], datasets: [{ data: [Number(data.income)||0, Number(data.expenses)||0], backgroundColor: ["#10B981","#EF4444"], borderWidth: 0 }] }, options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { position: "bottom" } } } });
  }
}
function renderTxTable(rows, bodyId, reloadPage) {
  const body = document.getElementById(bodyId);
  if (!body) return;
  if (!rows.length) { body.innerHTML = `<tr><td colspan="6" class="empty">No records for this period.</td></tr>`; return; }
  body.innerHTML = rows.map(tx => `<tr>
    <td>${tx.occurred_on}</td><td><strong>${escapeHtml(tx.title)}</strong></td>
    <td>${escapeHtml(tx.category_name)}</td><td>${escapeHtml(tx.payment_method_name || "—")}</td>
    <td class="${tx.kind==="income"?"amount-pos":"amount-neg"}">${tx.kind==="income"?"+":"−"}${money(tx.amount)}</td>
    <td><button class="btn btn-secondary" style="padding:4px 8px;font-size:12px" onclick="deleteTx('${tx.id}','${reloadPage}')">Delete</button></td>
  </tr>`).join("");
}
async function renderIncome() {
  const page = await PFMS_API.listTransactions(txParams({ kind: "income" }));
  const rows = page.items || [];
  const total = rows.reduce((s,r)=>s+Number(r.amount),0);
  document.getElementById("incomeKpis").innerHTML = `
    <div class="kpi-card"><div class="kpi-label">Total Income</div><div class="kpi-value amount-pos">${money(total)}</div></div>
    <div class="kpi-card"><div class="kpi-label">Records</div><div class="kpi-value">${rows.length}</div></div>
    <div class="kpi-card"><div class="kpi-label">Average</div><div class="kpi-value">${money(rows.length?total/rows.length:0)}</div></div>`;
  renderTxTable(rows, "incomeTableBody", "income");
}
async function renderExpenses() {
  const page = await PFMS_API.listTransactions(txParams({ kind: "expense" }));
  const rows = page.items || [];
  const total = rows.reduce((s,r)=>s+Number(r.amount),0);
  document.getElementById("expenseKpis").innerHTML = `
    <div class="kpi-card"><div class="kpi-label">Total Expenses</div><div class="kpi-value amount-neg">${money(total)}</div></div>
    <div class="kpi-card"><div class="kpi-label">Records</div><div class="kpi-value">${rows.length}</div></div>
    <div class="kpi-card"><div class="kpi-label">Average</div><div class="kpi-value">${money(rows.length?total/rows.length:0)}</div></div>`;
  renderTxTable(rows, "expenseTableBody", "expenses");
}
async function renderTransactions() {
  const page = await PFMS_API.listTransactions(txParams());
  renderTxTable(page.items || [], "txTableBody", "transactions");
}
async function deleteTx(id, reloadPage) {
  if (!confirm("Delete this transaction?")) return;
  await PFMS_API.deleteTransaction(id);
  toast("Deleted");
  await showPage(reloadPage || "transactions");
}
async function exportCSV() {
  try {
    const blob = await PFMS_API.exportTransactions();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a"); a.href = url; a.download = "pfms-transactions.csv"; a.click(); URL.revokeObjectURL(url);
  } catch (e) { toast(e.message); }
}
async function renderBudget() {
  const rows = await PFMS_API.listBudgets(currentPeriod === "custom" ? "month" : currentPeriod);
  let totalB=0,totalS=0; rows.forEach(r=>{totalB+=Number(r.amount);totalS+=Number(r.spent);});
  document.getElementById("budgetKpis").innerHTML = `
    <div class="kpi-card"><div class="kpi-label">Total Budget</div><div class="kpi-value">${money(totalB)}</div></div>
    <div class="kpi-card"><div class="kpi-label">Total Spent</div><div class="kpi-value">${money(totalS)}</div></div>
    <div class="kpi-card"><div class="kpi-label">Remaining</div><div class="kpi-value">${money(totalB-totalS)}</div></div>`;
  document.getElementById("budgetTableBody").innerHTML = rows.length ? rows.map(r => {
    const pct = Number(r.utilization_percent); const cls = pct>=100?"over":pct>=80?"warn":"";
    return `<tr><td>${escapeHtml(r.category_name)}</td><td>${money(r.amount)}</td><td>${money(r.spent)}</td><td>${money(r.remaining)}</td>
      <td style="min-width:120px">${pct}%<div class="progress-bar"><div class="progress-fill ${cls}" style="width:${Math.min(pct,100)}%"></div></div></td></tr>`;
  }).join("") : `<tr><td colspan="5" class="empty">No budgets set.</td></tr>`;
}
async function renderSavings() {
  const goals = await PFMS_API.listSavings();
  const el = document.getElementById("savingsList");
  if (!goals.length) { el.innerHTML = `<div class="empty">No savings goals yet.</div>`; return; }
  el.innerHTML = goals.map(g => `<div class="card"><div class="card-body">
    <div style="display:flex;justify-content:space-between"><strong>${escapeHtml(g.name)}</strong><span>${g.progress_percent}%</span></div>
    <div style="font-size:20px;font-weight:700;margin:8px 0 4px">${money(g.current_amount)}</div>
    <div style="font-size:13px;color:var(--text-muted)">of ${money(g.target_amount)}</div>
    <div class="progress-bar"><div class="progress-fill" style="width:${Math.min(Number(g.progress_percent),100)}%"></div></div>
  </div></div>`).join("");
}
function openSavingsModal() {
  const name = prompt("Goal name:"); if (!name) return;
  const target = prompt("Target amount (TZS):"); if (!target) return;
  PFMS_API.createSavings({ name, target_amount: Number(target), current_amount: 0 })
    .then(function(){ toast("Created"); renderSavings(); }).catch(function(e){ toast(e.message); });
}
async function renderInvestments() {
  const results = await Promise.all([PFMS_API.listInvestments(), PFMS_API.portfolio()]);
  const list = results[0], port = results[1];
  document.getElementById("investKpis").innerHTML = `
    <div class="kpi-card"><div class="kpi-label">Invested</div><div class="kpi-value">${money(port.invested)}</div></div>
    <div class="kpi-card"><div class="kpi-label">Current</div><div class="kpi-value">${money(port.current_value)}</div></div>
    <div class="kpi-card"><div class="kpi-label">Gain</div><div class="kpi-value">${money(port.gain)}</div><div class="kpi-sub">${port.return_percent}%</div></div>`;
  document.getElementById("investTableBody").innerHTML = list.length ? list.map(i => `<tr>
    <td><strong>${escapeHtml(i.name)}</strong></td><td>${escapeHtml(i.instrument_type)}</td>
    <td>${money(i.invested_amount)}</td><td>${money(i.current_value)}</td>
    <td class="${Number(i.gain_amount)>=0?"amount-pos":"amount-neg"}">${money(i.gain_amount)}</td></tr>`).join("") : `<tr><td colspan="5" class="empty">None</td></tr>`;
}
async function renderDebts() {
  const list = await PFMS_API.listDebts();
  const outstanding = list.reduce(function(s,d){return s+Number(d.outstanding_amount);},0);
  const monthly = list.reduce(function(s,d){return s+Number(d.monthly_payment);},0);
  document.getElementById("debtKpis").innerHTML = `
    <div class="kpi-card"><div class="kpi-label">Outstanding</div><div class="kpi-value">${money(outstanding)}</div></div>
    <div class="kpi-card"><div class="kpi-label">Monthly</div><div class="kpi-value">${money(monthly)}</div></div>
    <div class="kpi-card"><div class="kpi-label">Count</div><div class="kpi-value">${list.length}</div></div>`;
  document.getElementById("debtTableBody").innerHTML = list.length ? list.map(d => `<tr>
    <td><strong>${escapeHtml(d.name)}</strong></td><td>${escapeHtml(d.creditor||"—")}</td>
    <td>${money(d.outstanding_amount)}</td><td>${money(d.monthly_payment)}</td>
    <td>${d.progress_percent}%</td></tr>`).join("") : `<tr><td colspan="5" class="empty">None</td></tr>`;
}
async function renderGoals() {
  const list = await PFMS_API.listGoals();
  const el = document.getElementById("goalsList");
  if (!list.length) { el.innerHTML = `<div class="empty">No goals yet.</div>`; return; }
  el.innerHTML = list.map(g => `<div class="card"><div class="card-body">
    <strong>${escapeHtml(g.title)}</strong>
    <div style="font-size:20px;font-weight:700;margin:8px 0">${money(g.current_amount)}</div>
    <div style="font-size:13px;color:var(--text-muted)">of ${money(g.target_amount)} · ${g.progress_percent}%</div>
    <div class="progress-bar"><div class="progress-fill" style="width:${Math.min(Number(g.progress_percent),100)}%"></div></div>
  </div></div>`).join("");
}
async function renderVariance() {
  const data = await PFMS_API.budgetVariance(currentPeriod === "custom" ? "month" : currentPeriod);
  document.getElementById("varianceKpis").innerHTML = `
    <div class="kpi-card"><div class="kpi-label">Budget</div><div class="kpi-value">${money(data.total_budget)}</div></div>
    <div class="kpi-card"><div class="kpi-label">Actual</div><div class="kpi-value">${money(data.total_actual)}</div></div>
    <div class="kpi-card"><div class="kpi-label">Remaining</div><div class="kpi-value">${money(data.remaining)}</div></div>
    <div class="kpi-card"><div class="kpi-label">Utilization</div><div class="kpi-value">${data.utilization_percent}%</div></div>`;
  document.getElementById("varianceTableBody").innerHTML = (data.rows||[]).map(r => {
    const badge = r.status==="over"?"badge-red":r.status==="watch"?"badge-amber":"badge-green";
    const label = r.status==="over"?"Over":r.status==="watch"?"Watch":"Under";
    return `<tr><td>${escapeHtml(r.category)}</td><td>${money(r.budget)}</td><td>${money(r.actual)}</td><td>${money(r.remaining)}</td><td><span class="badge ${badge}">${label}</span></td></tr>`;
  }).join("") || `<tr><td colspan="5" class="empty">No data</td></tr>`;
}
async function renderReports() {
  const data = await PFMS_API.reports(currentPeriod === "custom" ? "month" : currentPeriod);
  document.getElementById("reportKpis").innerHTML = `
    <div class="kpi-card"><div class="kpi-label">Income</div><div class="kpi-value">${money(data.income)}</div></div>
    <div class="kpi-card"><div class="kpi-label">Expenses</div><div class="kpi-value">${money(data.expenses)}</div></div>
    <div class="kpi-card"><div class="kpi-label">Net</div><div class="kpi-value">${money(data.net)}</div></div>
    <div class="kpi-card"><div class="kpi-label">Savings Rate</div><div class="kpi-value">${data.savings_rate_percent}%</div></div>`;
  document.getElementById("reportExpenses").innerHTML = (data.expense_by_category||[]).slice(0,8).map(c =>
    `<div style="display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid var(--border)"><span>${escapeHtml(c.category)}</span><strong>${money(c.amount)}</strong></div>`).join("") || `<div class="empty">No data</div>`;
  document.getElementById("reportIncome").innerHTML = (data.income_by_category||[]).slice(0,8).map(c =>
    `<div style="display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px solid var(--border)"><span>${escapeHtml(c.category)}</span><strong>${money(c.amount)}</strong></div>`).join("") || `<div class="empty">No data</div>`;
}
function renderSettings() {
  document.getElementById("settingsAccount").innerHTML = `
    <div style="margin-bottom:12px"><strong>Name:</strong> ${escapeHtml(currentUser.full_name)}</div>
    <div style="margin-bottom:12px"><strong>Email:</strong> ${escapeHtml(currentUser.email)}</div>
    <div style="margin-bottom:12px"><strong>Currency:</strong> ${escapeHtml(currentUser.currency||"TZS")}</div>
    <div><strong>Language:</strong> ${escapeHtml(currentUser.language||"en")}</div>`;
}
function openTxModal(prefillKind) {
  if (!catalog) return toast("Catalog not loaded");
  const kind = document.getElementById("txKind");
  const cat = document.getElementById("txCategory");
  const method = document.getElementById("txMethod");
  if (prefillKind) kind.value = prefillKind;
  function fillCategories() {
    cat.innerHTML = catalog.categories.filter(c => c.kind === kind.value)
      .map(c => `<option value="${c.id}">${escapeHtml(c.name)}</option>`).join("");
  }
  kind.onchange = fillCategories; fillCategories();
  method.innerHTML = catalog.payment_methods.map(m => `<option value="${m.id}">${escapeHtml(m.name)}</option>`).join("");
  document.getElementById("txTitle").value = "";
  document.getElementById("txAmount").value = "";
  document.getElementById("txNotes").value = "";
  document.getElementById("txDate").value = selectedDate || new Date().toISOString().slice(0, 10);
  document.getElementById("txModal").classList.add("open");
}
function closeModal(id) { document.getElementById(id).classList.remove("open"); }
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
  if (!payload.title || !payload.amount || !payload.occurred_on || !payload.category_id) return toast("Fill all required fields");
  try {
    await PFMS_API.createTransaction(payload);
    closeModal("txModal");
    toast("Saved");
    const active = document.querySelector(".page.active");
    if (active) await showPage(active.id.replace("page-", ""));
  } catch (e) { toast(e.message || "Failed"); }
}
async function loadDemo() {
  if (!confirm("Load demo data? This may replace existing records.")) return;
  try { await PFMS_API.loadDemo(true); toast("Demo loaded"); await showPage("overview"); } catch (e) { toast(e.message); }
}
async function resetData() {
  if (!confirm("Delete ALL financial records?")) return;
  try { await PFMS_API.resetWorkspace(true); toast("Cleared"); await showPage("overview"); } catch (e) { toast(e.message); }
}
async function logout() {
  try { await PFMS_API.logout(); } catch (e) {}
  TokenStore.clear();
  location.href = "login.html";
}
window.openTxModal = openTxModal;
window.closeModal = closeModal;
window.saveTransaction = saveTransaction;
window.deleteTx = deleteTx;
window.exportCSV = exportCSV;
window.loadDemo = loadDemo;
window.resetData = resetData;
window.logout = logout;
window.openSavingsModal = openSavingsModal;
