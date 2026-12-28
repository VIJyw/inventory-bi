"""
REPORT 4 - Stockout forecast  (owned by the `forecast-analyst` agent)

  forecast daily demand = 60% x (last 14 days average) + 40% x (last 30 days average)
                          -> reacts to recent trends without overreacting to one spike
  days of stock left    = on hand / forecast daily demand
  stockout date         = today + days left
  PO saves us?          = does an open purchase order arrive BEFORE the stockout date?
  revenue at risk (30d) = days we'd be out of stock in the next 30 days x daily demand x price
"""
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common import RUN_DATE, avg_daily, load_snapshot, write_metrics  # noqa: E402

HORIZON = 30
snap = load_snapshot()
rows = []
for s in snap["skus"]:
    f = 0.6 * avg_daily(s["daily_units"], 14) + 0.4 * avg_daily(s["daily_units"], 30)
    if f <= 0:
        continue
    days_left = s["on_hand"] / f
    stockout = RUN_DATE + timedelta(days=int(days_left))
    first_eta = min((date.fromisoformat(p["eta"]) for p in s["open_po"]), default=None)
    po_in_time = first_eta is not None and first_eta <= stockout
    if days_left >= HORIZON:
        out_days = 0
    elif po_in_time:
        out_days = 0
    else:
        # we're out from the stockout date until a PO lands (or the end of the horizon)
        back = (first_eta - RUN_DATE).days if first_eta else HORIZON
        out_days = max(0, min(HORIZON, back) - int(days_left))
    trend = avg_daily(s["daily_units"], 14) / avg_daily(s["daily_units"], 30) if avg_daily(s["daily_units"], 30) else 1
    rows.append({
        "sku": s["sku"], "title": s["title"], "category": s["category"], "on_hand": s["on_hand"],
        "forecast_daily_demand": round(f, 2), "trend_vs_30d": round(trend, 2),
        "days_left": round(days_left, 1), "stockout_date": stockout.isoformat() if days_left < HORIZON else None,
        "open_po_eta": first_eta.isoformat() if first_eta else None, "po_arrives_in_time": po_in_time,
        "lead_time_days": s["lead_time_days"],
        "stockout_days_next_30": out_days, "revenue_at_risk_30d": round(out_days * f * s["price"]),
    })

rows.sort(key=lambda r: r["days_left"])
at_risk = [r for r in rows if r["days_left"] < HORIZON]
write_metrics("forecast", {
    "report": "Stockout forecast", "run_date": RUN_DATE.isoformat(), "horizon_days": HORIZON,
    "summary": {
        "stockouts_within_7d": sum(r["days_left"] < 7 for r in rows),
        "stockouts_within_14d": sum(r["days_left"] < 14 for r in rows),
        "stockouts_within_30d": len(at_risk),
        "saved_by_open_po": sum(r["po_arrives_in_time"] for r in at_risk),
        "revenue_at_risk_30d": sum(r["revenue_at_risk_30d"] for r in rows),
        "trending_up_skus": sum(r["trend_vs_30d"] >= 1.1 for r in rows),
    },
    "at_risk": at_risk,
    "all_skus": rows,
})
