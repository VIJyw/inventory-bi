"""
STEP 1 - The Collector.

Reads the 4 sources (each speaks a different "language"), and merges them into ONE
clean record per SKU: data/unified/inventory_snapshot.json

  Google Sheet  -> how many units sit on each shelf, per warehouse
  Shopify       -> what customers bought, day by day (demand)
  SQL database  -> purchase orders on the way + stock received
  ERP           -> cost price, supplier, lead time, min order qty
  (Shopify also gives the customer's US state -> sales map)

It also runs data-quality checks (SKU missing in a source, stale stock counts),
because a report built on broken data is worse than no report.

Run:  python scripts/collect.py
"""
import csv
import json
import sqlite3
from collections import defaultdict
from datetime import date, datetime, timedelta

from common import RUN_DATE, SOURCES, UNIFIED

HISTORY_DAYS = 90
start = RUN_DATE - timedelta(days=HISTORY_DAYS)
issues = []

# --- 1. ERP item master: the "who/what/how much" of each product ---
items = {}
with open(SOURCES / "erp_item_master.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        items[r["Item Code"]] = {
            "sku": r["Item Code"], "title": r["Item Name"], "category": r["Category"],
            "unit_cost": float(r["Unit Cost (USD)"]), "price": float(r["Selling Price (USD)"]),
            "supplier_id": r["Supplier ID"], "supplier": r["Supplier Name"],
            "lead_time_days": int(r["Lead Time (days)"]), "min_order_qty": int(r["Min Order Qty"]),
            "safety_stock_days": int(r["Safety Stock Days"]),
            "supplier_email": r.get("Supplier Email", ""), "supplier_phone": r.get("Supplier Phone", ""),
        }

# --- 2. Shopify products: check the catalogue matches the ERP ---
shopify_skus = set()
for p in json.loads((SOURCES / "shopify_products.json").read_text(encoding="utf-8"))["products"]:
    for v in p["variants"]:
        shopify_skus.add(v["sku"])
        if v["sku"] in items and abs(float(v["price"]) - items[v["sku"]]["price"]) > 1:
            issues.append(f"{v['sku']}: Shopify price {v['price']} differs from ERP price {items[v['sku']]['price']}")
for sku in set(items) - shopify_skus:
    issues.append(f"{sku}: in ERP but not listed on Shopify")
for sku in shopify_skus - set(items):
    issues.append(f"{sku}: on Shopify but missing from ERP (no cost/supplier data)")

# --- 3. Shopify orders -> daily units sold per SKU (+ per warehouse) ---
daily = defaultdict(lambda: [0] * HISTORY_DAYS)
last_sale = {}
by_wh_30d = defaultdict(lambda: defaultdict(int))
by_state_30d = defaultdict(lambda: {"units": 0, "revenue": 0.0})
for o in json.loads((SOURCES / "shopify_orders.json").read_text(encoding="utf-8"))["orders"]:
    d = date.fromisoformat(o["created_at"][:10])
    idx = (d - start).days
    if not 0 <= idx < HISTORY_DAYS:
        continue
    for li in o["line_items"]:
        daily[li["sku"]][idx] += li["quantity"]
        last_sale[li["sku"]] = max(last_sale.get(li["sku"], d), d)
        if idx >= HISTORY_DAYS - 30:
            by_wh_30d[li["sku"]][o["fulfillment_location"]] += li["quantity"]
            st = o.get("shipping_address", {}).get("province_code")
            if st:
                by_state_30d[st]["units"] += li["quantity"]
                by_state_30d[st]["revenue"] += li["quantity"] * float(li["price"])

# --- 4. Google Sheet -> stock on hand per warehouse ---
on_hand = defaultdict(dict)
with open(SOURCES / "google_sheet_warehouse_stock.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        on_hand[r["SKU"]][r["Warehouse"]] = int(r["On Hand"])
        age = (RUN_DATE - date.fromisoformat(r["Last Counted"])).days
        if age > 7:
            issues.append(f"{r['SKU']} @ {r['Warehouse']}: stock count is {age} days old")
for sku in set(items) - set(on_hand):
    issues.append(f"{sku}: no stock count in the warehouse sheet")

# --- 5. SQL database -> open purchase orders + receipts ---
con = sqlite3.connect(SOURCES / "warehouse.db")
open_po = defaultdict(list)
for sku, qty, eta, po_id in con.execute("SELECT sku, qty_ordered, expected_date, po_id FROM purchase_orders WHERE status='open'"):
    open_po[sku].append({"po_id": po_id, "qty": qty, "eta": eta})
received_30d = defaultdict(int)
for sku, qty in con.execute("SELECT sku, SUM(qty) FROM stock_receipts WHERE received_date >= ? GROUP BY sku",
                            ((RUN_DATE - timedelta(days=30)).isoformat(),)):
    received_30d[sku] = qty
con.close()

# --- 6. Merge into one record per SKU ---
records = []
for sku, it in sorted(items.items()):
    series = daily[sku]
    wh = on_hand.get(sku, {})
    records.append({
        **it,
        "on_hand_by_warehouse": wh,
        "on_hand": sum(wh.values()),
        "open_po": open_po.get(sku, []),
        "open_po_qty": sum(p["qty"] for p in open_po.get(sku, [])),
        "daily_units": series,                       # 90 numbers, oldest -> newest
        "units_7d": sum(series[-7:]), "units_prev_7d": sum(series[-14:-7]),
        "units_30d": sum(series[-30:]), "units_prev_30d": sum(series[-60:-30]),
        "units_90d": sum(series),
        "units_30d_by_warehouse": dict(by_wh_30d.get(sku, {})),
        "received_30d": received_30d.get(sku, 0),
        "last_sale_date": last_sale[sku].isoformat() if sku in last_sale else None,
    })

UNIFIED.parent.mkdir(parents=True, exist_ok=True)
UNIFIED.write_text(json.dumps({
    "run_date": RUN_DATE.isoformat(),
    "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
    "history_start": start.isoformat(),
    "sources": ["google_sheet_warehouse_stock.csv", "shopify_products.json", "shopify_orders.json", "warehouse.db", "erp_item_master.csv"],
    "data_quality_issues": issues,
    "sales_by_state_30d": {k: {"units": v["units"], "revenue": round(v["revenue"], 2)}
                           for k, v in sorted(by_state_30d.items(), key=lambda kv: -kv[1]["revenue"])},
    "skus": records,
}, indent=1), encoding="utf-8")

print(f"Unified {len(records)} SKUs from 4 sources -> {UNIFIED.name}")
print(f"Data-quality issues: {len(issues)}")
for i in issues[:10]:
    print("  -", i)
