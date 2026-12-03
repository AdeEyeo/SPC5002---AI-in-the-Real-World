"""
src/clinic_audit.py

Stage 3 of the clinic lab. What each column of the joined table is allowed to be,
written so that it can fail.

    python src/clinic_audit.py

Each rule is the set of rows that break it, with a one-line reason, as in Week 3's
constraints.py. A range or domain rule looks at one column, and an identity rule
asks whether columns agree. What a column may hold is written in
docs/clinic_dictionary.md, and a rule is that sentence turned into code.

Two rules are given, to show the form. The rest are yours. The script writes every
broken rule, row by row, to outputs/clinic/violations.csv.
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "clinic"

appts = pd.read_csv(OUT / "joined.csv", parse_dates=["booked_on", "appt_date", "cancelled_on"])
lead = (appts["appt_date"] - appts["booked_on"]).dt.days   # days from booking to appointment

rules = []   # (kind, name, rows that break it, reason)


def rule(kind, name, broken, reason):
    rules.append((kind, name, broken.astype(bool), reason))


# ---- given ------------------------------------------------------------------

rule("domain", "reminder_sms is Y or N", ~appts.reminder_sms.isin(["Y", "N"]),
     "The portal and the phone log both record a reminder as a yes or a no.")
rule("identity", "a cancellation date only on a cancellation",
     appts.cancelled_on.notna() & ~appts.status.str.lower().str.contains("cancel"),
     "A date of cancellation belongs to an appointment that was cancelled.")

# ---- yours ------------------------------------------------------------------
# One rule for every line of docs/clinic_dictionary.md that a row can break, in the form
#     rule("range", "a short name", <the rows that break it>, "why that row cannot be right")
# Add a rule, run make clinic-audit, and look at how many rows it flags before you add the next.


def main():
    rows = []
    for kind, name, broken, reason in rules:
        print(f"{kind:9s} {name:44s} {int(broken.sum()):5d}")
        for i in broken[broken].index:
            rows.append({"kind": kind, "rule": name, "row": int(i), "id": appts.appointment_id[i],
                         "reason": reason})
    any_broken = pd.concat([b for _, _, b, _ in rules], axis=1).any(axis=1)
    print(f"{int(any_broken.sum())} of {len(appts)} appointments break at least one rule")

    OUT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows, columns=["kind", "rule", "row", "id", "reason"]).to_csv(
        OUT / "violations.csv", index=False, lineterminator="\n")
    print(f"wrote outputs/clinic/violations.csv, {len(rows)} rows")


if __name__ == "__main__":
    main()
