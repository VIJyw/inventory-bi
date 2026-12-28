---
name: design-polish
description: The project's design rulebook. 18 polish rules plus 4 review passes (hierarchy, distinct direction, clear first screen, desktop and mobile review). Use whenever building, restyling or reviewing the dashboard or any page. The ui-designer, animator and product-manager agents all follow it.
---

# Design polish: rules and review passes

Two parts: **rules** (always true for every page) and **passes** (structured reviews to run before handing work off).
Each rule says *why* and *how* to apply it in this codebase (`scripts/build_dashboard.py`, `scripts/theme/*`).

## Part A: the 18 polish rules

| # | Rule | How to apply it here |
|---|---|---|
| 1 | **Use fewer alignment lines** | Snap everything to one 12-column grid with one gutter (24px desktop, 16px mobile). Card contents share a single left edge: don't indent icons, titles and numbers to different x positions. Count the distinct left edges in a section; fewer is better. |
| 2 | **Add meta tags + preview image** | `<meta name="description">`, `og:title`, `og:description`, `og:image` (an inline-generated or bundled PNG if published from files), `theme-color` for both schemes. |
| 3 | **Don't let animations drop below 24 FPS** | Animate only `transform`/`opacity`. Measure frame time with `requestAnimationFrame`; if the average over ~1s falls below 24 FPS, add `class="lite"` to `<html>`, which turns off blur-heavy and continuous effects (orbs, parallax, 3D). See the motion-library skill. |
| 4 | **Keep all shades the same hue** | Build each colour's tints and shades from ONE hue (e.g. `oklch(L C H)` with fixed H, or `color-mix()` of the base with white/black). Never mix a blue-grey shade with a purple-blue tint of "the same" colour. |
| 5 | **Never let button text wrap** | `white-space: nowrap` on every button and chip; give buttons `min-width: max-content`; on narrow screens make the button full-width or shorten the label. Never squeeze it. |
| 6 | **Use eased gradients, not linear ones** | Gradients get 5–8 stops following an ease curve (e.g. alpha 1, .74, .52, .34, .2, .1, .04, 0) so they fade without a visible band. Applies to scrims, glows and fades. |
| 7 | **Use slashed zeros in code** | Anything code-like (SKUs such as `APP-0004`, PO numbers, timestamps) uses `font-variant-numeric: slashed-zero` (Inter supports `"zero"`: `font-feature-settings: "zero" 1`). |
| 8 | **Fade overlapping things as one group** | When a group of overlapping elements fades (a stacked avatar row, a card with a floating badge), animate the *group container's* opacity, not each child, so overlaps don't flash darker mid-fade. |
| 9 | **Let highlights stick out past the text** | Text highlights (marker behind a key number) extend ~0.15em past the glyphs on each side: `padding: 0 .15em; margin: 0 -.15em; box-decoration-break: clone`. |
| 10 | **Use my design system** | Use the tokens in `scripts/theme/dashboard.css` (`:root` variables). Never hard-code a one-off colour, radius or spacing in markup. |
| 11 | **Never remove the focus ring** | No `outline: none` without a replacement. Use `:focus-visible { outline: 2px solid var(--focus); outline-offset: 2px }` on every interactive element, visible on every surface in both themes. |
| 12 | **Make sure nothing scrolls sideways** | `overflow-x: clip` on body; `min-width: 0` on grid/flex children; long tables in their own `overflow-x: auto` wrapper; check `document.documentElement.scrollWidth === innerWidth` at 375px. |
| 13 | **No thin fonts on small text** | Below 14px use weight ≥ 450 (Inter 500 is safe); never 300 or lighter on small labels, especially light-on-dark surfaces. |
| 14 | **Show urgency in words, don't just use red** | Every red/amber state carries a word and an icon: "Sold out", "Runs out in 2 days", "Order today". Colour is never the only signal. |
| 15 | **Use SVH so pages don't jump on mobile** | Full-height sections use `min-height: 100svh` (with a `100vh` fallback before it), never plain `100vh`, so the mobile URL bar doesn't make the layout jump. |
| 16 | **Tint shadows on colour backgrounds** | Shadows on a coloured or dark surface use a darker shade of the *background hue* (e.g. a dark warm brown on kraft paper), not neutral black or grey. |
| 17 | **Hang quote marks outside the text** | Quoted text (the agents' headline quotes) uses `hanging-punctuation: first` plus a negative text-indent fallback so the opening quote sits outside the text block's left edge. |
| 18 | **Opening one thing never moves its siblings** | Any grid or flex row holding expandable cards uses `align-items:start` (never `stretch`), and every toggle has its own `aria-controls` panel id. Test: open one card and check that every other card in the row keeps its height. (Owner bug, Dec 27, 2026.) |

## Part B: the 4 review passes

Run them in this order before handing off. Write findings as a ranked list, fix, then **re-open the page and verify**.

1. **Give the eye a clear path (visual hierarchy).** Audit the type scale, spacing and alignment. The headline, the
   supporting copy and the primary CTA must each have a distinct visual priority, in that order. Keep content and brand intact.
2. **Drop the template look (distinct visual direction).** Remove unnecessary gradients, repeated identical cards and
   decorative badges. Replace them with one coherent direction: purposeful type, spacing and imagery (maps, illustrations, timelines).
   Keep every useful function.
3. **Make the hero make sense (clarify the first screen).** A first-time viewer must understand, from the first screen
   alone: *what this is* (today's inventory report), *who it's for* (the store owner/ops lead), *the practical benefit*
   (what to fix today) and *the next action* (one primary CTA). Plain language only.
4. **One more design review (desktop and mobile).** Inspect the live page at 1440×900 and 375×812, in light and dark. Rank the
   **ten** most important design issues, apply focused fixes, then reopen both views and verify each fix. Report the list with
   ✅/❌.
