# Inventory dashboard: product spec v2

**Owner:** product-manager agent · **For:** ui-designer agent · **Run date:** Dec 27, 2026
**Page:** `output/2026-12-27/dashboard.html`, built by `scripts/build_dashboard.py` with `scripts/theme/`
**Status:** Ready for design. I review the build against section 5 and write `design/pm-review.md`.

The glass look stays: dark hero theme, light theme, drifting orbs, Inter. This spec changes **what is shown, in
what order, and where every control sits**. The page should feel like a calm morning briefing with pictures,
not a spreadsheet.

---

## 0. What I saw on today's page (Dec 27, screenshots at 1440×900 and 375×812)

- The page is long: **7,276 px on desktop, 12,078 px on mobile** (about 15 phone screens). Most of the length is
  text-heavy findings cards and tables.
- Every section repeats the same figures three times: in the findings text, in the chart, then in a table.
- The hero is a long sentence followed by 5 number tiles and a 3-bullet data-quality card. That is 6 big numbers before
  any picture.
- Section headers carry "01 / 02 / 03" numbering and an "agent · Written findings" chip. Neither helps a decision.
- On mobile, the hero is **blank on first paint** until the scroll-reveal fires, and after reload the section pill
  "Dead stock" stays highlighted while the hero is on screen (scroll-spy bug).
- The hero headline and every findings card still show ₹ and Indian cities. These are stale findings; the analysts are
  rewriting them now in USD. Not a design issue, but the page must never show ₹ again (criterion A3).
- What works: the glass surfaces, the colour discipline, the days-left bar chart, the collapsible full tables.

---

## 1. Owner feedback → problems to solve

| # | What the owner said | The problem to solve |
|---|---|---|
| F1 | "This is in USA not in India so $ and US states" | **Locale trust.** Any ₹, lakh-style grouping (25,50,003), Indian city or DD-MM date breaks trust instantly. The page must read as a US business: `$`, `$57.8K`, `Dec 27, 2026`, US state codes, and the warehouses Newark, NJ · Dallas, TX · Reno, NV. And it should *show* US geography: a map of where customers buy. |
| F2 | "Too much quantitative data, use images or graphs" | **Cognitive load.** The owner has 30 seconds and the page asks them to read numbers. Each region must lead with a picture (map, ring, timeline, treemap, product thumbnails) and allow **at most one big number per tile**. Tables and long bullet lists move behind "View all" or "Analyst notes". |
| F3 | "Still not appealing; button placement everything should go through a PM's eyes" | **No clear path to action.** Today there is one real control (a table toggle) and nothing tells the owner what to *do*. The page needs a visible primary action per section, always in the same spot, and real things to do in a static page: copy purchase orders, copy a clearance list, tick off today's plan. Appeal comes from product imagery (illustrated product thumbnails), fewer words, and a strong top-to-bottom story. |
| F4 | "Change everything" | Licence to restructure. Every value visible today must still be reachable (designer rule), but most of it moves into Details. |

---

## 2. Page structure, top to bottom

Five regions plus a trust strip at the end. Section names in the UI use plain words:

| Tab label | Anchor | Replaces |
|---|---|---|
| Today | `#today` | Hero, KPI tiles, data-quality card |
| Order | `#order` | Low stock & reorder |
| Sales | `#sales` | Stock movement |
| Stuck cash | `#stuck` | Dead stock & inventory value |
| Run-outs | `#runouts` | Stockout forecast |
| (no tab) | `#data` | Data quality + footer |

**Target length with all details collapsed:** ≤ 4,800 px at 1440 wide, ≤ 8,500 px at 375 wide.

### Shared building blocks (used in several regions)

**B1. Product thumbnail.** A 40 px (mobile 36 px) rounded-square glass tile holding a line-art illustration of the
product type, filled with the item's colourway. Both come from the item `title` ("Trail Boot - Olive" → type
"Trail Boot", colourway "Olive"). One consistent line style for all.
- Product types in today's data (28): Socks 3-Pack, Cargo Shorts, Leather Sandal, Ceramic Mug, Cushion Cover,
  Water Bottle, Cap, Leather Belt, Wallet, Backpack, Beanie, Denim Jacket, Polo Shirt, Wool Sweater, Slide,
  Trail Boot, Scented Candle, Throw Blanket, Tote Bag, Sunglasses, Cotton Tee, Hoodie, Track Pants, Linen Shirt,
  Running Shoe, Canvas Sneaker, Loafer, Desk Organizer.
- Unknown type → fall back to a category icon (Apparel = hanger, Footwear = shoe, Accessories = bag, Home = house).
- Colourways: White, Black, Navy, Tan, Olive, Grey. Use a soft product fill per colourway; White gets a visible outline
  so it reads on light theme. Product colour is illustration, not data encoding, so it is allowed alongside the
  "status colours mean status only" rule. Never use red/amber/green as a product fill.
- A status badge (small dot + icon) can sit on the thumbnail's top-right corner: red "sold out / runs out first",
  amber "order now", green "PO arrives in time".

**B2. Item popover.** Tapping or clicking any thumbnail, map tile, treemap cell or timeline dot opens a small glass
popover (not a hover-only tooltip). Contents: thumbnail, item name, status chip, then 3–4 facts relevant to that
section (listed per region below). Closes on Esc, outside click or the × button. On desktop, hover may preview it.

**B3. Insight line.** Under each section title, one sentence: the analyst's `**Headline:**` from
`findings/<name>.md`, word for word, with a tiny byline "Reorder analyst" (no avatar card). If the findings file is
missing, use the fallback template given per section, built from metrics only.

**B4. Watch-out callout.** The analyst's "## Watch out" bullets (max 3, verbatim) in a slim amber-edged strip with a
⚠ icon and the label "Watch out". Placed at the bottom of the section, above "Analyst notes".

**B5. Analyst notes.** The analyst's "## What we see" bullets, verbatim, collapsed behind a quiet "Analyst notes" text
toggle at the bottom-left of the section. Closed by default.

**B6. Copy action.** Copies plain text to the clipboard and shows a toast at bottom-centre: "Copied · 5 purchase
orders, 14 lines, $57,820.80". If the Clipboard API fails (file:// or the hosted viewer may block it), open a modal
with the same text pre-selected in a read-only textarea and the hint "Press Ctrl+C / ⌘C". Copied text always starts
with "SAMPLE DATA" while `config.mode` is `sample`. Copied text uses exact cents; on-screen figures are rounded.

### Region 0: App bar (sticky, glass)

- **Left:** logo + "Inventory" + date "Dec 27, 2026" (click → top).
- **Centre (desktop ≥ 1024):** tabs Today · Order · Sales · Stuck cash · Run-outs, with scroll-spy highlight.
- **Right, in this order:** data-health chip ("3 data issues", amber ⚠; green ✓ "Data OK" when none), "Sample data"
  chip, light/dark toggle.
- **Mobile (< 768):** the tabs move to a **bottom tab bar** (5 icons + short labels, safe-area aware) so they are
  thumb-reachable. The top bar keeps logo + date on the left; on the right a compact "Sample" chip, a data-health dot
  (amber dot + "3"), and the theme toggle. No second row of pills at the top.
- Under the date, in small text: "Runs daily at 12:01 PM ET" (from `config.schedule_local_time` and `config.timezone`;
  see Data requests D3).

### Region 1: Today (hero) `#today`

**Question:** Is anything on fire, and what do I do first?

**Layout, desktop 1440×900** (everything below fits above the fold):
- **Left (8/12 columns):**
  - Eyebrow: "Today · Sunday, Dec 27"
  - **Headline** (built from `forecast.at_risk`, ≤ 12 words, 44–52 px):
    - if any item has `on_hand == 0`: "**{sold_out} items are sold out; {in_7_days − sold_out} more run out this week.**"
      Today: *"3 items are sold out; 4 more run out this week."*
    - else if `stockouts_within_7d > 0`: "{n} items run out this week."
    - else: "Nothing runs out this week."
    - (`in_7_days` = `summary.stockouts_within_7d` = 7, which includes the 3 sold out.)
  - **Subline** (≤ 16 words): "{revenue_at_risk_30d} in sales at risk over 30 days. Today's orders: {n} items, {total_order_cost}."
    Today: *"$77.7K in sales at risk over 30 days. Today's orders: 14 items, $57.8K."*
  - **Buttons**, left-aligned under the subline:
    **[Review today's orders · $57.8K]** (primary, filled, the only filled button in the hero) and
    "What runs out next →" (quiet text button).
- **Right (4/12 columns): "On fire" card.**
  - Row 1, label "Sold out now": thumbnails of the 3 items with `days_left == 0` (Beanie - White, Polo Shirt - White,
    Cushion Cover - Tan), red badge, name under each (2-line clamp).
  - Row 2, label "Out within 7 days": the other 4 (Backpack - Olive, Desk Organizer - Grey, Beanie - Black,
    Denim Jacket - Olive), each with a chip "Jan 1" (stockout date, US short format).
  - Popover facts: on hand, days left, runs out (date), revenue at risk, open PO ETA or "No PO".
  - Footer of card, bottom-left: "See all 29 run-outs" quiet link → `#runouts`.
- **Below, full width: 4 vital tiles** in one row (bento, equal width). Each tile = a label, **one** big number, one
  visual, one 1-line note. The whole tile is a link to its section (subtle → on hover/focus).

| Tile | Big number | Visual | Note | Links to |
|---|---|---|---|---|
| Stock health | **14** "to order" (in the ring centre) | Donut ring of 45 tracked items: 11 critical (red), 3 low (amber), 31 OK (green); legend with icons | "11 can't be restocked in time" | `#order` |
| Sales, last 30 days | **$407.7K** | 90-day daily revenue sparkline (`daily_revenue_90d`), last 30 days emphasised | "▲ 7% vs previous 30 days" | `#sales` |
| Cash on shelves | **$310.1K** | Two-part bar: moving $119.0K vs tied up $191.1K | "62% is overstock, slow or dead" | `#stuck` |
| Sales at risk | **$77.7K** | Three stepped bars: 7 → 15 → 29 items running out within 7 / 14 / 30 days | "Open orders save 6 of 29" | `#runouts` |

Note the label fix: today's tile says "Cash stuck in slow & dead stock" but the figure includes overstock. The new label
"tied up = overstock, slow or dead" is correct.

**Mobile 375×812:** headline (3 lines, 30–32 px) → subline → "On fire" strip as one horizontally scrollable row of 7
thumbnails (sold-out first, a divider, then the 4 with dates) → primary button **full-width**. All of that must sit
above the bottom tab bar on first load. Vital tiles follow in a 2×2 grid (ring and sparkline shrink, one number each).

**Details:** none in the hero. No data-quality bullets here any more (moved to the app bar chip and Region 6).

**Motion:** the hero renders immediately with no scroll-reveal (fixes the blank first paint). The ring draws, the
sparkline draws, numbers count up once.

### Region 2: Today's plan (part of the "Today" tab, directly under the hero)

**Question:** What exactly do I do today, and what have I done?

- **Visual:** a checklist grouped into 4 small columns (desktop) or stacked groups (mobile): Order, Sales, Stuck cash,
  Run-outs. Each group has its section icon and label. Each item is one "## Do today" line from that analyst's findings,
  **verbatim**, with a checkbox. A progress ring in the header: "0 of 10 done" (count = number of Do-today items).
- Ticks persist per run date in `localStorage` (try/catch; works without it). Ticked items dim and strike through.
- **Primary action (section header, top-right):** **[Copy plan]** → copies the checklist as plain text
  (`☐ / ☑` per line, grouped by area, with the date). Mobile: full-width at the bottom of the card.
- **Secondary:** each group has a quiet "Go to Order →" link at its bottom-left.
- If a findings file is missing, its group shows "Plan not written yet" in muted text (no fake items).

### Region 3: Order `#order` (low stock & reorder)

**Question:** Who do I order from today, and how urgent is it?

- **Insight line (B3):** reorder headline. Fallback: "{critical} items can't be restocked in time; order {total} today."
- **Primary action (section header, top-right):** **[Copy all purchase orders]**. Copies one block per supplier:
  ```
  SAMPLE DATA · Purchase orders · Dec 27, 2026 · Demo Store (US)

  Hearth & Home Traders · 4 lines · 840 units · $17,312.70
    HOM-xxxx  Desk Organizer - Grey      500 units   $9,395.00
    ...
  ...
  Total: 5 suppliers · 14 lines · 2,620 units · $57,820.80
  ```
  Mobile: full-width at the bottom of the section.
- **Visual A: supplier cards** (the centrepiece; replaces the supplier table). One glass card per entry in
  `purchase_orders_by_supplier`, in metrics order. Desktop: 3 + 2 grid (or 5 across at ≥ 1280 if it fits); mobile:
  horizontal snap-scroll carousel with the next card peeking.
  Each card:
  - Supplier initials avatar + name.
  - Order value, one big number ("$17.3K"), and a thin bar showing its share of today's $57.8K total.
  - Stack of its items' thumbnails (max 4, then "+n"), each with its status badge.
  - Chips: "4 critical" (red, icon) if any; "Arrives in ~15 days" (= max `lead_time_days` of its lines, labelled
    "if sent today").
  - Card actions (max 2): "Copy" quiet button at the card's top-right (copies just that supplier's PO);
    "Show 4 items" quiet toggle at bottom-left that expands the lines inside the card
    (thumbnail · name · status chip · order qty · cost).
- **Visual B: "Will it arrive in time?"** (evolves today's days-left chart). One row per item, most urgent first:
  thumbnail · name · status chip · a 0–30 day track where a **solid bar = days of stock left** and a **hollow marker =
  delivery time** (`lead_time_days`). When the bar ends before the marker, the gap between them is hatched red and
  labelled "~{lead − cover} days sold out" (e.g. Denim Jacket - Olive: 5.9 days left, 21-day lead → ~15 days sold out).
  Show the **6 most urgent** rows; "View all 14 items" quiet toggle at bottom-left reveals the rest, then the full table.
  Legend under the chart with icon + label for critical / low.
  Popover facts: on hand by warehouse (Newark, NJ / Dallas, TX / Reno, NV), sold per day, days left, lead time,
  open PO, order qty and cost.
- **Details (collapsed):** the full 11-column reorder table (as today, US formats), opened by "View all 14 items".
- **Watch out (B4)** and **Analyst notes (B5)** at the bottom.

### Region 4: Sales `#sales` (stock movement)

**Question:** Is the business healthy, and where and what does it sell?

- **Insight line (B3):** movement headline. Fallback: "Sales are {up/down} {x}% on the previous 30 days."
- **Primary action:** none, by design. This section is a health check; a filled button with no real job is noise.
  This is the one documented exception to "one primary action per section".
- **Visual A: US sales map** (largest visual on the page, ~60% width on desktop, full width on mobile).
  Tile-grid map of the 50 states + DC (equal-size hex or square tiles in standard tile-grid positions), revenue last
  30 days from `movement.by_state_30d`, single-hue sequential blue scale (5 steps), state code on every tile.
  - **Top 3 labelled on the map** with value: CA $50.0K, TX $33.4K, FL $30.1K.
  - **Warehouse pins** on NJ, TX and NV (pin icon + city), with units shipped from `by_warehouse_units_30d`
    (Newark, NJ 3,607 · Dallas, TX 2,244 · Reno, NV 1,962) in the pin's popover and in the legend.
  - **ND** has no entry in `by_state_30d`: draw its tile hatched/empty with the popover text "No sales in 30 days".
  - Tap a tile → popover: state name, revenue, units, share of total.
  - Caption under the map: "CA, TX and FL bring 28% of sales." (top-3 revenue ÷ sum of all states, computed).
- **Visual B: sales trend** (beside the map on desktop, under it on mobile): 90-day **daily revenue** area chart
  (switch from units; the owner thinks in dollars), last 30 days shaded, crosshair shows date + revenue + units.
  Above it, two compact stat chips (not tiles): "Last 7 days: 1,870 units ▲1%" and "30 days: $407.7K ▲7%".
- **Visual C: categories.** 4 small cards in a row (2×2 on mobile): category icon, revenue 30d (one number),
  ▲/▼ % change chip, and a thin share-of-revenue bar. Footwear $145.8K ▲6% · Accessories $106.2K ▲13% ·
  Apparel $98.6K ▲2% · Home $57.0K ▲7%.
- **Visual D: stock in vs out** (small card): two horizontal bars, received 4,910 vs shipped 7,813 units (30 days),
  caption "Shipped 1.6× what came in." (ratio computed).
- **Visual E: movers.** Two side-by-side lists, "Rising" and "Falling": the top 3 of `top_risers` / `top_fallers`
  as thumbnail · name · ▲80% / ▼21% chip (30 days vs previous 30). "View all products" quiet toggle at bottom-left
  expands all 5 of each plus the full per-SKU table (52 rows; ABC class shown there as "Sales rank A/B/C").
- **Details (collapsed):** per-SKU table, risers/fallers tables, units by warehouse, ABC counts (A 21 · B 12 · C 19).
- **Watch out (B4)** and **Analyst notes (B5)**.

### Region 5: Stuck cash `#stuck` (dead stock & inventory value)

**Question:** Where is cash sitting still, and what should I discount?

- **Insight line (B3):** deadstock headline. Fallback: "{stuck} of {total} is tied up in overstock, slow or dead stock."
- **Primary action (section header, top-right):** **[Copy clearance list]**. Copies the 14 items as
  type · item · units on hand · value at cost · suggested action (the `action` field, verbatim), largest value first.
- **Visual A: treemap of tied-up cash** (one rectangle per item, area = `value_at_cost`), split into two labelled groups
  so the message isn't confusing (93% of stock *sold* in the last 30 days, yet 62% is "stuck"):
  - "Too much stock (still selling)": the 7 overstock items, $167.9K. Trail Boot - Olive ($66.8K) dominates.
  - "Not selling": 6 slow + 1 dead, $23.2K.
  - Each cell: thumbnail + name + value when big enough; small cells show only the thumbnail. Type shown with icon +
    label ("Overstock", "Slow", "Dead"). Dead = red; slow = amber; overstock = a neutral or blue tone (it is not an
    emergency), and every cell also carries its icon/label.
  - Popover facts: units on hand, value at cost, days of stock (overstock) or days since last sale (slow/dead),
    supplier, suggested action.
- **Visual B: where it sits** (small card): two compact donuts side by side: value by category
  (Footwear $118.9K, Accessories $85.7K, Apparel $67.4K, Home $38.1K) and value by warehouse
  (Reno, NV $118.8K, Dallas, TX $112.3K, Newark, NJ $78.9K). Labels outside, legend with values.
- **Details (collapsed, "View all 14 items" bottom-left):** the stuck-stock table; the ageing breakdown
  (0–30 days $286.9K · 31–60 $0 · 61–90 $21.7K · 90+ $1.5K) as today's segmented bar inside Details.
- **Watch out (B4)** and **Analyst notes (B5)**.

### Region 6: Run-outs `#runouts` (stockout forecast)

**Question:** What runs out next, and what will it cost?

- **Insight line (B3):** forecast headline. Fallback: "{n7} items run out within 7 days; {risk} in sales at risk."
- **Primary action (section header, top-right):** **[Copy rush list]**. Rush list = `at_risk` items with
  `days_left ≤ 7` and `po_arrives_in_time == false` (today: 7 items), as item · supplier · days left · runs out ·
  lead time · revenue at risk, so the owner can ask suppliers to air-freight.
- **Visual A: 30-day run-out timeline.** A horizontal calendar strip from Dec 27 to Jan 26 with week ticks
  ("Dec 27", "Jan 3", "Jan 10", "Jan 17", "Jan 24") and a "Today" marker. Each of the 29 at-risk items is a thumbnail
  dot placed on its `stockout_date`, stacked when dates collide. Status ring around each dot:
  red = runs out before any order can arrive (`days_left < lead_time_days`, no PO in time);
  amber = order now, still time; green = open PO arrives in time. For items with an open PO, a small truck icon on
  `open_po_eta` joined to the dot by a thin line (green if in time, red if late: Cushion Cover - Tan Jan 3,
  Slide - Tan Jan 10).
  Mobile: the strip becomes vertical (dates down the left, thumbnails stacked to the right), one week per group.
  Popover facts: runs out (date), days left, forecast per day, trend vs 30 days ("selling 11% faster"), open PO ETA,
  revenue at risk.
- **Visual B: biggest sales at risk.** Top 5 items by `revenue_at_risk_30d` as thumbnail + name + bar + "$14.5K":
  Denim Jacket - Olive $14.5K, Desk Organizer - Grey $10.7K, Beanie - Black $10.0K, Polo Shirt - Navy $6.3K,
  Beanie - White $5.3K.
- **Details (collapsed, "View all 29 items" bottom-left):** the full at-risk table (US dates: "Jan 3, 2027").
- **Watch out (B4)** and **Analyst notes (B5)**.

### Region 7: Data health & sources `#data` (trust strip, no tab)

**Question:** Can I trust today's numbers?

- Status chip from `findings/data_quality.md` `**Status:**` (today: ⚠ "Warning").
- Each issue from that file as a small card: a short title (the SKU + warehouse if any), the text verbatim, and the
  "Fix:" owner highlighted as "Who fixes it". Today: 3 cards (APP-0004 price mismatch, GIFT-0001 missing from ERP,
  APP-0008 at Reno, NV count 12 days old).
- One line: "5 sources · 52 items · history Sep 28 – Dec 27, 2026" and "Sample data: figures are generated, not real."
- "Sources & method" quiet toggle at bottom-left: source file names and the forecast formula
  (60% × last-14-day + 40% × last-30-day average daily sales).
- The app-bar data-health chip scrolls here.

---

## 3. Button & control inventory

Every interactive element on the page. **Primary** = filled accent button; there is at most one per section, always at
the section header's top-right on desktop and full-width at the bottom of the section on mobile.

| # | Label | Region | Placement (desktop / mobile) | What it does | Priority |
|---|---|---|---|---|---|
| 1 | Logo + "Inventory" + date | App bar | Top-left / top-left | Scrolls to top | Secondary |
| 2 | Today · Order · Sales · Stuck cash · Run-outs | App bar | Top-centre tabs / bottom tab bar | Jump to section; scroll-spy highlights the section in view | Secondary (nav) |
| 3 | "3 data issues" chip | App bar | Top-right, 1st / top-right amber dot + count | Scrolls to `#data` | Secondary |
| 4 | "Sample data" chip | App bar | Top-right, 2nd / top-right "Sample" | Tap/click shows a small popover: "Figures are generated sample data, not real." | Secondary |
| 5 | Theme toggle (sun/moon) | App bar | Top-right, last / top-right, last | Switches light/dark, remembered | Secondary |
| 6 | **Review today's orders · $57.8K** | Today | Under the subline, left-aligned / full-width under the "On fire" strip | Scrolls to `#order` and focuses the first supplier card | **Primary** |
| 7 | What runs out next → | Today | Right of #6 / text link under #6 | Scrolls to `#runouts` | Secondary |
| 8 | Product thumbnails (7) | Today, "On fire" card | In card / scroll row | Opens item popover | Secondary |
| 9 | See all 29 run-outs | Today, "On fire" card | Card bottom-left | Scrolls to `#runouts` | Secondary |
| 10 | Vital tiles (4) | Today | Tile is the link / same | Scrolls to the tile's section | Secondary |
| 11 | Checkboxes (one per to-do) | Plan | Left of each item | Ticks item; saved per run date | Secondary |
| 12 | **Copy plan** | Plan | Section header top-right / full-width at card bottom | Copies the checklist (B6) | **Primary** |
| 13 | Go to {section} → (4) | Plan | Bottom-left of each group | Scrolls to that section | Secondary |
| 14 | **Copy all purchase orders** | Order | Section header top-right / full-width at section bottom | Copies all 5 POs (B6) | **Primary** |
| 15 | Copy (per supplier) | Order, supplier card | Card top-right / same | Copies that supplier's PO | Secondary |
| 16 | Show {n} items | Order, supplier card | Card bottom-left / same | Expands/collapses the card's lines | Secondary |
| 17 | Chart rows / thumbnails | Order, "Will it arrive in time?" | In chart | Opens item popover | Secondary |
| 18 | View all 14 items | Order | Chart card bottom-left | Shows remaining rows + full table | Secondary |
| 19 | State tiles + warehouse pins | Sales, map | In map | Opens state / warehouse popover | Secondary |
| 20 | Trend chart crosshair | Sales | In chart (hover, tap, drag) | Shows date, revenue, units | Secondary |
| 21 | Mover thumbnails | Sales | In lists | Opens item popover | Secondary |
| 22 | View all products | Sales, movers card | Card bottom-left | Expands full movers + per-SKU table | Secondary |
| 23 | **Copy clearance list** | Stuck cash | Section header top-right / full-width at section bottom | Copies the 14 stuck items (B6) | **Primary** |
| 24 | Treemap cells | Stuck cash | In treemap | Opens item popover | Secondary |
| 25 | View all 14 items | Stuck cash | Treemap card bottom-left | Opens table + ageing breakdown | Secondary |
| 26 | **Copy rush list** | Run-outs | Section header top-right / full-width at section bottom | Copies the 7 rush items (B6) | **Primary** |
| 27 | Timeline dots + truck icons | Run-outs | In timeline | Opens item popover | Secondary |
| 28 | View all 29 items | Run-outs | Timeline card bottom-left | Opens the full at-risk table | Secondary |
| 29 | Analyst notes (×4) | Order, Sales, Stuck cash, Run-outs | Section bottom-left / same | Expands "What we see" bullets | Secondary |
| 30 | Sources & method | Data health | Card bottom-left | Expands source list + formula | Secondary |
| 31 | Popover × / Esc / outside click | Global | Popover top-right | Closes popover | Secondary |
| 32 | Copy fallback modal: "Done" | Global | Modal bottom-right / full-width | Closes the manual-copy modal | Secondary |

Rules the designer must keep:
- Primary buttons share one style (filled accent, icon on the left: clipboard for copy, arrow for navigate), 44 px
  min height, same position in every section header.
- "View all …" and "Analyst notes" are always quiet text toggles at the **bottom-left** of their card, with a chevron
  that rotates when open.
- Status chips always sit **right after the item name**, never in a separate column on cards.
- No card shows more than 2 visible buttons. Thumbnails, tiles and chart marks don't count as buttons.
- All controls are keyboard reachable with a visible focus ring; every popover trigger is a `button`.

---

## 4. Cut list

| What goes | Where it goes / why |
|---|---|
| Findings cards as text walls beside every chart | Headline becomes the insight line; "Do today" goes into Today's plan; "Watch out" becomes a slim callout; "What we see" goes behind "Analyst notes". The owner reads 1 sentence per section, not 12 bullets. |
| Agent avatar chips and "Written findings" tags | Replaced by a tiny byline under the insight line. |
| Section numbers "01–04" | Cut; they add nothing. |
| Data-quality card inside the hero | Moved to the app-bar chip + Region 7. The hero is for decisions. |
| Duplicate "Sample data · not real figures" note in the hero | Cut; the sticky app-bar chip is always visible, plus Region 7. |
| "Demo Store (US) · Sunday… · generated automatically" line | Replaced by the eyebrow date and "Runs daily at 12:01 PM ET" in the app bar. |
| Feature KPI tile "Items to reorder today" with split bar | Replaced by the "Stock health" ring tile + the "On fire" thumbnails. |
| Purchase-orders-by-supplier table | Replaced by supplier cards. |
| Units-per-day line chart | Replaced by a daily revenue chart (units shown in the crosshair). |
| "Stock in vs out" and "ABC classes" mini stats | In-vs-out becomes a small visual card; ABC moves into Details and the product table as "Sales rank". "ABC" is jargon. |
| Units-by-warehouse bar chart | Becomes warehouse pins on the US map. |
| Revenue-by-category bar chart | Becomes 4 category cards with icons. |
| Risers / fallers tables | Become thumbnail lists (top 3 each); full tables in Details. |
| Ageing segmented bar | Moved into Details; it contradicts the "stuck" message at a glance (93% sold recently). |
| Inventory-value-by-category bar chart | Becomes a small donut next to a warehouse donut. |
| Stuck-stock table shown open | Behind "View all 14 items". |
| Footer paragraph | Becomes Region 7, "Sources & method". |
| Scroll-reveal on the hero | Cut; the hero must paint instantly. Reveal stays for sections below. |

---

## 5. Acceptance criteria (I review against these)

**A. Locale & trust**
- [ ] A1. Every money value uses `$`; on screen rounded ($57.8K, $1.5K, $820), exact cents only in tables and copied text.
- [ ] A2. Every date is US format: "Dec 27, 2026" on first mention, "Jan 3" in charts, never ISO (2026-12-27) on screen except in the page `<title>`.
- [ ] A3. No ₹, no lakh grouping (25,50,003), no Indian city appears anywhere on the page or in copied text.
- [ ] A4. Warehouses appear as "Newark, NJ", "Dallas, TX", "Reno, NV"; states as 2-letter codes on the map and full names in popovers.
- [ ] A5. "Sample data" is visible at all times (sticky app bar) and copied text starts with "SAMPLE DATA".
- [ ] A6. Data-health status is visible in the app bar at all widths and leads to Region 7.

**B. Show, don't tell**
- [ ] B1. No section shows a table before a visual; no table is open on load.
- [ ] B2. Every tile and card shows at most **one** big number.
- [ ] B3. Product thumbnails appear in the hero, Order, Sales movers, Stuck cash treemap and Run-outs timeline; all 28 product types have a drawn icon in one consistent style; White items are visible on light theme.
- [ ] B4. The US map shows all 50 states + DC, the top 3 labelled with values, 3 warehouse pins, and ND drawn as "no sales".
- [ ] B5. Each section's insight line is the analyst's headline verbatim (or the stated fallback), ≤ 1 line on desktop where possible.
- [ ] B6. Status colours appear only for status and always with an icon + label.

**C. Hero**
- [ ] C1. At **1440×900**, without scrolling: headline, subline, primary button, the "On fire" card with 7 thumbnails, and all 4 vital tiles are fully visible.
- [ ] C2. At **375×812**, without scrolling: headline, subline, the "On fire" row and the full-width primary button are visible above the bottom tab bar.
- [ ] C3. The hero is visible on first paint (no blank screen while waiting for scroll-reveal).
- [ ] C4. Headline ≤ 12 words and built from the template in Region 1.

**D. Actions & placement**
- [ ] D1. Exactly one filled primary button per section that has one (Today, Plan, Order, Stuck cash, Run-outs); none in Sales.
- [ ] D2. On desktop every section primary sits at the top-right of its section header; on mobile it is full-width at the bottom of its section.
- [ ] D3. Every "View all …", "Show n items", "Analyst notes" and "Sources & method" toggle sits bottom-left of its card.
- [ ] D4. Each copy button copies the specified text and shows a toast; when the clipboard is blocked, the fallback modal appears with the text pre-selected.
- [ ] D5. Today's plan ticks survive a reload; the progress ring updates.
- [ ] D6. Every popover opens on tap/click and keyboard (Enter/Space), closes on Esc and outside click; no key fact is hover-only.
- [ ] D7. Scroll-spy highlights the correct tab, including "Today" at the top after a reload.
- [ ] D8. No card has more than 2 visible buttons.

**E. Layout & quality**
- [ ] E1. Page height with details collapsed: ≤ 4,800 px at 1440 wide, ≤ 8,500 px at 375 wide.
- [ ] E2. Nothing scrolls sideways at 360–1440 px except tables, the supplier carousel and the "On fire" row (intended).
- [ ] E3. Light and dark both pass WCAG AA for text on glass; map tiles and treemap labels stay readable in both.
- [ ] E4. No console errors; no overlapping labels; nothing clipped at 375 px.
- [ ] E5. All motion off under `prefers-reduced-motion: reduce`.
- [ ] E6. Every value on today's page is still reachable (on screen, in a popover with a tap path, or in Details).

---

## 6. Data requests

Everything in this spec uses fields that exist today in `output/2026-12-27/metrics/*.json`, `findings/*.md` or
`config.json`, with simple arithmetic (shares, ratios, top-N, `title` split into type and colourway). These would make
the page better; until they exist, build without them and **don't invent values**:

| # | Need | Why | Owner | Until then |
|---|---|---|---|---|
| D1 | Last-30-day daily units per SKU in `movement.json` `per_sku` (it exists in `data/unified/inventory_snapshot.json` but not in metrics) | Tiny sparkline in each item popover | movement analyst / `scripts/analysis/movement.py` | No per-item sparkline; show "7-day vs previous 7-day" chip instead |
| D2 | Confirm ND: no orders in 30 days, or missing data? `by_state_30d` has 50 keys (49 states + DC) | The owner was told "customers in all 50 states + DC" | movement analyst | Draw ND as "No sales in 30 days" |
| D3 | Actual run timestamp (e.g. `generated_at`) in each metrics file | "Updated 12:01 PM ET" is stronger trust than "Runs daily at 12:01 PM ET" | collector / pipeline | Show the schedule from `config.json` |
| D4 | Why 45 items are tracked in reorder/forecast but the catalog has 52 | The stock-health ring says "45 tracked"; the owner will ask about the other 7 | reorder analyst | Ring label "45 items with recent sales" only if confirmed; otherwise "45 tracked items" |
| D5 | Supplier contact (email / account no.) | Copied POs ready to paste into an email | ERP / collector | PO text has supplier name only |
| D6 | Real product photos | Real thumbnails instead of illustrations | Shopify collector (`image` URL) | Inline SVG illustrations (a self-contained page can't load remote images anyway; would need base64 embedding) |

---

### Engineering answers to the data requests (added after the spec; all numbers unchanged)
- **D1 done:** `movement.json` → `per_sku[].daily_units_30d` (30 daily unit counts, oldest first). Build the item sparklines.
- **D2 confirmed:** ND had 2 orders in the quarter and **0 in the last 30 days**. That's real, not missing data. Draw "No sales in 30 days".
- **D3 done:** every metrics file now has `generated_at` (ISO timestamp with offset). Show "Updated Dec 27, 6:56 PM" from it.
- **D4 confirmed:** the 7 untracked items had **no sales in the last 30 days**, so they can't have a demand-based reorder or forecast.
  They appear in the dead/slow stock report instead. Label the ring "45 items selling now".
- **D5 done:** `reorder.json` → `purchase_orders_by_supplier[]` now has `email` and `phone` (sample contacts on reserved
  `.example` domains and 555 numbers). Include them in copied PO text.
- **D6 stays:** use inline SVG product illustrations.

## 7. Notes for the designer

- Build exactly this structure and control placement; put disagreements in your changelog and I'll weigh them in review.
- Keep the Glass system, and use extra polish where it earns its place: the map tiles filling in, thumbnails
  popping into the timeline, the ring drawing. One animation per visual, ≤ 900 ms, transform/opacity only.
- Don't hard-code today's numbers. Every figure, top-N and caption in this spec must be computed from the metrics
  so the page stays right tomorrow at 12:01 PM.
- The findings are being rewritten now ("# Title / **Headline:** / ## What we see / ## Do today / ## Watch out").
  Parse those four parts; `data_quality.md` uses `**Status:**` and `## Issues`.

---

## Revisions (after review of build v2, Dec 27, 2026; see `design/pm-review.md`)
- **E1:** desktop target revised to **≤ 5,400 px** at 1440 (was 4,800). Mobile stays ≤ 8,500 px. Each section keeps one lead
  visual and at most one support visual; repeats move into Details.
- **A1:** popovers are on-screen too: money is rounded there ($50.0K). Exact cents only in tables and copied text.
- **D2 (mobile):** a section's primary button is full-width and sits directly after the section's last visual card, before
  Watch out and Analyst notes.
- **Region 1 eyebrow:** "Daily inventory report · {Weekday}, {Mon D}".
- **D7:** when `#data` is in view, no tab is highlighted; the data-health chip shows the active state. There is no Data tab.
- **Region 4:** the 4 category cards become one category bar in the Daily sales card (units-based change shown in its popover);
  "Stock in vs out" moves to Details. **Region 5:** the donuts move to Details as bar lists. **Region 6:** "Biggest sales at risk"
  and the open-PO lanes move to Details.
- **B2 (popovers):** at most 4 facts plus the sparkline.
