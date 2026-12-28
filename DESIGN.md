# DESIGN.md: "Shipping label"

The style file for every page this project makes (dashboard, email, Notion export). It follows the
DESIGN.md convention (getdesign.md / awesome-design-md): an AI design agent reads this file **before**
touching any markup, and must not invent tokens outside it.

**Idea in one line:** the report looks like the things in the warehouse it reports on: shipping labels,
packing slips, rubber stamps and kraft boxes. Warm paper, black ink, one safety-orange accent.

**Why:** the owner rejected the dark navy glassmorphism with glowing orbs as "the regular AI backdrop
template". This direction is made from the subject itself, so it can't be mistaken for a template.

---

## 1. Never use these
- Glass, `backdrop-filter`, blur, glowing orbs, mesh or aurora gradients, neon, purple-to-pink anything.
- Decorative gradients of any kind. The only allowed gradient is an eased scrim/fade (polish rule 6).
- Rows of identical rounded cards with an icon in a circle on top (the "bento template").
- Pill-shaped everything. Pills are only for small chips.
- Emoji as icons. Stock 3D blobs.

## 2. Colour tokens

| Token | Light ("day shift") | Dark ("night shift") | Use |
|---|---|---|---|
| `--paper` | `#F4EFE6` | `#16140F` | page background |
| `--label` | `#FBF8F2` | `#201D17` | cards, labels, tables |
| `--kraft` | `#D9C3A0` | `#5A4A33` | box art, tape, quiet fills |
| `--ink` | `#141414` | `#EFE8DA` | text, borders, main chart series |
| `--ink-2` | `#4A4740` | `#B9B0A0` | secondary text |
| `--ink-3` | `#665F55` | `#968E80` | axis labels, captions (≥ 14px or weight ≥ 500) |
| `--rule` | `rgba(20,20,20,.14)` | `rgba(239,232,218,.16)` | hairlines, perforations |
| `--orange` | `#FF5A1F` | `#FF6A33` | THE accent: primary button, today's highlight, "you act here" |
| `--orange-ink` | `#141414` | `#141414` | text on orange (contrast ≥ 6:1) |
| `--critical` | `#B42318` | `#FF7A66` | status only: sold out, critical, runs out ≤ 7 days |
| `--warning` | `#8A5600` | `#E8B04A` | status only: reorder soon, slow |
| `--good` | `#276B41` | `#6CC48E` | status only: OK, arrives in time |
| `--focus` | `#0B57D0` | `#8AB4FF` | focus ring only |

Rules:
- **Orange means "action", never "status".** Status is always a stamp with a word plus an icon (polish rule 14).
  Orange and critical red never sit side by side as the only difference between two things.
- **Orange is never text** on paper or label (2.7:1). It is a fill (button, highlight, tape, map tile) with ink on top.
- Every text colour above passes WCAG AA (≥ 4.5:1) on `--paper`, `--label` and a 30% kraft tint in both themes (checked Dec 27, 2026 after the PM flagged the first values).
- One accent. A second hue appears only in charts as status, or as a muted ink tint.
- Shadows are **hard and short, never blurry glows**: `2px 2px 0 rgba(20,20,20,.9)` for a raised label
  ("sticker"), `0 1px 0 var(--rule)` for flat rows. In dark mode use `rgba(0,0,0,.6)`.
- Paper grain: one inline SVG `feTurbulence` noise layer at 3–5% opacity on `--paper`. No other background art.
- Validate every chart palette with the dataviz validator against `--label` in both themes.

## 3. Type
Google Fonts, three families:
- **Display: `Archivo`** (variable, `wdth` 62–125, `wght` 500–900). Headlines use `wdth 75–85`, `wght 800`,
  `letter-spacing -0.01em`, sentence case. Big numbers use `wdth 100`, `wght 700`, tabular.
- **Body: `IBM Plex Sans`** 400/500/600. Body is 16px/1.5; small text is never below 13px, and below 14px it is weight ≥ 500.
- **Label/code: `IBM Plex Mono`** 500/600. Used for SKUs, PO numbers, dates on labels, the "FROM / TO / QTY" field names
  (UPPERCASE, 11–12px, `letter-spacing .08em`), stamp text and chart axis ticks. Slashed zero: `font-feature-settings:"zero" 1`.

Scale: **six sizes only**: 64 / 30 / 18 / 16 / 14 / 12 (desktop); on ≤ 767px 40 / 22 / 18 / 16 / 14 / 12. See section 9.

## 4. Signature components

**Label card** (replaces the glass card)
- `--label` background, `1.5px solid var(--ink)` border, radius **6px**, sticker shadow.
- A header strip: a mono UPPERCASE field row such as `FROM CAROLINA TEXTILE CO · SHIP TO NEWARK, NJ · PO DRAFT`.
- **Perforated divider** between sections of a card: a dashed `var(--rule)` line with two half-circle notches cut
  from the card edges (radial-gradient mask or two pseudo-elements in `--paper`).
- An optional **barcode** in a corner: an SVG generated deterministically from the SKU or supplier name
  (`aria-hidden="true"`, decorative only, max 120×28).

**Stamp** (the status badge)
- Mono UPPERCASE 12–13px/600, a 2px double border in the status colour, radius 3px, rotated −3° to −5°
  (alternate per item so they don't line up), and a subtle ink-wear mask (an SVG noise mask at 15%).
- Always a word: `SOLD OUT`, `ORDER TODAY`, `RUNS OUT IN 2 DAYS`, `ARRIVES IN TIME`, `STUCK 120+ DAYS`.

**Tape**
- A kraft strip (`--kraft`, 70% opacity, slightly rotated, ragged ends via `clip-path`) holding a hero
  illustration or a "Today's plan" note to the page. At most two per screen.

**Buttons**
- Primary: solid `--orange`, `--orange-ink` text, 1.5px ink border, sticker shadow, radius 6px, 44px min height.
  Pressed state: shadow to 0 and translate 2px 2px (like pressing a sticker down). **One primary button per screen.**
- Secondary: transparent, 1.5px ink border, same shape.
- Quiet toggle ("Show 4 items"): mono 13px with a ▸ that turns 90° on open, no border, underline on hover.
- All buttons: `white-space:nowrap`, never wrap; `:focus-visible` ring `2px solid var(--focus)` offset 2px.

**Checkbox (Today's plan)**
- A square box drawn in ink; when checked, an orange hand-drawn tick draws itself (SVG stroke-dashoffset),
  and the row text gets an ink strike. Styled after Uiverse CSS checkboxes (MIT), rewritten to these tokens.

**Tables** look like a packing slip: mono header row on a `--kraft` 30% tint, hairline rows, right-aligned tabular numbers.

## 5. Imagery
- **Product thumbnails:** the existing line-art icons (`scripts/theme/icons.py`), drawn in `--ink` at 1.5px stroke on a
  small label tile. No colour fills except `--kraft`.
- **Illustrations:** hand-drawn, black-ink, flat. Use **Open Peeps (CC0)** style people (a stock clerk with a clipboard,
  someone carrying a box) for the hero and for empty states ("Nothing stuck. Nice."). If an Open Peeps SVG is fetched,
  inline it and recolour it to `--ink`/`--kraft`/`--orange`. Otherwise draw an original figure in the same loose ink style.
  Credit CC0 sources in the page's "Sources & method" footer anyway.
- **Hero object:** a stack of **kraft cardboard boxes** with an orange tape stripe and a small label decal: as a three.js
  scene on desktop (low-poly, flat shading, ink edges) and as an SVG drawing everywhere else.
- **US map:** keep the tile grid. Tiles are tiny labels (ink border), value shaded in one ink ramp; top three states get orange.
- No photos.

## 6. Layout
- Max width 1240px, 12 columns, 24px gutter; on 375px, 16px side padding.
- Content is grouped like a clipboard: each section has a mono section tag (`01 / ORDER`) above an Archivo headline.
- **Any grid that holds expandable cards uses `align-items:start`.** Never stretch siblings: opening one card must not
  change the other cards' size (bug reported by the owner on Dec 27, 2026).
- Each expandable has its own `aria-controls` id and opens only itself.

## 7. Motion
Feels physical: things are **stamped, peeled, slid and taped**, not floated or glowed.
- Allowed library: **Anime.js v3** (vanilla, from cdnjs: `https://cdnjs.cloudflare.com/ajax/libs/animejs/3.2.2/anime.min.js`),
  loaded lazily. Without it the page works with CSS transitions only.
- Signature moves:
  - stamps "thunk" in (scale 1.6→1, rotate settles, 180ms, a slight overshoot) when their section enters;
  - labels slide up 16px and settle with a 1° rotation correction;
  - the hero barcode gets a one-time orange **scan line** sweep;
  - tape strips draw across (clip-path);
  - numbers count up in mono;
  - the 3D box stack turns gently toward the mouse (desktop only).
- No parallax on text. Parallax only on the hero illustration and box art, factor ≤ 0.15.
- Everything is off under `prefers-reduced-motion: reduce`, and the FPS guard (motion-library recipe 0) stays.

## 8. Toolkit decisions (the owner's 21-resource list)
The dashboard is **one static HTML file** that Python writes every day and that also works as an email and a hosted page.
So only libraries that run without a build step fit:

| Resource | Used? | How |
|---|---|---|
| Anime.js | ✅ | the motion engine (CDN, vanilla) |
| Motion (motion.dev) | ⚪ optional | its vanilla `animate()` build would also work; Anime.js chosen to have one engine |
| Uiverse | ✅ | CSS-only checkbox, toggle and button patterns, re-tokened |
| Open Peeps | ✅ | CC0 hand-drawn people for the hero and empty states |
| unDraw | ⚪ | allowed (recolourable SVG), but its flat style clashes with ink; prefer Open Peeps |
| 3dicons | ❌ | glossy 3D renders clash with the print look |
| getdesign.md / awesome-design-md / Refero Styles | ✅ | the format of this file |
| Httpster / Land-book / Mobbin / Component Gallery | ✅ | reference only (packing slips, label UIs, logistics sites) |
| three.js (from the earlier motion library) | ✅ | the kraft box hero, desktop only |
| Spline | ❌ for now | needs a hosted scene plus a runtime; three.js does the same job offline-safe |
| React Bits, Motion Primitives, Aceternity UI, Magic UI, shadcn/ui, 21st.dev, mapcn | ❌ for now | React/Tailwind component kits; they need a React app and a build step, which a daily emailed HTML file doesn't have. They become usable if the dashboard moves to a hosted React app later. |
