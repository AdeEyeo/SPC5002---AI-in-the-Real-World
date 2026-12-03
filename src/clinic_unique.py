"""
src/clinic_unique.py

Stage 9 of the clinic lab, the second half of Milestone 3. A table without names is
not anonymous when a few of its columns together point at one row, and an identifier
that has been hashed is not hidden when the ids that could have been hashed are few
enough to try one by one.

    python src/clinic_unique.py

It reads outputs/clinic/clinic_clean.csv and writes outputs/clinic/uniqueness.json.
For every set of columns it counts the appointments that are the only one with their
values in those columns, and the appointments that are in a group of fewer than five
with the same values, which is the least that anybody who knows those values about a
patient has to guess from. It then hashes the patient ids of a sample, as a clinic might do to share
the table, and tries to reverse every hash by trying every candidate id.

Two places are yours, marked TODO, and everything else is given.
"""

import hashlib
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "outputs" / "clinic" / "clinic_clean.csv"
OUT = ROOT / "outputs" / "clinic"
SAMPLE = 200

# Sets of columns that look harmless one at a time, each of at most four columns.
SETS = [
    ["age", "sex"],                          # what a neighbour or a colleague knows
    ["age", "sex", "site"],                  # ... and which site the patient uses
    ["age", "sex", "site", "clinic"],        # ... and what kind of care they go for
    ["site", "appt_date", "appt_hour"],      # what anybody who saw the patient in the waiting room knows
]  # TODO, at least three sets of at most four columns, and one of them has to make most appointments unique


def unique_on(df, columns):
    """How many appointments are alone with their values in these columns, and how many nearly are."""
    size = df.groupby(columns, dropna=False)[columns[0]].transform("size")
    return {"columns": columns, "unique_appointments": int((size == 1).sum()),
            "share_unique": round(float((size == 1).mean()), 4),
            "share_in_groups_under_5": round(float((size < 5).mean()), 4)}


def hash_id(patient_id):
    """The hash of a patient id, as a clinic would write it into a table that it shares."""
    return hashlib.sha256(str(int(patient_id)).encode()).hexdigest()


def main():
    if not SETS:
        sys.exit("Fill in SETS at the top of the file first.")
    df = pd.read_csv(CLEAN)

    ids = sorted(df["patient_id"].unique())
    candidates = range(10001, 11301)  # TODO, every id that somebody who held a hash would have to try, from what the dictionary says that an id looks like
    if candidates is None:
        sys.exit("Fill in the TODO line for candidates in main() first.")
    lookup = {hash_id(c): c for c in candidates}
    sample = ids[:SAMPLE]
    reversed_ids = sum(lookup.get(hash_id(i)) == i for i in sample)

    report = {
        "appointments": len(df),
        "sets": [unique_on(df, list(columns)) for columns in SETS],
        "hashed_ids": {"ids_in_table": len(ids), "values_to_try": len(lookup),
                       "hashes_in_sample": len(sample), "hashes_reversed": int(reversed_ids)},
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "uniqueness.json").write_text(json.dumps(report, indent=2) + "\n")

    print(f"{len(df)} appointments")
    for s in report["sets"]:
        print(f"{' + '.join(s['columns']):40s} alone {s['share_unique']:6.1%}   in a group of fewer than 5 {s['share_in_groups_under_5']:6.1%}")
    h = report["hashed_ids"]
    print(f"{h['hashes_reversed']} of {h['hashes_in_sample']} hashed patient ids reversed by trying {h['values_to_try']} ids")


if __name__ == "__main__":
    main()
