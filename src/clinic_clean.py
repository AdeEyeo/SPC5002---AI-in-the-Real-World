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
def swap_reversed_booking_dates(df, led):
    """Swap day and month in a booking date that falls after its appointment.

    The audit found 22 online bookings made after the appointment they booked, which
    cannot happen. Every one has a day of 12 or less, and swapping day and month puts
    each booking between 2 and 42 days before its appointment, so the portal wrote
    these dates month first. The rest of each row is sound, so the row stays and the
    date is repaired.
    """
    out = df.copy()
    booked, appt = pd.to_datetime(out["booked_on"]), pd.to_datetime(out["appt_date"])
    bad = (booked > appt) & (booked.dt.day <= 12)
    swapped = pd.to_datetime(dict(year=booked[bad].dt.year, month=booked[bad].dt.day, day=booked[bad].dt.month))
    out["booked_on"] = booked.mask(bad, swapped).dt.strftime("%Y-%m-%d")
    led.record("swap_reversed_booking_dates", len(df), len(out),
               f"swapped day and month in {int(bad.sum())} booking dates that fell after the appointment, removed nothing")
    return out


def fix_mistyped_appointment_year(df, led):
    """Set an appointment year of 2052 back to 2025.

    The table holds appointments for 2025, and five are dated 2052, which is 2025 with
    two digits transposed. With 2025 each falls between 7 and 57 days after its booking
    and on a weekday, so the day and month are right and only the year was mistyped.
    """
    out = df.copy()
    appt = pd.to_datetime(out["appt_date"])
    bad = appt.dt.year == 2052
    out["appt_date"] = appt.where(~bad, appt - pd.DateOffset(years=27)).dt.strftime("%Y-%m-%d")
    led.record("fix_mistyped_appointment_year", len(df), len(out),
               f"set {int(bad.sum())} appointment years from 2052 to 2025, removed nothing")
    return out


def blank_placeholder_ages(df, led):
    """Set an age of -1 or 999 to blank and keep the appointment.

    The dictionary allows an age from 0 to 110 and a blank when it is not known, and
    -1 and 999 are the registration system's placeholders for an age nobody typed.
    The true age cannot be rebuilt, but the appointment itself is sound, so the row
    stays and the median imputer of Stage 5 fills the blank inside each training fold.
    """
    out = df.copy()
    bad = out["age"].notna() & ~out["age"].between(0, 110)
    out["age"] = out["age"].astype(float).where(~bad)
    led.record("blank_placeholder_ages", len(df), len(out),
               f"set {int(bad.sum())} placeholder ages (-1, 999) to blank, removed nothing")
    return out


def standardise_sex(df, led):
    """Write sex as F, M or blank, as the dictionary allows.

    The clerks typed the same two answers in several spellings, Female, FEMALE, Male
    and male, and wrote Unknown where the dictionary asks for a blank. The spelling is
    mapped onto F and M, and Unknown becomes a blank, so that there is one spelling for
    each answer and one kind of blank.
    """
    out = df.copy()
    before = out["sex"].copy()
    mapping = {"female": "F", "f": "F", "male": "M", "m": "M"}
    out["sex"] = out["sex"].str.strip().str.lower().map(mapping)
    changed = int((before.fillna("") != out["sex"].fillna("")).sum())
    led.record("standardise_sex", len(df), len(out),
               f"rewrote {changed} values of sex as F, M or blank, removed nothing")
    return out


def standardise_status(df, led):
    """Write status as one of the dictionary's four and correct a cancellation on the day.

    Seven phone bookings say Cancelled late, the phone log's own words for a Late cancel.
    The dictionary also defines a Late cancel as one made on the day of the appointment,
    and 18 appointments marked Cancelled were cancelled on that day, so they are Late
    cancels and the slot was lost. This has to run before no_show is worked out.
    """
    out = df.copy()
    late_words = out["status"] == "Cancelled late"
    on_the_day = (out["status"] == "Cancelled") & (out["cancelled_on"] == out["appt_date"])
    out.loc[late_words | on_the_day, "status"] = "Late cancel"
    led.record("standardise_status", len(df), len(out),
               f"set {int(late_words.sum())} Cancelled late and {int(on_the_day.sum())} same-day Cancelled "
               "to Late cancel, removed nothing")
    return out


def add_no_show(df, led):
    """Add no_show, 1 for a DNA or a Late cancel and 0 otherwise.

    The dictionary defines a no-show as the two ways in which the clinic loses a slot
    it could have filled, so a Cancelled appointment, made at least a day ahead, is
    not one. It reads the statuses after standardise_status has corrected them.
    """
    out = df.copy()
    out["no_show"] = out["status"].isin(["DNA", "Late cancel"]).astype(int)
    led.record("add_no_show", len(df), len(out),
               f"added no_show, {int(out['no_show'].sum())} DNA or Late cancel, removed nothing")
    return out


def drop_after_outcome_columns(df, led):
    """Remove status, cancelled_on and letter_sent from the table the model reads.

    The dictionary says each is written after the appointment or when the patient
    cancels, so none is known at booking. status has given no_show and is no longer
    needed, and letter_sent alone scored a ROC-AUC of 0.92 in Stage 1. The columns go
    and every row stays.
    """
    out = df.drop(columns=["status", "cancelled_on", "letter_sent"])
    led.record("drop_after_outcome_columns", len(df), len(out),
               "dropped status, cancelled_on and letter_sent, written after the outcome, removed no rows")
    return out

STEPS = (add_lead_days, swap_reversed_booking_dates, fix_mistyped_appointment_year, add_lead_days, blank_placeholder_ages, standardise_sex, standardise_status, add_no_show, drop_after_outcome_columns)  # TODO, add your own functions in the order they run, and work lead_days out again after any step that changes a date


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
