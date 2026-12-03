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
rule("domain", "appointment_id is APT- and six digits", ~appts.appointment_id.str.fullmatch(r"APT-\d{6}"),
     "Every appointment id the clinic issues is APT- followed by six digits.")
rule("identity", "appointment_id is different in every row", appts.appointment_id.duplicated(keep=False),
     "One appointment is one row, so an id that repeats means the appointment was counted twice.")
rule("range", "patient_id from 10001 to 11300", ~appts.patient_id.between(10001, 11300),
     "Patient ids are five digits issued from 10001 to 11300.")
rule("domain", "booking_channel is online or phone", ~appts.booking_channel.isin(["online", "phone"]),
     "An appointment is booked either through the portal or by telephone.")
rule("domain", "site is one of the six sites",
     ~appts.site.isin(["Millbrook Central", "Eastfield", "Harbour Road", "Westgate", "Stonebridge", "Ashby Lane"]),
     "The clinic has six sites and no appointment can be anywhere else.")
rule("domain", "clinic is one of the six kinds",
     ~appts.clinic.isin(["General review", "Physiotherapy", "Diabetes review", "Blood test", "Dermatology",
                         "Counselling"]),
     "The clinic books six kinds of appointment and no others.")
rule("domain", "appt_date is Monday to Friday", appts.appt_date.dt.dayofweek >= 5,
     "The clinic is open on weekdays only, so no appointment falls on a weekend.")
rule("range", "appt_date is in 2025", appts.appt_date.dt.year != 2025,
     "The table holds the appointments booked for 2025, so a later year is a mistyped date.")
rule("range", "appt_hour from 8 to 17", ~appts.appt_hour.between(8, 17),
     "Appointments start on the hour between 8 and 17, when the sites are open.")
rule("range", "lead time from 0 to 120 days", ~lead.between(0, 120),
     "A booking is made on or before the day of the appointment, and never more than 120 days ahead.")
rule("range", "age from 0 to 110 or blank", appts.age.notna() & ~appts.age.between(0, 110),
     "An age below 0 or above 110 years is a placeholder and not a real age.")
rule("domain", "sex is F, M or blank", appts.sex.notna() & ~appts.sex.isin(["F", "M"]),
     "The register records sex as F or M, and blank when it was not recorded.")
rule("range", "distance_km above 0", ~(appts.distance_km > 0),
     "Every patient lives some distance from the nearest site, so the distance is above zero.")
rule("domain", "status is one of the four", ~appts.status.isin(["Attended", "DNA", "Cancelled", "Late cancel"]),
     "An appointment is Attended, DNA, Cancelled or Late cancel, and the codes must match exactly.")
rule("identity", "a cancellation has a cancellation date",
     appts.status.str.lower().str.contains("cancel") & appts.cancelled_on.isna(),
     "A patient who cancelled did so on some day, so a cancellation without that date is incomplete.")
rule("identity", "Cancelled means at least a day before",
     (appts.status == "Cancelled") & (appts.cancelled_on >= appts.appt_date),
     "A Cancelled appointment is cancelled at least one day before it, otherwise it is a Late cancel.")
rule("identity", "Late cancel means on the day",
     (appts.status == "Late cancel") & (appts.cancelled_on != appts.appt_date),
     "A Late cancel is cancelled on the day of the appointment itself, by the dictionary's definition.")
rule("identity", "cancelled between booking and appointment",
     appts.cancelled_on.notna() & ~appts.cancelled_on.between(appts.booked_on, appts.appt_date),
     "A patient can only cancel after booking and no later than the day of the appointment.")
rule("domain", "letter_sent is Y or N", ~appts.letter_sent.isin(["Y", "N"]),
     "The front desk records a letter as sent or not sent.")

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
