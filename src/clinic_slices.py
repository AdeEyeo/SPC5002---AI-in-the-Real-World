"""
src/clinic_slices.py

Stage 8 of the clinic lab, the first half of Milestone 3. One number for the whole
table is an average over groups that are not equally large and not equally easy to
predict, so this stage reports what the model does for each slice of the
appointments, at the threshold that Stage 6 chose, with the number of appointments
and of no-shows behind every figure.

    python src/clinic_slices.py

It reads outputs/clinic/clinic_clean.csv and outputs/clinic/imbalance.json and writes
outputs/clinic/slices.csv. A slice is every appointment that has one value of one
column, such as the site Westgate, and the slices of one column cover the table once,
so their counts add up to the whole. The out-of-fold probabilities come from the
oof_proba of your own src/clinic_imbalance.py, with the splits grouped by patient.

Four lines are yours, marked TODO, and everything else is given.
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from clinic_features import CATEGORICAL, FINAL, GROUP_COLUMN, NUMERIC, TARGET, feature_frame, final_pipeline  # noqa: E402
from clinic_imbalance import oof_proba  # noqa: E402

CLEAN = ROOT / "outputs" / "clinic" / "clinic_clean.csv"
IMBALANCE = ROOT / "outputs" / "clinic" / "imbalance.json"
OUT = ROOT / "outputs" / "clinic"

# The columns to slice by. A number such as age is cut into bands first, by add_age_band.
SLICES = ["age_band", "sex", "site", "clinic", "booking_channel", "reminder_sms"]  # TODO, the columns to slice by, as many as you can defend

# The fewest no-shows that a slice needs before its recall is worth reading.
MIN_NO_SHOWS = 20  # TODO, the fewest no-shows that a slice needs, as a number that is at least 10


def add_age_band(df):
    """Cut age into bands, and keep a blank age as a band of its own."""
    bands = pd.cut(df["age"], bins=[-1, 29, 44, 59, 74, 110],
                   labels=["under 30", "30 to 44", "45 to 59", "60 to 74", "75 and over"])
    return df.assign(age_band=bands.astype(object).where(bands.notna(), "unknown"))


def slice_row(name, value, y, flagged):
    """The row of the table for one slice. y and flagged are 0 and 1 for that slice's appointments."""
    n, bad, f = len(y), int(y.sum()), int(flagged.sum())
    tp = int((y * flagged).sum())
    recall = tp / bad if bad else float("nan")  # TODO, the share of this slice's no-shows that the model flags
    precision = tp / f if f else float("nan")  # TODO, the share of this slice's flagged appointments that are no-shows
    if recall is None or precision is None:
        sys.exit("Fill in the two TODO lines in slice_row() first.")
    return {"slice": name, "value": value, "appointments": n, "no_shows": bad,
            "no_show_rate": round(bad / n, 4), "flagged": f,
            "recall": round(recall, 4), "precision": round(precision, 4),
            "small": int(bad < MIN_NO_SHOWS)}


def main():
    if not (SLICES and MIN_NO_SHOWS):
        sys.exit("Fill in SLICES and MIN_NO_SHOWS at the top of the file first.")
    if not (GROUP_COLUMN and NUMERIC and CATEGORICAL and FINAL):
        sys.exit("Fill in the four TODO lines at the top of src/clinic_features.py first, because this stage builds on them.")
    if not IMBALANCE.exists():
        sys.exit("outputs/clinic/imbalance.json is missing, and Stage 6 writes it.")

    df = add_age_band(pd.read_csv(CLEAN))
    y = df[TARGET].to_numpy()
    threshold = json.loads(IMBALANCE.read_text())["matching_threshold"]["threshold"]
    proba = oof_proba(final_pipeline(), feature_frame(df), y, df[GROUP_COLUMN])
    flagged = (proba >= threshold).astype(int)

    rows = [slice_row("all", "all", y, flagged)]
    for column in SLICES:
        values = df[column].astype(object).where(df[column].notna(), "unknown")   # a blank is a slice of its own
        for value in sorted(values.unique(), key=str):
            mask = (values == value).to_numpy()
            rows.append(slice_row(column, str(value), y[mask], flagged[mask]))

    table = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    table.to_csv(OUT / "slices.csv", index=False, lineterminator="\n")

    print(f"threshold {threshold}, a slice with fewer than {MIN_NO_SHOWS} no-shows is marked small")
    print(f"{'slice':16s} {'value':22s} {'appts':>6s} {'no-shows':>8s} {'rate':>6s} {'recall':>7s} {'precision':>9s}")
    for r in rows:
        mark = "  small" if r["small"] else ""
        print(f"{r['slice']:16s} {r['value']:22s} {r['appointments']:6d} {r['no_shows']:8d} "
              f"{r['no_show_rate']:6.3f} {r['recall']:7.3f} {r['precision']:9.3f}{mark}")


if __name__ == "__main__":
    main()
