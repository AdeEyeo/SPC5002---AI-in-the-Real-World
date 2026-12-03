"""
src/clinic_baseline.py

Stage 1 of the clinic lab, the first model, written the way Week 1 wrote it.
Takes no arguments, finds everything from its own location and writes
outputs/clinic/baseline.json, and two runs of it write the same bytes.

The table is data/clinic/clinic_appointments_week1.csv, which operations made by
joining the three sources. Every column goes to the model except the
identifiers, the dates, the answer and the columns in DROPPED, and each column
in DROPPED has to carry the reason it is there.
"""

from pathlib import Path
import hashlib
import json
import platform

import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "clinic" / "clinic_appointments_week1.csv"
OUT = ROOT / "outputs" / "clinic"

TARGET = "no_show"
NEVER = ["appointment_id", "patient_id", "booked_on", "appt_date", TARGET]
CV_SEED = 0        # the folds
SPLIT_SEED = 7     # the holdout

# A column goes here, with its reason, when the clinic would not know it at the moment of booking.
DROPPED = {"letter_sent": "The front desk sends the letter only once the status of the appointment is known, which is after the outcome."}  # TODO, one line for every column that fails the Week 1 question, "column": "reason"


def columns(df, dropped=None):
    """The numeric and the categorical columns that reach the model."""
    dropped = DROPPED if dropped is None else dropped
    keep = [c for c in df.columns if c not in NEVER and c not in dropped]
    numeric = [c for c in keep if pd.api.types.is_numeric_dtype(df[c])]
    return numeric, [c for c in keep if c not in numeric]


def build_model(numeric, categorical):
    """Imputing, scaling and encoding go inside, so each training fold refits them."""
    pre = ColumnTransformer([
        ("num", Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler())]), numeric),
        ("cat", Pipeline([("impute", SimpleImputer(strategy="most_frequent")),
                          ("onehot", OneHotEncoder(handle_unknown="ignore"))]), categorical),
    ])
    return Pipeline([("pre", pre), ("clf", LogisticRegression(max_iter=2000))])


def cv_scores(df, numeric, categorical):
    """ROC-AUC on each of 5 stratified folds, for the columns given."""
    return cross_val_score(build_model(numeric, categorical), df[numeric + categorical], df[TARGET],
                           cv=StratifiedKFold(5, shuffle=True, random_state=CV_SEED), scoring="roc_auc")


def evaluate(df):
    numeric, categorical = columns(df)
    X, y = df[numeric + categorical], df[TARGET]
    folds = cv_scores(df, numeric, categorical)
    every = cv_scores(df, *columns(df, dropped=()))
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=SPLIT_SEED, stratify=y)
    holdout = roc_auc_score(
        y_test, build_model(numeric, categorical).fit(X_train, y_train).predict_proba(X_test)[:, 1])
    return {
        "n_rows": int(len(df)),
        "n_columns": int(df.shape[1]),
        "n_no_shows": int(df[TARGET].sum()),
        "base_rate": round(float(df[TARGET].mean()), 4),
        "features": numeric + categorical,
        "dropped": DROPPED,
        "roc_auc_cv_mean": round(float(folds.mean()), 6),
        "roc_auc_cv_sd": round(float(folds.std()), 6),
        "roc_auc_cv_mean_all_columns": round(float(every.mean()), 6),
        "roc_auc_cv_sd_all_columns": round(float(every.std()), 6),
        "roc_auc_holdout": round(float(holdout), 6),
        "cv_seed": CV_SEED,
        "seed": SPLIT_SEED,
    }


def provenance():
    """What has to be true for the numbers above to mean anything."""
    return {
        "data_sha256": hashlib.sha256(DATA.read_bytes()).hexdigest()[:16],
        "python": platform.python_version(),
        "pandas": pd.__version__,
        "scikit_learn": sklearn.__version__,
    }


def main():
    df = pd.read_csv(DATA)
    metrics = {"metrics": evaluate(df), "provenance": provenance()}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "baseline.json").write_text(json.dumps(metrics, sort_keys=True, indent=2) + "\n")
    m = metrics["metrics"]
    print(f"{m['n_rows']} rows, {m['n_no_shows']} missed, base rate {m['base_rate']}")
    print(f"dropped   {', '.join(m['dropped']) or 'nothing'}")
    print(f"ROC-AUC over 5 folds {m['roc_auc_cv_mean']:.4f}  sd {m['roc_auc_cv_sd']:.4f}   holdout {m['roc_auc_holdout']:.4f}")
    if m["dropped"]:
        print(f"with every column    {m['roc_auc_cv_mean_all_columns']:.4f}  sd {m['roc_auc_cv_sd_all_columns']:.4f}")


if __name__ == "__main__":
    main()
