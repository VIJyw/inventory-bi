# Inventory report: Dec 27, 2026

> **Sample data, not real figures.** Demo Store (US).

## 3 items are sold out; 4 more run out this week.

## Headlines
- 11 critical items need action today; full reorder totals $57.8K.
- 7 items run out within 7 days; $77.7K revenue at risk over 30 days.
- Sales reached $407.7K in the last 30 days, up 7% on the prior 30.
- Of $310.1K inventory at cost, $191.1K (62%) is dead, slow or overstocked.

## Top 5 actions today
1. **Purchasing:** order from Pacific Imports first (2 lines, $14.4K); its lead times run 21–24 days.
1. **Purchasing:** rush-order Desk Organizer Grey (0.7 days left, no PO) and air-freight Denim Jacket Olive (5.8 days left, 21-day lead).
1. **Purchasing:** expedite the Cushion Cover Tan PO due January 3; it's already sold out.
1. **Warehouse:** Navy Polo is empty in Newark; transfer from Dallas or Reno (19 each).
1. **Sales:** pause reorders on the 7 overstocked items and promote Trail Boot Olive and Socks 3-Pack Tan (+74%, plenty in stock).

## Low stock / Reorder
**Headline:** 11 critical items need action today; full reorder totals $57.8K.
### What we see
- Out of stock: White Beanie, White Polo, Tan Cushion Cover.
- Largest order: Hearth & Home Traders, $17.3K.
- Pacific Imports lead times run 21–24 days.
### Do today
1. Purchasing: order Pacific Imports first, 2 lines, $14.4K.
2. Purchasing: send Hearth (4 lines, $17.3K), Urban Goods (3, $14.3K).
3. Purchasing: send Carolina Textile (4, $7.6K), Summit (1, $4.3K).
### Watch out
- Navy Polo: Newark empty; transfer from Dallas or Reno (19 each).

## Stock movement
**Headline:** Sales reached $407.7K in the last 30 days, up 7% on the prior 30.
### What we see
- Units: 7,813 in 30 days (+8%); 1,870 in 7 days (+1%).
- 7,813 units sold, 4,910 received: net 2,903 down.
- Footwear leads at $145.8K; Newark ships most; California tops states.
### Do today
1. Promote Socks 3-Pack Tan (+74%); plenty in stock.
2. Promote Denim Jacket Black (+50%); plenty in stock.
3. Check Backpack Black's listing: A item, down 13%.
### Watch out
- Leather Sandal White: up 38% over 30 days, down 32% this week.

## Dead stock & inventory value
**Headline:** Of $310.1K inventory at cost, $191.1K (62%) is dead, slow or overstocked.
### What we see
- Overstock: $167.9K; slow: $21.7K; dead: $1.5K.
- Trail Boot Olive: $66.8K, 96 days of cover.
- Next: Tan Socks $28.2K, White Track Pants $23.4K.
### Do today
1. Pause reorders on 7 overstocked items; promote Trail Boot Olive.
2. Bundle 6 slow items with fast sellers, or discount 20%.
3. Clear Trail Boot White 40-50% off, or return to Summit.
### Watch out
- Trail Boot White has no recorded sale date; verify first.

## Stockout forecast
**Headline:** 7 items run out within 7 days; $77.7K revenue at risk over 30 days.
### What we see
- Stockouts: 15 within 14 days, 29 within 30.
- Open POs save only 6 items.
- Top risks: Denim Jacket Olive $14.5K, Desk Organizer Grey $10.7K.
### Do today
1. Air-freight Denim Jacket Olive: 5.8 days left, 21-day lead.
2. Rush-order Desk Organizer Grey: 0.7 days left, no PO.
3. Expedite Cushion Cover Tan PO, due January 3; already out.
### Watch out
- Assumes recent demand continues; 10 SKUs are trending up.
- Polo Navy (1.15×) and Backpack Olive (1.11×) are accelerating.

## Data quality
**Status:** WARNING
**Sources read:** google_sheet_warehouse_stock.csv, shopify_products.json, shopify_orders.json, warehouse.db, erp_item_master.csv · **SKUs:** 52 · **History:** 2026-09-28 → 2026-12-27
### Issues
- APP-0004: the Shopify price ($53.99) does not match the ERP price ($58.99). Customers may be charged the wrong amount, and sales value and margin figures for this item may be off. Fix: the person who manages Shopify pricing, together with the ERP/accounts owner, to confirm the correct price.
- GIFT-0001: listed on Shopify but missing from the ERP, so it has no cost or supplier data and is not among the 52 SKUs in this report. Fix: the ERP/accounts owner should add it, or confirm that it is a non-stock item to be ignored.
- APP-0008 at Reno, NV: the stock count is 12 days old. The on-hand figure may be wrong, which affects its reorder and stockout numbers. Fix: the Reno, NV warehouse team should recount it and update the sheet.

