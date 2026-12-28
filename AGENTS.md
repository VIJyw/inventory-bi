# Instructions for AI coding agents (Cursor, Codex, etc.)

This project produces a daily inventory report. In an AI assistant that supports sub-agents it runs as a team of agents
(`agents/`, orchestrated by `skills/inventory-daily-report/SKILL.md`).
If you can't launch sub-agents, do the same steps yourself, **in this order**:

1. **Collect:** follow `agents/inventory-collector.md`.
2. **Analyse:** follow each of these, one after another:
   `agents/reorder-analyst.md`, `movement-analyst.md`, `deadstock-analyst.md`, `forecast-analyst.md`.
3. **Publish:** follow `agents/report-publisher.md`.

Each file says exactly which script to run, which JSON to read and the exact format of the
findings file to write. Keep to those formats: `build_dashboard.py` parses them.

## Rules when editing code
- All numbers are computed in `scripts/`. Never hard-code a figure in a findings file or the dashboard.
- Python standard library only (no pandas), so it runs anywhere.
- After changing any script, run `python scripts/run_pipeline.py --sample` and open the dashboard to check.
- Formulas are documented at the top of each `scripts/analysis/*.py` file. Update the docstring if you change one.
