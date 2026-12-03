"""
src/clinic_features.py

Stage 5 of the clinic lab, Week 5 on the clinic table. It builds the feature
pipeline and measures three ways of giving the model what is known about a
patient, each scored twice, once with a random split and once with the split
grouped by patient, so that no patient is in training and in test at once.
Every score comes with its sd over 25 folds.

    python src/clinic_features.py

It reads outputs/clinic/clinic_clean.csv and writes outputs/clinic/features.json.
Everything that learns a number lives inside the Pipeline that build_pipeline
returns, so a Pipeline fitted inside cross-validation never sees the rows that it is
tested on. routes() builds the three ways, and the table of scores that main() prints
is what you choose the route for Stages 6 and 7 from.

Four lines are yours, marked TODO. Stages 6 and 7 import final_pipeline from here.
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler, TargetEncoder

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "outputs" / "clinic" / "clinic_clean.csv"
OUT = ROOT / "outputs" / "clinic"
TARGET = "no_show"

# The columns of outputs/clinic/clinic_clean.csv that the model reads. weekday and month
# are two numbers that feature_frame() makes from appt_date, and a flag that your own
# cleaning added, such as age_missing, is a number too. A column that exists only after
# the outcome is never one of them.
NUMERIC = ["appt_hour", "lead_days", "age", "distance_km"]  # TODO, the numeric columns the model reads
CATEGORICAL = ["booking_channel", "site", "clinic", "reminder_sms", "sex"]  # TODO, the categorical columns the model reads
HIGH_CARDINALITY = ["patient_id"]
DATE_FEATURES = ["weekday", "month"]

# The column whose rows must stay on one side of every split, because a patient has several appointments.
GROUP_COLUMN = "patient_id"  # TODO, that column

# The route you build Stages 6 and 7 on, one of the three names that routes() returns.
FINAL = "without_patient"  # TODO, one of the three route names, chosen after you have read the scores


def date_features(df):
    """Two numbers from each appointment's own date, the day of the week and the month."""
    when = pd.to_datetime(df["appt_date"])
    return pd.DataFrame({"weekday": when.dt.dayofweek, "month": when.dt.month}, index=df.index)


def feature_frame(df):
    """The columns handed to cross-validation. Raw, nothing fitted.

    Every value comes from its own row, so nothing here needs to be inside a fold.
    """
    raw = [c for c in NUMERIC + CATEGORICAL + HIGH_CARDINALITY if c not in DATE_FEATURES]
    return pd.concat([df[raw], date_features(df)], axis=1)


def build_pipeline(numeric=None, categorical=None, target_encode=None):
    """Every step that learns a number, in one object, ending in the model.

    The imputer learns a median, the scaler a mean and an sd, the one-hot encoder the
    list of categories and the target encoder a rate for each patient, and fitted inside
    cross-validation each of them learns from the training folds only.
    """
    numeric = NUMERIC if numeric is None else numeric
    categorical = CATEGORICAL if categorical is None else categorical
    parts = [
        ("num", Pipeline([("impute", SimpleImputer(strategy="median")),
                          ("scale", StandardScaler())]), numeric),
        ("cat", OneHotEncoder(handle_unknown="ignore"), categorical),
    ]
    if target_encode:
        parts.append(("target", TargetEncoder(target_type="binary", random_state=0), target_encode))
    return Pipeline([("features", ColumnTransformer(parts)),
                     ("model", LogisticRegression(max_iter=2000))])


def final_pipeline():
    """The pipeline of the route that you chose, which Stages 6 and 7 score."""
    return build_pipeline(target_encode=HIGH_CARDINALITY if FINAL == "target_encoded_in_the_pipeline" else None)


def cv_auc(model, X, y, groups=None, repeats=5):
    """ROC-AUC over 5 folds, repeated, as a mean and an sd. groups keeps each group's rows on one side."""
    scores = []
    for r in range(repeats):
        cv = (StratifiedKFold(5, shuffle=True, random_state=r) if groups is None
              else StratifiedGroupKFold(5, shuffle=True, random_state=r))
        scores += list(cross_val_score(model, X, y, cv=cv, groups=groups, scoring="roc_auc"))
    return {"mean": round(float(np.mean(scores)), 4), "sd": round(float(np.std(scores)), 4)}


def patient_rate_on_every_appointment(df):
    """Each patient's no-show rate over every appointment in the table, as one column."""
    return df.groupby(GROUP_COLUMN)[TARGET].transform("mean")


def routes(df):
    """Three ways to tell the model about a patient, each with the frame that it reads."""
    X = feature_frame(df)
    with_rate = X.assign(patient_rate=patient_rate_on_every_appointment(df))
    return {
        "without_patient": (build_pipeline(), X),
        "target_encoded_in_the_pipeline": (build_pipeline(target_encode=HIGH_CARDINALITY), X),
        "patient_rate_on_every_appointment": (build_pipeline(numeric=NUMERIC + ["patient_rate"]), with_rate),
    }


def main():
    if not (GROUP_COLUMN and NUMERIC and CATEGORICAL):
        sys.exit("Fill in NUMERIC, CATEGORICAL and GROUP_COLUMN at the top of the file first.")
    df = pd.read_csv(CLEAN)
    y, groups = df[TARGET], df[GROUP_COLUMN]
    scores = {}
    for name, (model, frame) in routes(df).items():
        scores[name] = {"random_split": cv_auc(model, frame, y),
                        "grouped_by_patient": cv_auc(model, frame, y, groups=groups)}
        r, g = scores[name]["random_split"], scores[name]["grouped_by_patient"]
        print(f"{name:34s} random {r['mean']:.4f} sd {r['sd']:.4f}   grouped {g['mean']:.4f} sd {g['sd']:.4f}")
    if not FINAL:
        sys.exit("Read the table above, set FINAL at the top of the file to the route that you build on, and run it again.")
    if FINAL not in scores:
        sys.exit(f"FINAL is {FINAL!r}, and it has to be one of {', '.join(scores)}.")

    report = {
        "appointments": len(df),
        "columns_in": {"numeric": NUMERIC, "categorical": CATEGORICAL, "high_cardinality": HIGH_CARDINALITY},
        "group_column": GROUP_COLUMN,
        "routes": scores,
        "final": {"route": FINAL, "split": "grouped_by_patient", "roc_auc": scores[FINAL]["grouped_by_patient"]},
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "features.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"final route {FINAL}, scored with the split grouped by patient")


if __name__ == "__main__":
    main()
