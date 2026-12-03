"""
src/clinic_ingest.py

Stage 2 of the clinic lab, three sources in and one table of appointments out.
Takes no arguments and writes two files.

    outputs/clinic/ingest_report.json   every row count, and what happened at each step
    outputs/clinic/joined.csv           the join, one row for each appointment

The three readers are given, and each is Week 2's reader for the same kind of
file, so your own src/ingest.py shows how they work. Every step that can change
the number of rows says first how many rows it expects, and the join is yours.
Four lines and one sentence are left for you, marked TODO.
"""

from pathlib import Path
import json
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "data" / "clinic"
WEEK1 = SOURCES / "clinic_appointments_week1.csv"
OUT = ROOT / "outputs" / "clinic"


class RowCountError(AssertionError):
    pass


def expect(df, n, what):
    if len(df) != n:
        raise RowCountError(f"{what}: expected {n}, got {len(df)}")
    return df


# The phone log's words for things, mapped onto the booking portal's. Each line is
# a decision, and the one late code that the phone log has maps to the portal's.
PHONE_SITE = {"MILLBROOK": "Millbrook Central", "EASTFIELD": "Eastfield", "HARBOUR_RD": "Harbour Road",
              "WESTGATE": "Westgate", "STONEBRIDGE": "Stonebridge", "ASHBY": "Ashby Lane"}
PHONE_CLINIC = {"GP": "General review", "PHYSIO": "Physiotherapy", "DIABETES": "Diabetes review",
                "BLOODS": "Blood test", "DERM": "Dermatology", "COUNSEL": "Counselling"}
PHONE_STATUS = {"ATTENDED": "Attended", "DID_NOT_ATTEND": "DNA", "CANCELLED": "Cancelled",
                "CANCELLED_LATE": "Late cancel"}

COLUMNS = ["appointment_id", "patient_id", "booking_channel", "site", "clinic", "booked_on", "appt_date",
           "appt_hour", "reminder_sms", "status", "cancelled_on", "letter_sent"]
REGISTER_COLUMNS = ["age", "sex", "distance_km"]


# ------------------------------------------------------------ the readers

def read_online():
    """One row for each appointment. Booking portal export, dates day first."""
    df = expect(pd.read_csv(SOURCES / "online_bookings_2025.csv"), 2_148, "online file")
    out = pd.DataFrame({
        "appointment_id": df["Appointment ID"],
        "patient_id": df["Patient ID"].astype(int),
        "booking_channel": "online",
        "site": df["Site"].str.strip(),
        "clinic": df["Clinic"].str.strip(),
        "booked_on": pd.to_datetime(df["Booked On"], format="%d/%m/%Y"),
        "appt_date": pd.to_datetime(df["Appointment Date"], format="%d/%m/%Y"),
        "appt_hour": df["Time"].str[:2].astype(int),
        "reminder_sms": df["Reminder SMS"],
        "status": df["Status"].str.strip(),
        "cancelled_on": pd.to_datetime(df["Cancelled On"], format="%d/%m/%Y"),
        "letter_sent": df["Letter Sent"],
    })
    return expect(out, 2_148, "online read")


def read_phone():
    """One call for each object, the booking nested inside it."""
    calls = json.loads((SOURCES / "phone_bookings_2025.json").read_text())["calls"]
    expect(calls, 252, "phone calls")
    rows = []
    for c in calls:
        b = c["booking"]
        rows.append({
            "appointment_id": b["ref"],
            "patient_id": int(c["caller"]["patient_ref"]),        # a string in the file
            "booking_channel": "phone",
            "site": PHONE_SITE[b["site"]],
            "clinic": PHONE_CLINIC[b["clinic"]],
            # logged_at is a UTC timestamp, whereas the portal records a date
            "booked_on": pd.Timestamp(c["logged_at"][:10]),
            "appt_date": pd.Timestamp(b["slot"][:10]),
            "appt_hour": int(b["slot"][11:13]),
            "reminder_sms": "Y" if b["sms_reminder"] else "N",
            "status": PHONE_STATUS[b["outcome"]],
            "cancelled_on": pd.Timestamp(b["cancelled_on"]) if b["cancelled_on"] else pd.NaT,
            "letter_sent": "Y" if b["letter"] == "SENT" else "N",
        })
    return expect(pd.DataFrame(rows), 252, "phone read")


def read_register():
    """The register, as the registration system exports it."""
    df = pd.read_excel(SOURCES / "patient_register.xlsx", skiprows=2)
    out = pd.DataFrame({
        "patient_id": df["Patient ID"].astype(int),
        "age": df["Age (years)"].astype(int),
        "sex": df["Sex"],                                    # as the clerks typed it
        "distance_km": df["Distance to nearest site (km)"].astype(float),
    })
    return expect(out, 1_330, "register read")


# ---------------------------------------------------------------- the join

# Which register row you keep for a patient, in words, for the report.
KEPT = "For each of the patients with two register rows I keep the lower row, because in every pair it is the same age or one year older and has a new distance, so it reads as the later registration."  # TODO, in words, which register row you keep for a patient and why


def join(appointments, register):
    """Attach age, sex and distance_km to every appointment."""
    # Keep the last (lower) row for a patient with two: in all 30 pairs it is the same age or one year older, so it is the later registration. Dropping both, as in Week 2, would leave 67 appointments without a distance.
    one_each = expect(register.drop_duplicates("patient_id", keep="last"), register["patient_id"].nunique(),
                      "register, one row for each patient")  # TODO, one row for each patient, and a comment that says which row you keep and why
    return appointments.merge(one_each, on="patient_id", how="left", validate="many_to_one")  # TODO, ask the merge to refuse a join that adds rows


def compare_with_week1(appointments, register):
    """Run the join the way operations ran it, and set it beside Stage 1's table."""
    naive = appointments.merge(register, on="patient_id", how="left")
    week1 = pd.read_csv(WEEK1)
    return {"naive_join_rows": len(naive), "week1_rows": len(week1),
            "week1_appointment_ids": int(week1["appointment_id"].nunique()),
            "week1_rows_beyond_the_appointments": int(len(week1) - week1["appointment_id"].nunique())}


def main():
    online, phone = read_online(), read_phone()
    appointments = expect(pd.concat([online, phone], ignore_index=True), 2_400, "online plus phone")
    if not appointments["appointment_id"].is_unique:
        raise ValueError("appointment_id is not unique across the two sources")

    register = read_register()
    to_ask = register.loc[register["patient_id"].duplicated(), "patient_id"]  # TODO, the patient ids that the report lists for the registration team
    expected = len(appointments)  # TODO, how many rows the joined table must have, from the sources and not from the join
    if to_ask is None or expected is None:
        sys.exit("Fill in the TODO lines in main() first.")
    if not KEPT.strip():
        sys.exit("Say in KEPT which register row you keep for a patient.")
    joined = expect(join(appointments, register), expected, "join")

    report = {
        "online": len(online),
        "phone": len(phone),
        "appointments": len(appointments),
        "register": {"rows": len(register), "patients": int(register["patient_id"].nunique()),
                     "patients_to_ask_about": len(to_ask),
                     "patients_with_no_2025_appointment":
                         int((~pd.Series(register["patient_id"].unique()).isin(appointments["patient_id"])).sum())},
        "appointments_of_those_patients": int(appointments["patient_id"].isin(to_ask).sum()),
        "join": {"rows": len(joined), "kept": KEPT.strip(),
                 "patients_to_ask_about": sorted(int(i) for i in to_ask)},
        "week1_reconstruction": compare_with_week1(appointments, register),
    }

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "ingest_report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    dates = ["booked_on", "appt_date", "cancelled_on"]
    joined.assign(**{c: joined[c].dt.strftime("%Y-%m-%d") for c in dates}).to_csv(
        OUT / "joined.csv", index=False, lineterminator="\n")

    r, w = report, report["week1_reconstruction"]
    print(f"online {r['online']}   phone {r['phone']}   appointments {r['appointments']}")
    print(f"register {r['register']['rows']} rows, {r['register']['patients']} patients, "
          f"{r['register']['patients_to_ask_about']} to ask about")
    print(f"appointments of those {r['register']['patients_to_ask_about']} patients: {r['appointments_of_those_patients']}")
    print(f"join {r['join']['rows']}   as operations ran it {w['naive_join_rows']}")
    print(f"the Stage 1 table has {w['week1_rows']} rows, {w['week1_rows_beyond_the_appointments']} more "
          f"than there are appointments")


if __name__ == "__main__":
    main()
