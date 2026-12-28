> **Status: rolled back (Dec 27, 2026).** The owner preferred the previous, fuller version, so this cut list is NOT applied.
> A backup of the built calm version was kept outside the project.

# Declutter pass: spec v3.1 ("Shipping label", calm)

**Owner:** product-manager agent · **For:** ui-designer · **Date:** Dec 27, 2026
**Page:** `output/2026-12-27/dashboard.html` · **Base spec:** `design/pm-spec.md` (v3) · **Style:** `DESIGN.md` (now with section 9, "Calm")

This file **overrides v3 wherever they disagree**. Everything v3 says about data, locale, copy formats, page order, the
one-orange-per-screen rule (D1), rule 18 (D9), accessibility (section 7) and the data requests still holds. Nothing in
the analysts' findings or the numbers changes. This pass changes only **what is on the surface**.

---

## 0. Why

| Owner said | Problem |
|---|---|
| "Looks cluttered." | The motif is applied to **everything**. Each of the 5 supplier cards wears a full label (strip, barcode, contacts, badges, counts, toggle, border, shadow), every section stacks 7 layers, and the page has 9 stamps, 13 font sizes and 55 bordered boxes (35 of them inside another box). Nothing stands out because everything is decorated. |
| (earlier) "Too much quantitative data, use images or graphs." | Mono field rows (`LINES 4 · UNITS 840 · ARRIVES ~JAN 11`), legends and notes put numbers next to every picture. 196 words on the first screen. |
| (earlier) "Clean and more appealing." | Paper, ink and orange stay. The *amount* of label decoration drops to one hero label and one accent per section. |

### What I measured (1440×900, all Details closed unless noted)

| Metric | Now | How measured |
|---|---|---|
| Page height | **5,250** px (375 wide: **8,055**) | `document.documentElement.scrollHeight` |
| Distinct font sizes | **12** visible, **13** in DOM (11, 12, 13, 14, 15, 16, 18, 22, 30, 36, 40, 44, 64) | computed `font-size` of every non-empty text node |
| Stamps | **9** (SAMPLE DATA, SOLD OUT, RUNS OUT THIS WEEK, SEND FIRST, PO LATE ×2, OVERSTOCK, SLOW…, DEAD) | visible `.stamp` |
| Mono text fragments | **1,278** in DOM (Sales 545, Order 297, Run-outs 230, Stuck 101); **317** visible | text nodes whose computed family is IBM Plex Mono |
| `<button>` elements | **265** (Run-outs 106, Sales 70, Order 55, Stuck 17, hero 7) | `document.querySelectorAll('button').length` |
| Words on the first screen | **196** at 1440×900, **144** at 375×812 | words in visible text nodes intersecting the viewport, app bar included |
| Bordered boxes | **55**, of which **35** sit inside another bordered box (max depth 2) | elements > 40×24 with a border on all four sides |
| Sticker shadows | **20** visible | elements with a non-`none` `box-shadow` |
| Section gap | 48px (plan 36px) | `padding-top` of each section |

---

## 1. The rules of this pass

1. **Decoration budget.** The label motif (header strip, barcode, perforation, stamps) lives on **the hero cover label only**.
   Every other section gets **at most one accent** (named per region below). All other surfaces are **calm paper**:
   `--label` fill, `1px solid var(--rule)` hairline, radius 6px, **no shadow**, no barcode, no header strip, no notches.
2. **One idea per section:** mono tag → headline → **one visual** → **one action row** → **one `Details` disclosure**.
   The analyst byline, WATCH OUT slip, `Analyst notes`, secondary visuals, contacts, per-item badges, counts and full
   tables all move into that section's `Details`. Nothing else sits on the surface.
3. **Six font sizes, total.** Mono UPPERCASE only for section tags, SKUs, the hero header strip and the 4 stamp words.
4. **Four stamps on the whole page.** Every other status is a sentence-case chip *inside Details*, or a pattern on a chart.
5. **Whitespace:** bigger gaps between sections, no box inside a box.
6. **Fewer targets:** a thumbnail, tile or cell is a button **only** where no list of the same items exists. The list
   lives in Details and stays fully keyboard-reachable.
7. **App bar:** one small status replaces the warning chip and the SAMPLE DATA stamp.
8. **Cut from the surface, never from the page.** Every number still on today's page stays reachable (Details, a popover,
   or the copied text). Criterion E6 of v3 still applies.

---

## 2. Global specs

### 2.1 Type scale: 6 sizes (replaces DESIGN.md's 8-step scale)

| Slot | Desktop | ≤ 767px | Family / weight | Used for (only) |
|---|---|---|---|---|
| 1 | **64** | **40** | Archivo `wdth 80` 800 | hero headline |
| 2 | **30** | **22** | Archivo 800 (headlines) / `wdth 100` 700 tabular (numbers) | section headlines, the 3 vital numbers |
| 3 | **18** | 18 | Plex Sans 400/600 | hero subline, section totals on the action row, Details sub-heads |
| 4 | **16** | 16 | Plex Sans 400/500/600 | body, plan items, Details text, buttons, supplier names |
| 5 | **14** | 14 | Plex Sans 500/600 | captions, legends, table cells, chips, tabs, app-bar status, vital labels |
| 6 | **12** | 12 | Plex Mono 600 UPPERCASE `.08em` **or** Plex Sans 600 tabular | mono: section tags, SKUs, hero header strip, stamp words. Sans: chart axis ticks, map state codes |

Gone: 11, 13, 15, 22 (desktop), 36, 40 (desktop), 44. The 44px vital numbers drop to 30.
**Mono becomes sans** (sentence case, `font-variant-numeric: tabular-nums`) for: tabs, the date in the app bar, all
table headers and cells except the SKU column, field rows (`LINES / UNITS / ARRIVES`), chart axis ticks and legends,
calendar week labels, map state codes, plan group labels and counter, quiet toggles, chips, toast, popover facts,
`WHO FIXES IT`, `RUSH LIST`/`CLEARANCE LIST`/`TOTAL` lines. Copied clipboard text is unchanged (v2 B6).

### 2.2 Stamps: 4, fixed

| # | Stamp | Where | Status |
|---|---|---|---|
| 1 | `SOLD OUT` | hero, over the 3 sold-out thumbnails | critical |
| 2 | `RUNS OUT THIS WEEK` | hero, over the 4 thumbnails | critical |
| 3 | `SEND FIRST` | Order, on the Pacific Imports LLC row | critical |
| 4 | `NOT SELLING` (new word, replaces `SLOW · NO SALE IN 60+ DAYS`) | Stuck cash, over the right-hand group | warning |

Cut as stamps: `SAMPLE DATA` (becomes app-bar status text), `PO LATE` ×2 (chip in Run-outs Details), `OVERSTOCK`
(plain group label), `DEAD` (cross-hatch + ✕ icon on the one cell; chip "No sale on record" in Details).
**Chips** (inside Details only): Plex Sans 14/600, sentence case, icon + word, 1px border in the status colour, not
rotated: "Sold out", "~15 days short", "Reorder soon", "Arrives in time", "PO late", "Overstock",
"Slow · no sale in 60+ days", "No sale on record". The thunk animation runs on the 4 stamps only.

### 2.3 Spacing (desktop / ≤ 767px)

| Gap | Now | New |
|---|---|---|
| Between sections (`padding-top` of each section) | 48 (plan 36) | **112 / 72** |
| Section tag → headline | 8 | 8 / 8 |
| Headline → visual (byline removed) | ~44 (byline + 16) | **32 / 24** |
| Visual → action row | varies, often 0 (strip glued to card) | action row is the panel's last row, **24** padding above a hairline |
| Panel → `Details` toggle | 12 to 20 | **16 / 16** |
| Calm panel inner padding | 12–14 (supplier body) | **32 / 20** |
| Rows inside a panel | bordered cards | **hairline rows, 16 / 14 vertical padding** |
| Hero label inner padding | ~24 | **40 / 20** |

**Box rules:** a section holds **at most one bordered panel**; nothing inside it has its own four-sided border (rows
use top hairlines; thumbnails are borderless on a 30% `--kraft` tile; the slip-total box is gone). Sticker shadow only on
the hero cover label, the 4 primary buttons, the popover and the toast.

### 2.4 The `Details` disclosure (one per section, replaces Watch out + Analyst notes + every "View all / Show n")

- **Control:** `Details` + chevron, Plex Sans 14/600, sentence case, no border, underline on hover, 44px tall hit area,
  **bottom-left under the section's panel**. If the section has a watch-out, a 16px `--warning` "!" icon sits before the
  word and the `aria-label` reads "Details, includes 1 watch-out". `aria-expanded` + `aria-controls="{sec}-details"`.
- **Opens inline**, full width, one column, blocks separated by 32px and a hairline, no cards, always in this order:
  1. **Watch out**: warning icon + "Watch out:" (600) + the analyst's watch-out text verbatim, 3px `--warning` left rule.
  2. **What we see**: the analyst's bullets verbatim (Plex Sans 16).
  3. **Secondary visuals** moved off the surface (listed per region).
  4. **Tables** (packing-slip look kept: 30% kraft header, hairline rows; headers sentence case sans, SKU column mono).
  5. **Source line**: "Written by the reorder analyst." (replaces the `— REORDER ANALYST` byline).
- Opening it never moves sibling columns (rule 18); it only pushes the next section down.

---

## 3. Region by region: before → after

### 3.0 App bar

| Now | After |
|---|---|
| Box glyph + "Inventory" + mono `DEC 27, 2026` | Box glyph + "Inventory" (Archivo 18/800). **Date cut** (it is in the hero strip). |
| 5 mono UPPERCASE tabs | Same 5 tabs in **Plex Sans 14/500, sentence case**: Today · Order · Run-outs · Sales · Stuck cash. Ink underline on the active tab stays. |
| `! WARNING · 3 ISSUES` chip **and** `SAMPLE DATA` stamp | **One status**: warning "!" icon + "Sample data · 3 issues", Plex Sans 14/500, `--ink-2`, no border. Click → scroll to `#data` (which explains both). With no issues: ✓ icon + "Sample data · checks OK". Live data: "3 issues" only. |
| DAY / NIGHT text switch | **Icon-only toggle** (sun / moon, 32px, 44px hit area), `aria-label` "Switch to night shift" / "day shift", remembered. |
| Mobile: `DEC 27`, `! 3`, `SAMPLE`, switch | Glyph left; right: "! Sample · 3" status + theme icon. Bottom tab bar unchanged except labels in sans. |

**Controls:** brand, 5 tabs, status, theme = 8. Accent: none (the active-tab ink underline is location, not decoration).

### 3.1 Hero (`#today`): the one shipping label. Fills the first screen.

**Keeps the whole motif, and is the only place that does:** 1.5px ink border, sticker shadow, header strip, barcode with
the one-time scan line, one perforated divider, stamps 1 and 2.

| Now | After |
|---|---|
| Header strip `REPORT DAILY INVENTORY · FOR STORE OWNER & OPS · DEMO STORE (US) · UPDATED DEC 27, 9:28 PM ET` | `DAILY INVENTORY · DEC 27, 2026 · 9:28 PM ET` + barcode. Store name moves to the footer line. |
| Headline 64 | Same words, same size. |
| Subline "$77.7K in sales at risk over 30 days. Today's orders: 14 items, $57.8K." (orange highlight on $57.8K) | "$77.7K in sales at risk over 30 days." **The $57.8K lives once, on the button.** Highlight cut. |
| Primary + quiet `What runs out next ▸` | **Primary only**: [Review today's orders · $57.8K]. The quiet link is cut (the Run-outs tab does this). |
| `CONTENTS · ON FIRE` + 7 × (56px bordered tile, 2-line name, mono date) | Field label cut. **7 thumbnails only** (56px, borderless, 30% kraft tile, 12px apart) in two groups under the 2 stamps. Names and dates move to the item popover (tap / Enter) and the `aria-label` ("Beanie - White, sold out"). Thumbnails stay buttons: the hero has no list of these items. |
| Art panel: kraft-tinted box + tape strip + clerk + box stack | **Tinted box and tape cut.** The clerk and the box stack stand on the hairline floor, straight on the paper. |
| Tear-off ticket: 4 stubs, perforations with notches, border, shadow, 4 notes, 2 legends | **Vitals row, calm:** no card, no border, no shadow, no notches; 3 columns divided by 1px `--rule` vertical hairlines. Each: label (14/500), number (30), one mini visual. **No notes, no legends.** See below. |

Vitals (3, was 4; "Sales at risk" was a duplicate of the subline):

| Label | Number | Mini visual | Links to | Moved off the surface → where |
|---|---|---|---|---|
| Stock health | `31/45` in the ring centre | the ring (critical / low / OK arcs + icons at the arc ends) | `#order` | "11 critical · 3 low · 31 OK", "11 can't be restocked in time" → ring `aria-label` + Order Details |
| Sales, 30 days | `$407.7K` | the 90-day sparkline (no kraft band) | `#sales` | "▲ 7% vs previous 30 days" → Sales headline (already says it) + Sales Details |
| Cash on shelves | `$310.1K` | the two-part bar (no legend) | `#stuck` | "Moving $119.0K / Tied up $191.1K", "62% is overstock, slow or dead" → Stuck cash headline + Details |
| ~~Sales at risk~~ | | | | $77.7K stays in the subline; 7 / 15 / 29 steps and "Open orders save 6 of 29" → Run-outs Details |

**Layout:** at ≥ 1024px wide the hero is `min-height: calc(100svh − app bar)`, content distributed top to bottom (label
at top, vitals pinned 40px above the fold), so **the plan never peeks into the first screen**. Mobile: label → art SVG on
its top-right edge → thumbnails as one snap row → full-width primary; the vitals follow below the fold as a 3-column row
(number 22, visual under it).

**First-screen words at 1440×900 (target ≤ 60), counted:** app bar 11 (Inventory, 5 tabs = 6 words, "Sample data · 3
issues" = 4) + strip 8 + headline 10 + subline 8 + button 4 + stamps 6 + vitals 11 (Stock health, 31/45, Sales 30 days,
$407.7K, Cash on shelves, $310.1K) = **58**.

### 3.2 `00 / TODAY'S PLAN`

**Accent:** the small metal clip at the top centre of the sheet (the kraft clipboard board is cut).

| Now | After |
|---|---|
| Kraft board frame + clip + `--label` sheet | Calm sheet (hairline, no shadow) + the clip. |
| Tag `00 / TODAY'S PLAN` + headline "Today's plan" (says the same thing twice) | Tag stays; headline becomes the count: **"12 things to do today"** (computed from the findings). |
| Mono `0 OF 12 DONE` + tally bar | "0 of 12 done" Plex Sans 14 + the tally bar, top-right, left of [Copy plan] (secondary, the one action). |
| Mono group labels `ORDER` … | Plex Sans 14/600: Order · Run-outs · Sales · Stuck cash. Hairline column rules stay. |
| 4 × `Go to … ▸` (+ 4 × `2 more ▸` on mobile) | **Cut.** Tabs already navigate. Mobile shows all 12 rows (no per-group toggles). |
| (no Details) | No Details: the plan *is* the detail. Checkboxes, the orange tick and the strike stay exactly as built. |

### 3.3 `01 / ORDER`

**Accent:** stamp 3, `SEND FIRST`. **Visual:** one bar list "Purchase orders by supplier". **Action:** [Copy all purchase orders].

| Now (×5 supplier label cards + slip total + arrival chart + watch-out + notes) | After |
|---|---|
| 5 bordered label cards with sticker shadows, 2-column grid | **One calm panel, 5 hairline rows** (metrics order = largest first). |
| Per card: `FROM … · TO DEMO STORE (US) · PO DRAFT` strip + barcode | **Cut** (all 5 strips, all 5 barcodes). |
| Supplier name Archivo 22 + mono email · phone | Name in Plex Sans 16/600. **Email and phone → Details.** |
| Amount Archivo 36 + thin share bar along the card's bottom edge | **The share bar becomes the visual:** an 8px ink bar, length ∝ PO value, then the amount at its end (18/600 tabular). |
| Up to 4 bordered thumbnails, each with a status badge, `+n` | Up to 4 borderless 28px thumbnails, **no badges**, `+n`. Not buttons (the lines list is in Details). |
| Mono `LINES 4 · UNITS 840 · ARRIVES ~JAN 11` | "Arrives ~Jan 11" (14, `--ink-2`, `title` "if you send the PO today"). Lines and units → Details. |
| Quiet `Copy PO` + `Show 4 items ▸` per card (10 controls) | **Cut from the rows.** Each supplier's Copy PO and its lines move into Details. |
| `SEND FIRST` stamp on Pacific's card | `SEND FIRST` at the right end of Pacific's row. |
| Slip-total card (6th grid cell): mono `TOTAL · 5 SUPPLIERS · 14 LINES · 2,620 UNITS`, $57.8K, primary | **Action row** = the panel's last row, hairline above: left "5 suppliers · $57.8K" (18/600); right **[Copy all purchase orders]**. Lines and units → Details. |
| "Will it arrive in time?" packing-slip chart (6 rows + `View all 14 items ▸`) | **→ Details** (block 3, the first visual there, all 14 rows). |
| WATCH OUT slip + `Analyst notes ▸` + byline | → Details blocks 1, 2, 5. |

**Details (Order):** watch out · what we see · "Will it arrive in time?" chart (14 rows, chips) · per supplier: name,
email, phone, quiet `Copy PO`, lines (thumbnail · name · SKU · chip · qty · cost) · "11 critical · 3 low · 31 OK of 45
selling now" and "11 can't be restocked in time" (from the hero ring) · the full 11-column table · source line.

### 3.4 `02 / RUN-OUTS`

**Accent:** the orange `TODAY` column (no stamp). **Visual:** the 30-day calendar strip. **Action:** [Copy rush list].

| Now | After |
|---|---|
| Panel header strip `DEC 27 – JAN 26 · ITEMS 29 · EACH ITEM SITS ON THE DAY IT RUNS OUT` | **Cut.** One caption under the headline's visual: "Each item sits on the day it runs out." (14, `--ink-2`). |
| 29 bordered tiles, each a button, each with a corner status badge | 29 borderless 28px thumbnails, **not buttons, no badges**. Status by **fill, not colour**: the 7 rush items are solid `--ink` tiles with `--label` line art; the other 22 are 30% kraft tiles. |
| Mono week labels `DEC 27`, `JAN 3` … + day ticks | Plex Sans 12 tabular "Dec 27", "Jan 3", …; day ticks as plain hairlines. |
| Truck marks, PO lanes (hairlines below the axis), 2 × `PO LATE` stamps | **→ Details** ("Open orders vs run-out dates" lanes, with "PO late" chips). |
| 3-entry mono legend with icons | **2 entries**, Plex Sans 14: "■ No order arrives in time (7)" · "□ Ordered, or still time (22)". |
| Total line mono `RUSH LIST · 7 ITEMS · NO PO IN TIME` + primary + `View all 29 items ▸` | Action row: "7 items need a rush order" (18/600) + **[Copy rush list]** right. `View all` → Details. |
| WATCH OUT + notes + byline | → Details. |

**Details (Run-outs):** watch out · what we see · "Sales at risk: 7 items in 7 days, 15 in 14, 29 in 30" stepped bars
(from the hero ticket) · "Open orders save 6 of 29" · open-orders lanes with the 2 "PO late" chips · at-risk table (29
rows, inline ink bar) · source line. The item popover is reachable from each table row's thumbnail.

### 3.5 `03 / SALES`

**Accent:** the 3 orange top-state tiles. **Visual:** the US tile map. **Action:** none by design (v3 2.2), only Details.

| Now | After |
|---|---|
| Map panel header strip `WHERE CUSTOMERS BUY · SALES BY STATE · LAST 30 DAYS · TAP A STATE` | **Cut.** |
| 51 tiles, each a button with a popover, 1px ink border, mono codes | **Not buttons**; **no tile borders** (4px paper gaps do the separating); codes Plex Sans 12/600. Ink ramp and orange top 3 (with "CA $50.0K" etc. in ink) stay. The per-state values live in the Details table. |
| Warehouse box marks on NJ, TX, NV (3 more buttons) | **→ Details** ("Warehouses: Newark, NJ · Dallas, TX · Reno, NV" with their figures). |
| ND hatched "No sales" | ND is the empty (paper) end of the ramp; legend says "No sales" there. |
| 7-entry legend (`$392+ … $10.9K+`, No sales, Top 3, Warehouse) | **One ramp legend**, 14: "No sales ▢▢▢▢▢ More · ■ Top 3". |
| Caption "CA, TX and FL bring 28% of sales." | Kept. It is the section's insight line. |
| Till receipt (90-day chart, receipt lines, category bar) + movers tally + `View all products ▸` (right column) | **→ Details.** The map gets the full content width (max 960px, centred), so the section reads as one picture. |
| WATCH OUT + notes + byline | → Details. |

**Details (Sales):** watch out · what we see · 90-day revenue chart with crosshair (keyboard: arrow keys) · "Last 30 days
$407.7K ▲7% · last 7 days 1,870 units ▲1%" · category bar · rising / falling movers (thumbnails, popovers) · sales by
state table (51 rows) · warehouses · stock in vs out · per-SKU table with sales rank · source line.

### 3.6 `04 / STUCK CASH`

**Accent:** stamp 4, `NOT SELLING`. **Visual:** the pallet treemap. **Action:** [Copy clearance list].

| Now | After |
|---|---|
| Panel header strip `PALLET · TOTAL $191.1K · EACH BOX IS ONE ITEM, SIZED BY ITS VALUE AT COST` | **Cut.** Caption: "Each box is one item, sized by its value at cost." |
| Group headers "Too much stock (still selling) $167.9K · 7 items" + `OVERSTOCK` stamp / "Not selling $23.2K · 6 slow, 1 dead" + 2 stamps | Left: "Too much stock · $167.9K" (14/600), **no stamp**. Right: **`NOT SELLING`** stamp + "$23.2K". Counts (7 items; 6 slow, 1 dead) → Details. |
| 17 cells, each a button, 1.5px ink edges, a corner glyph on every cell, thumbnails on most | **Not buttons; no corner glyphs; 2px paper gaps instead of ink edges.** Labels by cell size: ≥ 140×100 → thumbnail + name + value; ≥ 64×36 → value only; smaller → nothing. Slow cells keep the diagonal `--warning` hatch; the dead cell gets a **cross-hatch** in `--critical` + one ✕ icon (pattern differs, not just colour). |
| Pallet base rail under the treemap (reads as a scrollbar) | **Cut.** |
| Total line mono `CLEARANCE LIST · 14 ITEMS · $191.1K AT COST` + primary + `View all 14 items ▸` | Action row: "14 items to clear · $191.1K at cost" (18/600) + **[Copy clearance list]**. `View all` → Details. |
| WATCH OUT + notes + byline | → Details (this watch-out, "Trail Boot White has no recorded sale date; verify first", gets the "!" on the Details control). |

**Details (Stuck cash):** watch out · what we see · moving $119.0K vs tied up $191.1K bar (from the hero) · value by
category and by warehouse bar lists · stuck-stock table with chips (Overstock / Slow · no sale in 60+ days / No sale on
record) · ageing bar · source line.

### 3.7 `05 / DATA CHECK` + footer

**Accent:** none. **No panel.**

| Now | After |
|---|---|
| QC slip: bordered label, header strip `QC CHECK · 5 SOURCES · 52 ITEMS · HISTORY …`, barcode, `WARNING · 3 ISSUES` chip, "3 data issues to fix · Runs daily … · Updated …" | Headline "Can I trust today's numbers?" stays. Under it, one line (16): warning icon + **"3 data issues to fix. Figures are generated sample data, not real."** Strip, barcode and chip **cut**. |
| 3 issue rows with printed ✕/! boxes, mono SKU, mono `WHO FIXES IT` field | **→ Details** as a plain list: SKU (mono) · issue sentence · "Who fixes it: The ERP/accounts owner" (sans). |
| `Full details ▸` + `Sources & method ▸` | **One `Details`** holding: issue list, full issue text, "5 sources · 52 items · history Sep 28 – Dec 27, 2026 · runs daily at 12:01 PM ET · updated Dec 27, 9:28 PM ET", file names, forecast formula, credits (fonts, Open Peeps CC0, Anime.js, three.js). |
| Footer "Sample data: figures are generated, not real." | Footer: "Demo Store (US) · daily inventory report · Dec 27, 2026". (The sample sentence is now in the data line above and the app bar.) |

### 3.8 Shared parts

- **Item popover (hang tag):** keeps the punched hole and sticker shadow (it floats, it's not a section). Header: SKU in
  mono + category in sans. Facts in sans (was mono field/value pairs). Still ≤ 4 facts + sparkline.
- **Toast:** sans 14: "Copied 5 purchase orders · $57,820.80".
- **Copy modal:** unchanged except the mono header becomes a sans 18/600 title.

---

## 4. Control inventory after (replaces v3 section 4 where it differs)

| Region | Visible controls (Details closed) | Inside Details (still keyboard-reachable) |
|---|---|---|
| App bar | brand, 5 tabs, status, theme = **8** | — |
| Hero | **[Review today's orders]** (P), 7 thumbnails (T), 3 vitals (links) = **11** | — |
| Plan | 12 checkboxes, [Copy plan] (S) | — |
| Order | **[Copy all purchase orders]** (P), Details | 5 × Copy PO, chart/table row thumbnails (T) |
| Run-outs | **[Copy rush list]** (P), Details | table row thumbnails (T) |
| Sales | Details | chart crosshair, mover thumbnails (T) |
| Stuck cash | **[Copy clearance list]** (P), Details | table row thumbnails (T) |
| Data | Details | — |
| Overlays | popover ×, modal Done | — |

**Cut controls:** `link-runouts`, 5 × `sup-{i}-toggle`, 5 × `sup-{i}-copy` on the surface (moved), `arrive-more`,
`runouts-more`, `mv-more`, `stuck-more`, 4 × `notes-*`, `dq-more` + `src-more` (merged), 4 × `plan-go-*`,
4 × `plan-more-*`, `sample-chip` (merged into status), 29 calendar tiles + truck marks, 51 map tiles + 3 warehouse
marks, 17 treemap cells, every thumbnail badge. The one-orange-per-screen rule (v3 D1) is unchanged: 4 primaries.

---

## 5. Acceptance targets (I review against these; measure with the methods in section 0)

| # | Target | Now | New |
|---|---|---|---|
| K1 | Distinct font sizes, 1440 and 375 separately, Details closed **and** all open | 12–13 | **≤ 6** each (64/30/18/16/14/12; 40/22/18/16/14/12 on mobile) |
| K2 | Stamps on the page (all Details open) | 9 | **≤ 4**, exactly the 4 in 2.2 |
| K3 | Mono text fragments in the DOM (incl. closed Details and SVG text) | 1,278 | **≤ 300** (−77%) |
| K4 | Visible mono fragments, Details closed, whole page | 317 | **≤ 40** |
| K5 | Mono UPPERCASE outside section tags, SKUs, the hero strip and the 4 stamps | many | **0** |
| K6 | `<button>` elements in the DOM | 265 | **≤ 45** (−83%) |
| K7 | Words on the first screen, 1440×900 / 375×812 | 196 / 144 | **≤ 60 / ≤ 60** |
| K8 | Bordered boxes (four-sided border, excluding buttons, stamps, chips, inputs), Details closed | 55 (35 nested) | **≤ 6, 0 nested** (hero label, plan sheet, Order, Run-outs, Sales, Stuck panels) |
| K9 | Visible sticker shadows, Details closed | 20 | **≤ 5** (hero label + 4 primaries) |
| K10 | Barcodes / header strips / perforations | 7 / 10 / 4 | **1 / 1 / 1** (all on the hero label) |
| K11 | Section gap (`padding-top`) | 48 | **112** desktop, **72** mobile |
| K12 | Each section surface = tag, headline, 1 visual, ≤ 1 action row, 1 Details | 7 layers | yes, for Order, Run-outs, Sales, Stuck cash, Data |
| K13 | Every value on today's page still reachable (v3 E6) | — | yes; list any you could not place |
| K14 | Page height, all Details closed | **5,250** / **8,055** | **≤ 4,500** at 1440 / **≤ 5,800** at 375 |
| K15 | v3 D1 (one orange per viewport), D9 (rule 18), E2–E5 (no sideways scroll, AA both themes, no console errors, reduced motion) | pass | still pass |

**Region height budgets (desktop / 375, including each section's top gap):**

| Region | Now | New |
|---|---|---|
| App bar + hero | 808 / 1,073 | **= 900** (fills the screen) / **≤ 1,000** |
| 00 Plan | 394 / 721 | ≤ 480 / ≤ 900 |
| 01 Order | 1,283 / 1,365 | **≤ 680** / ≤ 760 |
| 02 Run-outs | 676 / 1,377 | ≤ 620 / ≤ 1,100 |
| 03 Sales | 836 / 1,450 | ≤ 720 / ≤ 600 |
| 04 Stuck cash | 698 / 1,127 | ≤ 640 / ≤ 800 |
| 05 Data + footer (to page end) | 556 / ~880 | ≤ 400 / ≤ 420 |
| **Total** | **5,250 / 8,055** | **≤ 4,500 / ≤ 5,800** |

Plan and the first screen grow slightly on purpose (whitespace); Order, Sales, Data and the mobile page shrink most.

---

## 6. Notes for the designer

- Do the cuts in this order: (1) app bar + hero, (2) build the shared `Details` component once and move every watch-out,
  notes block, byline, secondary visual and table into it, (3) Order rows, (4) strip mono and sizes page-wide,
  (5) calendar / map / treemap interactivity and badges, (6) spacing.
- Don't add new decoration to fill the space you free up. Empty paper is the point.
- Re-measure K1–K15 with the scripts' methods from section 0 and paste the numbers in your changelog, with screenshots
  at 1440×900 and 375×812 in Day and Night. Then send it back to me.
