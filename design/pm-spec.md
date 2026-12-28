# Inventory dashboard: product spec v3 ("Shipping label")

**Owner:** product-manager agent · **For:** ui-designer (and animator) · **Run date:** Dec 27, 2026
**Page:** `output/2026-12-27/dashboard.html`, built by `scripts/build_dashboard.py` with `scripts/theme/`
**Look:** `DESIGN.md` (project root) is the style law. This spec says **what each region is, as which physical object,
and where every control sits**. If this spec and DESIGN.md disagree on a token or component, DESIGN.md wins, except
the accessibility rulings in section 7.
**Previous:** v2 is in `design/pm-spec.v2.md`. Its data rules, copy formats, popover facts and fallbacks still hold
unless this file changes them. I review the build against section 6 and write `design/pm-review.md`.

---

## 0. What changes from v2, in one screen

1. **The glass look is gone.** No navy, no orbs, no blur, no Inter, no blue accent. The page is paper, ink and one
   orange, built from shipping labels, packing slips, stamps, tape and kraft boxes (DESIGN.md).
2. **One orange button per screen**, measured on the viewport, not "per section". Primaries move from the section
   header to **the bottom-right of the section's lead visual** (where the totals are read), "Copy plan" becomes an
   outline button, and **Run-outs moves up to sit after Order** so two orange buttons can never share a viewport.
3. **No region is a row of identical cards.** Each region is a different object: the hero is one big shipping label,
   the vitals are one tear-off ticket, the plan is a clipboard, suppliers are a label stack, the delivery check is a
   packing slip, run-outs are a calendar strip, sales is a tile map plus a till receipt, stuck cash is boxes on a
   pallet, data health is a QC inspection slip.
4. **Status speaks in stamps** with fixed words (section 2.3). Big rotated stamps are rare (about 1 to 3 per screen);
   item-level status uses the flat "stamp chip".
5. **Rule 18 is an acceptance test:** opening one expandable never changes a sibling's height.

---

## 1. Owner feedback → problems to solve

| # | What the owner said | The problem to solve |
|---|---|---|
| F1–F4 | (v2) US locale; too many numbers; button placement; change everything | Still in force. All v2 locale, show-don't-tell and action rules carry over unchanged. |
| F5 | "I don't want the regular AI backdrop template." | **The page looks generic.** Dark navy glass with drifting glow orbs reads as a template that could be about anything. The look must come from the subject (a warehouse: labels, slips, stamps, boxes), so it can't be mistaken for a template. Every glass card, orb, blur and gradient goes. |
| F6 | "Clicking 'Show N items' on one supplier card made all the cards to its right grow." | **Opening one thing moved others.** The grid stretched siblings (`align-items:stretch`), so closed cards looked open and the owner lost track of what they had opened. Fixed in code; it's now polish rule 18 and acceptance test D9 for every grid that holds expandables. |

---

## 2. Global rules for v3

### 2.1 Page order, tabs and section tags

| Order | Tab label | Anchor | Section tag (mono, above the Archivo headline) | Object |
|---|---|---|---|---|
| Hero | Today | `#today` | none (the cover label's header strip does this job) | Cover shipping label + kraft box stack + tear-off ticket |
| 1 | (Today) | `#plan` | `00 / TODAY'S PLAN` | Clipboard checklist |
| 2 | Order | `#order` | `01 / ORDER` | Label stack + packing slip |
| 3 | Run-outs | `#runouts` | `02 / RUN-OUTS` | Calendar strip |
| 4 | Sales | `#sales` | `03 / SALES` | Tile map + till receipt |
| 5 | Stuck cash | `#stuck` | `04 / STUCK CASH` | Boxes on a pallet |
| 6 | (no tab) | `#data` | `05 / DATA CHECK` | QC inspection slip + footer |

**Why Run-outs moved up:** the owner's questions are "what's on fire?" then "what do I do?" then "is the business
healthy?". Order and Run-outs are both "on fire", so they sit together. It also puts Sales (no orange button) between the
Run-outs and Stuck-cash buttons, which is what makes the one-orange-per-screen rule hold (2.2). Tab order, plan group
order, section tags and `aria` order all follow this table.

**Section header (every section, same shape):** mono tag (`01 / ORDER`, 12px, `--ink-2`) → Archivo headline =
the analyst's `**Headline:**` **verbatim** (30px desktop / 22px mobile, `wdth 80`, `wght 800`, no quote marks) →
mono byline `— REORDER ANALYST` (12px/600). Fallback headlines are v2's per-section templates. The header has no
buttons and no icons. Headline max width 9 columns.

### 2.2 Buttons: one orange per screen

- **Primary** (solid `--orange`, ink text, ink border, sticker shadow, press = shadow 0 + translate 2px 2px).
  Exactly four on the page: `cta-orders` (hero), `po-copy-all` (Order), `rush-copy` (Run-outs), `clear-copy`
  (Stuck cash). Sales and Data have **none by design**: Sales is a health check and Data is a trust strip, and a filled
  button with no real job there is noise.
- **Placement, same everywhere:** a primary sits **at the bottom-right of its section's lead visual**, on that visual's
  "total" line, where the eye lands after reading the totals. Mobile (< 768): full width, 48px tall, directly under the
  lead visual, before Watch out and Analyst notes. (Hero exception: under the subline, see 3.1.)
- **Spacing guarantee:** with the page order above and the height budgets in 2.6, any two primaries are ≥ 1,100px apart
  on desktop and ≥ 1,300px apart on mobile, so no viewport at 1440×900 or 375×812 ever shows two orange buttons. The
  designer measures this (criterion D1).
- **Secondary** (transparent, 1.5px ink border, same shape): "Copy plan", the modal's "Done".
- **Quiet** (mono 13px/500, ▸ rotates 90° on open, no border, underline on hover): every "Show n items", "View all…",
  "Analyst notes", "2 more", "Full details", "Sources & method", "Go to … ▸", "What runs out next ▸", per-supplier "Copy PO".
- Toggles always sit **bottom-left** of their object. Max **2 visible buttons per object** (tap targets such as
  thumbnails, tiles, cells and dots don't count).
- Nothing else on the page is orange-filled. Orange also appears, unclickable, only as: the hero barcode's scan line,
  the tape stripe on the box art, the "TODAY" column on the calendar strip, the top-3 map tiles, the checkbox tick and
  the one highlight behind "$57.8K" in the hero subline. Never as status, never as text colour (it fails contrast).

### 2.3 Stamps: the status vocabulary

Two sizes, the same words and the same colour rule:
- **Stamp** (DESIGN.md: mono 12–13px/600, 2px double border, radius 3px, rotated −3° to −5°, alternating, "thunk" in):
  headline-level status only. **Budget: ≤ 3 stamps in any viewport** (app-bar stamps excluded).
- **Stamp chip** (same word, mono 12px/600, single 1.5px border in the status colour, not rotated, no animation):
  sits **right after the item name** in rows, expanded lines, popovers and tables.

| Word (exact) | Colour | Rule | Where it appears as a big stamp |
|---|---|---|---|
| `SOLD OUT` | critical | `on_hand == 0` | Hero contents, across the 3-item group |
| `RUNS OUT THIS WEEK` | critical | `0 < days_left ≤ 7` | Hero contents, across the 4-item group |
| `RUNS OUT TODAY` / `RUNS OUT TOMORROW` / `RUNS OUT IN {n} DAYS` | critical | item level, from `stockout_date` vs run date | chip only |
| `SEND FIRST` | critical | the supplier with critical lines and the longest max `lead_time_days` (today: Pacific Imports LLC, 24 days) | Order label stack, on that one label |
| `~{gap} DAYS SHORT` | critical | reorder row where `days_of_cover < lead_time_days`; gap = lead − cover, rounded | chip in the packing slip |
| `REORDER SOON` | warning | reorder `status == REORDER` | chip only |
| `ARRIVES IN TIME` | good | cover ≥ lead, or open PO with `po_arrives_in_time` | chip only |
| `PO LATE` | critical | open PO with `po_arrives_in_time == false` (Cushion Cover - Tan, Slide - Tan) | Run-outs calendar, at the truck mark (2 stamps) |
| `OVERSTOCK` | ink (neutral, not an emergency) | deadstock overstock list | Stuck cash, over the "Too much stock" group |
| `SLOW · NO SALE IN 60+ DAYS` | warning | slow list; "60+" = floor of the group's min days to the 10 | Stuck cash, over the slow cells |
| `DEAD` + chip `NO SALE ON RECORD` or `NO SALE IN {d} DAYS` | critical | dead list; Trail Boot - White has no sale date | Stuck cash, on the dead cell |
| `WARNING · 3 ISSUES` / `ALL CHECKS OK` | warning / good | `data_quality.md` `**Status:**` + issue count | chip only (app bar and the head of the QC slip; review v3: a big stamp here made 4 in one viewport next to Stuck cash) |
| `SAMPLE DATA` | ink | `config.mode == sample` | App bar (always) |

Every stamp and chip carries an inline SVG icon (✕ critical, ! warning, ✓ good) from `icons.py`. No emoji: the
⚠ character renders as a colour emoji on iOS, so it is replaced by the SVG warning icon everywhere, copied text excepted.

### 2.4 Imagery placement (DESIGN.md section 5)

| Image | Where | Desktop | Mobile |
|---|---|---|---|
| Kraft box stack (orange tape stripe, small label decal) | Hero, right of the cover label | three.js, ~360×300, turns toward the mouse, parallax ≤ 0.15 | SVG, ≤ 120×88, sitting on the top-right edge of the cover label |
| Stock clerk with clipboard (Open Peeps style, ink + kraft) | Hero, standing left of the box stack, feet on the same baseline | SVG ~220px tall | hidden |
| Tape strips | Hero: 1 strip holding the clerk + boxes panel to the page; Plan: none (it's a clipboard) | ≤ 2 per screen | 1 (on the box SVG) |
| Product line-art thumbnails (`icons.py`) | Every item mention | ink 1.5px stroke on a small label tile, kraft fill only | same |
| Person carrying a box | Empty states only: Order "Nothing to order today.", Run-outs "Nothing runs out in 30 days.", Stuck cash "Nothing stuck. Nice.", Data "All checks passed." | ~160px | ~120px |
| Barcodes (deterministic SVG, `aria-hidden`) | Cover label (from the run date), each supplier label (from the supplier name), the QC slip (from "data-check") | max 120×28 | same |

No other art. Paper grain is the only background layer.

### 2.5 Motion (DESIGN.md section 7)
Hero paints instantly: no reveal on the cover label, ticket or contents. The barcode scan line sweeps once on load. Section
labels slide up 16px and settle; big stamps thunk in when their section enters; tape draws across; mono numbers count up
once; box stack turns toward the mouse. Anime.js loaded lazily; CSS-only works. All off under reduced motion; FPS guard
stays and also turns off three.js.

### 2.6 Height budgets (all details collapsed)

| Region | Desktop 1440 | Mobile 375 |
|---|---|---|
| App bar + hero (first screen) | ≤ 900 | ≤ 812 |
| 00 Plan | ≤ 400 | ≤ 730 |
| 01 Order | ≤ 1,300 | ≤ 1,700 |
| 02 Run-outs | ≤ 680 | ≤ 1,400 |
| 03 Sales | ≤ 860 | ≤ 1,900 |
| 04 Stuck cash | ≤ 720 | ≤ 1,150 |
| 05 Data check + footer (to the page end, incl. `main` bottom padding) | ≤ 580 | ≤ 920 |
| **Total** | **≤ 5,400** | **≤ 8,500** |

*Rebudgeted in review v3 (Dec 27, 2026): Order desktop 1,250 → 1,300, Plan mobile 600 → 730, Data + footer
450 / 750 → 580 / 920, now measured to the page end. The total stays the same. See `design/pm-review.md` ACCEPT 11.*

---

## 3. Page structure, top to bottom

### 3.0 App bar (sticky): a strip of label tape across the top
- Surface: `--paper`, bottom border 1.5px `--ink`. No shadow, no blur.
- **Left:** small box glyph + "Inventory" (Archivo 18/800) + mono date `DEC 27, 2026` (click → top).
- **Centre (≥ 1024):** mono uppercase tabs `TODAY · ORDER · RUN-OUTS · SALES · STUCK CASH`. Active tab = 3px **ink**
  underline (location is not action, so not orange). Scroll-spy as v2; in `#data` no tab is active and the data stamp-chip
  gets `aria-current`.
- **Right, in order:** `WARNING · 3 ISSUES` stamp-chip (warning; `ALL CHECKS OK` good when none) → scrolls to `#data`;
  `SAMPLE DATA` ink stamp (tap: popover "Figures are generated sample data, not real.") ; Day/Night shift switch
  (Uiverse-style toggle, mono labels `DAY` / `NIGHT`, remembered).
- **Mobile (< 768):** top bar = box glyph + `DEC 27` left; right: `! 3` warning chip, `SAMPLE` stamp, theme switch.
  Tabs move to a **bottom tab bar**: `--label` surface, ink top border, 5 line icons + mono labels, active tab filled
  `--ink` with `--label` text, safe-area aware.

### 3.1 Hero (`#today`): the cover shipping label

**Question:** What is this, is anything on fire, and what do I do first?

**Desktop 1440×900 layout** (everything fits above the fold, ending ≤ 860px):
- **Cols 1–8: the cover label** (one label card, the largest object on the page):
  1. **Header strip** (mono field row, field names `--ink-2`, values `--ink`):
     `REPORT  DAILY INVENTORY · FOR  STORE OWNER & OPS · STORE  DEMO STORE (US) · UPDATED  DEC 27, 6:56 PM ET`
     (from `config.company_name` and `generated_at` shown in `config.timezone`). Barcode top-right (run date), scan line once.
  2. **Headline** (Archivo 64, `wdth 80`, `wght 800`, ≤ 12 words, v2 template, numbers joined to nouns with `&nbsp;`):
     *"3 items are sold out; 4 more run out this week."*
  3. **Subline** (Plex Sans 18, ≤ 16 words): *"$77.7K in sales at risk over 30 days. Today's orders: 14 items, $57.8K."*
     One highlight only: orange tint (rule 9 overhang) behind **$57.8K**, the same money as the button.
  4. **Action row:** **[Review today's orders · $57.8K]** (`cta-orders`, primary, left-aligned) and quiet
     `What runs out next ▸` (`link-runouts`) to its right.
  5. **Perforated divider**, then the **contents field**: mono field name `CONTENTS · ON FIRE`, then two groups side by
     side, each with **one big stamp** slapped across its top edge: `SOLD OUT` over Beanie - White, Polo Shirt - White,
     Cushion Cover - Tan; `RUNS OUT THIS WEEK` over Backpack - Olive, Desk Organizer - Grey, Beanie - Black,
     Denim Jacket - Olive. Each item = 56px thumbnail tile + name (2-line clamp, 13px/500) + mono date line
     (`OUT TODAY`, `DEC 28`, `JAN 1` from `stockout_date`). Thumbnails open the item popover.
- **Cols 9–12: the art panel**, no card: the kraft box stack (three.js) with the stock clerk beside it, standing on a
  hairline "floor", held to the page by one tape strip at the panel's top-left corner.
- **Full width below: the tear-off ticket** (vitals): **one** label card split by vertical perforations (with notches
  top and bottom) into **4 stubs**. Each stub is a link to its section, with a mono label, one big number (Archivo
  `wdth 100`, 44px), one visual and one note. Different visuals so the stubs never read as clones:

| Stub (mono label) | Big number | Visual | Note | Links to |
|---|---|---|---|---|
| `STOCK HEALTH` | **14** to order | Ink ring of 45 items selling now: critical / low / OK arcs in status colours, ring centre holds the number; legend with icons | "11 can't be restocked in time" | `#order` |
| `SALES · 30 DAYS` | **$407.7K** | 90-day daily revenue sparkline in ink, last 30 days on a kraft band | "▲ 7% vs previous 30 days" | `#sales` |
| `CASH ON SHELVES` | **$310.1K** | Two-part stencil bar: moving $119.0K (ink outline) vs tied up $191.1K (kraft fill) | "62% is overstock, slow or dead" | `#stuck` |
| `SALES AT RISK` | **$77.7K** | Three stepped bars 7 → 15 → 29 items (7 / 14 / 30 days) | "Open orders save 6 of 29" | `#runouts` |

**Mobile 375×812:** cover label full width; the box-stack SVG sits on its top-right edge; header strip becomes a 2×2
field grid (`REPORT Daily inventory` · `FOR Store owner` · `DATE Dec 27, 2026` · `UPDATED 6:56 PM ET`); headline 40px
(3 lines); subline; contents row = one horizontal snap row of the 7 items (the two group stamps stay over their groups);
**`cta-orders` full width at the bottom of the cover label**; `What runs out next ▸` under it. All of that sits above the
bottom tab bar. The ticket follows as a 2×2 grid of stubs with perforations both ways.

**Review pass 3, answered on the first screen in plain words:**
- *What is this?* Header strip `REPORT DAILY INVENTORY` + the date.
- *Who is it for?* `FOR STORE OWNER & OPS`.
- *The benefit?* The headline says what's broken; the subline says what it costs and what fixing it costs.
- *The next action?* The only orange thing that's a button: "Review today's orders · $57.8K".

### 3.2 `00 / TODAY'S PLAN` (`#plan`): a clipboard

**Question:** What exactly do I do today, and what have I done?
- **Object:** one clipboard (kraft board drawn in SVG, a metal clip at the top centre) holding one `--label` sheet.
  Sheet header row: Archivo headline "Today's plan", mono counter `0 OF 12 DONE` with an ink tally bar, and
  **[Copy plan]** (`plan-copy`, **secondary outline**, top-right of the sheet).
- **Body:** 4 groups in 4 columns on desktop, in page order: Order, Run-outs, Sales, Stuck cash. Each group: mono group
  label (`ORDER`), its "## Do today" lines **verbatim**, each with the DESIGN.md hand-drawn checkbox (orange tick draws
  itself, row gets an ink strike). Quiet `Go to Order ▸` at the group's bottom-left. Group columns are separated by
  hairline rules, not boxed (one sheet, not 4 cards). Grid uses `align-items:start`.
- Ticks persist per run date (`localStorage`, try/catch). Missing findings file → "Plan not written yet" in `--ink-2`.
- **Mobile:** groups stack; each shows its first to-do, the rest behind quiet `2 more ▸` at the group's bottom-left
  (beside `Go to … ▸`; 2 controls max); `Copy plan` full-width secondary at the bottom of the sheet. Copied text has all 12.

### 3.3 `01 / ORDER` (`#order`): a label stack and a packing slip

**Question:** Who do I order from today, and will it arrive in time?
- **Header:** tag, reorder headline verbatim, `— REORDER ANALYST`.
- **Lead visual: the label stack.** One **shipping label per supplier** (`purchase_orders_by_supplier`, metrics order).
  Desktop: 2-column grid, `align-items:start`; reading order label 1 | 2, 3 | 4, 5 | **slip total**. Each label:
  - Header strip: `FROM HEARTH & HOME TRADERS · TO DEMO STORE (US) · PO DRAFT` (no ship-to warehouse or PO number
    exists; see data request D7). Barcode top-right.
  - Body row: supplier name (Archivo 22) and mono contact line (`orders@hearthhome.example · (615) 555-0164`, 13px/500);
    on the right, the order value as the one big number (`$17.3K`, Archivo `wdth 100`).
  - Item thumbnails (max 4, then `+n`) with a tiny corner status glyph; mono fields `LINES 4 · UNITS 840 · ARRIVES ~JAN 11`
    (run date + max lead time; "if you send the PO today" in `title` and `aria-label`), `white-space:nowrap`.
  - A thin ink bar along the label's bottom edge = its share of $57.8K.
  - One big stamp on the whole stack: `SEND FIRST` on Pacific Imports LLC (2.3). No stamps on the other labels.
  - Controls (2): quiet `Copy PO` top-right of the body (copies that PO), quiet `Show 4 items ▸` bottom-left
    (`aria-controls="sup-{i}-lines"`). Expanded lines = a mini packing slip: thumbnail · name · stamp chip · qty · cost.
  - **The 6th grid cell is the slip total**, a kraft-tinted strip, not a label: mono
    `TOTAL · 5 SUPPLIERS · 14 LINES · 2,620 UNITS` and Archivo `$57.8K`, then **[Copy all purchase orders]**
    (`po-copy-all`, primary) right-aligned on the same strip. If the supplier count is even, the total spans both columns
    under the stack.
  - Mobile: labels become one horizontal snap carousel (next label peeks, `align-items:start`), then the slip total
    as a full-width strip, then `po-copy-all` full width.
- **Support visual: the packing slip "Will it arrive in time?"** A packing-slip table-chart: mono header row on a 30% kraft
  tint (`ITEM · STOCK LEFT vs DELIVERY TIME · STATUS`), hairline rows, most urgent first. Per row: thumbnail · name ·
  a 0–30 day track with a **solid ink bar = days of stock left** and an **outlined box glyph = delivery time** · stamp chip
  (`SOLD OUT`, `~15 DAYS SHORT`, `ARRIVES IN TIME`). The gap between bar end and box glyph is hatched in `--critical`.
  6 rows shown; quiet `View all 14 items ▸` bottom-left opens the rest and the full 11-column table (packing-slip style).
  Mobile: same rows, track full width under the name.
- **Then:** Watch out (3.8) and `Analyst notes ▸`.

### 3.4 `02 / RUN-OUTS` (`#runouts`): a calendar strip

**Question:** What runs out next, and what will it cost?
- **Header:** tag, forecast headline verbatim, `— FORECAST ANALYST`.
- **Lead visual: the 30-day calendar strip.** One long label printed like a wall-calendar strip from Dec 27 to Jan 26:
  mono day ticks, week starts labelled (`DEC 27`, `JAN 3`, `JAN 10`, `JAN 17`, `JAN 24`), the **`TODAY` column in
  orange** with an ink outline and ink `TODAY` text. Each of the 29 at-risk items is a thumbnail tile on its
  `stockout_date`, stacked when dates collide, with a corner status glyph: critical (runs out before any order can
  arrive), warning (order now, still time), good (open PO arrives in time). Open POs: a small truck mark on `open_po_eta`
  joined by a hairline; the two late ones get the big stamp `PO LATE`. Legend (3 entries, icon + word) under the strip.
  - Total line under the legend: mono `RUSH LIST · 7 ITEMS · NO PO IN TIME` with **[Copy rush list]** (`rush-copy`,
    primary) at its right. Quiet `View all 29 items ▸` at the bottom-left of the same line (2 controls).
  - Mobile: the strip turns vertical (one week per row group, dates down the left, tiles to the right); `rush-copy`
    full width under it; `View all 29 items ▸` below.
- **Details (`View all 29 items`):** "Open orders vs run-out dates" lanes, then the at-risk table sorted by sales at risk
  with an inline ink bar (v2 revision).
- **Then:** Watch out, `Analyst notes ▸`.

### 3.5 `03 / SALES` (`#sales`): a tile map and a till receipt

**Question:** Is the business healthy, and where and what does it sell?
- **Header:** tag, movement headline verbatim, `— MOVEMENT ANALYST`. **No primary** (2.2).
- **Row:** map cols 1–7, receipt cols 8–12, `align-items:start` (opening "View all products" must not stretch the map).
- **Lead visual: US tile map** (50 states + DC). Tiles are tiny labels: `--label` fill shaded by a 5-step **ink** ramp,
  1px ink border, radius 2px, mono state code. **Top 3 states filled orange** with ink text and their value
  (`CA $50.0K`, `TX $33.4K`, `FL $30.1K`). Warehouse marks = 14px ink box glyph at the tile's top-right (NJ, TX, NV) so codes
  stay readable. ND hatched, popover "No sales in 30 days". Caption: "CA, TX and FL bring 28% of sales." Mobile: map
  full width, top-3 as a mono list under it.
- **Support visual: the till receipt** (right column): a narrow `--label` strip with a zig-zag torn bottom edge, mono
  throughout. Top: `SALES · LAST 90 DAYS`, the daily revenue area chart (ink line, flat kraft fill, last 30 days on a
  darker kraft band, crosshair shows date + revenue + units). Then receipt lines with dotted leaders:
  `LAST 30 DAYS ....... $407.7K ▲7%`, `LAST 7 DAYS ....... 1,870 UNITS ▲1%`. Then `BY CATEGORY`: one 100% bar of 4 ink-tint
  segments labelled with icon + name + share (popover: revenue, "Units sold ▲6% vs prior 30 days", units).
- **Under the receipt: movers tally** (same column): two mono columns `RISING ▲` / `FALLING ▼`, top 3 each, thumbnail ·
  name · mono % (good / critical text colour plus the ▲▼ glyph). Quiet `View all products ▸` bottom-left (opens all
  risers/fallers, stock in vs out, per-SKU table with "Sales rank A/B/C").
- **Then:** Watch out, `Analyst notes ▸`.

### 3.6 `04 / STUCK CASH` (`#stuck`): boxes on a pallet

**Question:** Where is cash sitting still, and what should I discount?
- **Header:** tag, deadstock headline verbatim, `— DEADSTOCK ANALYST`.
- **Lead visual: the pallet treemap**, full width, cell area ≤ 340px tall. Each cell is a kraft box face (`--kraft`
  fill, 1.5px ink edges, area = `value_at_cost`, min area 2.2% for tapping) with thumbnail, name and value when it fits.
  Two groups on one pallet (a hairline "pallet" base under both): left `Too much stock (still selling)` $167.9K with the
  ink stamp `OVERSTOCK`; right `Not selling` $23.2K with the warning stamp `SLOW · NO SALE IN 60+ DAYS`, and the dead
  cell (Trail Boot - White) carries the critical stamp `DEAD`. Slow cells get a `--warning` diagonal hatch, the dead cell
  a `--critical` hatch, each also with its icon. 3 stamps, the screen budget.
  - Total line under the pallet: mono `CLEARANCE LIST · 14 ITEMS · $191.1K AT COST` with **[Copy clearance list]**
    (`clear-copy`, primary) at its right; quiet `View all 14 items ▸` bottom-left of the same line.
  - Mobile: treemap full width (≤ 420px tall), `clear-copy` full width under it.
- **Details:** value by category and by warehouse as two bar lists, the stuck-stock table, the ageing bar.
- **Empty state:** person carrying a box + "Nothing stuck. Nice."
- **Then:** Watch out, `Analyst notes ▸`.

### 3.7 `05 / DATA CHECK` (`#data`): a QC inspection slip + footer

**Question:** Can I trust today's numbers?
- **Object:** one label styled as a QC inspection slip. Header strip:
  `QC CHECK · 5 SOURCES · 52 ITEMS · HISTORY SEP 28 – DEC 27, 2026`; big stamp `WARNING · 3 ISSUES`; barcode.
- Rows like a checklist with a printed (not clickable) ✕/! box: mono SKU (+ warehouse) · first sentence of the issue,
  first letter capitalised · `WHO FIXES IT` field in `--ink-2`. Quiet `Full details ▸` and `Sources & method ▸` at the
  bottom-left (2 controls). Sources & method holds the file names, the forecast formula and the credits
  (fonts, Open Peeps CC0, Anime.js, three.js).
- One line under the slip: "Sample data: figures are generated, not real."

### 3.8 Shared parts

- **Watch out:** a slim **caution slip** (not tape): `--label`, 1.5px `--warning` left border 4px wide, the warning stamp
  chip `WATCH OUT` + icon inline before the text, one row ≤ 64px for one bullet. Full width under the section's lead
  and support visuals, after the mobile primary.
- **Analyst notes:** quiet toggle bottom-left of the section; opens the "What we see" bullets verbatim in Plex Sans 16.
- **Item popover = a hang tag:** label card with a punched hole drawn top-left, sticker shadow, mono header strip
  (`SKU ACC-0037 · ACCESSORIES`), thumbnail, name, stamp chip, **4 facts max** as mono field/value pairs (v2 lists), the
  30-day sparkline in ink, × top-right. Opens on click/Enter/Space, closes on Esc/outside/×, focus returns.
- **Toast:** small label at bottom-centre with sticker shadow, mono: `COPIED · 5 POs · 14 LINES · $57,820.80`.
- **Copy fallback modal:** a packing slip over an eased `--paper` scrim (rule 6, no blur): mono header, read-only textarea
  pre-selected, "Press Ctrl+C / ⌘C", **[Done]** secondary bottom-right (full width on mobile). No orange in the modal.
- **Tables (Details):** packing slip: mono header on 30% kraft, hairline rows, right-aligned tabular numbers, slashed zeros,
  in their own `overflow-x:auto` wrapper.
- **Copy text formats:** exactly v2 B6 (starts `SAMPLE DATA`, exact cents, supplier email and phone in POs).

---

## 4. Button & control inventory

Priority: **P** = primary (orange), **S** = secondary (outline), **Q** = quiet (mono text), **T** = tap target (not a
button for the 2-per-object count). Every row is a real `<button>` or `<a>` with a visible focus ring.

| id | Label (exact) | Region / object | Desktop placement | Mobile (< 768) placement | Pri | Does |
|---|---|---|---|---|---|---|
| `brand` | box glyph + "Inventory" + `DEC 27, 2026` | App bar | top-left | top-left (`DEC 27`) | Q | scroll to top |
| `tab-{today,order,runouts,sales,stuck}` | TODAY · ORDER · RUN-OUTS · SALES · STUCK CASH | App bar | top-centre, ink underline when active | bottom tab bar | Q | jump; scroll-spy |
| `dq-chip` | `WARNING · 3 ISSUES` | App bar | top-right, 1st | top-right `! 3` | Q | scroll to `#data` |
| `sample-chip` | `SAMPLE DATA` | App bar | top-right, 2nd | top-right `SAMPLE` | Q | popover "Figures are generated sample data, not real." |
| `theme-toggle` | DAY / NIGHT | App bar | top-right, last | top-right, last | Q | switch theme, remembered |
| `cta-orders` | **Review today's orders · $57.8K** | Hero, cover label | under the subline, left | full width, bottom of the cover label | **P** | scroll to `#order`, focus first supplier label |
| `link-runouts` | What runs out next ▸ | Hero, cover label | right of `cta-orders` | under `cta-orders` | Q | scroll to `#runouts` |
| `fire-{sku}` (×7) | item thumbnails | Hero, contents field | two groups under the stamps | snap row | T | item popover |
| `vital-{stock,sales,cash,risk}` | ticket stubs | Hero, tear-off ticket | 4 stubs in one row | 2×2 | T | scroll to section |
| `plan-{area}-{i}` (×12) | checkbox + to-do text | Plan, clipboard | left of each line | same | T | tick; saved per run date |
| `plan-copy` | Copy plan | Plan, sheet header | top-right of the sheet | full width, bottom of the sheet | S | copy checklist |
| `plan-more-{area}` (×4) | 2 more ▸ | Plan, group | — (all shown) | group bottom-left | Q | show the rest of the group |
| `plan-go-{area}` (×4) | Go to Order ▸ (etc.) | Plan, group | group bottom-left | group bottom-left, after `2 more` | Q | scroll to section |
| `sup-{i}-copy` (×5) | Copy PO | Order, supplier label | top-right of the label body | same | Q | copy that supplier's PO |
| `sup-{i}-toggle` (×5) | Show 4 items ▸ | Order, supplier label | label bottom-left | same | Q | open only `sup-{i}-lines` |
| `po-copy-all` | **Copy all purchase orders** | Order, slip total | right end of the slip-total strip (6th grid cell) | full width under the slip total | **P** | copy all 5 POs |
| `arrive-{sku}` | row thumbnails | Order, packing slip | in rows | same | T | item popover |
| `arrive-more` | View all 14 items ▸ | Order, packing slip | slip bottom-left | same | Q | rest of rows + full table |
| `notes-reorder` | Analyst notes ▸ | Order | section bottom-left | same | Q | "What we see" |
| `tl-{sku}` / `tl-po-{sku}` | tiles and truck marks | Run-outs, calendar strip | on the strip | vertical strip | T | item popover |
| `rush-copy` | **Copy rush list** | Run-outs, total line | right end of the total line | full width under the strip | **P** | copy the 7 rush items |
| `runouts-more` | View all 29 items ▸ | Run-outs, total line | bottom-left of the total line | under `rush-copy`, left | Q | lanes + at-risk table |
| `notes-forecast` | Analyst notes ▸ | Run-outs | section bottom-left | same | Q | "What we see" |
| `map-{st}` / `wh-{st}` | state tiles, warehouse marks | Sales, map | on the map | same | T | state / warehouse popover |
| `trend` | crosshair | Sales, receipt | in chart (hover, tap, drag, arrow keys) | same | T | date, revenue, units |
| `cat-{name}` (×4) | category segments | Sales, receipt | in the bar | same | T | category popover |
| `mv-{sku}` | mover thumbnails | Sales, movers tally | in lists | same | T | item popover |
| `mv-more` | View all products ▸ | Sales, movers tally | bottom-left | same | Q | full movers, in vs out, per-SKU table |
| `notes-movement` | Analyst notes ▸ | Sales | section bottom-left | same | Q | "What we see" |
| `tm-{sku}` | box cells | Stuck cash, pallet | on the treemap | same | T | item popover |
| `clear-copy` | **Copy clearance list** | Stuck cash, total line | right end of the total line | full width under the pallet | **P** | copy the 14 items |
| `stuck-more` | View all 14 items ▸ | Stuck cash, total line | bottom-left of the total line | under `clear-copy`, left | Q | bar lists, table, ageing |
| `notes-deadstock` | Analyst notes ▸ | Stuck cash | section bottom-left | same | Q | "What we see" |
| `dq-more` | Full details ▸ | Data check slip | slip bottom-left | same | Q | full issue text |
| `src-more` | Sources & method ▸ | Data check slip | right of `dq-more` | under `dq-more` | Q | sources, formula, credits |
| `pop-close` | × | Popover | hang tag top-right | same | Q | close |
| `cm-done` | Done | Copy modal | bottom-right | full width | S | close modal |

**Count:** 4 primaries, one per action screen (Today, Order, Run-outs, Stuck cash); Sales and Data have none.
Removed since v2: "See all 29 run-outs" (duplicate of `link-runouts`; the merged cover label would otherwise hold 3 buttons).

---

## 5. Cut list (v3)

| What goes | Why / where |
|---|---|
| Glass surfaces, `backdrop-filter`, blur, drifting orbs, mesh/aurora gradients, glow shadows, Inter, blue accent, the logo gradient | Owner: "regular AI backdrop template". Replaced by DESIGN.md tokens, paper grain, hard sticker shadows, Archivo / IBM Plex. |
| Primary buttons at the section header's top-right | Moved to the lead visual's total line; makes one-orange-per-screen hold and puts the action after the totals. |
| "Copy plan" as a filled button | Same screen as the hero CTA; now secondary. |
| Separate "On fire" card | Merged into the cover label's contents field under two big stamps. |
| 4 equal vital tiles | One tear-off ticket with 4 different stubs (DESIGN.md §1, "rows of identical cards"). |
| Supplier cards with an initials avatar circle | Shipping labels; the icon-in-a-circle is the template look. |
| Section icons in headers; quoted insight with hanging quote | Mono tag + Archivo headline (the analyst headline) + byline. v2 cut the section numbers; DESIGN.md brings them back as clipboard tags, so they return. |
| Status dots and badges on every thumbnail | Group stamps for headline status; a small corner glyph on tiles; stamp chips in rows. |
| Plan progress ring | Mono `0 OF 12 DONE` + ink tally bar (the hero ticket already has a ring). |
| Amber Watch-out strip with ⚠ emoji | Caution slip with the SVG icon and the `WATCH OUT` chip. |
| 3D glassy box material (motion-library recipe 4) | Kraft, flat shading, ink edges, orange tape stripe (DESIGN.md §5). |
| Order of sections Sales → Stuck → Run-outs | Run-outs moves to second (2.1). |

Nothing is deleted from the data: every value still lives on screen, in a popover or in Details (E6).

---

## 6. Acceptance criteria (I review against these)

**A. Locale & trust** (v2, unchanged)
- [ ] A1–A6 as in v2 (rounded $ on screen incl. popovers, US dates, no ₹/lakh/Indian cities, warehouses as "Newark, NJ",
  `SAMPLE DATA` always visible and at the start of copied text, data status in the app bar at all widths).

**B. Look (DESIGN.md)**
- [ ] B1. **"Never use these" grep is clean.** In `output/2026-12-27/dashboard.html` and `scripts/theme/*`: `backdrop-filter`
  → 0; `blur(` → 0; `feGaussianBlur` → 0; `radial-gradient` → 0; `conic-gradient` → 0; any class or id containing `orb`
  → 0; `linear-gradient` only inside the eased scrim/fade rules, each with ≥ 5 stops; no `box-shadow` with a non-zero
  blur radius; no `font-family` naming Inter.
- [ ] B2. Only DESIGN.md colour tokens are used (no hex outside the `:root` / theme blocks and the dataviz-validated chart palette).
- [ ] B3. Fonts: Archivo for headlines and big numbers, IBM Plex Sans for body, IBM Plex Mono for SKUs, dates on labels,
  field names, stamps and axis ticks; slashed zero on mono.
- [ ] B4. **No region is a row of identical cards.** Each region is the object named in 2.1; no icon-in-a-circle; pills only on small chips.
- [ ] B5. Orange appears only in the places listed in 2.2; never as status and never as text.
- [ ] B6. Stamp words come only from the 2.3 vocabulary; ≤ 3 big stamps in any viewport (app bar excluded); every stamp and
  chip has an icon and a word; no emoji anywhere on screen.
- [ ] B7. Imagery as in 2.4: three.js box stack on desktop with SVG fallback (and SVG under reduced motion and `.lite`),
  the clerk on desktop, ≤ 2 tape strips per screen, empty-state illustrations exist in code, CC0 credit in Sources & method.
- [ ] B8. Product thumbnails in the hero, Order, Run-outs, Sales movers and Stuck cash, all 28 types, one ink style.

**C. First screen**
- [ ] C1. At 1440×900 without scrolling: header strip, headline, subline, `cta-orders`, the 7 contents items with both
  stamps, the art panel and all 4 ticket stubs are fully visible.
- [ ] C2. At 375×812 without scrolling: header fields, headline, subline, the contents row and the full-width `cta-orders`
  are visible above the bottom tab bar.
- [ ] C3. The hero paints instantly (no reveal); the headline is ≤ 12 words and never ends a line on a bare number.
- [ ] C4. **Review pass 3 passes** as mapped in 3.1: a first-time viewer can say what it is, who it's for, the benefit and
  the next action, from the first screen alone.

**D. Actions & placement**
- [ ] D1. **Exactly one orange button per action screen, never two in view.** Scrolling the page in 100px steps at 1440×900
  and at 375×812, the number of `.btn-primary` elements intersecting the viewport is never > 1. Jumping to Today, Order,
  Run-outs and Stuck cash shows exactly 1; Sales and Data have 0 in their own section.
- [ ] D2. Every primary sits on its lead visual's total line, right end (desktop), or full width directly under the lead
  visual, before Watch out and Analyst notes (mobile). Hero: under the subline / bottom of the cover label.
- [ ] D3. Every quiet toggle sits bottom-left of its object; ▸ rotates on open; no button text wraps (`nowrap`).
- [ ] D4. Copy buttons copy the v2 formats and show the toast; blocked clipboard → fallback modal with text selected.
- [ ] D5. Plan ticks survive a reload; the counter updates; the orange tick draws and the row strikes.
- [ ] D6. Popovers open on click/Enter/Space, close on Esc/outside/×, return focus, show ≤ 4 facts + sparkline.
- [ ] D7. Scroll-spy follows the new tab order; `#data` highlights no tab and sets `aria-current` on `dq-chip`.
- [ ] D8. No object has more than 2 visible buttons (targets excluded); the inventory in section 4 matches the page 1:1
  (same ids, labels and places).
- [ ] D9. **Rule 18: opening one thing never moves its siblings.** Every grid or flex row holding expandables
  (supplier labels incl. the mobile carousel and the slip-total cell, plan groups, the Sales map/receipt row) uses
  `align-items:start`. Test: open `sup-0-toggle` → the heights of `sup-1`…`sup-4` and the slip total are unchanged and
  only `sup-0-lines` is expanded; open `mv-more` → the map card's height is unchanged. Each toggle has its own
  `aria-controls` id.

**E. Layout & quality**
- [ ] E1. Page height, all details closed: **≤ 5,400px at 1440**, **≤ 8,500px at 375**; each region within its 2.6 budget
  (report the measured numbers).
- [ ] E2. **No sideways scroll at 375px**: `document.documentElement.scrollWidth === 375`. Only the contents row, the
  supplier carousel and table wrappers scroll inside themselves.
- [ ] E3. **WCAG AA in both themes (Day and Night):** body and small text ≥ 4.5:1, large text and UI/status marks
  (borders, ticks, chart marks, focus ring) ≥ 3:1, measured on `--paper` and `--label`, including stamp text under the
  ink-wear mask and labels on map tiles, kraft cells and the orange button. Apply the rulings in section 7.
- [ ] E4. No console errors; no overlapping labels (map codes, timeline tiles, treemap names); nothing clipped at 375.
- [ ] E5. All motion off under `prefers-reduced-motion: reduce`; the FPS guard turns off three.js and continuous motion.
- [ ] E6. Every value on the v2 page is still reachable (screen, popover with a tap path, or Details).
- [ ] E7. Polish rules 1–18 pass; review passes 1–4 are written up in the designer's changelog.

---

## 7. Rulings where DESIGN.md tokens fail AA (designer: apply these, don't invent tokens)

I measured DESIGN.md's light-theme tokens (WCAG contrast):
- `--ink-3` `#7A766C` is **3.96:1 on `--paper`** and **4.27:1 on `--label`**: it fails AA for text at any weight below
  large-text size. **Ruling:** in the Day theme, text uses `--ink` or `--ink-2` only; `--ink-3` is for hairlines, axis
  lines and non-text marks. (Night `--ink-3` is 4.84 / 4.42: use it for text only on `--paper`, otherwise `--ink-2`.)
- `--warning` `#A86B00` is **3.85 / 4.15:1** in Day: fine for borders, hatches and icons (≥ 3:1), **not for text**.
  **Ruling:** in the Day theme, warning stamps and chips print their word in `--ink`, with the double border and icon in
  `--warning`. Critical (4.94 / 5.34) and good (4.58 / 4.95) may print their words in colour; in Night all status colours pass.
- `--orange` is **2.72:1 on `--paper`**: never text, and every orange mark that carries meaning (the `TODAY` column,
  the checkbox tick, the top-3 map tiles) also gets an ink edge or ink label so it passes 3:1 as a UI mark. Orange with
  `--orange-ink` text is 5.9:1 (Day) / 6.5:1 (Night): fine.
- The ink-wear mask on stamps applies to the border only, or at ≤ 15% on the word, provided the word still measures ≥ 4.5:1.
**Resolved (Dec 27, 2026):** DESIGN.md was updated after this ruling. `--ink-3` is now `#665F55` (Day) / `#968E80` (Night),
`--warning` is `#8A5600`, `--critical` is `#B42318` and `--good` is `#276B41`; all pass ≥ 4.5:1 on paper, label and a 30% kraft tint
in both themes. So `--ink-3` and status colours MAY now be used for text. The orange rule stands: orange is never text.

---

## 8. Data requests

v2's D1–D6 are answered (see `design/pm-spec.v2.md`). New, optional; build without them and **don't invent values**:

| # | Need | Why | Until then |
|---|---|---|---|
| D7 | Ship-to warehouse per PO line in `reorder.json` | Supplier label header could read `SHIP TO NEWARK, NJ` like a real label | `TO DEMO STORE (US)` |
| D8 | A PO number per supplier (or a deterministic draft number from the pipeline) | Labels and copied POs could carry a reference | `PO DRAFT`, no number; never fabricate one in the page |

---

## 9. Notes for the designer

- Build exactly this structure, order and placement; put disagreements in your changelog and I'll rule in review.
- Compute every figure, top-N, stamp, date and caption from the metrics, findings and `config.json`; nothing hard-coded.
- Ask the animator to re-skin motion-library recipe 4 (box stack: kraft, flat, ink edges, orange tape) and to add the
  stamp thunk, label settle, tape draw and barcode scan-line moves with Anime.js v3 (lazy, CDN).
- Re-measure and report: page heights at 1440 and 375, the D1 scroll-step count, the D9 sibling-height test, the B1 grep
  output, and AA results for both themes. Then send it back to me for sign-off.
