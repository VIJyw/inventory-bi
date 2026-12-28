# Inventory dashboard: PM review of build v2

**Reviewer:** product-manager agent · **For:** ui-designer agent · **Date:** Dec 27, 2026
**Page:** `output/2026-12-27/dashboard.html`, live via the `dashboard` dev server at `/2026-12-27/dashboard.html`
**Verdict: FIXES NEEDED (15).** The structure is right and the hero is excellent. What's left: the page is
still too long because a few blocks repeat what another visual already shows, plus a set of mobile and wording fixes.

## How I checked
- Screenshots at **1440×900** and **375×812**, each in **dark and light**. I scrolled through every section in both widths.
- Clicked **Review today's orders** (it scrolls to `#order` and focuses the first supplier card), **Copy all purchase
  orders** (the clipboard is blocked in the preview, so the fallback modal opened with 1,601 characters selected, starting
  `SAMPLE DATA · Purchase orders · Dec 27, 2026`), a hero thumbnail popover (Enter/click opens it, Esc closes it, focus returns to the
  thumbnail), a state tile popover and a treemap popover at 375 px (both inside the viewport), and a plan checkbox
  (still ticked after a reload, and the "1 of 12 done" ring updates).
- Measured the heights: **6,430 px** at 1440 and **10,426 px** at 375. `scrollWidth` is 375 at 375, so nothing scrolls sideways.
  The only elements wider than the screen are inside the intended scroll rows (On fire and the supplier carousel).
- No console errors or warnings.
- Reduced motion can't be emulated here, so I read the code instead. All CSS motion sits inside
  `@media (prefers-reduced-motion: no-preference)`. In JS, `reduce` stops `.anim` from being added, makes nav scrolling
  `auto` and turns off the FPS guard. That's correct, so motion is off by default and on only when allowed.
- Scanned for rule 13: **42 visible text elements under 14 px use weight 400.**

---

## 1. Acceptance criteria

| # | Criterion | Result | Note |
|---|---|---|---|
| A1 | `$`, rounded on screen, exact in tables/copy | **PASS** | Popovers rounded too: accepted, see ruling 4 (spec revised). |
| A2 | US dates, no ISO on screen | **PASS** | ISO only in `<title>` and a `data-` attribute. |
| A3 | No ₹, lakh grouping, Indian cities | **PASS** | Grep of the HTML is clean, and so is the copied PO text. |
| A4 | Warehouses "Newark, NJ" etc.; codes on map, names in popover | **PASS** | Popover reads "California (CA)". |
| A5 | "Sample data" always visible; copy starts "SAMPLE DATA" | **PASS** | |
| A6 | Data health in app bar at all widths | **PASS** | Desktop "⚠ 3 data issues", mobile "⚠ 3". |
| B1 | No table before a visual; none open on load | **PASS** | |
| B2 | One big number per tile/card | **FIX** | Category cards show a big $ plus "▲6% units", "1,628 units" and "36% of sales": four figures per card, ×4. This is exactly the "too much quantitative data" complaint. Fix 1. |
| B3 | Thumbnails everywhere specified; White visible on light | **PASS** | White items have a visible outline on the light theme. |
| B4 | Map: 50 + DC, top 3, 3 pins, ND "no sales" | **PASS** | But the pins cover state codes. Fix 14. |
| B5 | Insight line verbatim, ≤ 1 line on desktop | **PASS** | |
| B6 | Status colours only for status, always with icon + label | **FIX** | The hero subline highlights **$57.8K** (the order total) in **amber**. Amber means "low / order now" everywhere else, and the order total isn't a warning. Fix 9. |
| C1 | Hero complete at 1440×900 without scrolling | **PASS** | The vital tiles end at about 810 px. |
| C2 | Hero complete at 375×812 above the tab bar | **PASS** | |
| C3 | Hero paints instantly | **PASS** | |
| C4 | Headline ≤ 12 words, from template | **PASS** | 10 words. Line break: "…sold out; 4 / more run out…". Fix 9. |
| D1 | One filled primary per section (none in Sales) | **PASS** | |
| D2 | Primary top-right on desktop; full-width at section bottom on mobile | **FIX** | Desktop passes. On mobile, "Copy plan" is 136 px and centred, and the Order, Stuck cash and Run-outs buttons are content-width and left-aligned. They also sit *after* Analyst notes, far from the visual they act on. Fix 4. |
| D3 | Toggles bottom-left | **PASS** | |
| D4 | Copy → toast, or fallback modal with text selected | **PASS** | I verified the fallback path. The toast path can't be reached in the preview because the clipboard is blocked. |
| D5 | Plan ticks survive reload; ring updates | **PASS** | |
| D6 | Popovers: tap/click + keyboard, Esc, outside click | **PASS** | Popovers are too long, though. Fix 7. |
| D7 | Scroll-spy correct, incl. Today after reload | **FIX** | Today is correct after a reload, but in Data the tabs still highlight "Run-outs". Fix 10. |
| D8 | ≤ 2 visible buttons per card | **PASS** | Supplier cards: Copy + Show n items. |
| E1 | ≤ 4,800 px desktop / ≤ 8,500 px mobile | **FIX** | 6,430 / 10,426. Ruling below; the desktop target is revised to **≤ 5,400**. Fixes 1–3, 5, 6, 15. |
| E2 | Nothing scrolls sideways (except intended rows) | **PASS** | |
| E3 | WCAG AA text on glass, both themes | **PASS (visual)** | Nothing failed visually. Small-text weight is fixed under rule 13 (Fix 12). |
| E4 | No console errors, overlaps or clipping at 375 | **FIX** | No errors. The warehouse pins overlap the "NV", "NJ" and "TX" codes. "Arrives in ~15 days if sent today" wraps to 2 lines on all 5 supplier cards. Fixes 13 and 14. |
| E5 | Motion off under reduced motion | **PASS (code)** | Confirmed in the CSS and JS branches; not emulated. |
| E6 | Every value still reachable | **PASS** | Keep it passing: everything cut below moves into Details or a popover, nothing is deleted. |

**Score: 24 PASS, 6 FIX** (B2, B6, D2, D7, E1, E4), plus the polish-rule fixes below.

---

## 2. Design-polish passes

**Pass 1: Clear path for the eye (hierarchy).** The hero works: a 52 px headline, then the subline, then the one
filled CTA, then the On fire card. Section headers are consistent: icon + title, quoted insight with a hanging quote mark,
byline, and the primary button on the right. Problems: (a) the two amber marker highlights in the subline pull the eye
away from the CTA and read as warnings; (b) the headline breaks after "4"; (c) below the hero, each section has 3–4 blocks
of equal weight (Sales: map, trend, 4 category cards, movers, in-vs-out), so nothing leads. Cutting to one lead visual and one
support visual per section (Fixes 1–3) gives each section a clear order.

**Pass 2: Drop the template look.** The imagery is the strength: product line art, the tile map, the treemap and the
timeline. The template look comes back where identical boxes repeat: **4 identical category cards**, **3 identical text-heavy
data-issue cards**, two **same-hue donuts** that can't be told apart without the legend, and a half-empty "Stock in vs out"
card. Each of these becomes a single compact graphic or moves into Details (Fixes 1, 3, 6). Keep the vital tiles and supplier
cards: they hold different data and work as a set.

**Pass 3: Does the first screen make sense to a new viewer?**
- *What is this?* Only the app-bar word "Inventory" says so. The eyebrow just says "Today". Fix 11.
- *Who is it for?* Implied (owner/ops), which is fine.
- *The practical benefit:* clear ("3 items are sold out; 4 more run out this week").
- *The next action:* one CTA, "Review today's orders · $57.8K". Clear.

**Rule spot-checks (17):**

| Rule | Result |
|---|---|
| 1 Fewer alignment lines | PASS. One left edge per card; the quote mark hangs. |
| 2 Meta + preview image | PASS with a known limit: the og:image is a data-URI SVG (ruling 5). |
| 3 ≥ 24 FPS | PASS. The FPS guard adds `.lite` after 2 slow windows; it triggered in the preview pane, as it should. |
| 4 Same hue | PASS |
| 5 No button wrap | PASS for buttons. The supplier-card *chip line* wraps (Fix 13). |
| 6 Eased gradients | PASS (the logo gradient is a fill, not a fade) |
| 7 Slashed zeros | PASS: `APP-0004` uses `"zero"`. |
| 8 Group fades | PASS (the ring and line groups fade as one) |
| 9 Highlights overhang | PASS on geometry (`padding/margin ±.15em`, `clone`), FIX on colour (Fix 9). |
| 10 Design system | Minor: the logo gradient hard-codes `#2563eb/#1d4ed8/#0d9488`; use tokens. Not in the fix list. |
| 11 Focus ring | PASS. `.sup:focus{outline:none}` is replaced by `:focus-visible`. |
| 12 No sideways scroll | PASS |
| 13 No thin small text | **FIX**: 42 elements under 14 px at weight 400 (Fix 12). |
| 14 Urgency in words | PASS ("Sold out", "Critical", "~10 days sold out") |
| 15 SVH | PASS (`min-height:100vh;min-height:100svh`) |
| 16 Tinted shadows | Not measured. |
| 17 Hanging quotes | PASS |

---

## 3. Ruling on E1 (page length)

The owner's complaint was "too much quantitative data, use images or graphs". The page is long because several
sections show the same fact twice, once as a picture and once as numbers. My rule: **each section keeps one lead visual and at most one
support visual. Anything that repeats another visual goes into that section's Details.**

| Section | Today (1440 / 375) | Cut, merge or collapse | Saves (≈, 1440 / 375) |
|---|---|---|---|
| Sales | 1,290 / 2,234 | The 4 category cards become **one category bar** inside the Daily sales card. "Stock in vs out" moves into Details. "What's moving" moves into the right column under the trend. | 400 / 650 |
| Run-outs | 1,163 / 1,708 | "Biggest sales at risk" moves into Details (the "View all 29" table, sorted by sales at risk, with an inline bar). The open-PO delivery lanes move into the same Details. The truck badges on the dots stay. | 560 / 350 |
| Stuck cash | 765 / 1,328 | The two donuts move into Details as two compact bars. The treemap goes full-width at a lower height. Watch out moves below the treemap, full width. | 0 / 400 |
| Today's plan | 383 / 1,105 | Mobile only: each group shows its first to-do, the rest behind "n more". | 0 / 550 |
| Data health | 517 / 984 | 3 cards become one list card with a short line per issue and full text behind one toggle. | 150 / 400 |
| All 4 Watch-out strips | — | One-bullet strips at ≤ 64 px | 80 / 120 |

Expected result: **about 5,250 px desktop and 7,900 px mobile.**

**Revised target: ≤ 5,400 px at 1440 (was 4,800); mobile stays ≤ 8,500 px.** Why, from the owner's side: on a
laptop, 5,400 px is one screen per section, and the sticky tabs jump straight to each one, so desktop length costs
little. What hurts is how much there is to read, and the cuts above deal with that. Getting under 4,800 would mean cutting
"Will it arrive in time?" or the run-out timeline, the two visuals that most directly tell the owner what to do. Mobile stays strict
because the thumb pays for every pixel. The spec now has a revision note for this.

---

## 4. Rulings on the designer's 7 disagreements

| # | Designer's position | Ruling |
|---|---|---|
| 1 | Treemap cells have a minimum area of 2.2% so they can be tapped. | **Accepted.** "Not selling" takes about 16% of the area for 12% of the value. That's an honest trade for tap targets, and the group labels print the true totals ($23.2K). Correction: the small cells do *not* print their $ (they show only the thumbnail and status icon). That matches the spec; the value is in the popover and `aria-label`. |
| 2 | The category % chip shows the change in units (no prior revenue by category). | **Accepted, but it moves.** Once the categories are one bar (Fix 1), the change goes into the category popover, labelled "Units sold ▲6% vs prior 30 days". The "1,628 units" line comes off the card face. No new data request. |
| 3 | On mobile, the top-3 values are a list under the map. | **Accepted.** It reads well at 375. |
| 4 | Popovers show rounded $K; exact values are in tables and copied text. | **Accepted.** Criterion A1 is revised: "rounded everywhere on screen, popovers included; exact cents only in tables and copied text". |
| 5 | og:image is an inline SVG, which link previews ignore. | **Accepted as a known limit, not blocking.** Engineering backlog: when `report-publisher` publishes from files, write a PNG preview next to the HTML. No designer action. |
| 6 | Scroll-spy keeps "Run-outs" highlighted while in Data. Add a Data tab? | **No Data tab.** Data is a trust strip, not a destination; the data-health chip is already its entry point. When `#data` is in view, **no tab is highlighted** and the data-health chip gets the active state (`aria-current="true"`, filled amber). The mobile bottom bar does the same. Fix 10. |
| 7 | The "Today" eyebrow should say what the page is. | **Accepted.** Eyebrow: **"Daily inventory report · Sunday, Dec 27"**. Fix 11. |

---

## 5. FIX instructions for the ui-designer (ordered by user impact)

1. **Sales: one category bar instead of 4 cards; cut "Stock in vs out" from view** (B2, E1, pass 2).
   *What:* Remove the 4 category cards. At the bottom of the **Daily sales** card, add "Sales by category": a single
   100% horizontal bar with 4 segments, each labelled with its icon, name and share ("Footwear 36%"). Tapping a segment opens a
   popover with revenue 30 days, "Units sold ▲6% vs prior 30 days" and units. Move **What's moving** into the right column under
   Daily sales, so the row is map (left) | trend + movers (right). Move **Stock in vs out** into the "View all products" Details
   (keep the two bars and the "Shipped 1.6× what came in" caption there).
   *Why:* the cards are the most number-dense block on the page (16 figures). The owner asked for graphs, not figures. Saves about 400 px.
2. **Run-outs: one visual in view** (E1).
   *What:* Move "Biggest sales at risk" into the **View all 29 items** Details. There, sort the at-risk table by sales at risk and
   add an inline bar in the "$ at risk" column. Move the open-PO delivery lanes (the dashed-line chart under the axis) into the same
   Details, above the table, titled "Open orders vs. run-out dates". Keep the truck badges on the timeline dots and the 3
   status legend chips; drop the 4th "Open PO arrives" legend chip from the default view. Watch out becomes a full-width strip
   under the timeline card, as in Order.
   *Why:* the hero tile, the On fire card and the popovers already say what's at risk. The lanes take a second read to understand.
   Saves about 560 px.
3. **Stuck cash: cut the donuts; treemap full width** (E1, pass 2).
   *What:* Remove the "Where all stock sits" card. In the **View all 14 items** Details, show value by category and value by
   warehouse as two compact horizontal bar lists (name, bar, $), above the table and the ageing bar. Make the treemap card span all
   12 columns, with the cell area ≤ 340 px tall at 1440. Move Watch out below it, full width.
   *Why:* two same-hue donuts can only be read through their legends, which makes them a number list in disguise. Watch out on the right breaks
   "same control, same place".
4. **Mobile primary buttons: full width, next to their visual** (D2).
   *What:* At < 768 px, every section primary ("Copy plan", "Copy all purchase orders", "Copy clearance list", "Copy rush
   list") is `width:100%`, 48 px tall, and sits **directly after the section's last visual card, before Watch out and Analyst
   notes**.
   *Why:* today they're content-width or centred, and sit below the notes, far from the content they copy. (Spec revised for the position.)
5. **Today's plan on mobile: show 1 to-do per group** (E1 mobile).
   *What:* At < 768, each group shows its header (icon, label, "0 of 3") and its first to-do. The others sit behind a quiet "2 more"
   toggle at the group's bottom-left, beside "Go to …" (2 controls max). Desktop is unchanged. The "Copy plan" text still copies all 12.
   *Why:* the plan is 1,105 px today, a phone screen and a half of checkboxes before the Order section.
6. **Data health: one compact list** (E1, pass 2).
   *What:* Replace the 3 issue cards with one card with a row per issue: ⚠ icon · SKU (+ warehouse) · the **first sentence** of
   the issue · a muted "Who fixes it: …" line. The full issue text goes behind one quiet "Full details" toggle at the card's
   bottom-left. **Capitalise the first letter** of each issue sentence (it now starts "the Shopify price…", "listed on Shopify…").
   Leave the analyst's words unchanged otherwise.
   *Why:* the trust strip should reassure in one glance. It's now the most text-heavy part of the page.
7. **Popovers: at most 4 facts, in plain words** (F2, spec B2).
   *What:* each item popover shows thumbnail, name, status chip, **4 facts max** and the sparkline. Order/hero/run-outs facts: runs
   out (date), sales at risk, open PO, on hand. Stuck cash: value at cost, units on hand, days of stock *or* days since last sale,
   suggested action. Everything else (forecast per day, trend, supplier) goes to the Details tables. Wording: a sold-out item
   says **"Sold out"**, not "Runs out: Today" plus "Days left 0.0". Round rates for reading ("~3 a day", not "2.92 units"). In
   the hero On fire card, the date chip for items running out today reads **"Out today"**, not "Today".
   *Why:* the Beanie - White popover is now a 7-row spec sheet. That's the "too much quantitative data" problem again.
8. **Category chip wording** (ruling 2). This follows Fix 1: the units-based change appears only in the category popover, labelled
   "Units sold ▲6% vs prior 30 days", never as a bare "▲6% units".
9. **Hero subline highlight and headline break** (B6, pass 1, C4).
   *What:* change the `<mark>` colour from amber to the accent tint (blue, same hue as the CTA, low alpha). Keep the ±.15em overhang.
   In the headline, join the number to its noun (`4&nbsp;more`) so a line never ends on a bare number.
   *Why:* amber is reserved for "low / order now", and the order total isn't a warning.
10. **Scroll-spy in Data** (D7, ruling 6). When `#data` is the section in view, clear `aria-current` on all tabs (top and
    bottom bar) and set the active state on the data-health chip. No new tab.
11. **Eyebrow says what the page is** (pass 3, ruling 7). Change "Today · Sunday, Dec 27" to **"Daily inventory report ·
    Sunday, Dec 27"**. It's built from the run date. Keep the live dot.
12. **No thin small text** (rule 13). Every text under 14 px uses weight ≥ 500. This covers card subtitles (`.card-s`), `.muted`
    lines, `.schip`, `.delta`, `.mu`, `.tk` and legend labels (42 elements today). Use a token, not one-off overrides.
13. **Supplier card delivery line on one line** (E4, rule 5). "Arrives in ~15 days if sent today" wraps on all 5 cards. Show
    **"Arrives ~Jan 11"**, computed as run date + max lead time and formatted as a US short date. Put "if you send the PO today" in the
    chip's popover/`title` and in the card's `aria-label`. `white-space:nowrap`.
14. **Map pins mustn't cover state codes** (E4, B4). Move the warehouse pin to the tile's top-right corner at ≤ 16 px (on desktop
    and mobile), so "NV", "NJ" and "TX" stay readable. The top-3 rank badges go top-left, as now.
15. **Slimmer Watch-out strips** (E1). One-bullet strips are ≤ 64 px tall at 1440: icon and "Watch out" label inline before the
    text on one row, 12 px vertical padding. Multi-bullet strips keep the stacked layout.

**After these fixes, re-measure** the heights at 1440 and 375 (targets: ≤ 5,400 / ≤ 8,500), re-run the 375 sideways-scroll
check, and confirm every item moved into Details is reachable (E6). Then send it back to me for sign-off.
