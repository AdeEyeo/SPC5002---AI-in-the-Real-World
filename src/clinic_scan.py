"""
src/clinic_scan.py

One model per column, sorted, as in Week 1's scan.py. Each candidate column is
fitted on its own with the same folds every time, and the table is sorted by
ROC-AUC, so a column that does the work of a whole model stands out from the
rest. This file is given and is not yours to write.

    python src/clinic_scan.py

Identifiers, dates and the answer are never candidates. It writes
outputs/clinic/scan.csv.
"""

from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "clinic" / "clinic_appointments_week1.csv"
OUT = ROOT / "outputs" / "clinic"

TARGET = "no_show"
CV_SEED = 0
NEVER = ["appointment_id", "patient_id", "booked_on", "appt_date", TARGET]


def score_one(df, column):
    numeric = pd.api.types.is_numeric_dtype(df[column])
    if numeric:
        part = ("num", Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler())]), [column])
    else:
        part = ("cat", Pipeline([("impute", SimpleImputer(strategy="most_frequent")),
                                 ("onehot", OneHotEncoder(handle_unknown="ignore"))]), [column])
    model = Pipeline([("pre", ColumnTransformer([part])), ("clf", LogisticRegression(max_iter=2000))])
    folds = cross_val_score(model, df[[column]], df[TARGET],
                            cv=StratifiedKFold(5, shuffle=True, random_state=CV_SEED), scoring="roc_auc")
    return float(folds.mean())


def main():
    df = pd.read_csv(DATA)
    rows = [{"column": c, "roc_auc_cv": round(score_one(df, c), 4)} for c in df.columns if c not in NEVER]
    scan = pd.DataFrame(rows).sort_values("roc_auc_cv", ascending=False).reset_index(drop=True)
    OUT.mkdir(parents=True, exist_ok=True)
    scan.to_csv(OUT / "scan.csv", index=False, lineterminator="\n")
    print(scan.to_string(index=False))


if __name__ == "__main__":
    main()
