---
name: inventory-daily-report
description: Run the full daily inventory BI report (collect → 4 parallel analysts → publish dashboard, email, Notion). Use when asked to run, refresh or schedule the inventory report, or when the daily 12:01 PM schedule fires.
---

# Daily inventory report (the orchestrator)

You are the **manager**. You don't analyse anything yourself. You hand each job to the right
specialist agent, in the right order, and check their work.

Work from the `inventory-bi` project folder (the folder with `config.json`).

```
            ┌──────────────────────┐
  Step 1    │ inventory-collector  │  merge 4 sources + data-quality gate
            └──────────┬───────────┘
          ┌────────────┼────────────┬─────────────┐   Step 2: ALL FOUR AT ONCE (parallel)
   reorder-analyst  movement-analyst  deadstock-analyst  forecast-analyst
          └────────────┴──────┬─────┴─────────────┘
            ┌─────────────────┴────┐
  Step 3    │  report-publisher    │  dashboard + email + Notion
            └──────────────────────┘
```

## Step 1: Collect (must finish first)
Use the **inventory-collector** agent. Wait for its `STATUS=` line.
- `BLOCKING` → skip Step 2; go straight to Step 3 so the publisher sends the "Report paused" note.

## Step 2: Analyse (in parallel)
In ONE message, launch all four agents together, so they run at the same time:
**reorder-analyst**, **movement-analyst**, **deadstock-analyst**, **forecast-analyst**.
Each one runs its own script and writes `output/<run_date>/findings/<name>.md`.

## Step 3: Check, then publish
1. Check that all 5 findings files exist and each has a `**Headline:**` line. If one is missing, re-run that
   one agent once. If it fails again, continue and say which report is missing.
2. Spot-check: pick one number from each findings file and confirm it exists in the matching
   `metrics/*.json`. If a number isn't there, send the agent back to fix it (once).
3. **Cross-check for contradictions.** For every item named in a "Do today" line, make sure no other report says
   the opposite (e.g. one says "reorder X" while dead stock lists X as overstocked, or one says "promote X" while
   forecast says X runs out in 3 days). Send the agent that's out of its lane back to fix it (once).
4. Use the **report-publisher** agent.

## Finish
Reply with: the 4 headlines, the dashboard path, the email status, and the Notion link.
