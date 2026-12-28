# DESIGN.md: "Field notes"

The style file for every page this project makes (dashboard, email, Notion export). It follows the
DESIGN.md convention (getdesign.md / awesome-design-md): an AI design agent reads this file **before**
touching any markup, and must not invent tokens outside it.

**Idea in one line:** a calm working tool. A cool green-grey canvas, white panels, dark green-black ink and
**one blue accent**; green and red appear only as status. The data is the decoration.

**Where it lives:** `scripts/build_dashboard.py` writes the page, with `scripts/theme/dashboard.css` and
`scripts/theme/dashboard.js` inlined. Change those, never `output/<date>/dashboard.html` or the repo's `index.html`:
the daily run rebuilds them.

**History:** replaced the "Shipping label" style (paper, kraft, stamps, barcodes) on Dec 28, 2026.

---

## 1. Never use these
- Glass, `backdrop-filter`, blur, glowing orbs, mesh or aurora gradients, neon, purple-to-pink anything.
  The owner rejected that look as "the regular AI backdrop template". Sticky bars are solid `--surface`.
- Decorative gradients. The only gradients allowed are the chart's area fill (accent fading to transparent)
  and the skeleton shimmer.
- A second accent colour. Status colours (`--pos`, `--neg`) are never used for decoration or for "action".
- Emoji as icons. Illustrations, mascots, 3D objects, photos.
- Inverting the light palette to get dark mode. Dark has its own values (section 2).
- Animating anything the reader didn't ask for, apart from the one-time load motion (section 7).

## 2. Colour tokens

Defined once in `dashboard.css` (`:root`, `:root[data-theme="dark"]`, and the same dark values inside
`@media (prefers-color-scheme: dark)` for readers who haven't picked a theme).

| Token | Light | Dark | Use |
|---|---|---|---|
| `--canvas` | `#EEF1EE` | `#0E1412` | page background |
| `--surface` | `#FFFFFF` | `#151D1A` | panels, sidebar, top bar, popovers |
| `--surface-2` | `#F5F7F5` | `#1A2420` | table headers, inputs, quiet fills |
| `--ink` | `#14201B` | `#E5ECE8` | text, icons, crosshair |
| `--muted` | `#4B5953` | `#A6B3AD` | secondary text, axis labels, captions |
| `--line` | `#DBE1DC` | `#25302C` | borders, dividers |
| `--accent` | `#2F49D1` | `#8E9DFF` | THE accent: primary button, links, selected tab, chart series, focus ring |
| `--on-accent` | `#FFFFFF` | `#0E1412` | text on an accent fill |
| `--pos` | `#16774C` | `#4FC48C` | status only: up, OK, arrives in time |
| `--neg` | `#BE3A2B` | `#FF8170` | status only: down, sold out, critical, late |

Chart, shadow and skeleton tokens, each set separately per theme:

| Token | Light | Dark |
|---|---|---|
| `--chart-grid` | `#E5EAE6` | `#1E2824` |
| `--chart-axis` | `#C9D1CB` | `#2E3A35` |
| `--chart-area` | accent at 16% | accent at 24% |
| `--chart-dim` | `#C3CCC6` | `#3A4842` |
| `--chart-xhair` | `#14201B` | `#E5ECE8` |
| `--sh-1` (resting) | soft 1–2px ink shadow at 3–5% | 1px black edge at 35% |
| `--sh-2` (raised: popover, palette, full view) | 40px blur, ink at 24% | 48px blur, black at 70% |
| `--skel` / `--skel-hi` | `#E3E8E4` / `#F1F4F1` | `#1C2622` / `#24302B` |

Derived tints (never new hex values): every soft fill is one token mixed into `--surface` with `color-mix`:
`--accent-soft`, `--pos-soft`, `--neg-soft`, `--neutral-soft`, `--hover` (ink 4%), `--press` (ink 8%).
Ramps: `--m1`…`--m5` (accent 10 → 88%) for the sales map and ageing; `--n1`…`--n4` (ink 82 → 16%) for categories.

Rules:
- **Accent means "act here" or "this is selected", never "status".** Status is always a word plus an icon on a
  `-soft` chip, so it never depends on colour alone.
- **Warning has no colour of its own.** "Reorder soon", "slow" and data warnings use ink on `--neutral-soft`
  with a `!` icon. Only good (green) and bad (red) are coloured.
- Every text colour passes WCAG AA (4.5:1) on `--canvas`, `--surface` and `--surface-2` in both themes.
- **Theme:** follow the OS setting until the reader picks one with the top-bar toggle; then remember it in
  `localStorage` (`inventory-dashboard-theme`) as `data-theme` on `<html>`. The switch cross-fades colours
  (a short colour transition) and is instant under reduced motion.

## 3. Type
Google Fonts, two families:
- **Display: `Bricolage Grotesque`** (500–800). Headlines, section titles and big numbers. Sentence case,
  weight 650–700, slight negative letter-spacing.
- **Body: `Instrument Sans`** (400–700). Everything else: body, labels, chips, tables, axis ticks.
  Body is 16px/1.5; nothing is below 11px (map tiles, tab-bar labels), and text under 14px is weight 500 or more.
- **Tabular figures for every number:** `font-variant-numeric: tabular-nums` is set on `body`, so columns,
  counters and axis labels never jiggle.
- No monospace and no ALL-CAPS field labels; small labels are sentence case in `--muted`. Section tags
  (ORDER, RUN-OUTS…) and status chips are the uppercase exceptions: small, weight 600, with an icon.

Display sizes: 40 (hero headline) / 32–30 (big numbers) / 24 (section headline) / 20–17 (panel titles).
On phones the hero headline is 30 and key numbers 24.

## 4. Shape and depth
Corner radius goes down one step at each level:

| Level | Radius | Examples |
|---|---|---|
| Shell | `--r-shell` **16px** | sidebar, top bar, phone tab bar, full-view calendar, command palette |
| Panel | `--r-panel` **12px** | every section panel, the trend chart, popovers, empty states |
| Control | `--r-ctl` **8px** | buttons, search field, segmented control, inputs |
| Chip | `--r-chip` **6px** | status chips, keyboard hints, tooltips, map tiles |

Panels are `--surface` with a 1px `--line` border and `--sh-1`. Only things that float above the page
(popover, palette, full view, phone tab bar) get `--sh-2`.

## 5. Layout

```
┌───────────┐ ┌─────────────────────────────────────────────────────────┐
│ Inventory │ │ Demo Store (US)    [Search SKU, product...  Ctrl K]  ! i ☾ │  top bar
│           │ └─────────────────────────────────────────────────────────┘
│ ▌Today    │   [stale-report banner, only when the run is > 24 h old]
│  Order    │   SAMPLE DATA · Daily inventory · Updated ...
│  Run-outs │   3 items are sold out;                  [Review orders $57.8K]
│  Sales    │   4 more run out this week.
│  Stuck    │ ┌─────────────────────────────────────────────────────────┐
│  Data     │ │ Sales per day                             [30 d | 90 d] │
│           │ │           /\      /\         /\   hero trend chart      │
│           │ ├─────────────┬─────────────┬─────────────┬───────────────┤
│           │ │ Sales       │ Sales at    │ Cash on     │ Units sold    │  key numbers
│           │ │ $407.7K     │ risk $77.7K │ $310.1K     │ 7,813         │  = chart tabs
│           │ └─────────────┴─────────────┴─────────────┴───────────────┘
│           │   On fire, Today's plan, then Order, Run-outs, Sales,
│ < Collapse│   Stuck cash and Data check as panels
└───────────┘
```

- **Sidebar** (232px, sticky): the six sections (Today, Order, Run-outs, Sales, Stuck cash, Data check). A
  highlight slides to the section on screen (scroll-spy). "Collapse" shrinks it to 72px icons with tooltips
  on hover and focus; the choice is remembered (`inventory-dashboard-sidebar`). Tablets (768–1023px) always
  show icons.
- **Top bar** (sticky, solid): store name and date, search (opens the palette), data-check chip,
  "Sample data" chip, theme toggle.
- **Hero:** the headline, then one large trend chart with the four key numbers below it as tabs.
- **Sections** keep their order and content; each is a section tag, headline and analyst line, then panels.
  The sales map and summary sit side by side (7 / 5 columns); supplier orders are a two-column grid.
- **Phones (< 768px):** no sidebar; a floating bottom tab bar with the first five sections (Data check is
  reached by scrolling or the palette). Key numbers are a 2×2 grid; the run-out calendar becomes a
  week-by-week list; wide tables scroll inside their panel.
- **Any grid that holds expandable cards uses `align-items:start`.** Opening one card must not resize the others
  (bug reported by the owner on Dec 27, 2026). Each expandable has its own `aria-controls` id.
- Max content width 1240px; 20px gutters (14px on phones).

## 6. Charts and components

**Hero trend chart** (drawn in the browser from the `trend-data` JSON the builder writes)
- One SVG path that **morphs** between metrics and between 30 and 90 days: every series is resampled to the
  same 2,582 points, so a switch tweens the points (560ms) instead of redrawing. Bars are traced by the same path.
- Metrics: **Sales** per day and **Units sold** per day (30 or 90 days); **Sales at risk** as a running total
  over the next 30 days (the 30/90 switch is disabled); **Cash on shelves** as four bars by time since last
  sale, each labelled with its value (no time range, because only today's value is recorded).
- Hover, or focus the chart and use ← → (Home / End), to move a dashed crosshair with a tooltip; the value is
  also announced to screen readers.
- Accent line 2px, area fill `--chart-area` fading to transparent, grid `--chart-grid`, axis text `--muted` 12px.
- **Skeleton:** only this chart gets one, because it is the only thing drawn after load. It is shaped like the
  final chart (axis lines and a wave) and is hidden when JavaScript is off.

**Key numbers:** four `role="tab"` buttons (roving tabindex, arrow keys). Label 13px muted, value 30px
Bricolage, a note with a `--pos` / `--neg` arrow where there is a change. The selected tab gets an accent bar on top.

**Panels:** each section keeps its existing pieces, restyled: supplier PO cards, "Will it arrive in time?",
the run-out calendar, the US sales map, sales summary and movers, the stuck-cash pallet (treemap), the data check.

**Run-out calendar full view:** an Expand button opens the calendar fixed over the page (16px inset, shell
radius) with the open-order timeline and the full table. Focus moves in and is trapped; Esc or Close returns
focus to the Expand button. Phones show the week-by-week list instead.

**Command palette (Ctrl+K / ⌘K, or the search field):** jumps to any section and finds a product by SKU or
name; Enter on a product opens its detail popover. ↑ ↓ move, Enter opens, Esc closes.

**Empty states:** a panel with a check icon, one sentence, and the next step as a link:
"Nothing sold out today", "No reorders needed today", "Nothing runs out in the next 30 days",
"No cash stuck on shelves", "No data issues". When there is nothing to order, the hero says
"No orders needed today." instead of "0 items, $0".

**Stale-report banner:** when the report is more than 24 hours old (checked in the browser against the
`data-gen` time), a red-tinted banner under the top bar says how old it is and how to re-run it.

**Buttons:** primary is a solid accent fill with `--on-accent` text, 44px tall, **one per screen**. Secondary is
`--surface` with a `--line` border. Links are accent text with a small ▸. Every control has hover (`--hover`
or `--accent-hover`), press (`--press` or `--accent-press`) and a visible `:focus-visible` ring:
2px `--accent`, offset 2px.

**"Sample data"** stays labelled in three places: the top bar chip, the hero eyebrow chip and the footer line.

## 7. Motion
Motion confirms what the reader did; it never performs on its own.
- **Once on load:** numbers count up, the hero chart draws in, and panels marked `.viz` grow their bars and
  tiles the first time they scroll into view. Each finishes within about a second.
- **After that, only in response to the reader:** chart morph and crosshair, sidebar highlight, theme
  cross-fade, palette and popover open and close, calendar expand, toggles.
- Animate only `transform`, `opacity` and colour. Ease `cubic-bezier(.2,.8,.2,1)`.
- **`prefers-reduced-motion: reduce` turns all of it off:** numbers and charts appear in their final state,
  morphs become instant swaps, and transitions are removed.
- No animation libraries; the page is plain CSS and vanilla JS.

## 8. Toolkit decisions
The dashboard is **one static HTML file** that Python writes every day and that also works as an email and a
hosted page, so only things that need no build step fit:

| Resource | Used? | How |
|---|---|---|
| Google Fonts (Bricolage Grotesque, Instrument Sans) | ✅ | the two families above, with system-font fallbacks |
| Line-art product icons (`scripts/theme/icons.py`) | ✅ | product thumbnails and UI icons, drawn in `currentColor` |
| getdesign.md / awesome-design-md / Refero Styles | ✅ | the format of this file |
| Anime.js, three.js, Open Peeps, tape / stamp / barcode art | ❌ | belonged to the old "Shipping label" style; removed |
| React Bits, Motion Primitives, Aceternity UI, Magic UI, shadcn/ui, 21st.dev, mapcn | ❌ for now | React/Tailwind kits need a React app and a build step, which a daily emailed HTML file doesn't have |
