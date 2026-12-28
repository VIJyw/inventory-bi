# Data quality
**Status:** WARNING
**Sources read:** google_sheet_warehouse_stock.csv, shopify_products.json, shopify_orders.json, warehouse.db, erp_item_master.csv · **SKUs:** 52 · **History:** 2026-09-28 → 2026-12-27
## Issues
- APP-0004: the Shopify price ($53.99) does not match the ERP price ($58.99). Customers may be charged the wrong amount, and sales value and margin figures for this item may be off. Fix: the person who manages Shopify pricing, together with the ERP/accounts owner, to confirm the correct price.
- GIFT-0001: listed on Shopify but missing from the ERP, so it has no cost or supplier data and is not among the 52 SKUs in this report. Fix: the ERP/accounts owner should add it, or confirm that it is a non-stock item to be ignored.
- APP-0008 at Reno, NV: the stock count is 12 days old. The on-hand figure may be wrong, which affects its reorder and stockout numbers. Fix: the Reno, NV warehouse team should recount it and update the sheet.
