"""
src/clinic_imbalance.py

Stage 6 of the clinic lab, Week 6 on the clinic table. Two baselines that need no
model, a pipeline whose probabilities are collected out of fold, the same pipeline with
class_weight="balanced", and the threshold at which the unweighted pipeline finds as many
missed appointments as the weighted one does at 0.5.

Fill in the five places marked TODO, then run make clinic-imbalance, or
python src/clinic_imbalance.py. It writes outputs/clinic/imbalance.json, which part 4
of your datasheet quotes. Everything else in this file is given. It imports
TARGET, GROUP_COLUMN, feature_frame and final_pipeline from your own
src/clinic_features.py, and the splits are grouped by patient as in Stage 5.
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import (accuracy_score, average_precision_score, confusion_matrix,
                             f1_score, precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import StratifiedGroupKFold, cross_val_predict

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from clinic_features import CATEGORICAL, FINAL, GROUP_COLUMN, NUMERIC, TARGET, feature_frame, final_pipeline  # noqa: E402

CLEAN = ROOT / "outputs" / "clinic" / "clinic_clean.csv"
OUT = ROOT / "outputs" / "clinic"

# Your one-line rule in words, for the note. Stage 7 imports it, so it is written once, here.
RULE = "flag every Counselling or Dermatology appointment"  # TODO, your one-line rule in words


def rule_flags(appointments):
    """Your one-line rule as 0 and 1, with 1 for a flagged appointment."""
    return appointments["clinic"].isin(["Counselling", "Dermatology"]).astype(int).to_numpy()  # TODO, your rule as 0 and 1, the one RULE describes


def baselines(appointments):
    """Two predictions that need no model, as columns of 0 and 1."""
    majority = np.zeros(len(appointments), dtype=int)  # TODO, a 0 for every appointment
    rule = rule_flags(appointments)
    return majority, rule


def oof_proba(model, X, y, groups):
    """Out-of-fold probability of a no-show for every appointment, averaged over 5 shuffles."""
    runs = []
    for seed in range(5):
        cv = StratifiedGroupKFold(5, shuffle=True, random_state=seed)
        p = cross_val_predict(model, X, y, cv=cv, groups=groups, method="predict_proba")[:, 1]  # TODO, as in Week 6, cross_val_predict with method="predict_proba", column 1, and the groups
        if p is None:
            sys.exit("Fill in the TODO line in oof_proba() first.")
        runs.append(p)
    return np.mean(runs, axis=0)


def matching_threshold(proba, y, target):
    """The highest threshold at which proba finds at least target of the no-shows."""
    for t in np.arange(0.5, 0, -0.001):
        pred = proba >= t  # TODO, True where proba is at least t
        if pred is None:
            sys.exit("Fill in the TODO line in matching_threshold() first.")
        if recall_score(y, pred) >= target:
            return round(float(t), 3)
    return 0.0


def with_class_weight(pipe):
    """The same pipeline with class_weight="balanced" on its last step, whatever it is called."""
    last = pipe.steps[-1][0]
    return pipe.set_params(**{f"{last}__class_weight": "balanced"})


def at(y, pred):
    """What a yes or no prediction gets right, with the four counts."""
    tn, fp, fn, tp = confusion_matrix(y, pred).ravel()
    return {"accuracy": round(accuracy_score(y, pred), 4),
            "precision": round(precision_score(y, pred, zero_division=0), 4),
            "recall": round(recall_score(y, pred), 4),
            "f1": round(f1_score(y, pred), 4),
            "flagged": int(np.sum(pred)), "tp": int(tp), "fp": int(fp), "fn": int(fn), "tn": int(tn)}


def ranking(y, proba):
    """Threshold-free scores, which read only the order of the probabilities."""
    return {"roc_auc": round(roc_auc_score(y, proba), 4),
            "pr_auc": round(average_precision_score(y, proba), 4)}


def main():
    if not (GROUP_COLUMN and NUMERIC and CATEGORICAL and FINAL):
        sys.exit("Fill in the four TODO lines at the top of src/clinic_features.py first, because this stage builds on them.")
    appointments = pd.read_csv(CLEAN)
    y = appointments[TARGET].to_numpy()
    groups = appointments[GROUP_COLUMN]
    X = feature_frame(appointments)

    majority, rule = baselines(appointments)
    if majority is None or rule is None or not RULE.strip():
        sys.exit("Fill in the TODO lines in baselines(), rule_flags() and RULE first.")
    proba = oof_proba(final_pipeline(), X, y, groups)
    proba_w = oof_proba(with_class_weight(final_pipeline()), X, y, groups)
    target = recall_score(y, proba_w >= 0.5)
    t = matching_threshold(proba, y, target)

    report = {
        "appointments": len(appointments),
        "base_rate": round(float(y.mean()), 4),
        "baselines": {"majority": at(y, majority), "rule": {"description": RULE, **at(y, rule)}},
        "unadjusted": {**ranking(y, proba), "highest_probability": round(float(proba.max()), 4),
                       "at_0.5": at(y, proba >= 0.5)},
        "class_weight_balanced": {**ranking(y, proba_w), "at_0.5": at(y, proba_w >= 0.5)},
        "matching_threshold": {"threshold": t, **at(y, proba >= t)},
    }
    for name, part in [("majority", report["baselines"]["majority"]), ("rule", report["baselines"]["rule"]),
                       ("unadjusted at 0.5", report["unadjusted"]["at_0.5"]),
                       ("weighted at 0.5", report["class_weight_balanced"]["at_0.5"]),
                       (f"unadjusted at {t}", report["matching_threshold"])]:
        print(f"{name:20s} precision {part['precision']:.3f}  recall {part['recall']:.3f}  "
              f"flagged {part['flagged']:4d}  TP {part['tp']:3d}  FN {part['fn']:3d}")
    print(f"ROC-AUC {report['unadjusted']['roc_auc']}, highest probability "
          f"{report['unadjusted']['highest_probability']}, matching threshold {t}, "
          f"base rate {report['base_rate']}")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "imbalance.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
