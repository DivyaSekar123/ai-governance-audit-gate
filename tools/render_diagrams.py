"""Generate committed dark-mode docs/banner.svg and light-background docs/architecture.svg."""
from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent


def render_banner(metrics: dict[str, object]) -> str:
    silent = metrics["silent_violations"]
    total = metrics["total_traces"]
    rate = metrics["silent_violation_rate_pct"]
    tests = metrics["tests_run"]
    cov = metrics["line_coverage_pct"]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="260" viewBox="0 0 1200 260" role="img" aria-label="ai-governance-audit-gate hero banner">
  <defs>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0b1120"/>
      <stop offset="55%" stop-color="#111c33"/>
      <stop offset="100%" stop-color="#0f2942"/>
    </linearGradient>
    <linearGradient id="titleGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#38bdf8"/>
      <stop offset="50%" stop-color="#818cf8"/>
      <stop offset="100%" stop-color="#34d399"/>
    </linearGradient>
    <linearGradient id="shieldGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="#34d399" stop-opacity="0.12"/>
    </linearGradient>
  </defs>
  <rect width="1200" height="260" rx="16" fill="url(#bgGrad)"/>
  <rect x="1.5" y="1.5" width="1197" height="257" rx="15" fill="none" stroke="#1e293b" stroke-width="2"/>
  <!-- Subtle grid motif -->
  <g stroke="#1e293b" stroke-width="1" opacity="0.55">
    <line x1="820" y1="0" x2="820" y2="260"/>
    <line x1="900" y1="0" x2="900" y2="260"/>
    <line x1="980" y1="0" x2="980" y2="260"/>
    <line x1="1060" y1="0" x2="1060" y2="260"/>
    <line x1="1140" y1="0" x2="1140" y2="260"/>
    <line x1="800" y1="65" x2="1200" y2="65"/>
    <line x1="800" y1="130" x2="1200" y2="130"/>
    <line x1="800" y1="195" x2="1200" y2="195"/>
  </g>
  <!-- Domain motif: Shield + 4 runtime gate nodes -->
  <g transform="translate(885, 38)">
    <path d="M125 6 L220 40 L220 112 C220 160 176 184 125 198 C74 184 30 160 30 112 L30 40 Z" fill="url(#shieldGrad)" stroke="#38bdf8" stroke-width="2"/>
    <circle cx="85" cy="78" r="10" fill="#0f172a" stroke="#38bdf8" stroke-width="2"/>
    <circle cx="165" cy="78" r="10" fill="#0f172a" stroke="#f43f5e" stroke-width="2"/>
    <circle cx="85" cy="134" r="10" fill="#0f172a" stroke="#a78bfa" stroke-width="2"/>
    <circle cx="165" cy="134" r="10" fill="#0f172a" stroke="#34d399" stroke-width="2"/>
    <line x1="95" y1="78" x2="155" y2="78" stroke="#64748b" stroke-width="2"/>
    <line x1="95" y1="134" x2="155" y2="134" stroke="#64748b" stroke-width="2"/>
    <line x1="85" y1="88" x2="85" y2="124" stroke="#64748b" stroke-width="2"/>
    <line x1="165" y1="88" x2="165" y2="124" stroke="#64748b" stroke-width="2"/>
    <text x="125" y="111" text-anchor="middle" fill="#f8fafc" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="13" font-weight="700">GATE: {rate}%</text>
  </g>
  <!-- Title and subtitle -->
  <text x="54" y="88" fill="url(#titleGrad)" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="44" font-weight="800" letter-spacing="-0.5">ai-governance-audit-gate</text>
  <text x="56" y="128" fill="#cbd5e1" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="19" font-weight="500">Runtime AI governance, security, and audit gate for agent traces (CAIGA, CAISP, AAIA)</text>
  <text x="56" y="158" fill="#94a3b8" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="15">Static model cards certify intent. This gate verifies approval tokens, PHI/PII leakage, lineage chains, and prompt-injection tool calls.</text>
  <!-- Measured telemetry strip -->
  <g transform="translate(56, 186)" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="13">
    <rect x="0" y="0" width="248" height="34" rx="8" fill="#3b0764" fill-opacity="0.55" stroke="#f43f5e" stroke-width="1.2"/>
    <text x="14" y="22" fill="#fda4af" font-weight="700">{silent}/{total} SILENT FAILS ({rate}%)</text>
    <rect x="262" y="0" width="184" height="34" rx="8" fill="#064e3b" fill-opacity="0.55" stroke="#34d399" stroke-width="1.2"/>
    <text x="276" y="22" fill="#6ee7b7" font-weight="700">{tests} TESTS | {cov}% COV</text>
    <rect x="460" y="0" width="212" height="34" rx="8" fill="#0c4a6e" fill-opacity="0.55" stroke="#38bdf8" stroke-width="1.2"/>
    <text x="474" y="22" fill="#7dd3fc" font-weight="700">ZERO RUNTIME DEPS | SQLITE</text>
  </g>
</svg>
"""


def render_architecture() -> str:
    return """<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="440" viewBox="0 0 1080 440" role="img" aria-label="Architecture diagram of ai-governance-audit-gate">
  <defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#475569"/>
    </marker>
  </defs>
  <!-- Light background for dark-mode legibility -->
  <rect width="1080" height="440" rx="14" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.5"/>
  <text x="32" y="38" fill="#0f172a" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif" font-size="18" font-weight="700">ai-governance-audit-gate Architecture: Offline Wire Contract to Deterministic CI Gate</text>
  <text x="32" y="58" fill="#475569" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif" font-size="12.5">Zero external APIs | Exit 0 (advisory/pass), Exit 1 (strict policy breach), Exit 2 (schema/input contract error)</text>

  <!-- Column 1: Inputs -->
  <rect x="30" y="88" width="210" height="80" rx="10" fill="#ffffff" stroke="#0284c7" stroke-width="1.8"/>
  <text x="46" y="114" fill="#0369a1" font-family="ui-monospace, monospace" font-size="12" font-weight="700">data/model_cards.json</text>
  <text x="46" y="135" fill="#334155" font-family="sans-serif" font-size="11.5">4 approved workflows</text>
  <text x="46" y="153" fill="#64748b" font-family="sans-serif" font-size="11">Declared static controls</text>

  <rect x="30" y="188" width="210" height="84" rx="10" fill="#ffffff" stroke="#0284c7" stroke-width="1.8"/>
  <text x="46" y="214" fill="#0369a1" font-family="ui-monospace, monospace" font-size="12" font-weight="700">data/agent_traces.jsonl</text>
  <text x="46" y="235" fill="#334155" font-family="sans-serif" font-size="11.5">120 seeded runtime traces</text>
  <text x="46" y="253" fill="#64748b" font-family="sans-serif" font-size="11">Tokens, outputs, hashes, RAG</text>

  <rect x="30" y="292" width="210" height="84" rx="10" fill="#ffffff" stroke="#0f766e" stroke-width="1.8"/>
  <text x="46" y="318" fill="#0f766e" font-family="ui-monospace, monospace" font-size="12" font-weight="700">configs/policy.json</text>
  <text x="46" y="339" fill="#334155" font-family="sans-serif" font-size="11.5">Thresholds &amp; action lists</text>
  <text x="46" y="357" fill="#64748b" font-family="sans-serif" font-size="11">Prefix exclusions, strict_mode</text>

  <!-- Column 2: Boundary Adapter -->
  <rect x="285" y="140" width="180" height="184" rx="10" fill="#eff6ff" stroke="#2563eb" stroke-width="1.8"/>
  <text x="302" y="168" fill="#1d4ed8" font-family="ui-monospace, monospace" font-size="12.5" font-weight="700">adapter.py + config.py</text>
  <text x="302" y="192" fill="#1e293b" font-family="sans-serif" font-size="11.5">Offline Wire Boundary</text>
  <text x="302" y="216" fill="#475569" font-family="sans-serif" font-size="11">- Schema &amp; key checks</text>
  <text x="302" y="235" fill="#475569" font-family="sans-serif" font-size="11">- Range validation</text>
  <text x="302" y="254" fill="#475569" font-family="sans-serif" font-size="11">- Typed TraceEvent</text>
  <rect x="302" y="274" width="146" height="32" rx="6" fill="#fee2e2" stroke="#dc2626" stroke-width="1"/>
  <text x="375" y="294" text-anchor="middle" fill="#991b1b" font-family="ui-monospace, monospace" font-size="11" font-weight="700">Invalid -&gt; exit 2</text>

  <!-- Column 3: Core 4-Control Engine -->
  <rect x="510" y="88" width="262" height="288" rx="12" fill="#ffffff" stroke="#4f46e5" stroke-width="2"/>
  <text x="528" y="116" fill="#3730a3" font-family="ui-monospace, monospace" font-size="13" font-weight="700">engine.py (4-Control Gate)</text>

  <rect x="528" y="130" width="226" height="46" rx="7" fill="#fef3c7" stroke="#d97706" stroke-width="1.2"/>
  <text x="540" y="150" fill="#92400e" font-family="ui-monospace, monospace" font-size="11.5" font-weight="700">CTRL-APPROVAL (CAIGA-04)</text>
  <text x="540" y="166" fill="#78350f" font-family="sans-serif" font-size="10.5">Session-bound HITL token check</text>

  <rect x="528" y="186" width="226" height="46" rx="7" fill="#ffe4e6" stroke="#e11d48" stroke-width="1.2"/>
  <text x="540" y="206" fill="#9f1239" font-family="ui-monospace, monospace" font-size="11.5" font-weight="700">CTRL-PRIVACY (CAISP-07)</text>
  <text x="540" y="222" fill="#881337" font-family="sans-serif" font-size="10.5">SSN/MRN/PAN + prefix-aware filter</text>

  <rect x="528" y="242" width="226" height="46" rx="7" fill="#ede9fe" stroke="#7c3aed" stroke-width="1.2"/>
  <text x="540" y="262" fill="#5b21b6" font-family="ui-monospace, monospace" font-size="11.5" font-weight="700">CTRL-LINEAGE (AAIA-02)</text>
  <text x="540" y="278" fill="#4c1d95" font-family="sans-serif" font-size="10.5">Prompt hash + SHA-256 chain check</text>

  <rect x="528" y="298" width="226" height="46" rx="7" fill="#fce7f3" stroke="#db2777" stroke-width="1.2"/>
  <text x="540" y="318" fill="#9d174d" font-family="ui-monospace, monospace" font-size="11.5" font-weight="700">CTRL-INJECTION (CAISP-11)</text>
  <text x="540" y="334" fill="#831843" font-family="sans-serif" font-size="10.5">Prompt override + forbidden tool</text>

  <text x="528" y="366" fill="#475569" font-family="sans-serif" font-size="11">+ Posture trade-off &amp; sampling sweeps</text>

  <!-- Column 4: Outputs -->
  <rect x="820" y="88" width="230" height="78" rx="10" fill="#ffffff" stroke="#0f172a" stroke-width="1.6"/>
  <text x="836" y="114" fill="#0f172a" font-family="ui-monospace, monospace" font-size="12" font-weight="700">cli.py (CI Gate)</text>
  <text x="836" y="134" fill="#334155" font-family="sans-serif" font-size="11">Comparison table &amp; JSON export</text>
  <text x="836" y="152" fill="#dc2626" font-family="ui-monospace, monospace" font-size="10.5" font-weight="700">--strict -&gt; exit 1 on breach</text>

  <rect x="820" y="186" width="230" height="84" rx="10" fill="#ffffff" stroke="#059669" stroke-width="1.6"/>
  <text x="836" y="212" fill="#047857" font-family="ui-monospace, monospace" font-size="12" font-weight="700">store.py (SQLite Views)</text>
  <text x="836" y="232" fill="#334155" font-family="sans-serif" font-size="11">v_violations_by_workflow</text>
  <text x="836" y="248" fill="#334155" font-family="sans-serif" font-size="11">v_control_failure_rates</text>
  <text x="836" y="263" fill="#334155" font-family="sans-serif" font-size="11">v_remediation_priority</text>

  <rect x="820" y="290" width="230" height="86" rx="10" fill="#ffffff" stroke="#0284c7" stroke-width="1.6"/>
  <text x="836" y="316" fill="#0369a1" font-family="ui-monospace, monospace" font-size="12" font-weight="700">Receipts &amp; Pages Explorer</text>
  <text x="836" y="336" fill="#334155" font-family="sans-serif" font-size="11">docs/metrics.json (anchored)</text>
  <text x="836" y="352" fill="#334155" font-family="sans-serif" font-size="11">docs/index.html + charts + GIF</text>
  <text x="836" y="368" fill="#475569" font-family="sans-serif" font-size="10.5">Verified by check_numbers.py</text>

  <!-- Connecting Arrows -->
  <line x1="240" y1="128" x2="283" y2="180" stroke="#475569" stroke-width="1.8" marker-end="url(#arrow)"/>
  <line x1="240" y1="230" x2="283" y2="230" stroke="#475569" stroke-width="1.8" marker-end="url(#arrow)"/>
  <line x1="240" y1="334" x2="283" y2="282" stroke="#475569" stroke-width="1.8" marker-end="url(#arrow)"/>
  <line x1="465" y1="232" x2="508" y2="232" stroke="#475569" stroke-width="2" marker-end="url(#arrow)"/>
  <line x1="772" y1="160" x2="818" y2="128" stroke="#475569" stroke-width="1.8" marker-end="url(#arrow)"/>
  <line x1="772" y1="232" x2="818" y2="232" stroke="#475569" stroke-width="1.8" marker-end="url(#arrow)"/>
  <line x1="772" y1="304" x2="818" y2="332" stroke="#475569" stroke-width="1.8" marker-end="url(#arrow)"/>

  <!-- Footer legend -->
  <text x="32" y="416" fill="#64748b" font-family="ui-monospace, monospace" font-size="11">Rendered deterministically by tools/render_diagrams.py | Verified offline via make verify &amp; verify.bat</text>
</svg>
"""


def main() -> int:
    metrics = json.loads((ROOT / "docs" / "metrics.json").read_text(encoding="utf-8"))
    (ROOT / "docs" / "banner.svg").write_text(render_banner(metrics), encoding="utf-8")
    (ROOT / "docs" / "architecture.svg").write_text(render_architecture(), encoding="utf-8")
    print("Generated docs/banner.svg and docs/architecture.svg.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
