"""
REPORT 3 - Dead stock & inventory value  (owned by the `deadstock-analyst` agent)

  inventory value  = units on hand x unit COST (what the money tied up is worth)
  dead stock       = on hand > 0 and no sale in 90+ days
  ageing buckets   = days since last sale: 0-30 / 31-60 / 61-90 / 90+
  overstock        = more than 90 days of cover at the current sales speed
  suggested action = clearance discount / bundle / return to supplier, by bucket
"""
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common import RUN_DATE, avg_daily, load_snapshot, write_metrics  # noqa: E402

snap = load_snapshot()
buckets = {"0-30 days": 0.0, "31-60 days": 0.0, "61-90 days": 0.0, "90+ days": 0.0}
by_cat = defaultdict(float)
by_wh = defaultdict(float)
dead, slow, over = [], [], []
total_value = 0.0

for s in snap["skus"]:
    value = s["on_hand"] * s["unit_cost"]
    total_value += value
    by_cat[s["category"]] += value
    for w, q in s["on_hand_by_warehouse"].items():
        by_wh[w] += q * s["unit_cost"]

    since = (RUN_DATE - date.fromisoformat(s["last_sale_date"])).days if s["last_sale_date"] else 999
    bucket = "0-30 days" if since <= 30 else "31-60 days" if since <= 60 else "61-90 days" if since <= 90 else "90+ days"
    buckets[bucket] += value

    add = avg_daily(s["daily_units"], 30)
    cover = s["on_hand"] / add if add else None
    row = {"sku": s["sku"], "title": s["title"], "category": s["category"], "on_hand": s["on_hand"],
           "value_at_cost": round(value), "days_since_last_sale": since if since != 999 else None,
           "days_of_cover": round(cover) if cover is not None else None, "supplier": s["supplier"]}
    if s["on_hand"] > 0 and since > 90:
        dead.append({**row, "action": "Clearance at 40-50% off or return to supplier"})
    elif s["on_hand"] > 0 and since > 30:
        slow.append({**row, "action": "Bundle with a fast seller or 20% promo"})
    elif cover is not None and cover > 90:
        over.append({**row, "action": "Pause re-orders; consider a promo"})

write_metrics("deadstock", {
    "report": "Dead stock & inventory value", "run_date": RUN_DATE.isoformat(),
    "summary": {
        "total_inventory_value": round(total_value),
        "dead_stock_value": round(sum(r["value_at_cost"] for r in dead)),
        "slow_stock_value": round(sum(r["value_at_cost"] for r in slow)),
        "overstock_value": round(sum(r["value_at_cost"] for r in over)),
        "dead_sku_count": len(dead), "slow_sku_count": len(slow), "overstock_sku_count": len(over),
    },
    "value_by_ageing_bucket": {k: round(v) for k, v in buckets.items()},
    "value_by_category": {k: round(v) for k, v in sorted(by_cat.items(), key=lambda kv: -kv[1])},
    "value_by_warehouse": {k: round(v) for k, v in sorted(by_wh.items(), key=lambda kv: -kv[1])},
    "dead_stock": sorted(dead, key=lambda r: -r["value_at_cost"]),
    "slow_stock": sorted(slow, key=lambda r: -r["value_at_cost"]),
    "overstock": sorted(over, key=lambda r: -r["value_at_cost"]),
})
