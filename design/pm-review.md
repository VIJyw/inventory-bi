# Inventory dashboard: PM review of build v3 ("Shipping label")

**Reviewer:** product-manager agent · **For:** ui-designer agent · **Date:** Dec 27, 2026
**Page:** `output/2026-12-27/dashboard.html`, live at `http://localhost:8765/2026-12-27/dashboard.html`
**Previous review:** `design/pm-review.v2.md`

**Verdict: NOT APPROVED YET. 10 FIX items.** The direction is right and the hard parts work. The template look is gone,
the hero answers all four pass-3 questions on the first screen, rule 18 holds and the light theme passes AA. What blocks
sign-off: **on mobile the Order section's primary button is hidden at the end of the supplier carousel**, the run-out
calendar's PO arcs tangle, the stuck-cash treemap clips its labels and shows 4 big stamps in one view, and a few mobile
details. Motion is not reviewed (the animator owns it).

## How I checked (my own measurements, not the designer's report)
- Live page at **1440×900** and **375×812**, Day and Night. I scrolled every section at both widths.
- **Heights (all details closed):** desktop **5,393** (budget 5,400) · mobile **8,092** (budget 8,500). `scrollWidth` at 375 = **375**.
  Regions, desktop / mobile: app bar + hero 818 / 1,174 · Plan 394 / **721** · Order **1,296** / 1,273 · Run-outs **766** / **1,437**
  · Sales 849 / 1,478 · Stuck cash 703 / 1,110 · Data + footer **568** / **900**.
  The designer's Data numbers (504 / 771) leave out `main`'s bottom padding (64 / 129 px). That padding is part of
  "Data + footer", because the regions have to add up to the page total.
- **D1 (100px scroll steps):** never more than 1 `.btn.primary` in view at either width ✅. Desktop spacing: 1,456 / 1,195 / 1,570 px.
  But at 375 `po-copy-all` sits at **x = 1,572 px**, inside the carousel, so the vertical test counts a button nobody can see (FIX 1).
- **Stamp budget (B6), same scroll test:** desktop max **4** at scroll y ≈ 4,200 (`OVERSTOCK`, `SLOW…`, `DEAD`, `WARNING · 3 ISSUES`) ❌. Mobile max 3 ✅.
- **D9:** opening `sup-0-toggle` changed only label 0 (204 → 397). Labels 1–4 stayed at 204 and the slip total at 112.
  Opening `mv-more` left the map card at 514 ✅. Every toggle has its own `aria-controls`.
- **B1 grep** on the HTML and `scripts/theme/*`: 0 `backdrop-filter`, `blur(`, `feGaussianBlur`, `radial-`/`conic-gradient`, `orb`, Inter.
  No `linear-gradient`. All shadows are hard (0 blur). The one `outline:none` (`.chart .overlay`) has a focus stroke instead ✅.
- **AA:** I scanned every visible text node against its real background. Day: 0 failures. Night: **1**, the `DEAD`
  stamp on its kraft cell (3.34:1, FIX 7). Map-tile false positives checked by eye: fine.
- **Popover:** a hero thumbnail opens a hang tag (3 facts + sparkline), Esc closes it, focus returns ✅. No emoji on screen ✅.
  Meta tags all present ✅. No button text wraps ✅.

---

## Ranked list

### FIX 1. Mobile: `po-copy-all` is hidden at the end of the supplier carousel (D2, spec 3.3)
**Where:** `#order`, < 768. `.slip-total` is the 6th child of `.sups`, and `.sups` becomes the snap carousel at
`dashboard.css:756`, so the only primary for the most important section sits at x = 1,572 px, five swipes away.
**Do:** at < 768, take `.slip-total` out of the carousel. Render it after `.sups` as a full-width strip (mono total line +
`$57.8K`), then `po-copy-all` full width, 48px tall, directly under it, before the packing slip. On desktop it stays
as the 6th grid cell. Re-run D1 with a horizontal check too (`left < innerWidth && right > 0`). Mobile Order grows
by about 170px (≈ 1,440, budget 1,700: fine).

### FIX 2. Run-outs: the PO arcs tangle, and the section is 86px over budget (spec 3.4, E4, 2.6)
**Where:** `#runouts .cal-po` / `.po-arcs` (`dashboard.css:414–417`), desktop. Ten curved hairlines from the truck
marks (Jan 1–10) to tiles (Jan 17–24) cross each other. Both `PO LATE` stamps sit on top of a truck mark and the arcs.
This is the least readable picture on the page.
**Do:** (a) Drop the curves. Draw each open PO as a **straight horizontal hairline** in its own thin lane under the axis,
from the truck mark (ETA) to the run-out date tick (2–3 lanes, 14px apart; late ones `--critical`, dashed). Lower
`.cal-po` from 72px to ≤ 44px. Place each `PO LATE` stamp just right of its late line's end, never over a truck mark
or a line. (b) Merge the two Watch-out slips into **one** caution slip with one `WATCH OUT` chip and the bullets as
lines inside it, in every section that has 2+ bullets (spec 3.8 is one slip per section, not one per bullet).
Together these bring Run-outs to ≤ 680 desktop and ≤ 1,400 mobile (now 1,437). **Budget kept, so trim.**

### FIX 3. Stuck cash: the "Not selling" cells clip their names and the stamps cover them (E4)
**Where:** `#stuck` treemap, desktop. 7 cells about 70×65px show `Lo... - Olive`, `Su... - Bl...`, `Trail Boot -...`,
`Canv...`, `Scent.`. The `DEAD` stamp covers the top of the Trail Boot - White cell. The `SLOW · NO SALE IN 60+ DAYS`
stamp covers the top cells' corners.
**Do:** In any cell under 110px wide or 60px tall, show **thumbnail + mono value only**. The name goes in the popover,
which is already one tap away. Never show a truncated name. Move the `DEAD` stamp into the "Not selling" group header
line, right after `SLOW…`. Its cell keeps the critical hatch and ✕ icon, so the link stays clear and the stamp covers
no cell content. Keep the corner glyphs.

### FIX 4. Four big stamps in one desktop viewport (B6, spec 2.3)
**Where:** desktop at scroll y ≈ 4,200–4,400: the 3 pallet stamps plus the QC slip's `WARNING · 3 ISSUES` (`.qc-stamp`).
**Do:** render the QC slip's status as the **flat stamp chip** (single 1.5px border, not rotated, no thunk). Keep the word
and icon, and give it the same spot at the head of the slip. The app bar already carries the same status, so nothing is
lost. I've updated spec 2.3 to match. Also fix the source text `3 ISSUEs` (it reads "issue-s" in copy and to screen
readers): output `3 issues` and let CSS uppercase it.

### FIX 5. Mobile Stuck cash: the stamps sit on the wrong boxes
**Where:** `#stuck`, < 768. Both group headers and both group stamps stack above the treemap. The yellow
`SLOW · NO SALE IN 60+ DAYS` stamp then lands directly on top of the overstock cells (Trail Boot - Olive, Socks), and
`OVERSTOCK` floats two lines above with no boxes under it. A new viewer reads the overstock as slow.
**Do:** at < 768 lay the pallet out as **two stacked blocks**: "Too much stock" header + `OVERSTOCK` + its cells, then
"Not selling" header + `SLOW…` + its hatched cells (with `DEAD` on its cell). One hairline pallet base under both.
Keep the treemap ≤ 420px tall in total (spec 3.6).

### FIX 6. Mobile Run-outs: the late POs lose their word, and the truck marks overlap tiles (rule 14, E4)
**Where:** `#runouts` vertical strip, < 768. Both `.po-st` stamps render at 0×0, so the 2 late POs show only a truck
mark. Truck marks also overlap the bottom-right of tiles on Jan 3, Jan 8 and Jan 19.
**Do:** in the vertical strip, put the truck mark **after** the item's tiles on its ETA row, with a gap. For the 2 late
POs, add the `PO LATE` stamp chip after it (chip, not big stamp, which keeps the mobile stamp budget at 3). Tiles and
marks must not overlap anywhere.

### FIX 7. Night: the `DEAD` stamp fails AA on its kraft cell (E3)
**Where:** `.stamp.critical.dead-st` on the night `--kraft` cell: `#FF7A66` on `#5A4A33` = **3.34:1** (needs 4.5:1, 12px text).
**Do:** give the stamp a `--label` fill (as the other stamps have on paper) so the word sits on label, not kraft.
Re-measure ≥ 4.5:1 in both themes.

### FIX 8. Field rows break in the wrong places (rule 5 spirit, pass 1)
**Where:** (a) Desktop hero header strip: it wraps to 2 lines and line 2 starts with a bare `·` (`· UPDATED DEC 27, 6:56 PM ET`).
(b) Mobile supplier contact line: `(615)` / `555-0164` splits across lines. (c) Mobile QC header: `HISTORY SEP` / `28 – DEC 27, 2026`.
**Do:** wrap each field (name + value) in an element with `white-space:nowrap`. Draw separators as `::before` on fields
2…n and hide them when the field starts a line, or use `gap` with no separator characters at all. Phone numbers and date
ranges never break. On desktop the hero strip should fit on one line: shorten `STORE DEMO STORE (US)` to
`DEMO STORE (US)` (the field name repeats the value) before shrinking anything else.

### FIX 9. Legends are styled as stamp chips, which waters down the status vocabulary (B6, pass 2)
**Where:** hero ticket `STOCK HEALTH` legend (`11 CRITICAL`, `3 LOW`, `31 OK` in bordered chips) and the run-outs legend
(`RUNS OUT BEFORE ANY ORDER CAN ARRIVE`, `ORDER NOW · STILL TIME`, `OPEN PO ARRIVES IN TIME` in bordered chips).
**Do:** render legend entries as **icon + mono word with no border** (status colour on the icon, `--ink` text).
Bordered chips are only for real item status, using the words in spec 2.3. Then a chip always means "this item's
status", and the legends stop reading as six extra badges.

### FIX 10. Mobile calendar week labels repeat and overrun the window
**Where:** `#runouts` vertical strip group headers: `WEEK OF JAN 3 · JAN 3 – JAN 9` says Jan 3 twice, and the last group reads
`JAN 24 – JAN 30` although the strip ends Jan 26.
**Do:** label groups `DEC 27 – JAN 2`, `JAN 3 – 9`, `JAN 10 – 16`, `JAN 17 – 23`, `JAN 24 – 26`, with the first group
prefixed `THIS WEEK ·`. Clamp the last range to the strip's end date.

### ACCEPT 11. Over-budget regions, rebudgeted (spec 2.6 updated)
- **Order desktop 1,296 / 1,250:** accepted, budget **1,300**. It holds two visuals (label stack + packing slip). Each is
  already tight, and the page total still fits.
- **Plan mobile 721 / 600:** accepted, budget **730**. Four groups with one to-do each plus a full-width Copy plan is
  the minimum. Mobile has 400px of headroom.
- **Data + footer 568 / 450 desktop, 900 / 750 mobile** (measured to the page end, see "How I checked"): accepted,
  budgets **580 / 920**. Three issues with "who fixes it" are the trust content. Cutting them would hide it. The mobile
  padding clears the bottom tab bar.
- **Run-outs is not accepted:** trim it per FIX 2.
- New totals stay ≤ 5,400 / ≤ 8,500 (expected after the FIXes: about 5,310 desktop, about 8,200 mobile).

### ACCEPT 12. The Data jump lands with Stuck cash's orange button still in view
`#data` + footer (568px) is shorter than a 900px viewport, so `dq-chip` scrolls to the page end (y = 4,493), and
`Copy clearance list` (y 4,689–4,735) shows above the QC slip. D1 still holds: one orange in view, and Data's own section
has none. Padding the page bottom by about 330px to fix it would cost more than it gains. Accepted as is.

### ACCEPT 13. The hero art panel has a flat kraft-tint backdrop
Spec 3.1 says "no card". The panel has no border, no radius emphasis and no shadow. It reads as a floor/wall behind
the clerk and the boxes, not as a card, and it anchors the tape strip. Accepted.

### NICE 14. Small polish
- The calendar's `TODAY` label is 10.5px mono. Raise it to 11px, the mono floor in DESIGN.md §3.
- `og:image` is a `data:` SVG. Most link unfurlers ignore data URIs and SVG. Bundle a 1200×630 PNG when the page
  is published from files (rule 2).

---

## Criteria summary

| Area | Result |
|---|---|
| A Locale & trust | PASS (US dates and $, `SAMPLE DATA` and data status in the app bar at both widths) |
| B1–B3, B5, B7–B8 Look | PASS (grep clean, tokens, fonts, orange only in allowed places, imagery present) |
| B4 No identical-card rows | PASS |
| B6 Stamps | **FIX** 4, 9 |
| C1–C4 First screen | PASS (desktop hero ends at 818px; mobile `cta-orders` bottom 637 < tab bar 753; pass 3 answered) |
| D1 One orange per screen | PASS on the vertical test, but see FIX 1 |
| D2 Primary placement | **FIX** 1 (mobile Order) |
| D3, D5–D9 | PASS (D4 not re-tested this round; unchanged since v2) |
| E1 Heights | Total PASS; regions FIX 2 + ACCEPT 11 |
| E2 No sideways scroll | PASS (375) |
| E3 AA | **FIX** 7 (Night `DEAD`) |
| E4 No overlaps/clipping | **FIX** 2, 3, 6 |
| Review pass 1 (hierarchy) | PASS: headline 64 → subline 18 → one orange CTA, in that order |
| Review pass 2 (no template) | PASS, apart from FIX 9 |
| Review pass 3 (first screen) | PASS: what (`REPORT DAILY INVENTORY` + date), for whom (`FOR STORE OWNER & OPS`), benefit (headline + subline), action (`Review today's orders · $57.8K`) |

Send it back after FIX 1–10 with the re-measured heights (to the page end), the D1 test with the horizontal check, the
stamp-per-viewport count and the Night AA result for the stamps.
