"""
STEP 0 - Fake data factory.

Creates realistic sample data in the SAME shape your real tools would export,
so the rest of the pipeline doesn't care whether data is fake or real.

  data/sources/google_sheet_warehouse_stock.csv  <- like a Google Sheet / Excel of shelf counts
  data/sources/shopify_products.json             <- like Shopify's /products API
  data/sources/shopify_orders.json               <- like Shopify's /orders API (90 days)
  data/sources/warehouse.db                      <- like your SQL database (purchase orders, receipts)
  data/sources/erp_item_master.csv               <- like a NetSuite / QuickBooks / Odoo export (cost, supplier, lead time)

When you go live, you replace THIS script with real connectors. Nothing else changes.

Run:  python scripts/generate_sample_data.py
"""
import csv
import json
import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

random.seed(42)  # same "random" data every time -> repeatable demos

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources"
SRC.mkdir(parents=True, exist_ok=True)

TODAY = date.today()
DAYS = 90

CATEGORIES = {
    "Apparel":     (["Cotton Tee", "Hoodie", "Track Pants", "Denim Jacket", "Polo Shirt", "Linen Shirt", "Cargo Shorts", "Wool Sweater"], (18, 95)),
    "Footwear":    (["Running Shoe", "Canvas Sneaker", "Leather Sandal", "Slide", "Trail Boot", "Loafer"], (35, 160)),
    "Accessories": (["Cap", "Leather Belt", "Tote Bag", "Wallet", "Sunglasses", "Socks 3-Pack", "Backpack", "Beanie"], (12, 85)),
    "Home":        (["Ceramic Mug", "Scented Candle", "Throw Blanket", "Cushion Cover", "Water Bottle", "Desk Organizer"], (14, 70)),
}
# US fulfilment network: one warehouse per region
WAREHOUSES = ["Newark, NJ", "Dallas, TX", "Reno, NV"]
SUPPLIERS = [("SUP-01", "Carolina Textile Co", 7), ("SUP-02", "Summit Footwear Inc", 14), ("SUP-03", "Urban Goods Supply", 10),
             ("SUP-04", "Hearth & Home Traders", 12), ("SUP-05", "Pacific Imports LLC", 21)]
# fake contacts: .example domains and 555 numbers are reserved for samples, so they can never reach a real business
SUPPLIER_CONTACT = {"SUP-01": ("orders@carolinatextile.example", "(704) 555-0141"), "SUP-02": ("po@summitfootwear.example", "(503) 555-0187"),
                    "SUP-03": ("purchasing@urbangoods.example", "(312) 555-0122"), "SUP-04": ("orders@hearthhome.example", "(615) 555-0164"),
                    "SUP-05": ("po@pacificimports.example", "(562) 555-0109")}
# where customers live: rough share of US online orders by state (2-letter codes, like Shopify's province_code)
STATE_WEIGHTS = {"CA": 12, "TX": 9, "FL": 7, "NY": 6, "PA": 4, "IL": 4, "OH": 3.5, "GA": 3.3, "NC": 3.2, "MI": 3, "NJ": 2.8,
                 "VA": 2.6, "WA": 2.3, "AZ": 2.2, "MA": 2.1, "TN": 2.1, "IN": 2, "MD": 1.9, "MO": 1.9, "WI": 1.8, "CO": 1.8,
                 "MN": 1.7, "SC": 1.6, "AL": 1.5, "LA": 1.4, "KY": 1.4, "OR": 1.3, "OK": 1.2, "CT": 1.1, "UT": 1, "IA": 1,
                 "NV": 1, "AR": .9, "MS": .9, "KS": .9, "NM": .6, "NE": .6, "ID": .6, "WV": .5, "HI": .4, "NH": .4, "ME": .4,
                 "MT": .3, "RI": .3, "DE": .3, "SD": .3, "ND": .2, "AK": .2, "VT": .2, "WY": .2, "DC": .2}
WEST = {"CA", "WA", "OR", "NV", "AZ", "UT", "ID", "MT", "WY", "CO", "NM", "AK", "HI"}
CENTRAL = {"TX", "OK", "KS", "NE", "SD", "ND", "MN", "IA", "MO", "AR", "LA", "MS", "AL", "TN", "KY", "IL", "WI"}
STATES, SW = list(STATE_WEIGHTS), list(STATE_WEIGHTS.values())


def ships_from(state):
    return "Reno, NV" if state in WEST else "Dallas, TX" if state in CENTRAL else "Newark, NJ"

# ---------- build product catalogue ----------
products = []
n = 1
for cat, (names, (lo, hi)) in CATEGORIES.items():
    for name in names:
        for variant in random.sample(["Black", "White", "Navy", "Olive", "Grey", "Tan"], k=random.choice([1, 2, 2, 3])):
            sku = f"{cat[:3].upper()}-{n:04d}"
            price = round(random.uniform(lo, hi)) - 0.01  # $24.99-style pricing
            # "personality" of each product decides the story the data tells
            profile = random.choices(["fast", "steady", "slow", "dead", "seasonal_up"], weights=[15, 40, 20, 12, 13])[0]
            base = {"fast": random.uniform(6, 14), "steady": random.uniform(2, 5), "slow": random.uniform(0.3, 1.2),
                    "dead": 0.0, "seasonal_up": random.uniform(1.5, 3)}[profile]
            sup = {"Apparel": SUPPLIERS[0], "Footwear": SUPPLIERS[1], "Accessories": SUPPLIERS[2], "Home": SUPPLIERS[3]}[cat]
            if random.random() < 0.15:
                sup = SUPPLIERS[4]  # some items come from a slow importer
            products.append({"sku": sku, "title": f"{name} - {variant}", "category": cat, "price": price,
                             "cost": round(price * random.uniform(0.35, 0.6), 2), "profile": profile, "base": base,
                             "supplier": sup})
            n += 1

# ---------- simulate 90 days of orders (Shopify) ----------
orders = []
order_id = 100000
sold = {p["sku"]: 0 for p in products}
for d in range(DAYS, 0, -1):
    day = TODAY - timedelta(days=d)
    weekend = 1.35 if day.weekday() >= 5 else 1.0
    for p in products:
        rate = p["base"] * weekend
        if p["profile"] == "seasonal_up":
            rate *= 0.4 + 1.8 * (DAYS - d) / DAYS  # demand ramps up over the quarter
        if p["profile"] == "dead":
            # half are truly dead (nothing sold in 90 days), half stopped selling ~2 months ago
            rate = random.uniform(0.1, 0.5) if (int(p["sku"][-2:]) % 2 and d > 60) else 0.0
        qty = sum(1 for _ in range(int(rate * 3) + 1) if random.random() < rate / (int(rate * 3) + 1))
        if qty:
            order_id += 1
            sold[p["sku"]] += qty
            state = random.choices(STATES, weights=SW)[0]
            orders.append({"id": order_id, "created_at": f"{day.isoformat()}T{random.randint(8, 22):02d}:{random.randint(0, 59):02d}:00-05:00",
                           "line_items": [{"sku": p["sku"], "quantity": qty, "price": str(p["price"])}],
                           "shipping_address": {"province_code": state, "country_code": "US"},
                           "fulfillment_location": ships_from(state)})

# ---------- ERP item master (NetSuite / QuickBooks style) ----------
with open(SRC / "erp_item_master.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Item Code", "Item Name", "Category", "Unit Cost (USD)", "Selling Price (USD)", "Supplier ID", "Supplier Name",
                "Lead Time (days)", "Min Order Qty", "Safety Stock Days", "Supplier Email", "Supplier Phone"])
    for p in products:
        sid, sname, lead = p["supplier"]
        w.writerow([p["sku"], p["title"], p["category"], p["cost"], p["price"], sid, sname, lead + random.choice([-2, 0, 0, 3]),
                    random.choice([10, 20, 25, 50]), random.choice([5, 7, 7, 10]), *SUPPLIER_CONTACT[sid]])

# ---------- Shopify products ----------
with open(SRC / "shopify_products.json", "w", encoding="utf-8") as f:
    shop = [{"id": 7000000 + i, "title": p["title"], "product_type": p["category"], "status": "active",
             "variants": [{"sku": p["sku"], "price": str(p["price"])}]} for i, p in enumerate(products)]
    shop[3]["variants"][0]["price"] = str(round(products[3]["price"] - 5, 2))  # planted problem: price differs from ERP
    shop.append({"id": 7999999, "title": "Gift Card", "product_type": "Gift", "status": "active",
                 "variants": [{"sku": "GIFT-0001", "price": "50.00"}]})  # planted problem: SKU not in ERP
    json.dump({"products": shop}, f, indent=1)
with open(SRC / "shopify_orders.json", "w", encoding="utf-8") as f:
    json.dump({"orders": orders}, f)

# ---------- Google Sheet: current shelf counts per warehouse ----------
with open(SRC / "google_sheet_warehouse_stock.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["SKU", "Warehouse", "On Hand", "Last Counted", "Counted By"])
    for p in products:
        daily = max(p["base"], 0.2)
        if p["profile"] == "seasonal_up":
            daily *= 2
        # choose a stock story: some critically low, some healthy, dead stock piled up
        story = random.choices(["critical", "low", "healthy", "over"], weights=[12, 18, 58, 12])[0]
        days_cover = {"critical": random.uniform(0, 4), "low": random.uniform(5, 14), "healthy": random.uniform(20, 45),
                      "over": random.uniform(75, 150)}[story]
        total = int(daily * days_cover) if p["profile"] != "dead" else random.randint(40, 160)
        split = [random.random() for _ in WAREHOUSES]
        for i, (wh, s) in enumerate(zip(WAREHOUSES, split)):
            counted = TODAY - timedelta(days=random.randint(0, 3))
            if p["sku"] == products[7]["sku"] and i == 2:
                counted = TODAY - timedelta(days=12)  # planted problem: a stale shelf count
            w.writerow([p["sku"], wh, int(total * s / sum(split)), counted.isoformat(),
                        random.choice(["Maria", "James", "Aisha", "Kevin"])])

# ---------- SQL database: purchase orders & receipts ----------
db_path = SRC / "warehouse.db"
db_path.unlink(missing_ok=True)
con = sqlite3.connect(db_path)
con.executescript("""
CREATE TABLE purchase_orders (po_id TEXT PRIMARY KEY, sku TEXT, supplier_id TEXT, qty_ordered INT, order_date TEXT, expected_date TEXT, status TEXT);
CREATE TABLE stock_receipts (receipt_id INTEGER PRIMARY KEY AUTOINCREMENT, sku TEXT, warehouse TEXT, qty INT, received_date TEXT, po_id TEXT);
""")
po = 1
for p in products:
    # past receipts (stock coming IN over the quarter)
    for _ in range(random.randint(2, 4)) if p["profile"] != "dead" else range(1):
        d = TODAY - timedelta(days=random.randint(5, DAYS))
        pid = f"PO-{po:05d}"; po += 1
        q = max(10, int(round(p["base"] * random.uniform(18, 30), -1))) if p["profile"] != "dead" else 50
        con.execute("INSERT INTO purchase_orders VALUES (?,?,?,?,?,?,?)", (pid, p["sku"], p["supplier"][0], q, (d - timedelta(days=p["supplier"][2])).isoformat(), d.isoformat(), "received"))
        con.execute("INSERT INTO stock_receipts (sku, warehouse, qty, received_date, po_id) VALUES (?,?,?,?,?)", (p["sku"], random.choice(WAREHOUSES), q, d.isoformat(), pid))
    # some open POs already on the way
    if random.random() < 0.3:
        pid = f"PO-{po:05d}"; po += 1
        con.execute("INSERT INTO purchase_orders VALUES (?,?,?,?,?,?,?)", (pid, p["sku"], p["supplier"][0], random.choice([25, 50, 100]),
                    (TODAY - timedelta(days=random.randint(1, 6))).isoformat(), (TODAY + timedelta(days=random.randint(2, 15))).isoformat(), "open"))
con.commit()
con.close()

print(f"Sample data written to {SRC}")
print(f"  products: {len(products)}   orders: {len(orders)}   warehouses: {len(WAREHOUSES)}   days of history: {DAYS}")
