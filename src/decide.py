"""
src/decide.py

Week 10. From a score to a decision, for the returns model of Weeks 5 and 8.

The retailer wants to use the model before an order ships. A member of the care team sends the customer a fit check,
which is a message with sizing advice, photographs and an offer to swap or cancel, and the retailer believes that
this stops some of the returns that would have happened. The fit check costs money and the team can only do so many,
so the question is which orders should get one, and what the whole scheme is worth, including how sure anybody can be.

Fill in the lines marked TODO, one at a time, and run this file to see every number.

    python src/decide.py

Then run the scoreboard, which says which parts are done and what is still missing.

    python src/check10.py

The four parts are, in order, whether the probabilities can be believed, which orders to act on, how much doubt
the money figure carries, and what the pilot of the fit check really showed. The memo that you write at the end uses
the numbers that this file prints and writes to outputs/answers.json.
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.model_selection import StratifiedKFold

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from returns_model import load_orders, oof_probabilities  # noqa: E402

# The business case, as the client gave it. A return costs the retailer a fixed 3.50 pounds for carriage and handling
# and 18 per cent of the order value, which is what is lost when the item is sold again. One fit check costs 1.50
# pounds of the care team's time. The retailer believes that a fit check stops 25 per cent of the returns that would
# otherwise have happened, which nobody has tested yet, and the team can do 250 fit checks for the orders of the table.
RETURN_COST_FIXED = 3.50
RETURN_COST_SHARE = 0.18
ACTION_COST = 1.50
ASSUMED_EFFECT = 0.25
CAPACITY = 250


def cost_of_return(order_value):
    """What one return of an order costs the retailer, in pounds."""
    return RETURN_COST_FIXED + RETURN_COST_SHARE * np.asarray(order_value, dtype=float)


# ------------------------------------------------------------------ 1 are the probabilities honest

def reliability_table(y, p, bins=10):
    """One row for every bin of equally many orders, from the lowest scores to the highest, with the number of
    orders, the mean score and the share of the orders that were returned."""
    groups = np.array_split(np.argsort(p, kind="stable"), bins)
    rows = []
    for g in groups:
        mean_p = p[g].mean()   # TODO, the mean of p over the orders in g
        rate = y[g].mean()   # TODO, the share of returned orders among the orders in g, the mean of y over g
        if mean_p is None or rate is None:
            sys.exit("Fill in the two TODO lines of reliability_table() first.")
        rows.append({"n": len(g), "mean_p": float(mean_p), "rate": float(rate)})
    return pd.DataFrame(rows)


def calibration_error(table):
    """The gap between what the model says and what happened, averaged over the bins and weighted by their size."""
    return float((table["n"] * (table["mean_p"] - table["rate"]).abs()).sum() / table["n"].sum())


def logit(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def calibrate(p_fit, y_fit, p_new):
    """Platt scaling, which fits a logistic regression of the answer on the logit of the score and uses it to map
    new scores to probabilities that match what happened in the data it was fitted on."""
    model = LogisticRegression(C=1e6).fit(logit(p_fit).reshape(-1, 1), y_fit)   # TODO, a LogisticRegression(C=1e6) fitted on logit(p_fit).reshape(-1, 1) and y_fit
    if model is None:
        sys.exit("Fill in the TODO line of calibrate() first.")
    return model.predict_proba(logit(p_new).reshape(-1, 1))[:, 1]


def calibrated(p, y, seed=1):
    """Every score calibrated by a fit that did not see that order, in five folds."""
    out = np.zeros_like(p)
    for fit, new in StratifiedKFold(5, shuffle=True, random_state=seed).split(p, y):
        out[new] = calibrate(p[fit], y[fit], p[new])
    return out


# ------------------------------------------------------------------ 2 which orders to act on

def expected_benefit(p, order_value, effect=ASSUMED_EFFECT):
    """What acting on an order is worth on average, in pounds, which is the probability of a return times the share
    that the fit check stops times the cost of the return, less the cost of the fit check."""
    benefit = p * effect * cost_of_return(order_value) - ACTION_COST   # TODO, p * effect * cost_of_return(order_value) - ACTION_COST
    if benefit is None:
        sys.exit("Fill in the TODO line of expected_benefit() first.")
    return benefit


def choose(benefit, k):
    """The positions of the orders to act on, best first, at most k of them and none whose benefit is below zero."""
    ranked = np.argsort(-benefit, kind="stable")   # TODO, the positions of the orders from the highest benefit to the lowest, with np.argsort
    if ranked is None:
        sys.exit("Fill in the TODO line of choose() first.")
    top = ranked[:k]
    return top[benefit[top] > 0]


def realised_value(y, order_value, effect=ASSUMED_EFFECT):
    """What acting on each order would really have been worth, given what happened to it, in pounds."""
    real = y * effect * cost_of_return(order_value) - ACTION_COST   # TODO, y * effect * cost_of_return(order_value) - ACTION_COST
    if real is None:
        sys.exit("Fill in the TODO line of realised_value() first.")
    return real


def top_k(score, k):
    """The positions of the k orders with the highest score, best first, whatever their benefit."""
    return np.argsort(-score, kind="stable")[:k]


def break_even_effect(chosen, y, order_value):
    """The share of returns that the fit check would have to stop for the chosen orders to pay for it."""
    saved_at_full_effect = float((y[chosen] * cost_of_return(order_value[chosen])).sum())
    return ACTION_COST * len(chosen) / saved_at_full_effect


# ------------------------------------------------------------------ 3 how much doubt

def bootstrap_interval(values, seed=0, n_boot=2000):
    """The 95 per cent interval for the sum of the values, from resampling the values with replacement."""
    rng = np.random.default_rng(seed)
    totals = []
    for _ in range(n_boot):
        resample = rng.choice(values, size=len(values), replace=True)   # TODO, the values drawn with replacement, as many as there are, with rng.choice
        if resample is None:
            sys.exit("Fill in the TODO line of bootstrap_interval() first.")
        totals.append(resample.sum())
    return tuple(float(x) for x in np.percentile(totals, [2.5, 97.5]))


def gain_over_rule(real, model_flag, rule_flag):
    """For every order, the pounds that the model's choice adds to what the rule's choice earns, which is the value
    of the order if the model acts on it less the value if the rule does, and zero where they agree."""
    gain = real * (model_flag - rule_flag)   # TODO, real times the model's flag minus the rule's flag, where a flag is 1 for an order that is acted on and 0 for one that is not
    if gain is None:
        sys.exit("Fill in the TODO line of gain_over_rule() first.")
    return gain


# ------------------------------------------------------------------ 4 the pilot

def balance_by_week(pilot):
    """For every week, how far apart the treated and the control orders are on three columns, as the difference of
    the means divided by the pooled sd, so that a column on which the two arms agree gives a number near zero."""
    rows = {}
    for week, g in pilot.groupby("week"):
        t, c = g[g["arm"] == "treated"], g[g["arm"] == "control"]
        rows[week] = {col: float((t[col].mean() - c[col].mean()) / np.sqrt((t[col].var() + c[col].var()) / 2))
                      for col in ("p", "order_value", "prior_orders")}
    return pd.DataFrame(rows).T


def randomised_weeks(balance):
    """The weeks in which the two arms look alike on every column, which means a difference below 0.2 pooled sds."""
    weeks = balance.index[balance.abs().max(axis=1) < 0.2]   # TODO, the weeks whose largest absolute difference in the balance table is below 0.2
    if weeks is None:
        sys.exit("Fill in the TODO line of randomised_weeks() first.")
    return [int(w) for w in weeks]


def return_rates(pilot, weeks):
    """The share of orders returned in the treated arm and in the control arm, in the weeks given."""
    use = pilot[pilot["week"].isin(weeks)]
    treated, control = use[use["arm"] == "treated"], use[use["arm"] == "control"]
    rate_t = treated["returned"].mean()   # TODO, the share returned among the treated orders
    rate_c = control["returned"].mean()   # TODO, the share returned among the control orders
    if rate_t is None or rate_c is None:
        sys.exit("Fill in the two TODO lines of return_rates() first.")
    return float(rate_t), float(rate_c)


def effect_interval(pilot, weeks, seed=0, n_boot=2000):
    """The 95 per cent interval for the share of returns that the fit check stops, which is one minus the return
    rate of the treated orders divided by that of the control orders, from resampling each arm."""
    use = pilot[pilot["week"].isin(weeks)]
    t = use.loc[use["arm"] == "treated", "returned"].to_numpy()
    c = use.loc[use["arm"] == "control", "returned"].to_numpy()
    rng = np.random.default_rng(seed)
    effects = [1 - rng.choice(t, len(t)).mean() / rng.choice(c, len(c)).mean() for _ in range(n_boot)]
    return tuple(float(x) for x in np.percentile(effects, [2.5, 97.5]))


# ------------------------------------------------------------------ everything together

def analyse(upto=4):
    """Every number of the lab, up to the part given, which lets a part be checked before the later ones are written."""
    orders = load_orders()
    y = orders["returned"].to_numpy()
    value = orders["order_value"].to_numpy()
    p_raw = oof_probabilities(orders)
    p_balanced = oof_probabilities(orders, weighting="balanced")

    out = {"orders": int(len(orders)), "base_rate": round(float(y.mean()), 4), "roc_auc": round(float(roc_auc_score(y, p_raw)), 4)}

    # 1 are the probabilities honest
    out["calibration_error_raw"] = round(calibration_error(reliability_table(y, p_raw)), 4)
    out["calibration_error_balanced"] = round(calibration_error(reliability_table(y, p_balanced)), 4)
    p = calibrated(p_raw, y)
    out["calibration_error_calibrated"] = round(calibration_error(reliability_table(y, p)), 4)
    out["calibration_error_balanced_calibrated"] = round(calibration_error(reliability_table(y, calibrated(p_balanced, y))), 4)
    out["brier_raw"] = round(float(brier_score_loss(y, p_raw)), 4)
    out["brier_calibrated"] = round(float(brier_score_loss(y, p)), 4)
    out["mean_p_balanced"] = round(float(p_balanced.mean()), 4)
    if upto < 2:
        return out

    # 2 which orders to act on
    benefit = expected_benefit(p, value)
    chosen = choose(benefit, CAPACITY)
    if len(chosen) == 0:
        sys.exit("choose() gave no order worth acting on, so look at the line that ranks the orders.")
    real = realised_value(y, value)
    by_value = top_k(value, CAPACITY)
    by_probability = top_k(p, CAPACITY)
    flag = np.zeros(len(y), dtype=int)
    flag[chosen] = 1
    rule = np.zeros(len(y), dtype=int)
    rule[by_value] = 1
    out["k"] = CAPACITY
    out["value_model"] = round(float(real[chosen].sum()), 1)
    out["value_rule"] = round(float(real[by_value].sum()), 1)
    out["value_probability_only"] = round(float(real[by_probability].sum()), 1)
    out["median_value_chosen"] = round(float(np.median(value[chosen])), 0)
    out["median_value_probability_only"] = round(float(np.median(value[by_probability])), 0)
    out["median_value_all"] = round(float(np.median(value)), 0)
    out["shared_with_value_rule"] = int((flag * rule).sum())
    out["flagged_without_capacity"] = int((benefit > 0).sum())
    out["value_without_capacity"] = round(float(real[choose(benefit, len(y))].sum()), 1)
    out["value_balanced_weights"] = round(float(real[choose(expected_benefit(p_balanced, value), len(y))].sum()), 1)
    out["flagged_balanced_weights"] = int((expected_benefit(p_balanced, value) > 0).sum())
    out["break_even_effect"] = round(break_even_effect(chosen, y, value), 4)
    if upto < 3:
        return out

    # 3 how much doubt
    lo, hi = bootstrap_interval(real[chosen])
    out["value_model_interval"] = [round(lo, 0), round(hi, 0)]
    gain = gain_over_rule(real, flag, rule)
    glo, ghi = bootstrap_interval(gain)
    out["gain_over_rule"] = round(float(gain.sum()), 1)
    out["gain_over_rule_interval"] = [round(glo, 0), round(ghi, 0)]
    if upto < 4:
        return out

    # 4 the pilot
    pilot = pd.read_csv(ROOT / "data" / "pilot_orders.csv")
    balance = balance_by_week(pilot)
    weeks = randomised_weeks(balance)
    rate_t, rate_c = return_rates(pilot, weeks)
    effect = 1 - rate_t / rate_c
    elo, ehi = effect_interval(pilot, weeks)
    out["random_weeks"] = weeks
    out["rate_treated"], out["rate_control"] = round(rate_t, 4), round(rate_c, 4)
    out["effect"] = round(float(effect), 4)
    out["effect_interval"] = [round(elo, 4), round(ehi, 4)]
    first = pilot[pilot["week"] <= 2]
    naive = 1 - first.loc[first["arm"] == "treated", "returned"].mean() / first.loc[first["arm"] == "control", "returned"].mean()
    out["effect_weeks_1_and_2"] = round(float(naive), 4)
    at = {}
    for name, e in (("low", elo), ("estimate", effect), ("high", ehi)):
        picked = choose(expected_benefit(p, value, e), CAPACITY)
        at[name] = {"effect": round(float(e), 4), "chosen": int(len(picked)),
                    "value": round(float(realised_value(y, value, e)[picked].sum()), 1)}
    out["value_at_effect"] = at
    return out


def show1(a):
    print("1  are the probabilities honest")
    print(f"   calibration error {a['calibration_error_raw']:.4f} raw and {a['calibration_error_calibrated']:.4f} calibrated")
    print(f"   with balanced weights {a['calibration_error_balanced']:.4f} raw and {a['calibration_error_balanced_calibrated']:.4f} calibrated")
    print(f"   Brier score       {a['brier_raw']:.4f} raw, {a['brier_calibrated']:.4f} calibrated")


def show2(a):
    print("2  which orders to act on")
    print(f"   {a['k']} fit checks, chosen by expected benefit      worth {a['value_model']:8.1f} pounds")
    print(f"   the same number, the highest order values         worth {a['value_rule']:8.1f} pounds")
    print(f"   the same number, the highest probabilities        worth {a['value_probability_only']:8.1f} pounds")
    print(f"   the orders chosen by expected benefit have a median value of {a['median_value_chosen']:.0f} pounds, against {a['median_value_probability_only']:.0f} for the highest probabilities and {a['median_value_all']:.0f} for the table")
    print(f"   {a['shared_with_value_rule']} of them are also among the highest order values")
    print(f"   acting wherever the benefit is above zero, whatever the team can do, the calibrated probabilities give {a['flagged_without_capacity']} orders worth {a['value_without_capacity']:.1f} pounds")
    print(f"   and the balanced weights, believed as they stand, give {a['flagged_balanced_weights']} orders worth {a['value_balanced_weights']:.1f} pounds")
    print(f"   the fit check has to stop {100 * a['break_even_effect']:.1f} per cent of returns for this to pay")


def show3(a):
    print("3  how much doubt")
    print(f"   the value of the choice, 95 per cent interval {a['value_model_interval'][0]:.0f} to {a['value_model_interval'][1]:.0f} pounds")
    print(f"   the model's gain over the order value rule {a['gain_over_rule']:.1f} pounds, interval {a['gain_over_rule_interval'][0]:.0f} to {a['gain_over_rule_interval'][1]:.0f}")


def show4(a):
    print("4  what the pilot showed")
    print(f"   the weeks in which the arms look alike {a['random_weeks']}")
    print(f"   return rate {100 * a['rate_treated']:.1f} per cent treated, {100 * a['rate_control']:.1f} per cent control, "
          f"so the fit check stops {100 * a['effect']:.1f} per cent, interval {100 * a['effect_interval'][0]:.1f} to {100 * a['effect_interval'][1]:.1f}")
    print(f"   weeks 1 and 2 alone would have said {100 * a['effect_weeks_1_and_2']:.1f} per cent")
    for name, v in a["value_at_effect"].items():
        print(f"   if the effect is {100 * v['effect']:4.1f} per cent ({name}), act on {v['chosen']} orders, worth {v['value']:.1f} pounds")


def main():
    """Shows every part whose lines are filled in, and stops with the reason at the first part that is not. What
    could be worked out is written to outputs/answers.json whether or not every part is done."""
    done, complete = {}, True
    for part, show in enumerate((show1, show2, show3, show4), start=1):
        try:
            done = analyse(part)
        except SystemExit as e:
            print(f"{part}  stopped here, because {e.code}")
            complete = False
            break
        show(done)
    (ROOT / "outputs").mkdir(exist_ok=True)
    (ROOT / "outputs" / "answers.json").write_text(json.dumps(done, indent=2) + "\n")
    print("written to outputs/answers.json" if complete else "what could be worked out is written to outputs/answers.json")


if __name__ == "__main__":
    main()
