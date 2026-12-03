"""
src/clinic_evaluate.py

Stage 7 of the clinic lab, Week 8 on the clinic table. It scores your pipeline, two
alternatives and your Stage 6 rule on the same 25 folds, 5 folds shuffled 5 times with the
split grouped by patient, and writes outputs/clinic/evaluation.json, with every score beside
its spread, PR-AUC beside its floor and each alternative compared with your pipeline fold by
fold. Every fold's scores go to outputs/clinic/evaluation_folds.csv.

Fill in the four lines marked TODO or FIX, as in Week 8, then run make clinic-evaluate, or
python src/clinic_evaluate.py. Everything else is given. The pipeline comes from your own
src/clinic_features.py and the rule from your own src/clinic_imbalance.py.
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.tree import DecisionTreeClassifier

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from clinic_features import CATEGORICAL, FINAL, GROUP_COLUMN, NUMERIC, TARGET, feature_frame, final_pipeline  # noqa: E402
from clinic_imbalance import RULE, rule_flags  # noqa: E402

CLEAN = ROOT / "outputs" / "clinic" / "clinic_clean.csv"
OUT = ROOT / "outputs" / "clinic"
SEEDS = range(5)


def with_class_weight(pipe):
    """The same pipeline with class_weight="balanced" on its last step, as in Week 6."""
    last = pipe.steps[-1][0]
    return pipe.set_params(**{f"{last}__class_weight": "balanced"})


def with_model(pipe, model):
    """The same pipeline with its last step swapped for model, whatever the step is called."""
    last = pipe.steps[-1][0]
    return pipe.set_params(**{last: model})


def candidates():
    """Your pipeline first, then the two alternatives it is compared with."""
    return {
        "your pipeline": final_pipeline(),
        "class_weight balanced": with_class_weight(final_pipeline()),
        "decision tree, depth 4": with_model(final_pipeline(), DecisionTreeClassifier(max_depth=4, random_state=0)),
    }


def folds(y, groups):
    """The 25 folds every candidate meets, 5 folds shuffled 5 times, no patient on both sides."""
    out = []
    for seed in SEEDS:
        cv = StratifiedGroupKFold(5, shuffle=True, random_state=seed)  # FIX, shuffle with seed
        for k, (train, test) in enumerate(cv.split(np.zeros(len(y)), y, groups)):
            out.append((seed, k, train, test))
    return out


def fold_rows(appointments, X, y, groups):
    """One row for every fold and candidate, with ROC-AUC, PR-AUC and PR-AUC's floor."""
    rule = rule_flags(appointments)
    models = candidates()
    rows = []
    for seed, k, train, test in folds(y, groups):
        floor = y[test].mean()  # TODO, the share of no-shows in this test fold
        if floor is None:
            sys.exit("Fill in the TODO line for floor in fold_rows() first.")
        scores = {"the rule": rule[test]}
        for name, pipe in models.items():
            fitted = clone(pipe).fit(X.iloc[train], y[train])
            scores[name] = fitted.predict_proba(X.iloc[test])[:, 1]
        for name, p in scores.items():
            rows.append({"seed": seed, "fold": k, "candidate": name, "floor": floor,
                         "roc_auc": roc_auc_score(y[test], p),
                         "pr_auc": average_precision_score(y[test], p)})
    return pd.DataFrame(rows)


def summary(rows):
    """The mean and sd over the 25 folds for every candidate, and PR-AUC's floor and lift."""
    out = {}
    for name, g in rows.groupby("candidate", sort=False):
        lift = g["pr_auc"] / g["floor"]
        out[name] = {"roc_auc": spread(g["roc_auc"]), "pr_auc": spread(g["pr_auc"]),
                     "floor": r4(g["floor"].mean()), "lift": spread(lift)}
    return out


def paired(rows, against="your pipeline"):
    """Every other candidate minus your pipeline, ROC-AUC on the same fold."""
    wide = rows.pivot_table(index=["seed", "fold"], columns="candidate", values="roc_auc")
    out = {}
    for name in wide.columns:
        if name == against:
            continue
        a, b = wide[name].to_numpy(), wide[against].to_numpy()   # 25 scores each
        diffs = a - b  # TODO, fold by fold, this candidate minus your pipeline
        wins = int((diffs > 0).sum())  # TODO, in how many folds this candidate is higher
        if diffs is None or wins is None:
            sys.exit("Fill in the two TODO lines in paired() first.")
        if np.ndim(wins) != 0:
            sys.exit("wins should be one number, the count. Add up the True values with .sum().")
        out[name] = {"difference": r4(np.mean(diffs)), "sd": r4(np.std(diffs)),
                     "wins": int(wins), "folds": len(diffs)}
    return out


def spread(values):
    return {"mean": r4(np.mean(values)), "sd": r4(np.std(values))}


def r4(x):
    """A plain float rounded to four places, and never -0.0, so two runs write the same bytes."""
    return round(float(x), 4) + 0.0


def main():
    if not (GROUP_COLUMN and NUMERIC and CATEGORICAL and FINAL):
        sys.exit("Fill in the four TODO lines at the top of src/clinic_features.py first, because this stage builds on them.")
    appointments = pd.read_csv(CLEAN)
    y = appointments[TARGET].to_numpy()
    groups = appointments[GROUP_COLUMN].to_numpy()
    X = feature_frame(appointments)
    rows = fold_rows(appointments, X, y, groups)
    report = {
        "appointments": len(appointments),
        "base_rate": r4(y.mean()),
        "folds": "5 folds grouped by patient, stratified and shuffled with seeds 0 to 4, 25 in all",
        "group_column": GROUP_COLUMN,
        "rule": RULE,
        "candidates": summary(rows),
        "paired_with_your_pipeline": paired(rows),
    }
    print(f"{'':24s} {'ROC-AUC':>8s} {'sd':>7s}   {'PR-AUC':>7s} {'floor':>7s} {'lift':>6s}")
    for name, c in report["candidates"].items():
        print(f"{name:24s} {c['roc_auc']['mean']:8.4f} {c['roc_auc']['sd']:7.4f}   "
              f"{c['pr_auc']['mean']:7.4f} {c['floor']:7.4f} {c['lift']['mean']:6.2f}")
    print("paired with your pipeline, ROC-AUC on the same 25 folds")
    for name, p in report["paired_with_your_pipeline"].items():
        print(f"{name:24s} {p['difference']:+8.4f}  sd {p['sd']:.4f}  higher in {p['wins']:2d} of {p['folds']}")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "evaluation.json").write_text(json.dumps(report, indent=2) + "\n")
    rows.round(4).to_csv(OUT / "evaluation_folds.csv", index=False)


if __name__ == "__main__":
    main()
