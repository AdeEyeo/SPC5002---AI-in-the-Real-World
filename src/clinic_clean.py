"""
src/clinic_clean.py

Stage 4 of the clinic lab. One named function for every decision, and a ledger that
accounts for every appointment that leaves.

    python src/clinic_clean.py

It reads outputs/clinic/joined.csv and writes outputs/clinic/clinic_clean.csv and
outputs/clinic/ledger.csv. Every step takes a frame and the ledger and returns a new
frame, and none of them changes its input. A step that removes rows says so in the
ledger, a step that only changes values says that it removed none, and main()
asserts that the rows that left are the rows the ledger names.

The reason for a decision lives in the docstring of its function, because the reason
is what somebody will need in a year and the code is what they can read for themselves.
One step is given. The rest are yours, and so is the list at the bottom.
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
JOINED = ROOT / "outputs" / "clinic" / "joined.csv"
OUT = ROOT / "outputs" / "clinic"


class Ledger:
    """One line for every step, so every appointment that leaves has a reason."""

    def __init__(self):
        self.steps = []

    def record(self, step, before, after, reason):
        self.steps.append({"step": step, "before": before, "after": after,
                           "removed": before - after, "reason": reason})

    def total_removed(self):
        return sum(s["removed"] for s in self.steps)

    def to_frame(self):
        return pd.DataFrame(self.steps, columns=["step", "before", "after", "removed", "reason"])


# ------------------------------------------------------------------ given

def add_lead_days(df, led):
    """Add lead_days, the days from the booking to the appointment.

    The dictionary defines it as appt_date minus booked_on, and every later step and
    Stage 5's features read it. It removes no row, so its line in the ledger says so.
    """
    out = df.copy()
    out["lead_days"] = (pd.to_datetime(out["appt_date"]) - pd.to_datetime(out["booked_on"])).dt.days
    led.record("add_lead_days", len(df), len(out), "added lead_days, appt_date minus booked_on, and removed nothing")
    return out


# ------------------------------------------------------------------ yours
# One function for every decision, in the form of add_lead_days above, with its reason in the docstring.
# Say in the ledger line what happened, and remember that a step which keeps every row has removed 0.


STEPS = (add_lead_days,)  # TODO, add your own functions in the order they run, and work lead_days out again after any step that changes a date


def clean(df):
    """Apply every decision in order, and return the frame with its ledger."""
    led = Ledger()
    out = df
    for step in STEPS:
        out = step(out, led)
    return out.reset_index(drop=True), led


def main():
    df = pd.read_csv(JOINED)
    out, led = clean(df)

    print(led.to_frame()[["step", "before", "after", "removed"]].to_string(index=False))
    assert len(df) - len(out) == led.total_removed(), "an appointment left without a reason"

    print(f"\n{len(df)} -> {len(out)}   {led.total_removed()} appointments removed, all named")
    if "no_show" in out.columns:
        print(f"no-show rate {out['no_show'].mean():.4f}")

    OUT.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT / "clinic_clean.csv", index=False, lineterminator="\n")
    led.to_frame().to_csv(OUT / "ledger.csv", index=False, lineterminator="\n")


if __name__ == "__main__":
    main()
