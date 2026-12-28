"""
REPORT 2 - Stock movement  (owned by the `movement-analyst` agent)

  - Units & revenue: last 7 days vs the 7 before, last 30 vs the 30 before
  - Stock IN (received) vs stock OUT (sold) in the last 30 days
  - ABC classes by 90-day revenue: A = top 80% of revenue, B = next 15%, C = last 5%
  - Top movers (biggest growth) and fallers (biggest drop), fast vs slow sellers
  - Sales by category, by warehouse and by customer state (US map)
  - per_sku carries the last 30 daily unit counts (for sparklines)
"""
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common import RUN_DATE, load_snapshot, write_metrics  # noqa: E402


def pct(now, before):
    return None if before == 0 else round((now - before) / before * 100, 1)


snap = load_snapshot()
skus = snap["skus"]

# --- daily totals for the trend chart (units + revenue per day, 90 days) ---
n = len(skus[0]["daily_units"])
daily_units = [sum(s["daily_units"][i] for s in skus) for i in range(n)]
daily_revenue = [round(sum(s["daily_units"][i] * s["price"] for s in skus)) for i in range(n)]

# --- ABC classification ---
rev90 = sorted(((s["units_90d"] * s["price"], s) for s in skus), key=lambda x: -x[0])
total_rev = sum(r for r, _ in rev90) or 1
running, abc = 0.0, {}
for r, s in rev90:
    running += r
    share = running / total_rev
    abc[s["sku"]] = "A" if share <= 0.80 or not abc else ("B" if share <= 0.95 else "C")

per_sku, cat, wh = [], defaultdict(lambda: {"units_30d": 0, "revenue_30d": 0.0, "units_prev_30d": 0}), defaultdict(int)
for s in skus:
    per_sku.append({
        "sku": s["sku"], "title": s["title"], "category": s["category"], "abc_class": abc[s["sku"]],
        "units_7d": s["units_7d"], "units_prev_7d": s["units_prev_7d"], "change_7d_pct": pct(s["units_7d"], s["units_prev_7d"]),
        "units_30d": s["units_30d"], "units_prev_30d": s["units_prev_30d"], "change_30d_pct": pct(s["units_30d"], s["units_prev_30d"]),
        "revenue_30d": round(s["units_30d"] * s["price"]), "received_30d": s["received_30d"],
        "daily_units_30d": s["daily_units"][-30:],
    })
    c = cat[s["category"]]
    c["units_30d"] += s["units_30d"]; c["units_prev_30d"] += s["units_prev_30d"]; c["revenue_30d"] += s["units_30d"] * s["price"]
    for w, q in s["units_30d_by_warehouse"].items():
        wh[w] += q

movers = [p for p in per_sku if p["units_prev_30d"] >= 10 and p["change_30d_pct"] is not None]
write_metrics("movement", {
    "report": "Stock movement", "run_date": RUN_DATE.isoformat(),
    "summary": {
        "units_7d": sum(s["units_7d"] for s in skus), "units_prev_7d": sum(s["units_prev_7d"] for s in skus),
        "units_30d": sum(s["units_30d"] for s in skus), "units_prev_30d": sum(s["units_prev_30d"] for s in skus),
        "revenue_30d": round(sum(s["units_30d"] * s["price"] for s in skus)),
        "revenue_prev_30d": round(sum(s["units_prev_30d"] * s["price"] for s in skus)),
        "stock_in_30d": sum(s["received_30d"] for s in skus),
        "stock_out_30d": sum(s["units_30d"] for s in skus),
        "abc_counts": {k: sum(1 for v in abc.values() if v == k) for k in "ABC"},
    },
    "daily_units_90d": daily_units,
    "daily_revenue_90d": daily_revenue,
    "by_category": [{"category": k, **{kk: round(vv) for kk, vv in v.items()}, "change_30d_pct": pct(v["units_30d"], v["units_prev_30d"])}
                    for k, v in sorted(cat.items(), key=lambda kv: -kv[1]["revenue_30d"])],
    "by_warehouse_units_30d": dict(sorted(wh.items(), key=lambda kv: -kv[1])),
    "by_state_30d": snap.get("sales_by_state_30d", {}),
    "top_risers": sorted(movers, key=lambda p: -p["change_30d_pct"])[:5],
    "top_fallers": sorted(movers, key=lambda p: p["change_30d_pct"])[:5],
    "fastest_sellers": sorted(per_sku, key=lambda p: -p["units_30d"])[:10],
    "per_sku": per_sku,
})
