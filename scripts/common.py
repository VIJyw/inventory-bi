"""Shared helpers: paths, dates, reading the unified snapshot, writing metrics."""
import json
import os
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "data" / "sources"
UNIFIED = ROOT / "data" / "unified" / "inventory_snapshot.json"

# Run date can be overridden (useful for re-running an old day): INVENTORY_RUN_DATE=2026-12-20
RUN_DATE = date.fromisoformat(os.environ.get("INVENTORY_RUN_DATE", date.today().isoformat()))
OUT = ROOT / "output" / RUN_DATE.isoformat()
METRICS = OUT / "metrics"
FINDINGS = OUT / "findings"


def load_snapshot():
    if not UNIFIED.exists():
        raise SystemExit("No unified snapshot yet. Run: python scripts/collect.py")
    return json.loads(UNIFIED.read_text(encoding="utf-8"))


def write_metrics(name, payload):
    METRICS.mkdir(parents=True, exist_ok=True)
    path = METRICS / f"{name}.json"
    if UNIFIED.exists():
        payload = {"generated_at": json.loads(UNIFIED.read_text(encoding="utf-8")).get("generated_at"), **payload}
    path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
    print(f"wrote {path.relative_to(ROOT)}")
    return path


def avg_daily(series, days):
    """Average units/day over the most recent `days` days of a daily series (oldest -> newest)."""
    window = series[-days:]
    return sum(window) / len(window) if window else 0.0


def money(x):
    """US dollars: $12,480 for big amounts, $24.99 for small ones."""
    return f"${x:,.0f}" if abs(x) >= 100 else f"${x:,.2f}"
