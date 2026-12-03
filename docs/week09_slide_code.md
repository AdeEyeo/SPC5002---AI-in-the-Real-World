# Week 9, the code on Friday's slides

Every code box on the Friday slides, in slide order, to copy from. Copying out
of the PDF loses the indentation, and Python needs it. Where a slide leaves a
docstring out to fit, it is here. The places that you write are shown as they
arrive, marked TODO or FIX. This file is written by the same script that builds
the slides, so the two always match.

## Bringing the lab in, slide 4

```bash
cp -R lab_week09/. lab_week01/
cd lab_week01
source .venv/bin/activate      # Windows: .venv\Scripts\activate
make check9
git add -A
git commit -m "Add the Week 9 lab"
```

## Demo 1, slide 6

```bash
make clinic-baseline
```

## Demo 2, slide 7

```bash
make clinic-ingest
```

## Stage 1, slide 8

```bash
make clinic-baseline
make clinic-scan
```

## The line of Stage 1, slide 8

```python
# A column goes here, with its reason, when the clinic would not know it at the moment of booking.
DROPPED = {}  # TODO, one line for every column that fails the Week 1 question, "column": "reason"
```

## Stage 2. The join and its lines, slide 10

```python
# Which register row you keep for a patient, in words, for the report.
KEPT = ""  # TODO, in words, which register row you keep for a patient and why


def join(appointments, register):
    """Attach age, sex and distance_km to every appointment."""
    one_each = register  # TODO, one row for each patient, and a comment that says which row you keep and why
    return appointments.merge(one_each, on="patient_id", how="left")  # TODO, ask the merge to refuse a join that adds rows


    to_ask = None  # TODO, the patient ids that the report lists for the registration team
    expected = None  # TODO, how many rows the joined table must have, from the sources and not from the join
```

## Stage 3. The dictionary as rules, slide 11

```python
def rule(kind, name, broken, reason):
    rules.append((kind, name, broken.astype(bool), reason))

rule("domain", "reminder_sms is Y or N", ~appts.reminder_sms.isin(["Y", "N"]),
     "The portal and the phone log both record a reminder as a yes or a no.")
rule("identity", "a cancellation date only on a cancellation",
     appts.cancelled_on.notna() & ~appts.status.str.lower().str.contains("cancel"),
     "A date of cancellation belongs to an appointment that was cancelled.")
```

## Stage 4. The ledger and the steps, slide 13

```python
def add_lead_days(df, led):
    """Add lead_days, the days from the booking to the appointment.

    The dictionary defines it as appt_date minus booked_on, and every later step and
    Stage 5's features read it. It removes no row, so its line in the ledger says so.
    """
    out = df.copy()
    out["lead_days"] = (pd.to_datetime(out["appt_date"]) - pd.to_datetime(out["booked_on"])).dt.days
    led.record("add_lead_days", len(df), len(out), "added lead_days, appt_date minus booked_on, and removed nothing")
    return out


STEPS = (add_lead_days,)  # TODO, add your own functions in the order they run, and work lead_days out again after any step that changes a date
```
