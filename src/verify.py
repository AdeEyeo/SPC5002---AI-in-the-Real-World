"""
src/verify.py

This script is supplied and is not yours to write. It is what make verify runs,
and it is written in Python so that it also runs on Windows, where make is
usually missing.

It runs the clinic stages twice, in order, hashes every file that each of them
writes, prints both sets of hashes side by side and exits with an error when the
two runs differ, because a check that cannot fail is not a check. A stage that
stops, because it is not finished yet, ends the run, so the stages before it are
verified and the ones after it are named as not run. The line the two runs match
appears only when all nine stages have run.

    python src/verify.py
"""

import hashlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STAGES = [("clinic_baseline.py", ["baseline.json"]),
          ("clinic_ingest.py", ["ingest_report.json", "joined.csv"]),
          ("clinic_audit.py", ["violations.csv"]),
          ("clinic_clean.py", ["clinic_clean.csv", "ledger.csv"]),
          ("clinic_features.py", ["features.json"]),
          ("clinic_imbalance.py", ["imbalance.json"]),
          ("clinic_evaluate.py", ["evaluation.json", "evaluation_folds.csv"]),
          ("clinic_slices.py", ["slices.csv"]),
          ("clinic_unique.py", ["uniqueness.json"])]


def run_once():
    """Run the stages in order and hash what each writes, up to the first that stops."""
    hashes, stopped = {}, None
    for number, (script, outputs) in enumerate(STAGES, 1):
        r = subprocess.run([sys.executable, f"src/{script}"], cwd=ROOT, capture_output=True, text=True)
        if r.returncode != 0:
            lines = [l for l in (r.stderr or r.stdout).strip().splitlines() if l.strip()]
            stopped = (number, script, lines[-1].strip() if lines else "no message")
            break
        for name in outputs:
            path = ROOT / "outputs" / "clinic" / name
            if not path.exists():
                print(f"outputs/clinic/{name} was not written")
                sys.exit(1)
            hashes[name] = hashlib.sha256(path.read_bytes()).hexdigest()[:16]
    return hashes, stopped


first, stopped = run_once()
second, _ = run_once()
for name in first:
    print(f"{name:24s} {first[name]}  {second.get(name, '')}")
if first != second:
    print("THE TWO RUNS DIFFER. Something in your code is not seeded,")
    print("or depends on the order a set or dict happened to be in,")
    print("or writes the time it ran.")
    sys.exit(1)
if stopped:
    number, script, message = stopped
    print(f"the two runs match for stages 1 to {number - 1}" if number > 1 else "no stage has run yet")
    print(f"src/{script} stopped with {message.rstrip('.')}, so stages {number} to 9 were not run")
else:
    print("the two runs match")
