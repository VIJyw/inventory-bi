"""
Runs the whole NUMBERS part in one go (no AI needed):
    collect -> 4 analyses -> dashboard

    python scripts/run_pipeline.py            # use existing data
    python scripts/run_pipeline.py --sample   # regenerate sample data first

The AI agents then READ these numbers and write the findings + email + Notion page.
Splitting it this way means the math is always exact and repeatable,
and the AI only does what it's good at: explaining and deciding.
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
steps = []
if "--sample" in sys.argv:
    steps.append(HERE / "generate_sample_data.py")
steps += [HERE / "collect.py"] + [HERE / "analysis" / f"{n}.py" for n in ("reorder", "movement", "deadstock", "forecast")]
steps.append(HERE / "build_dashboard.py")

for s in steps:
    print(f"\n== {s.relative_to(HERE.parent)}", flush=True)
    r = subprocess.run([sys.executable, str(s)])
    if r.returncode:
        sys.exit(f"FAILED at {s.name}")
print("\nPipeline finished.")
