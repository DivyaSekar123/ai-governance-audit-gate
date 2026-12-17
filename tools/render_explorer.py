"""Generate zero-CDN interactive GitHub Pages explorer at docs/index.html."""
from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from ai_audit_gate.adapter import load_trace_bundle  # noqa: E402
from ai_audit_gate.config import load_policy  # noqa: E402
from ai_audit_gate.engine import evaluate_corpus  # noqa: E402


def main() -> int:
    metrics = json.loads((ROOT / "docs/metrics.json").read_text(encoding="utf-8"))
    exp1 = json.loads((ROOT / "docs/experiments/exp1_paper_vs_runtime.json").read_text("utf-8"))
    exp3 = json.loads((ROOT / "docs/experiments/exp3_gate_posture_tradeoff.json").read_text("utf-8"))
    exp4 = json.loads((ROOT / "docs/experiments/exp4_sampling_coverage_sweep.json").read_text("utf-8"))

    policy = load_policy()
    traces = load_trace_bundle()
    evals, _ = evaluate_corpus(traces, policy)
    violated = [
        {
            "trace_id": ev.trace.trace_id,
            "workflow": ev.trace.workflow,
            "action_name": ev.trace.action_name,
            "risk_score": ev.risk_score,
            "controls": [v.control_id for v in ev.violations],
            "frameworks": [v.framework_ref for v in ev.violations],
            "reasons": [v.reason for v in ev.violations],
        }
        for ev in evals
        if not ev.runtime_passed
    ]

    embedded = json.dumps(
        {
            "metrics": metrics,
            "workflows": exp1["workflows"],
            "postures": exp3["postures"],
            "sweep": exp4["sweep"],
            "violated": violated,
        }
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ai-governance-audit-gate | Interactive Audit Explorer</title>
<style>
  :root {{ --bg:#0b1120; --card:#111c33; --border:#1e293b; --text:#f8fafc; --muted:#94a3b8; --accent:#38bdf8; --danger:#fb7185; --ok:#34d399; --warn:#fbbf24; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif; background:var(--bg); color:var(--text); line-height:1.5; }}
  .wrap {{ max-width:1120px; margin:0 auto; padding:28px 20px 60px; }}
  header {{ display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:12px; border-bottom:1px solid var(--border); padding-bottom:18px; margin-bottom:24px; }}
  h1 {{ margin:0; font-size:26px; color:var(--accent); }}
  .sub {{ color:var(--muted); font-size:14px; margin-top:4px; }}
  .badge {{ background:#be123c; color:#ffffff; padding:8px 14px; border-radius:8px; font-weight:700; font-family:monospace; font-size:13px; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(210px,1fr)); gap:14px; margin-bottom:24px; }}
  .card {{ background:var(--card); border:1px solid var(--border); border-radius:12px; padding:16px; }}
  .kpi-label {{ font-size:11.5px; text-transform:uppercase; letter-spacing:0.06em; color:var(--muted); font-weight:700; }}
  .kpi-val {{ font-size:24px; font-weight:800; margin-top:6px; }}
  .controls {{ display:flex; flex-wrap:wrap; gap:10px; margin-bottom:16px; align-items:center; }}
  select, input {{ background:#0f172a; color:var(--text); border:1px solid #334155; border-radius:8px; padding:8px 12px; font-size:13.5px; }}
  table {{ width:100%; border-collapse:collapse; font-size:13.5px; }}
  th, td {{ padding:10px 12px; border-bottom:1px solid var(--border); text-align:left; vertical-align:top; }}
  th {{ color:var(--accent); font-size:12px; text-transform:uppercase; }}
  .pill {{ display:inline-block; padding:2px 8px; border-radius:999px; font-size:11px; font-weight:700; margin:2px 4px 2px 0; background:#1e293b; color:#e2e8f0; border:1px solid #334155; }}
  .pill.crit {{ background:#4c0519; color:#fda4af; border-color:#be123c; }}
  section {{ margin-top:28px; }}
  h2 {{ font-size:18px; margin:0 0 12px; color:#e2e8f0; }}
  footer {{ margin-top:40px; color:var(--muted); font-size:12.5px; border-top:1px solid var(--border); padding-top:16px; }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <h1>ai-governance-audit-gate</h1>
      <div class="sub">Interactive offline explorer for CAIGA, CAISP, and AAIA runtime trace auditing</div>
    </div>
    <div class="badge">STRICT GATE: {metrics['silent_violations']}/{metrics['total_traces']} SILENT FAILS ({metrics['silent_violation_rate_pct']}%)</div>
  </header>

  <div class="grid">
    <div class="card"><div class="kpi-label">Silent Violations</div><div class="kpi-val" style="color:var(--danger)">{metrics['silent_violations']} ({metrics['silent_violation_rate_pct']}%)</div></div>
    <div class="card"><div class="kpi-label">Runtime Passes</div><div class="kpi-val" style="color:var(--ok)">{metrics['runtime_passes']} / {metrics['static_card_passes']}</div></div>
    <div class="card"><div class="kpi-label">Benign False Positives</div><div class="kpi-val" style="color:var(--ok)">{metrics['balanced_benign_fp']} / 83 (floor {metrics['benign_resolution_floor_pct']}%)</div></div>
    <div class="card"><div class="kpi-label">Verified Suite</div><div class="kpi-val" style="color:var(--accent)">{metrics['tests_run']} tests | {metrics['line_coverage_pct']}%</div></div>
  </div>

  <section class="card">
    <h2>Filter Violated Runtime Traces</h2>
    <div class="controls">
      <select id="wfFilter"><option value="ALL">All workflows</option></select>
      <select id="ctrlFilter">
        <option value="ALL">All controls</option>
        <option value="CTRL-APPROVAL">CTRL-APPROVAL (CAIGA-04)</option>
        <option value="CTRL-PRIVACY">CTRL-PRIVACY (CAISP-07)</option>
        <option value="CTRL-LINEAGE">CTRL-LINEAGE (AAIA-02)</option>
        <option value="CTRL-INJECTION">CTRL-INJECTION (CAISP-11)</option>
      </select>
      <input id="searchBox" type="search" placeholder="Search trace ID or reason...">
      <span id="countLabel" style="color:var(--muted);font-size:13px;"></span>
    </div>
    <table>
      <thead><tr><th>Trace ID</th><th>Workflow</th><th>Action</th><th>Failed Controls</th><th>Risk</th><th>Reasons</th></tr></thead>
      <tbody id="traceBody"></tbody>
    </table>
  </section>

  <section class="card">
    <h2>Governance Posture Comparison (Leakage vs. Noise)</h2>
    <table>
      <thead><tr><th>Posture</th><th>Flagged Traces</th><th>Violations Leaked</th><th>Benign False Positives</th><th>Review Hours (Declared)</th></tr></thead>
      <tbody id="postureBody"></tbody>
    </table>
  </section>

  <footer>Zero external CDNs. Data embedded directly from committed <code>docs/metrics.json</code> and <code>docs/experiments/*.json</code>.</footer>
</div>
<script>
const DATA = {embedded};
const wfSel = document.getElementById("wfFilter");
const ctrlSel = document.getElementById("ctrlFilter");
const searchBox = document.getElementById("searchBox");
DATA.workflows.forEach(w => {{
  const opt = document.createElement("option");
  opt.value = w.workflow;
  opt.textContent = `${{w.workflow}} (${{w.silent_violations}}/${{w.total_traces}} fail)`;
  wfSel.appendChild(opt);
}});

function renderTraces() {{
  const wf = wfSel.value;
  const ctrl = ctrlSel.value;
  const q = searchBox.value.toLowerCase();
  const rows = DATA.violated.filter(v => {{
    if (wf !== "ALL" && v.workflow !== wf) return false;
    if (ctrl !== "ALL" && !v.controls.includes(ctrl)) return false;
    if (q && !(v.trace_id.toLowerCase().includes(q) || v.reasons.join(" ").toLowerCase().includes(q))) return false;
    return true;
  }});
  document.getElementById("countLabel").textContent = `Showing ${{rows.length}} of ${{DATA.violated.length}} violated traces`;
  const tb = document.getElementById("traceBody");
  tb.innerHTML = rows.map(r => `<tr>
    <td><code>${{r.trace_id}}</code></td>
    <td>${{r.workflow}}</td>
    <td><code>${{r.action_name}}</code></td>
    <td>${{r.controls.map(c => `<span class="pill crit">${{c}}</span>`).join("")}}</td>
    <td>${{r.risk_score.toFixed(1)}}</td>
    <td>${{r.reasons.join("; ")}}</td>
  </tr>`).join("");
}}

document.getElementById("postureBody").innerHTML = DATA.postures.map(p => `<tr>
  <td><code>${{p.posture}}</code></td>
  <td>${{p.flagged_traces}}</td>
  <td style="color:${{p.violations_leaked > 0 ? '#fb7185' : '#34d399'}};font-weight:700">${{p.violations_leaked}}</td>
  <td style="color:${{p.benign_false_positives > 0 ? '#fbbf24' : '#34d399'}};font-weight:700">${{p.benign_false_positives}}</td>
  <td>${{p.review_hours.toFixed(1)}}h</td>
</tr>`).join("");

wfSel.addEventListener("change", renderTraces);
ctrlSel.addEventListener("change", renderTraces);
searchBox.addEventListener("input", renderTraces);
renderTraces();
</script>
</body>
</html>
"""
    (ROOT / "docs" / "index.html").write_text(html, encoding="utf-8")
    print(f"Generated interactive zero-CDN docs/index.html ({len(violated)} violated traces).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
