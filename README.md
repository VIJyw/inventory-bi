# Inventory BI: a daily inventory report run by a team of AI agents

**[▶ Live demo](https://vijyw.github.io/inventory-bi/)** · sample data, US store

[![The daily inventory dashboard](design/screenshot.png)](https://vijyw.github.io/inventory-bi/)

The inventory version of the "BI plugin" idea: every day it pulls data from all your inventory tools,
analyses it, and delivers a **dashboard + email + Notion page**, with no human work.

> Right now it runs on **sample data** for a US store: 52 products, 90 days, warehouses in Newark NJ,
> Dallas TX and Reno NV, customers across the US, all money in USD. Swapping in your real
> sources is described in "Going live" below.

---

## 1. The big picture

```
 SOURCES (where data lives)            AGENTS (who does what)                 OUTPUTS
 ──────────────────────────            ──────────────────────                 ───────
 Google Sheet / Excel  ─┐
   shelf counts         │         ┌─────────────────────────┐
 Shopify               ─┤         │ 1. inventory-collector  │  merges + checks data quality
   products & orders    ├───────▶ └────────────┬────────────┘
 SQL database          ─┤                      │
   purchase orders      │      ┌───────────────┼───────────────┬───────────────┐   run IN PARALLEL
 ERP (NetSuite/QB/Odoo)─┘      ▼               ▼               ▼               ▼
   cost, supplier, lead   reorder-analyst movement-analyst deadstock-analyst forecast-analyst
                               └───────────────┴───────┬───────┴───────────────┘
                                          ┌────────────▼────────────┐            ┌─ dashboard.html
                                          │ 3. report-publisher     │ ─────────▶ ├─ email
                                          └─────────────────────────┘            └─ Notion page
          ▲
          └── the whole thing is started by a schedule at 12:01 PM every day
```

### Why many agents instead of one?
You were right that this is easier than one agent doing everything:

| One big agent | A team of small agents |
|---|---|
| One huge prompt; it forgets rules halfway | Each agent has a short, focused job description |
| Works through the 4 reports one after another | The 4 analysts run **at the same time** (faster) |
| If one part breaks, everything breaks | One analyst can fail and be re-run alone |
| Hard to improve one report without breaking others | Edit `reorder-analyst.md` and nothing else changes |
| Can't tell which part made a mistake | Each agent writes its own file, so you can see who said what |

This is the same "one skill per team" idea from the slide: there it was Pre-sales, Post-sales
and Performance; here it's Reorder, Movement, Dead stock and Forecast.

### Why Python does the math and the AI does the words
This is the most important design choice:

- **Scripts (Python)** calculate every number: reorder points, forecasts, values. Same input, same
  answer, every time. No AI guessing at arithmetic.
- **Agents (AI)** read those numbers and do what a human analyst does: decide what matters,
  explain it in plain English and recommend actions.
- Every agent has the rule *"every number must come from the JSON"*, and the orchestrator
  spot-checks it. That's how you stop an AI from making up figures.
- The orchestrator also **cross-checks the reports against each other**. Example from a real run: the movement
  agent said "reorder Trail Boot Olive" while the dead-stock agent listed it as the #1 overstock (96 days of stock).
  Now each agent stays in its lane (only the reorder agent may say "buy"), and contradictions are sent back.

### The product team: product manager + designer (on demand)
Two agents don't run every day. You call them when you want the dashboard changed:

```
 your feedback ──▶ product-manager ──writes──▶ design/pm-spec.md   (WHAT goes where, every button, pass/fail checks)
                                                      │
                                   ui-designer ◀──────┘            (HOW it looks: DESIGN.md, layout, pictures)
                                        │ builds
                                        ▼
                   product-manager ──reviews──▶ design/pm-review.md (PASS / FIX per check) ──▶ designer fixes
                                        │
                                   animator                         (motion: word reveals, parallax, 3D)
```

They share two **skills** (reusable rulebooks in `skills/`):
- **design-polish**: 17 polish rules (no wrapping buttons, focus rings always visible, nothing scrolls sideways,
  ≥24 FPS, urgency in words not just red…) and 4 review passes (hierarchy, no template look, a first screen that makes
  sense, a top-10 desktop and mobile review).
- **motion-library**: tested, ready-made effects (word-by-word reveals, parallax, 3D mouse tilt, a three.js 3D hero),
  so the animator drops them in instead of writing them from scratch.

**Agent vs skill:** an *agent* is a worker with a role (designer, animator). A *skill* is knowledge any agent can load
(the rulebook, the effects library). Several agents share one skill, so the rules stay in one place.

- **product-manager** thinks about *you*, the owner with 30 seconds: what decision each part of the page
  supports, which single action matters most, and where every button sits. It writes the spec and signs off.
- **ui-designer** owns the look (the "Field notes" style in `DESIGN.md`: light and dark palettes, one blue accent, a sidebar, a hero trend chart, panels, maps). Hard limit: **it may change how things
  look, never the numbers.** That's why the look lives in `scripts/theme/` and `build_dashboard.py`, apart from the data.

In your AI coding assistant: *"product-manager: here's my feedback … then have the ui-designer build it"*.

---

## 2. What's in the folder

```
inventory-bi/
├── config.json                    ← settings: sample/live mode, currency/locale, email, Notion page, thresholds
├── design/                        ← the PM's spec and review of the dashboard
├── agents/                        ← THE TEAM (one file = one agent's job description)
│   ├── inventory-collector.md
│   ├── reorder-analyst.md
│   ├── movement-analyst.md
│   ├── deadstock-analyst.md
│   ├── forecast-analyst.md
│   ├── report-publisher.md
│   ├── product-manager.md         ← on demand: decides what's shown + button placement, reviews the build
│   ├── ui-designer.md             ← on demand: owns the dashboard's look (not in the daily run)
│   └── animator.md                ← on demand: motion pass after the designer
├── skills/
│   ├── inventory-daily-report/SKILL.md   ← THE MANAGER (orchestrator: who runs when)
│   ├── design-polish/SKILL.md            ← design rulebook (18 rules + 4 review passes)
│   └── motion-library/SKILL.md           ← ready-made animations (incl. three.js 3D)
├── scripts/                       ← THE CALCULATOR (plain Python, no libraries needed)
│   ├── generate_sample_data.py    ← fake data factory (delete when live)
│   ├── collect.py                 ← merges 4 sources → one snapshot + data-quality checks
│   ├── analysis/reorder.py        ← report 1 math
│   ├── analysis/movement.py       ← report 2 math
│   ├── analysis/deadstock.py      ← report 3 math
│   ├── analysis/forecast.py       ← report 4 math
│   ├── build_dashboard.py         ← fills the dashboard with data
│   ├── theme/dashboard.css + .js  ← the dashboard's look & animations (designer's files)
│   └── run_pipeline.py            ← runs all the math in one go
├── data/
│   ├── sources/                   ← raw data, exactly as each tool exports it
│   └── unified/inventory_snapshot.json ← one clean record per product
└── output/<date>/
    ├── metrics/*.json             ← numbers (from scripts)
    ├── findings/*.md              ← plain-English analysis (from agents)
    ├── dashboard.html             ← the dashboard
    ├── email.html                 ← the email (subject line in the first comment)
    └── notion_page.md             ← the Notion page (created in Notion automatically when
                                     the Notion connector's write tools are enabled)
```

### The 3 building blocks, explained
- **Agent** (`agents/*.md`): a specialist with its own instructions, its own allowed tools,
  and its own model. It works in its own separate context, so its scratch work doesn't clutter the manager.
- **Skill** (`skills/*/SKILL.md`): a reusable "how-to" recipe. Ours is the manager's
  playbook: collector first, then 4 analysts in parallel, check their work, then the publisher.
- **Connector (MCP)**: a secure plug into an outside tool (Shopify, Google Sheets, Notion, Gmail, a database).
  Connectors are how agents read live data and deliver results.

---

## 3. The 4 reports: what they calculate

**1 · Low stock / Reorder**: *What must we order today?*
- Daily demand = units sold last 30 days ÷ 30
- Reorder point = daily demand × (supplier lead time + safety days)
- CRITICAL = runs out before a new order could arrive · REORDER = below reorder point
- Suggested qty = enough for lead time + safety + 30 days, rounded up to the supplier's minimum order
- Grouped by supplier → ready-made purchase-order list

**2 · Stock movement**: *How is stock flowing?*
- 7-day and 30-day sales vs the period before · stock in vs stock out
- ABC classes: A = the few items making 80% of revenue (never let them run out)
- Biggest risers/fallers · sales by category and warehouse

**3 · Dead stock & value**: *How much cash is stuck on shelves?*
- Value = units × cost · ageing by days since last sale (0–30 / 31–60 / 61–90 / 90+)
- Dead (no sale 90+ d), slow (31–90 d), overstock (90+ days of cover) → suggested action for each

**4 · Stockout forecast**: *What runs out in the next 30 days?*
- Forecast demand = 60% × last-14-day average + 40% × last-30-day average
- Days left, stockout date, and whether an open PO arrives in time
- Revenue at risk = days out of stock × daily demand × price

---

## 4. How to run it

### Just the numbers + dashboard (no AI, 2 seconds)
```powershell
python scripts/run_pipeline.py --sample
```
Then open `output/<today>/dashboard.html`.

### The full agent team
Open this folder in an AI coding assistant that supports sub-agents and skills. Point it at the agents and skills
from `agents/` and `skills/`. Then type:
```
/inventory-daily-report
```
or just say *"run the inventory report"*.

### In Cursor
Cursor's agent reads `AGENTS.md` in this folder, which walks it through the same steps.
In Cursor's agent chat, say *"run the daily inventory report"*. Cursor runs the steps one after another
(no parallel agents), but the scripts and outputs are identical. Use Cursor for **editing the code**
(e.g. changing a formula) and an assistant with sub-agent support for **running the team and the schedule**.

### Every day at 12:01 PM
A daily scheduled task in your AI assistant runs `/inventory-daily-report` every day at 12:01 PM.
It runs while the app is open and the computer is awake. If it's closed at 12:01, it runs at
the next launch.

---

## 5. Going live (replacing sample data)

Only the **collector's inputs** change. The scripts read files in `data/sources/` in a fixed format,
so for each real tool, you fill that file instead of generating it:

| Source | Sample file | How to connect for real |
|---|---|---|
| Google Sheets / Excel | `google_sheet_warehouse_stock.csv` | Google Drive connector, or File → Download → CSV into this folder |
| Shopify | `shopify_products.json`, `shopify_orders.json` | Shopify connector / Admin API (`/products.json`, `/orders.json`) |
| SQL database | `warehouse.db` | Point `collect.py` at your DB (Postgres/MySQL) with the same two queries |
| ERP (NetSuite / QuickBooks / Odoo) | `erp_item_master.csv` | ERP connector or a scheduled item-master export |

Then set `"mode": "live"` in `config.json`, fill `email_to`, and set `notion_parent_page` to the page where reports should go.
The collector agent's data-quality gate will tell you if anything doesn't match up.
