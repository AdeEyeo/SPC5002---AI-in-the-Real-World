"""
src/clinic_check.py

The scoreboard of the clinic lab. This file is supplied and is not yours to write.

    python src/clinic_check.py          read what is in outputs/clinic and say what is done
    python src/clinic_check.py --run    run the stage scripts in order first

make check9 is the second form. For each stage it says whether the thing that stage is
about has been dealt with, and when it has not, which part is still missing. It asserts no
score, because your choices are yours, and it never looks at how you did a thing, only at
what the table, the ledger or the report holds afterwards. It reads the three sources again
by itself, so it does not trust your reader.
"""

from __future__ import annotations

import json
import math
import re
import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "clinic"
OUT = ROOT / "outputs" / "clinic"
DATASHEET = ROOT / "docs" / "milestone3_datasheet.md"

SCRIPTS = ["clinic_baseline.py", "clinic_ingest.py", "clinic_audit.py", "clinic_clean.py",
           "clinic_features.py", "clinic_imbalance.py", "clinic_evaluate.py", "clinic_slices.py", "clinic_unique.py"]

PHONE_STATUS = {"ATTENDED": "Attended", "DID_NOT_ATTEND": "DNA", "CANCELLED": "Cancelled",
                "CANCELLED_LATE": "Late cancel"}
STATUSES = {"attended", "dna", "cancelled", "late cancel"}
BLANK_WORDS = {"", "unknown", "u", "n/a", "na", "none", "null", "-", "missing", "not recorded", "not known"}
AFTER_THE_OUTCOME = {"letter_sent", "status", "cancelled_on", "no_show"}
NOT_A_MEASUREMENT = {"appointment_id", "patient_id", "booked_on", "appt_date"}
CLEAN_COLUMNS = ["appointment_id", "patient_id", "booking_channel", "site", "clinic", "appt_date", "appt_hour",
                 "lead_days", "reminder_sms", "age", "sex", "distance_km", "no_show"]


class Fail(Exception):
    """A stage that is not done yet, with the reason in words."""


def rel(path):
    return str(Path(path).relative_to(ROOT)).replace("\\", "/")


def need(path, how):
    if not Path(path).exists():
        raise Fail(f"{rel(path)} is missing. {how}")
    return Path(path)


def load_json(path, how):
    try:
        return json.loads(need(path, how).read_text())
    except json.JSONDecodeError:
        raise Fail(f"{rel(path)} is not valid JSON. {how}")


# ------------------------------------------------- the sources, read again

def raw_appointments():
    """Every appointment as the sources hold it, one row each, indexed by appointment_id."""
    online = pd.read_csv(DATA / "online_bookings_2025.csv")
    a = pd.DataFrame({
        "appointment_id": online["Appointment ID"],
        "patient_id": online["Patient ID"].astype(int),
        "status": online["Status"].str.strip(),
        "booked_on": pd.to_datetime(online["Booked On"], format="%d/%m/%Y"),
        "appt_date": pd.to_datetime(online["Appointment Date"], format="%d/%m/%Y"),
        "cancelled_on": pd.to_datetime(online["Cancelled On"], format="%d/%m/%Y"),
    })
    calls = json.loads((DATA / "phone_bookings_2025.json").read_text())["calls"]
    b = pd.DataFrame([{
        "appointment_id": c["booking"]["ref"],
        "patient_id": int(c["caller"]["patient_ref"]),
        "status": PHONE_STATUS[c["booking"]["outcome"]],
        "booked_on": pd.Timestamp(c["logged_at"][:10]),
        "appt_date": pd.Timestamp(c["booking"]["slot"][:10]),
        "cancelled_on": pd.Timestamp(c["booking"]["cancelled_on"]) if c["booking"]["cancelled_on"] else pd.NaT,
    } for c in calls])
    return pd.concat([a, b], ignore_index=True).set_index("appointment_id")


def raw_register():
    df = pd.read_excel(DATA / "patient_register.xlsx", skiprows=2)
    return pd.DataFrame({"patient_id": df["Patient ID"].astype(int), "age": df["Age (years)"].astype(int),
                         "sex": df["Sex"]})


def late_cancel(raw):
    """A cancellation on the day, however the clerk typed it."""
    s = raw["status"].str.lower()
    return s.isin(["late cancel", "cancelled late"]) | ((s == "cancelled") & (raw["cancelled_on"] == raw["appt_date"]))


def expected_no_show(raw):
    """The dictionary's definition, a DNA or a late cancel, read off the sources."""
    return (raw["status"].str.lower().eq("dna") | late_cancel(raw)).astype(int)


def fault_groups(raw, register):
    """The appointments that carry each fault, as sets of appointment ids."""
    one = register.drop_duplicates("patient_id", keep=False)           # patients with a single register row
    age = raw["patient_id"].map(register.drop_duplicates("patient_id").set_index("patient_id")["age"])
    sex = raw["patient_id"].map(one.set_index("patient_id")["sex"])
    lead = (raw["appt_date"] - raw["booked_on"]).dt.days
    s = raw["status"].str.lower()
    return {
        "age": set(raw.index[age.notna() & ~age.between(0, 110)]),
        "sex": set(raw.index[sex.notna() & ~sex.isin(["F", "M"])]),
        "status": set(raw.index[~s.isin(STATUSES)]),
        "lead time": set(raw.index[~lead.between(0, 120)]),
        "status on the day": set(raw.index[(s == "cancelled") & (raw["cancelled_on"] == raw["appt_date"])]),
    }


# -------------------------------------------------------------- the stages

def stage1():
    rep = load_json(OUT / "baseline.json", "make clinic-baseline writes it.")
    m = rep["metrics"]
    auc = m["roc_auc_cv_mean"]
    if auc >= 0.85:
        raise Fail(f"the ROC-AUC is {auc:.3f}, which is far too high for a table of appointments. "
                   "make clinic-scan shows which column does the work, and DROPPED is where it goes, with its reason.")
    if "letter_sent" in m["features"]:
        raise Fail("a column that the clinic writes after an appointment has been missed is still one of the inputs.")
    if len(m["features"]) < 7:
        raise Fail(f"only {len(m['features'])} columns reach the model, and leaving honest columns out does not remove a leak.")
    for col, why in m["dropped"].items():
        if len(str(why).split()) < 6:
            n = len(str(why).split())
            raise Fail(f"{col} is in DROPPED with a reason of {n} word{'s' if n != 1 else ''}. "
                       "Say in a sentence why the clinic would not know it at booking.")
    if not m["dropped"]:
        raise Fail("nothing is in DROPPED, and a column that fails the Week 1 question has to be there with its reason.")
    return f"left out {', '.join(m['dropped'])}, ROC-AUC {auc:.3f}"


def stage2():
    raw = raw_appointments()
    reg = raw_register()
    n = len(raw)
    joined = pd.read_csv(need(OUT / "joined.csv", "make clinic-ingest writes it."))
    if len(joined) != n:
        raise Fail(f"the joined table has {len(joined):,} rows and the sources hold {n:,} appointments. A join must not add rows.")
    if not joined["appointment_id"].is_unique:
        raise Fail("appointment_id repeats in the joined table, so some appointments are in it twice.")
    for col in ("age", "sex", "distance_km"):
        if col not in joined.columns or joined[col].isna().all():
            raise Fail(f"{col} did not arrive from the register.")
    nodist = int(joined["distance_km"].isna().sum())
    if nodist:
        raise Fail(f"{nodist} appointments have no distance_km, so their patients did not arrive from the register.")
    rep = load_json(OUT / "ingest_report.json", "make clinic-ingest writes it.")
    repeated = int(reg["patient_id"].duplicated().sum())
    said = rep.get("register", {}).get("patients_to_ask_about")
    if said != repeated:
        raise Fail(f"ingest_report.json lists {said} patients to ask about, and the register has {repeated} patients with more than one row.")
    if rep.get("join", {}).get("rows") != n:
        raise Fail(f"ingest_report.json gives the join as {rep.get('join', {}).get('rows')} rows, and it has {n:,}.")
    if not str(rep.get("join", {}).get("kept", "")).strip():
        raise Fail("ingest_report.json does not say which of a patient's two register rows was kept.")
    return f"{n:,} appointments, {repeated} patients listed to ask about"


def stage3():
    raw, reg = raw_appointments(), raw_register()
    path = need(OUT / "violations.csv", "make clinic-audit writes it.")
    v = pd.read_csv(path)
    if "id" not in v.columns:
        raise Fail("violations.csv has no id column. main() in src/clinic_audit.py writes one.")
    flagged = set(v["id"])
    missing = []
    for name, ids in fault_groups(raw, reg).items():
        if not ids:
            continue
        got = len(ids & flagged)
        if got < math.ceil(0.9 * len(ids)):
            missing.append((name, round(100 * got / len(ids))))
    if missing:
        first, share = missing[0]
        more = len(missing) - 1
        after = f", and {more} more kind{'s' if more > 1 else ''} of fault after it" if more else ""
        raise Fail(f"the rules still miss appointments that break the dictionary, starting with {first} ({share} per cent flagged){after}.")
    if len(flagged) > 0.45 * len(raw):
        raise Fail(f"the rules flag {len(flagged):,} of {len(raw):,} appointments, and a rule that flags this many is too wide to be useful.")
    return f"{len(flagged)} appointments flagged by {v['rule'].nunique()} rules"


def stage4():
    raw = raw_appointments()
    joined = pd.read_csv(need(OUT / "joined.csv", "Stage 2 writes it."))
    clean = pd.read_csv(need(OUT / "clinic_clean.csv", "make clinic-clean writes it."))
    led = pd.read_csv(need(OUT / "ledger.csv", "make clinic-clean writes it."))

    for col in ("step", "before", "after", "removed", "reason"):
        if col not in led.columns:
            raise Fail(f"ledger.csv has no {col} column, and the Ledger class writes it.")
    if int(led["removed"].sum()) != len(joined) - len(clean):
        raise Fail(f"the ledger names {int(led['removed'].sum())} removed appointments, and {len(joined) - len(clean)} are gone.")
    if led["reason"].isna().any() or (led["reason"].astype(str).str.split().str.len() < 3).any():
        raise Fail("a step in the ledger has no reason, or a reason of fewer than three words.")
    for col in CLEAN_COLUMNS:
        if col not in clean.columns:
            raise Fail(f"clinic_clean.csv has no {col} column, and Stage 5 reads it.")
    if not clean["appointment_id"].is_unique or not set(clean["appointment_id"]) <= set(raw.index):
        raise Fail("appointment_id in the clean table repeats, or is not one of the appointments.")
    if len(clean) < 0.95 * len(raw):
        raise Fail(f"{len(raw) - len(clean)} of {len(raw):,} appointments are gone. Fix a value when the row is right, and remove the row only when no value can be.")

    if "booked_on" in clean.columns and "appt_date" in clean.columns:
        worked = (pd.to_datetime(clean["appt_date"]) - pd.to_datetime(clean["booked_on"])).dt.days
        stale = int((worked != clean["lead_days"]).sum())
        if stale:
            raise Fail(f"lead_days differs from appt_date minus booked_on in {stale} appointments, so it was worked out before a date was repaired, or a date changed after it.")
    lead = clean["lead_days"]
    if (~lead.between(0, 120)).any():
        raise Fail(f"{int((~lead.between(0, 120)).sum())} appointments still have a lead time below 0 or above 120 days.")
    age = clean["age"].dropna()
    if (~age.between(0, 110)).any():
        raise Fail(f"{int((~age.between(0, 110)).sum())} appointments still have an age that is not between 0 and 110.")

    vals = clean["sex"].dropna().astype(str).str.strip()
    groups = {"f": set(), "m": set(), "blank": set()}
    for t in set(vals):
        key = "blank" if t.lower() in BLANK_WORDS else ("f" if t.lower().startswith("f") else "m" if t.lower().startswith("m") else "blank")
        groups[key].add(t)
    if len(groups["f"]) > 1 or len(groups["m"]) > 1:
        raise Fail(f"sex still has more than one spelling for one answer, {', '.join(sorted(groups['f'] | groups['m']))}.")
    if len(groups["blank"]) > 1 or (groups["blank"] and clean["sex"].isna().any()):
        raise Fail("sex has two kinds of blank, and it should have one.")

    want = expected_no_show(raw).reindex(clean["appointment_id"]).to_numpy()
    wrong = int((clean["no_show"].to_numpy() != want).sum())
    if wrong:
        raise Fail(f"no_show differs from the dictionary's definition in {wrong} appointments. A no-show is a DNA or a late cancel, and a cancellation on the day itself is a late cancel.")
    return f"{len(joined):,} to {len(clean):,}, {int(led['removed'].sum())} removed and each one named"


def stage5():
    rep = load_json(OUT / "features.json", "make clinic-features writes it.")
    cols = rep["columns_in"]
    used = set(cols["numeric"]) | set(cols["categorical"])
    after = sorted(used & AFTER_THE_OUTCOME)
    if after:
        raise Fail(f"{', '.join(after)} is in the feature lists, and it exists only after the outcome.")
    ids = sorted(used & NOT_A_MEASUREMENT)
    if ids:
        raise Fail(f"{', '.join(ids)} is in the feature lists. An identifier or a date string is not a measurement, and a date goes in as features made from it.")
    if rep.get("group_column") != "patient_id":
        raise Fail("the split is not grouped by patient_id, and a patient has several appointments.")
    routes = rep["routes"]
    for name in ("without_patient", "target_encoded_in_the_pipeline", "patient_rate_on_every_appointment"):
        if name not in routes:
            raise Fail(f"{name} is missing from the routes, and main() writes all three.")
    if routes["patient_rate_on_every_appointment"]["grouped_by_patient"]["mean"] \
            < routes["without_patient"]["grouped_by_patient"]["mean"] + 0.10:
        raise Fail("the patient rate on every appointment did not lift the score by 0.10, so it was not built as in routes().")
    final = rep["final"]
    if final["route"] == "patient_rate_on_every_appointment":
        raise Fail("FINAL is the route that holds each appointment's own answer, and that route measures the mistake and is never built on.")
    if final["split"] != "grouped_by_patient":
        raise Fail("the final score has to come from the split grouped by patient.")
    if abs(final["roc_auc"]["mean"] - routes[final["route"]]["grouped_by_patient"]["mean"]) > 0.0001:
        raise Fail("the final score is not the grouped score of the route named in FINAL.")
    if not 0.55 < final["roc_auc"]["mean"] < 0.85:
        raise Fail(f"the final score is {final['roc_auc']['mean']:.3f}, which is outside what an honest pipeline gives on this table.")
    return f"final route {final['route']}, grouped ROC-AUC {final['roc_auc']['mean']:.3f}"


def stage6():
    rep = load_json(OUT / "imbalance.json", "make clinic-imbalance writes it.")
    clean = pd.read_csv(need(OUT / "clinic_clean.csv", "Stage 4 writes it."))
    for key in ("base_rate", "baselines", "unadjusted", "class_weight_balanced", "matching_threshold"):
        if key not in rep:
            raise Fail(f"imbalance.json has no {key}. Did you change main()?")
    if abs(rep["base_rate"] - clean["no_show"].mean()) > 0.0006:
        raise Fail("base_rate is not the no-show rate of the clean table.")
    majority, rule = rep["baselines"]["majority"], rep["baselines"]["rule"]
    if majority["flagged"] != 0:
        raise Fail("the majority baseline should flag no appointment at all.")
    if not 0 < rule["flagged"] < rep["appointments"]:
        raise Fail("the rule should flag some appointments and not others. A rule that flags all or none is the majority baseline again.")
    if not str(rule["description"]).strip():
        raise Fail("say in RULE, in words, what your rule flags.")
    u = rep["unadjusted"]
    if not 0.55 < u["roc_auc"] < 0.9:
        raise Fail(f"ROC-AUC is {u['roc_auc']}. Did you keep column 1 of predict_proba?")
    m, w = rep["matching_threshold"], rep["class_weight_balanced"]["at_0.5"]
    if not 0 < m["threshold"] < 0.5:
        raise Fail(f"the matching threshold is {m['threshold']}. pred should be True where proba is at least t, and proba should be the unadjusted model's.")
    if m["recall"] < w["recall"]:
        raise Fail(f"at {m['threshold']} the unadjusted model finds {m['recall']} of the no-shows, short of the class-weighted model's {w['recall']}.")
    if m["tp"] + m["fp"] + m["fn"] + m["tn"] != rep["appointments"]:
        raise Fail("the four counts should add up to the number of appointments.")
    return f"base rate {rep['base_rate']:.3f}, rule flags {rule['flagged']:,}, threshold {m['threshold']}"


def stage7():
    rep = load_json(OUT / "evaluation.json", "make clinic-evaluate writes it.")
    rows = pd.read_csv(need(OUT / "evaluation_folds.csv", "make clinic-evaluate writes it."))
    for key in ("base_rate", "folds", "candidates", "paired_with_your_pipeline"):
        if key not in rep:
            raise Fail(f"evaluation.json has no {key}. Did you change main()?")
    me = "your pipeline"
    if me not in rep["candidates"]:
        raise Fail(f'the candidates should include "{me}".')
    for name, c in rep["candidates"].items():
        if c["roc_auc"]["sd"] <= 0:
            raise Fail(f"{name} has an sd of 0 over its folds. Every score needs its spread.")
    mine = rows[rows["candidate"] == me].sort_values(["seed", "fold"])
    if len(mine) != 25:
        raise Fail(f"your pipeline has {len(mine)} fold scores, and 5 folds shuffled 5 times make 25.")
    by_seed = {s: tuple(g["roc_auc"]) for s, g in mine.groupby("seed")}
    if len(set(by_seed.values())) != 5:
        raise Fail("every shuffle gave the same five folds, so the 25 scores are 5 scores five times. The splitter needs random_state=seed inside the loop in folds().")
    floors = rows["floor"]
    if floors.nunique() == 1:
        raise Fail(f"every fold has the same floor, {floors.iloc[0]}. The floor is the share of no-shows in that fold's own test appointments.")
    base = rep["base_rate"]
    if ((floors - base).abs() > 0.06).any() or not ((floors > 0) & (floors < 1)).all():
        raise Fail("some floors are far from the base rate, so they are not the share of no-shows in a test fold of this table.")
    score = {(r.seed, r.fold, r.candidate): r.roc_auc for r in rows.itertuples()}
    keys = sorted({(r.seed, r.fold) for r in rows.itertuples()})
    for name, p in rep["paired_with_your_pipeline"].items():
        per = [score[(s, k, name)] - score[(s, k, me)] for s, k in keys]
        mean = sum(per) / len(per)
        if p["folds"] != 25:
            raise Fail(f"{name} is compared on {p['folds']} folds, and there are 25.")
        if abs(p["difference"] + mean) < 0.001 and abs(mean) > 0.001:
            raise Fail(f"for {name} that is your pipeline minus the candidate. Subtract your pipeline from the candidate, so a positive difference means the candidate is higher.")
        if abs(p["difference"] - mean) >= 0.001:
            raise Fail(f"for {name} the difference is {p['difference']}, and the per-fold scores give {mean:.4f}.")
        sure, maybe = sum(d > 0.0001 for d in per), sum(d > -0.0001 for d in per)
        if not sure <= p["wins"] <= maybe and 25 - maybe <= p["wins"] <= 25 - sure:
            raise Fail(f"for {name}, {p['wins']} is the number of folds your pipeline is higher. Count the folds where the difference is above 0.")
        if not sure <= p["wins"] <= maybe:
            raise Fail(f"for {name} wins is {p['wins']}, and the candidate is higher in {sure} folds.")
    c = rep["candidates"][me]
    return f"your pipeline {c['roc_auc']['mean']:.3f} sd {c['roc_auc']['sd']:.3f} over 25 folds"


def stage8():
    s = pd.read_csv(need(OUT / "slices.csv", "make clinic-slices writes it."), dtype={"slice": str, "value": str})
    clean = pd.read_csv(need(OUT / "clinic_clean.csv", "Stage 4 writes it."))
    imb = load_json(OUT / "imbalance.json", "make clinic-imbalance writes it.")
    for col in ("slice", "value", "appointments", "no_shows", "no_show_rate", "flagged", "recall", "precision", "small"):
        if col not in s.columns:
            raise Fail(f"slices.csv has no {col} column, and main() writes it.")
    n, bad = len(clean), int(clean["no_show"].sum())
    m = imb["matching_threshold"]
    whole = s[s["slice"] == "all"]
    if len(whole) != 1:
        raise Fail("the table needs one row for all the appointments, with slice all and value all.")
    a = whole.iloc[0]
    if int(a["appointments"]) != n or int(a["no_shows"]) != bad:
        raise Fail(f"the row for all the appointments holds {int(a['appointments']):,} appointments and {int(a['no_shows'])} no-shows, and the clean table holds {n:,} and {bad}.")
    if int(a["flagged"]) != m["flagged"] or abs(a["recall"] - m["recall"]) > 0.002:
        raise Fail(f"the row for all the appointments flags {int(a['flagged'])} with a recall of {a['recall']}, and imbalance.json gives {m['flagged']} and {m['recall']} at the matching threshold, so the probabilities or the threshold are not Stage 6's.")
    parts = s[s["slice"] != "all"]
    names = sorted(set(parts["slice"]))
    if len(names) < 4:
        raise Fail(f"the table slices by {len(names)} columns, and four are asked for.")
    if not ({"age", "age_band", "sex"} & set(names)):
        raise Fail("none of the slices is the age or the sex of the patient, and one of them has to be.")
    for name in names:
        g = parts[parts["slice"] == name]
        if int(g["appointments"].sum()) != n:
            raise Fail(f"the {name} slices hold {int(g['appointments'].sum()):,} appointments, and the table holds {n:,}. The slices of one column have to cover it once.")
        if int(g["no_shows"].sum()) != bad or int(g["flagged"].sum()) != m["flagged"]:
            raise Fail(f"the {name} slices hold {int(g['no_shows'].sum())} no-shows and {int(g['flagged'].sum())} flagged appointments, and the table holds {bad} and {m['flagged']}.")
        found = float((g["recall"].fillna(0) * g["no_shows"]).sum())
        if abs(found - m["tp"]) > 0.5:
            raise Fail(f"in the {name} slices the recalls and the no-shows add up to {found:.1f} no-shows found, and {m['tp']} are found in all, so a recall is not the share of its slice's no-shows that the model flags.")
        right = float((g["precision"].fillna(0) * g["flagged"]).sum())
        if abs(right - m["tp"]) > 0.5:
            raise Fail(f"in the {name} slices the precisions and the flagged appointments add up to {right:.1f} no-shows found, and {m['tp']} are found in all, so a precision is not the share of its slice's flagged appointments that are no-shows.")
    unmarked = parts[(parts["no_shows"] < 10) & (parts["small"] != 1)]
    if len(unmarked):
        many = len(unmarked) > 1
        raise Fail(f"{len(unmarked)} slice{'s have' if many else ' has'} fewer than 10 no-shows and {'are' if many else 'is'} not marked small, so the minimum has to be at least 10, since a recall from so few says very little.")
    return f"{len(names)} columns, {len(parts)} slices, recall from {parts['recall'].min():.2f} to {parts['recall'].max():.2f}"


def stage9():
    rep = load_json(OUT / "uniqueness.json", "make clinic-unique writes it.")
    clean = pd.read_csv(need(OUT / "clinic_clean.csv", "Stage 4 writes it."))
    sets = rep.get("sets", [])
    if len(sets) < 3:
        raise Fail(f"the file has {len(sets)} sets of columns, and three are asked for.")
    best = 0.0
    for s in sets:
        cols = s["columns"]
        if not 1 <= len(cols) <= 4 or any(c not in clean.columns for c in cols):
            raise Fail("a set has more than four columns, or a column that is not in the clean table.")
        size = clean.groupby(cols, dropna=False)[cols[0]].transform("size")
        alone, few = int((size == 1).sum()), round(float((size < 5).mean()), 4)
        if s["unique_appointments"] != alone or abs(s["share_in_groups_under_5"] - few) > 0.0002:
            raise Fail(f"for {' + '.join(cols)} the file says that {s['unique_appointments']} appointments are alone, and the clean table has {alone}.")
        best = max(best, alone / len(clean))
    if best < 0.5:
        raise Fail(f"no set makes most appointments unique, since the best makes {best:.0%} of them, and one has to make at least half.")
    h = rep.get("hashed_ids", {})
    if not h.get("hashes_in_sample") or h.get("hashes_reversed") != h.get("hashes_in_sample"):
        raise Fail("not every hashed patient id was reversed, so the candidates leave out an id that is in the table.")
    ids = clean["patient_id"].nunique()
    if not ids < h["values_to_try"] <= 1_000_000:
        raise Fail(f"the candidates hold {h['values_to_try']:,} ids, and the table holds {ids} patients. Somebody who holds a hash does not know which ids are in the table, so the candidates have to be more than those and still few enough to try.")
    return f"the best set makes {best:.0%} of the appointments unique, {h['hashes_reversed']} of {h['hashes_in_sample']} hashes reversed"


def datasheet():
    if not DATASHEET.exists():
        raise Fail("docs/milestone3_datasheet.md does not exist yet. Start from docs/milestone3_template.md.")
    text = DATASHEET.read_text()
    headings = re.findall(r"^##\s+\d", text, flags=re.M)
    if len(headings) < 5:
        raise Fail(f"the datasheet has {len(headings)} numbered parts, and five are asked for.")
    body = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    words = len(body.split())
    if words < 700:
        raise Fail(f"the datasheet has {words} words outside the template's comments, and at least 700 are asked for. Two to four pages is about 900 to 1,800 words of prose beside the tables.")
    rows = [l for l in body.splitlines() if re.match(r"^\s*\|.*\|\s*$", l) and not re.match(r"^\s*\|[\s:|-]+\|\s*$", l)]
    if len(rows) < 6:
        raise Fail(f"the datasheet holds a table of {max(len(rows) - 1, 0)} rows, and the per-slice table needs at least five rows beside its header.")
    if (OUT / "slices.csv").exists():
        values = set(pd.read_csv(OUT / "slices.csv", dtype=str)["value"]) - {"all"}
        named = [v for v in values if v in body]
        if len(named) < 5:
            raise Fail(f"the table names {len(named)} of the slices in slices.csv, and at least five have to be named.")
    return f"{words} words in {len(headings)} parts, with a table that names the slices"


STAGES = [
    ("1  the first score", "clinic_baseline.py", stage1),
    ("2  one row for each appointment", "clinic_ingest.py", stage2),
    ("3  the audit", "clinic_audit.py", stage3),
    ("4  the cleaning", "clinic_clean.py", stage4),
    ("5  the features", "clinic_features.py", stage5),
    ("6  the imbalance", "clinic_imbalance.py", stage6),
    ("7  the evaluation", "clinic_evaluate.py", stage7),
    ("8  the slices", "clinic_slices.py", stage8),
    ("9  the uniqueness", "clinic_unique.py", stage9),
    ("   the datasheet", None, datasheet),
]


# ------------------------------------------------------------ the scoreboard

def last_line(text):
    lines = [l for l in text.strip().splitlines() if l.strip()]
    last = lines[-1].strip() if lines else "no message"
    found = re.search(r"No such file or directory: '(.*)'", last)
    if found:
        path = found.group(1)
        try:
            path = rel(path)
        except ValueError:
            pass
        return f"no {path}, which the stage before it writes"
    return last


def run_scripts():
    """Run the stage scripts in order, whatever happens, and keep how each one ended."""
    if OUT.exists():
        for f in OUT.iterdir():
            if f.is_file():
                f.unlink()
    ended = {}
    for script in SCRIPTS:
        path = ROOT / "src" / script
        r = subprocess.run([sys.executable, str(path)], cwd=ROOT, capture_output=True, text=True)
        ended[script] = None if r.returncode == 0 else last_line(r.stderr or r.stdout)
    return ended


def scoreboard(ended=None):
    results = []
    for label, script, check in STAGES:
        if ended and script and ended.get(script):
            results.append((label, False, f"src/{script} stopped, {ended[script]}"
                            if ended[script].startswith("no ") else f"src/{script} stopped with {ended[script]}"))
            continue
        try:
            results.append((label, True, check()))
        except Fail as e:
            results.append((label, False, str(e)))
        except Exception as e:   # a file that does not hold what main() writes
            results.append((label, False, f"could not read the output ({type(e).__name__}: {e})"))
    return results


def main():
    ended = run_scripts() if "--run" in sys.argv else None
    results = scoreboard(ended)
    print("SPC5002 Week 9, the clinic check\n")
    for label, ok, msg in results:
        print(f"  {label:34s} {'done' if ok else 'not yet'}")
        print(f"     {msg}")
    done = sum(ok for _, ok, _ in results)
    print(f"\n{done} of {len(results)} done")
    sys.exit(0 if done == len(results) else 1)


if __name__ == "__main__":
    main()
