from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse, HTMLResponse
import os, hashlib, time, json
from .db import put_mapping, get_mapping, get_backend_type, increment_clicks
from .events import publish_click_event

app = FastAPI()



@app.get("/healthz")
def health():
    return {"status": "ok", "ts": int(time.time()), "db": get_backend_type()}


@app.post("/shorten")
async def shorten(req: Request):
    body = await req.json()
    url = body.get("url")
    if not url:
        raise HTTPException(400, "url required")
    short = hashlib.sha256(url.encode()).hexdigest()[:8]
    put_mapping(short, url)
    base_url = os.environ.get("BASE_URL", "")
    return {"short": short, "url": url, "short_url": f"{base_url}/{short}" if base_url else short}


@app.get("/stats/{short_id}")
def stats(short_id: str):
    item = get_mapping(short_id)
    if not item:
        raise HTTPException(404, "not found")
    return {"short": short_id, "url": item["url"], "clicks": item.get("clicks", 0)}

@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
      <meta charset="UTF-8" />
      <meta name="viewport" content="width=device-width, initial-scale=1.0" />
      <title>SnapLink — Cloud URL Shortener & Analytics</title>
      <link rel="preconnect" href="https://fonts.googleapis.com" />
      <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
      <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet" />
      <style>
        :root {
          --bg: #070b14;
          --surface: rgba(17, 24, 39, 0.72);
          --surface-solid: #0f172a;
          --border: rgba(255, 255, 255, 0.08);
          --border-hover: rgba(255, 255, 255, 0.16);
          --text: #f8fafc;
          --text-muted: #94a3b8;
          --text-dim: #64748b;
          --accent: #6366f1;
          --accent-hover: #4f46e5;
          --accent-glow: rgba(99, 102, 241, 0.25);
          --success: #10b981;
          --success-bg: rgba(16, 185, 129, 0.12);
          --danger: #f43f5e;
        }

        * { box-sizing: border-box; margin: 0; padding: 0; }

        body {
          font-family: 'Inter', system-ui, -apple-system, sans-serif;
          background-color: var(--bg);
          background-image:
            radial-gradient(ellipse 80% 50% at 50% -20%, rgba(99, 102, 241, 0.18), transparent),
            radial-gradient(ellipse 60% 40% at 80% 10%, rgba(16, 185, 129, 0.07), transparent);
          color: var(--text);
          min-height: 100vh;
          line-height: 1.5;
          -webkit-font-smoothing: antialiased;
        }

        .container {
          max-width: 1040px;
          margin: 0 auto;
          padding: 32px 20px 64px;
        }

        /* Header */
        header {
          display: flex;
          flex-wrap: wrap;
          justify-content: space-between;
          align-items: center;
          gap: 16px;
          margin-bottom: 36px;
          padding-bottom: 20px;
          border-bottom: 1px solid var(--border);
        }

        .brand {
          display: flex;
          align-items: center;
          gap: 12px;
        }

        .brand-icon {
          width: 40px;
          height: 40px;
          border-radius: 10px;
          background: linear-gradient(135deg, #6366f1, #8b5cf6);
          display: grid;
          place-items: center;
          box-shadow: 0 4px 20px var(--accent-glow);
        }

        .brand-text h1 {
          font-size: 1.25rem;
          font-weight: 700;
          letter-spacing: -0.02em;
        }

        .brand-text p {
          font-size: 0.82rem;
          color: var(--text-muted);
        }

        .header-actions {
          display: flex;
          align-items: center;
          gap: 12px;
        }

        .arch-pill {
          display: inline-flex;
          align-items: center;
          gap: 7px;
          padding: 6px 12px;
          border-radius: 999px;
          background: rgba(255, 255, 255, 0.04);
          border: 1px solid var(--border);
          font-size: 0.75rem;
          color: var(--text-muted);
          font-weight: 500;
        }

        .live-dot {
          width: 7px;
          height: 7px;
          border-radius: 50%;
          background: var(--success);
          box-shadow: 0 0 8px var(--success);
        }

        /* Cards */
        .card {
          background: var(--surface);
          backdrop-filter: blur(12px);
          -webkit-backdrop-filter: blur(12px);
          border: 1px solid var(--border);
          border-radius: 14px;
          padding: 22px;
          margin-bottom: 20px;
          transition: border-color 0.2s ease;
        }

        .card:hover { border-color: var(--border-hover); }

        .card-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 16px;
        }

        .card-title {
          font-size: 0.98rem;
          font-weight: 600;
          color: var(--text);
          letter-spacing: -0.01em;
        }

        .card-subtitle {
          font-size: 0.8rem;
          color: var(--text-dim);
        }

        /* Forms & Inputs */
        form.inline-form {
          display: flex;
          gap: 10px;
          flex-wrap: wrap;
        }

        .input-wrap {
          position: relative;
          flex: 1;
          min-width: 220px;
        }

        input[type="url"], input[type="text"] {
          width: 100%;
          padding: 12px 15px;
          border-radius: 10px;
          border: 1px solid var(--border);
          background: rgba(7, 11, 20, 0.8);
          color: var(--text);
          font-family: inherit;
          font-size: 0.92rem;
          outline: none;
          transition: border-color 0.2s, box-shadow 0.2s;
        }

        input:focus {
          border-color: var(--accent);
          box-shadow: 0 0 0 3px var(--accent-glow);
        }

        input::placeholder { color: var(--text-dim); }

        button {
          display: inline-flex;
          align-items: center;
          justify-content: center;
          gap: 8px;
          padding: 12px 20px;
          border-radius: 10px;
          border: none;
          background: var(--accent);
          color: #fff;
          font-family: inherit;
          font-size: 0.88rem;
          font-weight: 600;
          cursor: pointer;
          transition: background 0.15s, transform 0.1s;
          white-space: nowrap;
        }

        button:hover { background: var(--accent-hover); }
        button:active { transform: scale(0.98); }
        button:disabled { opacity: 0.6; cursor: not-allowed; }

        button.secondary {
          background: rgba(255, 255, 255, 0.06);
          border: 1px solid var(--border);
          color: var(--text);
          padding: 8px 14px;
          font-size: 0.82rem;
        }

        button.secondary:hover {
          background: rgba(255, 255, 255, 0.11);
          border-color: var(--border-hover);
        }

        /* Shorten Result Banner */
        #result {
          margin-top: 16px;
          padding: 14px 16px;
          border-radius: 10px;
          background: var(--success-bg);
          border: 1px solid rgba(16, 185, 129, 0.28);
          display: none;
          align-items: center;
          justify-content: space-between;
          gap: 12px;
          flex-wrap: wrap;
        }

        #result.error {
          background: rgba(244, 63, 94, 0.1);
          border-color: rgba(244, 63, 94, 0.3);
          color: #fda4af;
        }

        .result-link {
          display: flex;
          align-items: center;
          gap: 10px;
          font-size: 0.92rem;
        }

        .result-link a {
          color: #34d399;
          font-family: 'JetBrains Mono', monospace;
          font-weight: 500;
          text-decoration: none;
        }

        .result-link a:hover { text-decoration: underline; }

        /* KPI Grid */
        .kpi-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
          gap: 16px;
          margin-bottom: 20px;
        }

        .kpi-card {
          background: var(--surface);
          border: 1px solid var(--border);
          border-radius: 14px;
          padding: 20px;
          display: flex;
          flex-direction: column;
          gap: 8px;
        }

        .kpi-top {
          display: flex;
          justify-content: space-between;
          align-items: center;
          color: var(--text-muted);
          font-size: 0.8rem;
          font-weight: 500;
          text-transform: uppercase;
          letter-spacing: 0.04em;
        }

        .kpi-value {
          font-size: 2rem;
          font-weight: 700;
          letter-spacing: -0.03em;
          font-variant-numeric: tabular-nums;
        }

        /* Two-column layout for Inspector + Top Links */
        .grid-2 {
          display: grid;
          grid-template-columns: 1fr;
          gap: 20px;
        }

        @media (min-width: 860px) {
          .grid-2 { grid-template-columns: 1.15fr 0.85fr; }
        }

        /* Tables */
        .table-wrap { overflow-x: auto; }

        table {
          width: 100%;
          border-collapse: collapse;
          font-size: 0.86rem;
        }

        th, td {
          text-align: left;
          padding: 11px 10px;
          border-bottom: 1px solid var(--border);
        }

        th {
          color: var(--text-dim);
          font-size: 0.74rem;
          font-weight: 600;
          text-transform: uppercase;
          letter-spacing: 0.05em;
        }

        tbody tr:last-child td { border-bottom: none; }
        tbody tr:hover td { background: rgba(255, 255, 255, 0.02); }

        .code-badge {
          display: inline-block;
          padding: 3px 8px;
          border-radius: 6px;
          background: rgba(99, 102, 241, 0.14);
          border: 1px solid rgba(99, 102, 241, 0.25);
          color: #a5b4fc;
          font-family: 'JetBrains Mono', monospace;
          font-size: 0.8rem;
          text-decoration: none;
        }

        .code-badge:hover { background: rgba(99, 102, 241, 0.25); }

        .url-cell {
          max-width: 240px;
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
          color: var(--text-muted);
        }

        .url-cell a { color: var(--text-muted); text-decoration: none; }
        .url-cell a:hover { color: var(--text); text-decoration: underline; }

        .mono {
          font-family: 'JetBrains Mono', monospace;
          font-size: 0.8rem;
          color: var(--text-muted);
        }

        .num { font-variant-numeric: tabular-nums; font-weight: 600; }
        .muted { color: var(--text-dim); }

        /* Inspector Details & Bar Chart */
        #lookup-result {
          margin-top: 18px;
          padding-top: 16px;
          border-top: 1px solid var(--border);
          display: none;
        }

        .inspector-meta {
          display: flex;
          flex-wrap: wrap;
          gap: 14px;
          margin-bottom: 16px;
          font-size: 0.84rem;
          color: var(--text-muted);
        }

        .inspector-meta strong { color: var(--text); }

        .chart-wrap {
          display: flex;
          align-items: flex-end;
          gap: 6px;
          height: 110px;
          padding: 12px 10px 6px;
          background: rgba(7, 11, 20, 0.6);
          border: 1px solid var(--border);
          border-radius: 10px;
          overflow-x: auto;
        }

        .bar-col {
          flex: 1;
          min-width: 22px;
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: 6px;
          height: 100%;
          justify-content: flex-end;
        }

        .bar {
          width: 100%;
          max-width: 24px;
          background: linear-gradient(180deg, #818cf8, #6366f1);
          border-radius: 4px 4px 0 0;
          min-height: 4px;
          transition: height 0.3s ease;
        }

        .bar-label {
          font-size: 0.66rem;
          color: var(--text-dim);
          font-family: 'JetBrains Mono', monospace;
        }

        footer {
          margin-top: 36px;
          text-align: center;
          font-size: 0.78rem;
          color: var(--text-dim);
        }

        @keyframes spin { to { transform: rotate(360deg); } }
        .spinning { animation: spin 0.8s linear infinite; }
      </style>
    </head>
    <body>
      <div class="container">
        <header>
          <div class="brand">
            <div class="brand-icon">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/>
                <path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/>
              </svg>
            </div>
            <div class="brand-text">
              <h1>SnapLink</h1>
              <p>Distributed URL Shortener &amp; Click Analytics</p>
            </div>
          </div>

          <div class="header-actions">
            <span class="arch-pill"><span class="live-dot"></span> ECS Fargate &middot; FastAPI &middot; Go &middot; SQS</span>
            <button class="secondary" id="refresh-btn" onclick="loadAnalytics(true)">
              <svg id="refresh-icon" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M21 12a9 9 0 1 1-9-9c2.52 0 4.93 1 6.74 2.74L21 8"/><path d="M21 3v5h-5"/>
              </svg>
              Refresh
            </button>
          </div>
        </header>

        <!-- Hero Shortener -->
        <section class="card">
          <div class="card-header">
            <div>
              <div class="card-title">Shorten a Destination URL</div>
              <div class="card-subtitle">Generates an 8-character hash stored in PostgreSQL with asynchronous SQS click tracking</div>
            </div>
          </div>
          <form id="shorten-form" class="inline-form">
            <div class="input-wrap">
              <input type="url" id="url-input" placeholder="https://example.com/your/long/destination-url" required />
            </div>
            <button type="submit" id="shorten-btn">Shorten Link</button>
          </form>
          <div id="result"></div>
        </section>

        <!-- KPI Summary -->
        <section class="kpi-grid">
          <div class="kpi-card">
            <div class="kpi-top">
              <span>Total Short Links</span>
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/></svg>
            </div>
            <div class="kpi-value" id="total-urls">&mdash;</div>
          </div>
          <div class="kpi-card">
            <div class="kpi-top">
              <span>Total Redirects</span>
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 12h-4l-3 9L9 3l-3 9H2"/></svg>
            </div>
            <div class="kpi-value" id="total-clicks">&mdash;</div>
          </div>
          <div class="kpi-card">
            <div class="kpi-top">
              <span>Clicks Today (UTC)</span>
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
            </div>
            <div class="kpi-value" id="clicks-today">&mdash;</div>
          </div>
        </section>

        <!-- Top Links + Link Inspector -->
        <div class="grid-2">
          <section class="card">
            <div class="card-header">
              <div>
                <div class="card-title">Top Performing Links</div>
                <div class="card-subtitle">Click &ldquo;Inspect&rdquo; to view 24h hourly breakdown</div>
              </div>
            </div>
            <div class="table-wrap">
              <table>
                <thead>
                  <tr><th>Code</th><th>Destination</th><th>Clicks</th><th></th></tr>
                </thead>
                <tbody id="top-body">
                  <tr><td colspan="4" class="muted">Loading analytics...</td></tr>
                </tbody>
              </table>
            </div>
          </section>

          <section class="card">
            <div class="card-header">
              <div>
                <div class="card-title">Link Inspector</div>
                <div class="card-subtitle">24-hour click velocity by short code</div>
              </div>
            </div>
            <form id="lookup-form" class="inline-form">
              <div class="input-wrap">
                <input type="text" id="code-input" placeholder="Short code (e.g. ac6bb669)" required />
              </div>
              <button type="submit">Inspect</button>
            </form>
            <div id="lookup-result"></div>
          </section>
        </div>

        <!-- Recent Click Events -->
        <section class="card">
          <div class="card-header">
            <div>
              <div class="card-title">Recent Click Events</div>
              <div class="card-subtitle">Streamed asynchronously from FastAPI &rarr; Amazon SQS &rarr; Go Worker &rarr; RDS PostgreSQL</div>
            </div>
          </div>
          <div class="table-wrap">
            <table>
              <thead>
                <tr><th>Code</th><th>Client IP</th><th>User Agent</th><th>Timestamp (UTC)</th></tr>
              </thead>
              <tbody id="recent-body">
                <tr><td colspan="4" class="muted">Loading recent events...</td></tr>
              </tbody>
            </table>
          </div>
        </section>

        <footer>
          Built with Python (FastAPI), Go, Docker, Terraform &amp; AWS ECS Fargate (ALB + WAF + RDS + ElastiCache + SQS)
        </footer>
      </div>

      <script>
        function escapeHtml(str) {
          return String(str ?? "")
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#39;");
        }

        function formatTime(iso) {
          if (!iso) return "-";
          return escapeHtml(iso.replace("T", " ").replace("Z", "").slice(0, 19));
        }

        const form = document.getElementById("shorten-form");
        const result = document.getElementById("result");
        const shortenBtn = document.getElementById("shorten-btn");

        form.addEventListener("submit", async (e) => {
          e.preventDefault();
          const url = document.getElementById("url-input").value.trim();
          shortenBtn.disabled = true;
          shortenBtn.textContent = "Shortening...";

          try {
            const res = await fetch("/shorten", {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({ url })
            });
            const data = await res.json();
            result.style.display = "flex";
            if (res.ok) {
              result.classList.remove("error");
              const shortLink = `${window.location.origin}/${data.short}`;
              result.innerHTML = `
                <div class="result-link">
                  <span>Ready:</span>
                  <a href="${escapeHtml(shortLink)}" target="_blank" rel="noopener">${escapeHtml(shortLink)}</a>
                </div>
                <button class="secondary" type="button" onclick="copyLink(this, '${escapeHtml(shortLink)}')">Copy Link</button>
              `;
              document.getElementById("url-input").value = "";
              loadAnalytics();
            } else {
              result.classList.add("error");
              result.textContent = data.detail || "Unable to shorten that URL.";
            }
          } catch {
            result.style.display = "flex";
            result.classList.add("error");
            result.textContent = "Network error while contacting API.";
          } finally {
            shortenBtn.disabled = false;
            shortenBtn.textContent = "Shorten Link";
          }
        });

        async function copyLink(btn, text) {
          await navigator.clipboard.writeText(text);
          const original = btn.textContent;
          btn.textContent = "Copied!";
          setTimeout(() => { btn.textContent = original; }, 1800);
        }

        document.getElementById("lookup-form").addEventListener("submit", (e) => {
          e.preventDefault();
          const code = document.getElementById("code-input").value.trim();
          if (code) inspectCode(code);
        });

        async function inspectCode(code) {
          document.getElementById("code-input").value = code;
          const box = document.getElementById("lookup-result");
          box.style.display = "block";
          box.innerHTML = "<span class='muted'>Fetching link metrics...</span>";

          try {
            const res = await fetch(`/url/${encodeURIComponent(code)}`);
            const data = await res.json();
            if (!res.ok) {
              box.innerHTML = `<span class="muted">${escapeHtml(data.error || "Short code not found.")}</span>`;
              return;
            }

            const hourly = Array.isArray(data.hourly) ? [...data.hourly].reverse() : [];
            const maxClicks = Math.max(1, ...hourly.map(h => h.clicks || 0));
            const barsHtml = hourly.length
              ? `<div class="chart-wrap">${hourly.map(h => {
                  const pct = Math.max(8, Math.round(((h.clicks || 0) / maxClicks) * 100));
                  const hrLabel = (h.hour || "").slice(11, 16) || "-";
                  return `
                    <div class="bar-col" title="${escapeHtml(h.hour)}: ${h.clicks} clicks">
                      <div class="bar" style="height:${pct}%"></div>
                      <span class="bar-label">${escapeHtml(hrLabel)}</span>
                    </div>
                  `;
                }).join("")}</div>`
              : `<div class="muted" style="font-size:0.84rem;">No hourly buckets recorded in the last 24h yet.</div>`;

            box.innerHTML = `
              <div class="inspector-meta">
                <div><strong>Total Clicks:</strong> <span class="num">${data.total_clicks ?? 0}</span></div>
                <div><strong>Created:</strong> ${formatTime(data.created_at)}</div>
              </div>
              <div style="margin-bottom:12px; font-size:0.84rem; word-break:break-all;">
                <strong class="muted">Target:</strong>
                <a href="${escapeHtml(data.url)}" target="_blank" rel="noopener" style="color:#a5b4fc;">${escapeHtml(data.url)}</a>
              </div>
              ${barsHtml}
            `;
          } catch {
            box.innerHTML = "<span class='muted'>Analytics service unavailable (runs on ALB in production).</span>";
          }
        }

        async function loadAnalytics(animate = false) {
          const icon = document.getElementById("refresh-icon");
          if (animate) icon.classList.add("spinning");

          try {
            const [sumRes, topRes, recRes] = await Promise.all([
              fetch("/summary"),
              fetch("/top"),
              fetch("/recent")
            ]);

            if (sumRes.ok) {
              const s = await sumRes.json();
              document.getElementById("total-urls").textContent = (s.total_urls ?? 0).toLocaleString();
              document.getElementById("total-clicks").textContent = (s.total_clicks ?? 0).toLocaleString();
              document.getElementById("clicks-today").textContent = (s.clicks_today ?? 0).toLocaleString();
            }

            if (topRes.ok) {
              const top = await topRes.json();
              const tbody = document.getElementById("top-body");
              tbody.innerHTML = top.length ? top.map(row => `
                <tr>
                  <td><a class="code-badge" href="/${escapeHtml(row.short_code)}" target="_blank" rel="noopener">${escapeHtml(row.short_code)}</a></td>
                  <td class="url-cell" title="${escapeHtml(row.url)}"><a href="${escapeHtml(row.url)}" target="_blank" rel="noopener">${escapeHtml(row.url)}</a></td>
                  <td class="num">${row.clicks ?? 0}</td>
                  <td style="text-align:right;"><button class="secondary" onclick="inspectCode('${escapeHtml(row.short_code)}')">Inspect</button></td>
                </tr>
              `).join("") : `<tr><td colspan="4" class="muted">No links shortened yet.</td></tr>`;
            }

            if (recRes.ok) {
              const rec = await recRes.json();
              const rbody = document.getElementById("recent-body");
              rbody.innerHTML = rec.length ? rec.slice(0, 15).map(c => `
                <tr>
                  <td><span class="code-badge">${escapeHtml(c.short_code)}</span></td>
                  <td class="mono">${escapeHtml(c.ip || "-")}</td>
                  <td class="url-cell" title="${escapeHtml(c.user_agent || "-")}">${escapeHtml(c.user_agent || "-")}</td>
                  <td class="mono">${formatTime(c.clicked_at)}</td>
                </tr>
              `).join("") : `<tr><td colspan="4" class="muted">No click events recorded yet.</td></tr>`;
            }
          } catch {
            // Locally, dashboard runs on :8081; behind AWS ALB, both share the same domain.
          } finally {
            setTimeout(() => icon.classList.remove("spinning"), 400);
          }
        }

        loadAnalytics();
      </script>
    </body>
    </html>
    """


@app.get("/{short_id}")
def resolve(short_id: str, request: Request):
    item = get_mapping(short_id)
    if not item:
        raise HTTPException(404, "not found")

    # Increment click count
    increment_clicks(short_id)

    # Publish click event to SQS for analytics processing
    publish_click_event(
        short_code=short_id,
        ip=request.client.host if request.client else "unknown",
        user_agent=request.headers.get("user-agent", ""),
        referer=request.headers.get("referer", ""),
    )

    return RedirectResponse(item["url"])
