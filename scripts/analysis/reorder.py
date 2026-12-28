"""
REPORT 1 - Low stock / Reorder  (owned by the `reorder-analyst` agent)

For every SKU:
  avg daily demand   = units sold in last 30 days / 30
  reorder point      = avg daily demand x (supplier lead time + safety stock days)
  stock position     = on hand + already on order (open POs)
  status:
    CRITICAL -> on-hand runs out BEFORE a new order could arrive (days of cover < lead time)
                and no open PO lands before the stockout date
    REORDER  -> stock position is below the reorder point: order today
    OK       -> enough stock
  suggested qty      = enough to cover lead time + safety + 30 days, minus what we have,
                       rounded UP to the supplier's minimum order quantity
"""
import math
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common import RUN_DATE, avg_daily, load_snapshot, write_metrics  # noqa: E402

REVIEW_DAYS = 30  # how many days of stock we want after a new order lands

snap = load_snapshot()
rows = []
for s in snap["skus"]:
    add = avg_daily(s["daily_units"], 30)
    if add == 0:
        continue  # no demand -> never reorder (dead stock agent handles these)
    cover_days = s["on_hand"] / add
    rop = add * (s["lead_time_days"] + s["safety_stock_days"])
    position = s["on_hand"] + s["open_po_qty"]
    target = add * (s["lead_time_days"] + s["safety_stock_days"] + REVIEW_DAYS)
    need = max(0.0, target - position)
    qty = math.ceil(need / s["min_order_qty"]) * s["min_order_qty"] if need else 0

    # an open PO only "saves" the item if it lands before the shelf is empty
    stockout = RUN_DATE + timedelta(days=int(cover_days))
    po_in_time = any(date.fromisoformat(p["eta"]) <= stockout for p in s["open_po"])
    if cover_days < s["lead_time_days"] and not po_in_time:
        status = "CRITICAL"
    elif position < rop:
        status = "REORDER"
    else:
        status = "OK"

    rows.append({
        "sku": s["sku"], "title": s["title"], "category": s["category"], "supplier": s["supplier"],
        "on_hand": s["on_hand"], "open_po_qty": s["open_po_qty"], "avg_daily_demand": round(add, 2),
        "days_of_cover": round(cover_days, 1), "lead_time_days": s["lead_time_days"],
        "reorder_point": round(rop), "status": status, "suggested_order_qty": qty if status != "OK" else 0,
        "order_cost": round((qty if status != "OK" else 0) * s["unit_cost"], 2),
        "on_hand_by_warehouse": s["on_hand_by_warehouse"],
        "supplier_email": s.get("supplier_email", ""), "supplier_phone": s.get("supplier_phone", ""),
    })

rank = {"CRITICAL": 0, "REORDER": 1, "OK": 2}
rows.sort(key=lambda r: (rank[r["status"]], r["days_of_cover"]))
to_order = [r for r in rows if r["status"] != "OK"]

# group the order list by supplier -> ready-to-send purchase orders
by_supplier = {}
for r in to_order:
    sup = by_supplier.setdefault(r["supplier"], {"supplier": r["supplier"], "email": r["supplier_email"],
                                                 "phone": r["supplier_phone"], "lines": 0, "units": 0, "cost": 0.0})
    sup["lines"] += 1
    sup["units"] += r["suggested_order_qty"]
    sup["cost"] = round(sup["cost"] + r["order_cost"], 2)

write_metrics("reorder", {
    "report": "Low stock / Reorder", "run_date": RUN_DATE.isoformat(),
    "summary": {
        "critical": sum(r["status"] == "CRITICAL" for r in rows),
        "reorder": sum(r["status"] == "REORDER" for r in rows),
        "ok": sum(r["status"] == "OK" for r in rows),
        "total_order_cost": round(sum(r["order_cost"] for r in to_order), 2),
        "total_order_units": sum(r["suggested_order_qty"] for r in to_order),
    },
    "purchase_orders_by_supplier": sorted(by_supplier.values(), key=lambda x: -x["cost"]),
    "items_to_order": to_order,
})
