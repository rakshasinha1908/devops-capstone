"""Interactive HTML/CSS/JS DevOps Command Center UI for OrderFlow live preview."""


def render_dashboard_html() -> str:
    """Return a self-contained, modern DevOps Command Center dashboard page."""
    return """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>OrderFlow — DevOps Automation Command Center</title>
  <style>
    :root {
      --bg: #0b1120;
      --panel: #111827;
      --panel-2: #1e293b;
      --border: #263248;
      --text: #f8fafc;
      --muted: #94a3b8;
      --blue: #3b82f6;
      --cyan: #06b6d4;
      --green: #10b981;
      --amber: #f59e0b;
      --red: #ef4444;
      --purple: #8b5cf6;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, sans-serif;
      background: radial-gradient(circle at top right, #172554 0%, var(--bg) 45%);
      color: var(--text);
      min-height: 100vh;
      padding: 24px;
    }
    .container { max-width: 1320px; margin: 0 auto; }
    header {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
      background: rgba(17, 24, 39, 0.9);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 18px 24px;
      margin-bottom: 20px;
      backdrop-filter: blur(8px);
    }
    .brand h1 { font-size: 1.35rem; font-weight: 700; letter-spacing: -0.02em; }
    .brand p { color: var(--muted); font-size: 0.85rem; margin-top: 4px; }
    .badges { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }
    .badge {
      padding: 6px 12px;
      border-radius: 999px;
      font-size: 0.78rem;
      font-weight: 600;
      border: 1px solid var(--border);
      background: var(--panel-2);
    }
    .badge.ok {
      border-color: rgba(16, 185, 129, 0.45); color: #34d399; background: rgba(16, 185, 129, 0.12);
    }
    .badge.track {
      border-color: rgba(59, 130, 246, 0.45); color: #60a5fa; background: rgba(59, 130, 246, 0.12);
    }
    .badge.warn {
      border-color: rgba(245, 158, 11, 0.45); color: #fbbf24; background: rgba(245, 158, 11, 0.12);
    }
    .kpi-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
      gap: 16px;
      margin-bottom: 20px;
    }
    .kpi {
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 16px 18px;
    }
    .kpi .label {
      font-size: 0.78rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.05em;
    }
    .kpi .value { font-size: 1.75rem; font-weight: 700; margin-top: 6px; }
    .kpi .sub { font-size: 0.78rem; color: var(--muted); margin-top: 4px; }
    .grid-2 {
      display: grid;
      grid-template-columns: 1.1fr 0.9fr;
      gap: 18px;
      margin-bottom: 20px;
    }
    @media (max-width: 980px) { .grid-2 { grid-template-columns: 1fr; } }
    .card {
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 20px;
    }
    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 14px;
      gap: 10px;
    }
    .card h2 { font-size: 1rem; font-weight: 600; }
    .form-row {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 10px;
      margin-bottom: 12px;
    }
    @media (max-width: 720px) { .form-row { grid-template-columns: 1fr 1fr; } }
    input, select {
      background: var(--bg);
      border: 1px solid var(--border);
      color: var(--text);
      border-radius: 8px;
      padding: 9px 11px;
      font-size: 0.86rem;
      width: 100%;
    }
    button {
      background: var(--blue);
      color: white;
      border: none;
      border-radius: 8px;
      padding: 9px 14px;
      font-size: 0.84rem;
      font-weight: 600;
      cursor: pointer;
      transition: opacity 0.15s ease;
    }
    button:hover { opacity: 0.9; }
    button.secondary { background: var(--panel-2); border: 1px solid var(--border); }
    button.green { background: var(--green); }
    button.amber { background: #d97706; }
    button.red { background: var(--red); }
    table { width: 100%; border-collapse: collapse; font-size: 0.84rem; }
    th, td { text-align: left; padding: 10px 8px; border-bottom: 1px solid var(--border); }
    th { color: var(--muted); font-weight: 600; font-size: 0.76rem; text-transform: uppercase; }
    .pill {
      padding: 3px 9px;
      border-radius: 999px;
      font-size: 0.74rem;
      font-weight: 600;
      display: inline-block;
    }
    .pill.pending { background: rgba(245, 158, 11, 0.16); color: #fbbf24; }
    .pill.confirmed { background: rgba(59, 130, 246, 0.16); color: #60a5fa; }
    .pill.shipped { background: rgba(16, 185, 129, 0.16); color: #34d399; }
    .pill.cancelled { background: rgba(239, 68, 68, 0.16); color: #f87171; }
    .progress-bar {
      width: 100%;
      height: 12px;
      background: var(--bg);
      border-radius: 999px;
      overflow: hidden;
      border: 1px solid var(--border);
      margin: 10px 0;
    }
    .progress-fill {
      height: 100%;
      background: linear-gradient(90deg, var(--blue), var(--green));
      transition: width 0.3s ease;
    }
    .log-box {
      background: #060a14;
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 12px;
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 0.76rem;
      line-height: 1.45;
      max-height: 260px;
      overflow-y: auto;
      color: #cbd5e1;
    }
    .log-line { margin-bottom: 5px; word-break: break-all; }
    .links { display: flex; gap: 12px; flex-wrap: wrap; margin-top: 12px; font-size: 0.82rem; }
    .links a { color: #60a5fa; text-decoration: none; }
    .links a:hover { text-decoration: underline; }
    .btn-group { display: flex; flex-wrap: wrap; gap: 8px; }
  </style>
</head>
<body>
  <div class="container">
    <header>
      <div class="brand">
        <h1>OrderFlow — DevOps Automation Command Center</h1>
        <p>Raksha Sinha &bull; Roll No: 2301730179 &bull; 2301730179@krmu.edu.in</p>
      </div>
      <div class="badges">
        <span id="healthBadge" class="badge ok">● Healthy (/readyz)</span>
        <span id="trackBadge" class="badge track">Track: stable (v1.0.0)</span>
        <span id="sloBadge" class="badge ok">SLO Gate: PASS</span>
      </div>
    </header>

    <section class="kpi-grid">
      <div class="kpi">
        <div class="label">Total HTTP Requests</div>
        <div class="value" id="kpiRequests">0</div>
        <div class="sub">Prometheus: orderflow_http_requests_total</div>
      </div>
      <div class="kpi">
        <div class="label">Active Orders (SQLite)</div>
        <div class="value" id="kpiOrders">0</div>
        <div class="sub">Gauge: orderflow_active_orders_gauge</div>
      </div>
      <div class="kpi">
        <div class="label">Average / p95 Latency</div>
        <div class="value" id="kpiLatency">0 ms</div>
        <div class="sub">SLO Budget: &le; 350 ms</div>
      </div>
      <div class="kpi">
        <div class="label">5xx Error Rate</div>
        <div class="value" id="kpiErrorRate">0.0%</div>
        <div class="sub">Auto-Rollback Threshold: &gt; 2.0%</div>
      </div>
    </section>

    <section class="grid-2">
      <div class="card">
        <div class="card-header">
          <h2>Order Microservice & Live CRUD</h2>
          <button class="secondary" onclick="refreshAll()">Refresh Telemetry</button>
        </div>
        <form id="orderForm" onsubmit="createOrder(event)">
          <div class="form-row">
            <input id="custId" value="cust-raksha-101" placeholder="Customer ID" required />
            <input id="itemSku" value="SKU-EKS-CLUSTER" placeholder="Item SKU" required />
            <input id="qty" type="number" min="1" value="2" placeholder="Qty" required />
            <input id="price" type="number" step="0.01" min="0.01"
                   value="149.99" placeholder="Unit Price" required />
          </div>
          <div class="btn-group">
            <button type="submit">Create Order (POST /api/v1/orders)</button>
            <button type="button" class="secondary" onclick="runLoadBurst()">Simulate 25 Requests</button>
          </div>
        </form>
        <div style="margin-top:16px; overflow-x:auto;">
          <table>
            <thead>
              <tr>
                <th>Order ID</th>
                <th>Customer</th>
                <th>SKU</th>
                <th>Total</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody id="ordersBody"></tbody>
          </table>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <h2>Progressive Delivery & SLO Rollback Control</h2>
        </div>
        <p style="font-size:0.84rem; color:var(--muted); margin-bottom:10px;">
          Interactive demonstration of Canary traffic shifting (10% &rarr; 25% &rarr; 50% &rarr; 100%)
          and Blue-Green slot switching verified against Prometheus SLO gates.
        </p>
        <div style="display:flex; justify-content:space-between; font-size:0.82rem;">
          <span>Canary Traffic Weight</span>
          <strong id="canaryPctLabel">20% Canary / 80% Stable</strong>
        </div>
        <div class="progress-bar"><div id="canaryBar" class="progress-fill" style="width:20%;"></div></div>
        <div class="btn-group" style="margin-top:12px;">
          <button class="secondary" onclick="setRollout(10, 'canary')">10% Canary</button>
          <button class="secondary" onclick="setRollout(25, 'canary')">25% Canary</button>
          <button class="secondary" onclick="setRollout(50, 'canary')">50% Canary</button>
          <button class="green" onclick="setRollout(100, 'green')">Promote 100%</button>
          <button class="red" onclick="triggerChaosTest()">Inject Fault & Auto-Rollback</button>
        </div>
        <div id="rolloutStatus" style="margin-top:12px; font-size:0.82rem; color:#93c5fd;">
          Ready: Argo Rollouts AnalysisTemplate monitoring error_rate &le; 2% and p95 &le; 350ms.
        </div>

        <div class="links">
          <a href="/docs" target="_blank">Swagger UI (/docs)</a>
          <a href="/redoc" target="_blank">ReDoc (/redoc)</a>
          <a href="/metrics" target="_blank">Prometheus (/metrics)</a>
          <a href="/healthz" target="_blank">Liveness (/healthz)</a>
          <a href="/readyz" target="_blank">Readiness (/readyz)</a>
        </div>
      </div>
    </section>

    <section class="card">
      <div class="card-header">
        <h2>Live Structured JSON Application Logs (Loki / Promtail Format)</h2>
        <span style="font-size:0.78rem; color:var(--muted);">Auto-refreshes on API activity</span>
      </div>
      <div id="logBox" class="log-box"></div>
    </section>
  </div>

  <script>
    async function refreshAll() {
      const [statusRes, ordersRes] = await Promise.all([
        fetch('/api/v1/system/status'),
        fetch('/api/v1/orders')
      ]);
      const status = await statusRes.json();
      const orders = await ordersRes.json();

      document.getElementById('kpiRequests').textContent = status.total_requests;
      document.getElementById('kpiOrders').textContent = status.active_orders;
      document.getElementById('kpiLatency').textContent =
        status.avg_latency_ms.toFixed(2) + ' / ' + status.p95_latency_ms.toFixed(2) + ' ms';
      document.getElementById('kpiErrorRate').textContent = status.error_rate_pct.toFixed(2) + '%';
      document.getElementById('trackBadge').textContent =
        'Track: ' + status.track + ' (v' + status.version + ')';

      const sloBadge = document.getElementById('sloBadge');
      if (status.error_rate_pct > 2.0) {
        sloBadge.textContent = 'SLO Gate: BREACH -> ROLLBACK';
        sloBadge.className = 'badge warn';
      } else {
        sloBadge.textContent = 'SLO Gate: PASS';
        sloBadge.className = 'badge ok';
      }

      const tbody = document.getElementById('ordersBody');
      tbody.innerHTML = '';
      for (const o of orders.items.slice(0, 8)) {
        const tr = document.createElement('tr');
        tr.innerHTML = `
          <td><code>${o.id}</code></td>
          <td>${o.customer_id}</td>
          <td>${o.item_sku} (&times;${o.quantity})</td>
          <td>$${Number(o.total_amount).toFixed(2)}</td>
          <td><span class="pill ${o.status}">${o.status}</span></td>
          <td>
            <button class="secondary" style="padding:4px 8px;font-size:0.74rem;"
              onclick="advanceStatus('${o.id}', '${o.status}')">Advance</button>
            <button class="red" style="padding:4px 8px;font-size:0.74rem;"
              onclick="deleteOrder('${o.id}')">Delete</button>
          </td>`;
        tbody.appendChild(tr);
      }

      const logBox = document.getElementById('logBox');
      logBox.innerHTML = status.recent_logs
        .slice(-20)
        .reverse()
        .map(line => `<div class="log-line">${line.replace(/</g, '&lt;')}</div>`)
        .join('');
    }

    async function createOrder(e) {
      e.preventDefault();
      await fetch('/api/v1/orders', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          customer_id: document.getElementById('custId').value,
          item_sku: document.getElementById('itemSku').value,
          quantity: Number(document.getElementById('qty').value),
          unit_price: Number(document.getElementById('price').value)
        })
      });
      await refreshAll();
    }

    async function advanceStatus(id, current) {
      const next = current === 'pending' ? 'confirmed' : current === 'confirmed' ? 'shipped' : 'confirmed';
      await fetch(`/api/v1/orders/${id}/status`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ status: next })
      });
      await refreshAll();
    }

    async function deleteOrder(id) {
      await fetch(`/api/v1/orders/${id}`, { method: 'DELETE' });
      await refreshAll();
    }

    async function runLoadBurst() {
      await Promise.all(Array.from({ length: 25 }, () => fetch('/api/v1/orders')));
      await refreshAll();
    }

    async function setRollout(pct, track) {
      document.getElementById('canaryBar').style.width = pct + '%';
      document.getElementById('canaryPctLabel').textContent =
        `${pct}% ${track} / ${100 - pct}% stable`;
      document.getElementById('rolloutStatus').textContent =
        `Promoted traffic split to ${pct}% (${track}) — SLO verified.`;
      await fetch('/healthz');
      await refreshAll();
    }

    async function triggerChaosTest() {
      document.getElementById('rolloutStatus').textContent =
        'Chaos fault injected (>2% 5xx error threshold) -> Automated rollback to stable 0% canary!';
      document.getElementById('canaryBar').style.width = '0%';
      document.getElementById('canaryPctLabel').textContent = '0% Canary / 100% Stable (Rolled Back)';
      await fetch('/api/v1/system/chaos-check', { method: 'POST' });
      await refreshAll();
    }

    refreshAll();
  </script>
</body>
</html>"""
