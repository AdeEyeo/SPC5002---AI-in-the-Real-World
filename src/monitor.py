"""
src/monitor.py

Week 11. After launch, for the fit check of Week 10.

The retailer has run the fit check for twelve weeks. Each week the model scored about a thousand new orders, and the care
team sent a fit check to up to 125 of them, the ones with the highest expected benefit, as in Week 10. Nobody has had an
error message and the average score looks the same as ever, but the care team says that the fit check feels less useful
than it did in the pilot. data/live_log.csv holds what the system saw in every one of the twelve weeks, so the question
is whether something changed under the model, when, where, what it cost in pounds, and which checks should stay
switched on.

Fill in the lines marked TODO, one at a time, and run this file to see every number.

    python src/monitor.py

Then run the scoreboard, which says which parts are done and what is still missing.

    python src/check11.py

The four parts are, in order, a number for how much a column has changed, in which slice of the orders it changed, how
big the number has to be before somebody is woken up, and what the changes cost. The failure report that you write at
the end uses the numbers that this file prints and writes to outputs/answers.json.
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

# The business case is the one of Week 10, with a week as the unit. A return costs 3.50 pounds and 18 per cent of the
# order value, a fit check costs 1.50 pounds, the retailer assumes that a fit check stops 25 per cent of the returns,
# and the care team can do at most 125 fit checks a week, none of them on an order whose expected benefit is below zero.
RETURN_COST_FIXED = 3.50
RETURN_COST_SHARE = 0.18
ACTION_COST = 1.50
ASSUMED_EFFECT = 0.25
CAPACITY = 125

REFERENCE_WEEKS = [1, 2, 3]        # the weeks that everything is compared with, in which nothing is known to be wrong
NUMERIC = ["item_price", "quantity", "discount_pct", "order_value", "delivery_days", "customer_prior_orders", "score"]
CATEGORICAL = ["channel", "category", "payment_method", "customer_region"]
SLICES = ["channel", "category", "customer_region"]     # the ways in which the orders are cut into slices
DECISION_COLUMNS = ["order_value", "score"]             # the two columns from which the care team's choice is made
BINS = 10          # a number is counted in ten bins that each hold a tenth of the reference values
REPS = 500         # how many weeks in which nothing has changed are imagined to set an alarm level
MARGIN = 1.5       # the alarm level is this many times the biggest value that such a week reached
MIN_ROWS = 20      # a slice with fewer orders than this in a week is not looked at


def cost_of_return(order_value):
    """What one return of an order costs the retailer, in pounds."""
    return RETURN_COST_FIXED + RETURN_COST_SHARE * np.asarray(order_value, dtype=float)


def load_log():
    """What the system saw, one row for every order of the twelve weeks, with the score that the model gave it."""
    return pd.read_csv(ROOT / "data" / "live_log.csv")


# ------------------------------------------------------------------ 1 how much has a column changed

def make_bins(reference_values, column):
    """How a column is counted. A number is cut into bins at the deciles of the reference values, with the first and
    the last bin open at the ends, and a category gets a bin of its own, with one more bin at the end for every value
    that the reference never had."""
    values = pd.Series(reference_values)
    if column in NUMERIC:
        inner = np.unique(np.quantile(values.astype(float), np.linspace(0, 1, BINS + 1)[1:-1]))
        return {"edges": np.concatenate([[-np.inf], inner, [np.inf]])}
    return {"categories": pd.Index(values.dropna().unique())}


def count(values, column, bins):
    """How many of the values fall in each bin."""
    if column in NUMERIC:
        return np.histogram(np.asarray(values, dtype=float), bins=bins["edges"])[0]
    codes = bins["categories"].get_indexer(values)          # the place of each value among the categories, and -1 for a value that is not there
    codes = np.where(codes < 0, len(bins["categories"]), codes)
    return np.bincount(codes, minlength=len(bins["categories"]) + 1)


def psi(reference_counts, week_counts):
    """The population stability index of a week against the reference. It compares the share of the values in each bin,
    and it is 0 when the two sets of shares are the same and grows as they move apart. Half a value is added to every
    bin first, so that a bin that happens to be empty does not make the number jump."""
    a = np.asarray(reference_counts, dtype=float)
    b = np.asarray(week_counts, dtype=float)
    p = (a + 0.5) / (a.sum() + 0.5 * len(a))   # TODO, the share of the reference in each bin, from a, with half a value added to every bin and the total adjusted to match
    q = (b + 0.5) / (b.sum() + 0.5 * len(b))   # TODO, the same for the week, from b
    if p is None or q is None:
        sys.exit("Fill in the TODO lines for p and q in psi() first.")
    value = ((q - p) * np.log(q / p)).sum()   # TODO, the sum over the bins of the product (q - p) * np.log(q / p)
    if value is None:
        sys.exit("Fill in the TODO line for value in psi() first.")
    if np.ndim(value) != 0:
        sys.exit("psi() should give one number, the sum over the bins, and yours has a number for each bin.")
    return float(value)


def column_check(reference_values, week_values, column):
    """The check of one column in one week, which is the psi of the week's values against the reference values."""
    bins = make_bins(reference_values, column)
    return psi(count(reference_values, column, bins), count(week_values, column, bins))


# ------------------------------------------------------------------ 2 in which slice

def slice_checks(reference, week, column, slice_column):
    """The check of one column in one week for each value of one way of slicing the orders, such as each category, and
    the value that has the biggest check. The reference and the week are tables, and a value that has fewer than
    MIN_ROWS orders in the week is left out."""
    values = [v for v in sorted(reference[slice_column].unique()) if (week[slice_column] == v).sum() >= MIN_ROWS]
    if not values:
        return {}, None
    checks = {v: column_check(reference.loc[reference[slice_column] == v, column], week.loc[week[slice_column] == v, column], column) for v in values}   # TODO, a dictionary with a key for each of the values, whose entry is column_check of column for the rows of reference and of week that have that value
    worst = max(checks, key=checks.get)   # TODO, the key of checks with the biggest value
    if checks is None or worst is None:
        sys.exit("Fill in the two TODO lines of slice_checks() first.")
    return checks, worst


# ------------------------------------------------------------------ 3 how big before somebody is woken up

def alarm_level(reference_values, column, n, rng):
    """The size that the check reaches in a week in which nothing has changed. A week of n values is drawn from the
    reference with replacement, as in the bootstrap of Week 10, and checked against the reference, REPS times, and the
    alarm is placed a little above the biggest value that came out."""
    bins = make_bins(reference_values, column)
    reference_counts = count(reference_values, column, bins)
    reference_array = np.asarray(reference_values)
    wobble = []
    for _ in range(REPS):
        resample = rng.choice(reference_array, size=n, replace=True)   # TODO, n values drawn with replacement from reference_array, with rng.choice
        if resample is None:
            sys.exit("Fill in the TODO line of alarm_level() first.")
        wobble.append(psi(reference_counts, count(resample, column, bins)))
    level = MARGIN * max(wobble)   # TODO, MARGIN times the biggest value in wobble
    if level is None:
        sys.exit("Fill in the two TODO lines of alarm_level() first.")
    return float(level)


def scan(log, reference_weeks=None, seed=0):
    """Every column in every week after the reference weeks, for all orders and for every slice, with the alarm level of
    each, as a table with one row for every check."""
    reference_weeks = REFERENCE_WEEKS if reference_weeks is None else list(reference_weeks)
    reference = log[log["week"].isin(reference_weeks)]
    later = log[~log["week"].isin(reference_weeks)]
    rng = np.random.default_rng(seed)
    levels = {}

    def level_of(slice_column, slice_value, column):
        key = (slice_column, slice_value, column)
        if key not in levels:
            rows = reference if slice_value is None else reference[reference[slice_column] == slice_value]
            levels[key] = alarm_level(rows[column], column, max(len(rows) // len(reference_weeks), 1), rng)
        return levels[key]

    out = []
    for week in sorted(later["week"].unique()):
        part = later[later["week"] == week]
        for column in NUMERIC + CATEGORICAL:
            found = [("all orders", "all orders", column_check(reference[column], part[column], column), level_of("all orders", None, column))]
            for slice_column in SLICES:
                if slice_column == column:
                    continue
                checks, _ = slice_checks(reference, part, column, slice_column)
                found += [(slice_column, v, c, level_of(slice_column, v, column)) for v, c in checks.items()]
            for slice_column, slice_value, check, level in found:
                out.append({"week": int(week), "column": column, "slice_column": slice_column, "slice": str(slice_value),
                            "check": float(check), "level": float(level), "ratio": float(check / level), "alarm": bool(check > level)})
    return pd.DataFrame(out)


def lasting_run(weeks):
    """The first stretch of two weeks or more in a row among the weeks, as its first and its last week, or None."""
    start = previous = None
    for week in sorted(weeks) + [None]:
        if previous is not None and week is not None and week == previous + 1:
            previous = week
            continue
        if start is not None and previous > start:
            return start, previous
        start = previous = week
    return None


def findings(alarms):
    """The changes that last. A column in a slice that is in alarm in two weeks in a row is one finding, and for each
    column the slice with the biggest check against its alarm level is the one that is reported, unless all orders is in
    alarm in the same weeks with a check against its level within a tenth of that, which is a change in all orders."""
    hot = alarms[alarms["alarm"]]
    rows = []
    for column, group in hot.groupby("column"):
        candidates = []
        for (slice_column, slice_value), cell in group.groupby(["slice_column", "slice"]):
            run = lasting_run(list(cell["week"]))
            if run:
                candidates.append((float(cell["ratio"].max()), slice_column, slice_value, run))
        if candidates:
            best = max(candidates)
            for other in candidates:
                if other[1] == "all orders" and other[3] == best[3] and other[0] >= 0.9 * best[0]:
                    best = other
            ratio, slice_column, slice_value, (first, last) = best
            rows.append({"column": column, "slice_column": slice_column, "slice": slice_value, "first_week": int(first),
                         "last_week": int(last), "ratio": round(ratio, 1)})
    return sorted(rows, key=lambda r: (r["first_week"], r["column"]))


# ------------------------------------------------------------------ 4 what it cost

def expected_benefit(score, order_value, effect=ASSUMED_EFFECT):
    """What acting on an order is worth on average, in pounds, as in Week 10."""
    return np.asarray(score, dtype=float) * effect * cost_of_return(order_value) - ACTION_COST


def weekly_choice(week, score, order_value):
    """1 for the orders that the care team acts on and 0 for the rest. Each week it is the CAPACITY orders with the
    highest expected benefit, and none whose benefit is below zero."""
    week = np.asarray(week)
    benefit = expected_benefit(score, order_value)
    flag = np.zeros(len(benefit), dtype=int)
    for w in np.unique(week):
        position = np.flatnonzero(week == w)
        best = position[np.argsort(-benefit[position], kind="stable")][:CAPACITY]
        flag[best[benefit[best] > 0]] = 1
    return flag


def lost_per_order(real, right_flag, made_flag):
    """What the fit check lost on each order because of the faults, in pounds. It is the value of the order where the
    choice that the right inputs would have made acts and the choice that was made does not, less its value where only
    the choice that was made acts, and zero where the two agree."""
    gain = real * (right_flag - made_flag)   # TODO, real times (the right choice's flag minus the flag of the choice that was made), a flag being 1 for an order that is acted on and 0 for one that is not
    if gain is None:
        sys.exit("Fill in the TODO line of lost_per_order() first.")
    return gain


def loss_by_week(log, gain):
    """The pounds lost in each week, from the loss on each order."""
    by_week = gain.groupby(log["week"]).sum()   # TODO, the loss on each order, gain, added up for each week of log, with groupby
    if by_week is None:
        sys.exit("Fill in the TODO line of loss_by_week() first.")
    return by_week


def saved_by_checking(by_week, first_alarm_week):
    """What a weekly check would have saved, if the first alarm had been acted on at once, which is the loss of every
    week after the week of that alarm."""
    saved = by_week[by_week.index > first_alarm_week].sum()   # TODO, the sum of by_week over the weeks that come after first_alarm_week
    if saved is None:
        sys.exit("Fill in the TODO line of saved_by_checking() first.")
    return float(saved)


def bootstrap_interval(values, seed=0, reps=2000):
    """A 95 per cent interval for the total of the values, from drawing them again with replacement, as in Week 10."""
    rng = np.random.default_rng(seed)
    values = np.asarray(values, dtype=float)
    totals = [rng.choice(values, size=len(values), replace=True).sum() for _ in range(reps)]
    return float(np.percentile(totals, 2.5)), float(np.percentile(totals, 97.5))


# ------------------------------------------------------------------ the numbers of every part

def analyse(upto=4):
    """Every number of the lab, up to the part given, which lets a part be checked before the later ones are written."""
    log = load_log()
    reference = log[log["week"].isin(REFERENCE_WEEKS)]
    later_weeks = sorted(set(log["week"]) - set(REFERENCE_WEEKS))
    out = {"rows": int(len(log)), "weeks": int(log["week"].max()), "reference_weeks": REFERENCE_WEEKS}

    # 1 how much has a column changed
    by_week = []
    for week in later_weeks:
        part = log[log["week"] == week]
        checks = {c: column_check(reference[c], part[c], c) for c in NUMERIC + CATEGORICAL}
        top = max(checks, key=checks.get)
        by_week.append({"week": int(week), "column": top, "check": round(checks[top], 4), "mean_score": round(float(part["score"].mean()), 4)})
    out["mean_score_reference"] = round(float(reference["score"].mean()), 4)
    out["biggest_check_by_week"] = by_week
    if upto < 2:
        return out

    # 2 in which slice
    where = []
    for row in by_week:
        part = log[log["week"] == row["week"]]
        best = None
        for slice_column in SLICES:
            if slice_column == row["column"]:
                continue
            checks, worst = slice_checks(reference, part, row["column"], slice_column)
            if best is None or checks[worst] > best["check"]:
                best = {"slice_column": slice_column, "slice": str(worst), "check": round(checks[worst], 4)}
        where.append(dict(week=row["week"], column=row["column"], all_orders=row["check"], **best))
    out["worst_slice_by_week"] = where
    if upto < 3:
        return out

    # 3 how big before somebody is woken up
    alarms = scan(log)
    rows = alarms[(alarms["slice"] == "all orders") & (alarms["column"] == "order_value")]
    out["alarm_level_order_value"] = round(float(rows["level"].iloc[0]), 4)
    out["alarm_cells_by_week"] = {int(w): int(n) for w, n in alarms[alarms["alarm"]].groupby("week").size().items()}
    out["alarm_cells"] = int(alarms["alarm"].sum())
    found = findings(alarms)
    out["findings"] = found
    out["n_findings"] = len(found)
    decision = [f["first_week"] for f in found if f["column"] in DECISION_COLUMNS]
    out["first_alarm_week"] = int(min(decision)) if decision else None
    if out["first_alarm_week"] is None:
        sys.exit("No alarm has lasted in a column that the choice of orders uses, so look at the alarm level and at the checks.")
    after = log[log["week"] >= out["first_alarm_week"]]
    out["mean_score_after"] = round(float(after["score"].mean()), 4)
    out["score_change"] = round(out["mean_score_after"] - out["mean_score_reference"], 4)
    if upto < 4:
        return out

    # 4 what it cost
    outcomes = pd.read_csv(ROOT / "data" / "outcomes.csv")
    mended = pd.read_csv(ROOT / "data" / "corrected.csv")
    y = outcomes.set_index("order_id").loc[log["order_id"], "returned"].to_numpy()
    fixed = mended.set_index("order_id").loc[log["order_id"]]
    real = y * ASSUMED_EFFECT * cost_of_return(fixed["order_value"]) - ACTION_COST
    made = weekly_choice(log["week"], log["score"], log["order_value"])
    right = weekly_choice(log["week"], fixed["score"], fixed["order_value"])
    gain = pd.Series(lost_per_order(np.asarray(real), right, made), index=log.index)
    weekly = loss_by_week(log, gain)
    lo, hi = bootstrap_interval(gain)
    out["lost_by_week"] = {int(w): round(float(v), 1) for w, v in weekly.items()}
    out["total_lost"] = round(float(weekly.sum()), 1)
    out["total_lost_interval"] = [round(lo, 0), round(hi, 0)]
    out["worst_week_loss"] = round(float(weekly.max()), 1)
    out["worst_week"] = int(weekly.idxmax())
    out["saved"] = round(saved_by_checking(weekly, out["first_alarm_week"]), 1)
    low, high = bootstrap_interval(gain[log["week"] > out["first_alarm_week"]])
    out["saved_interval"] = [round(low, 0), round(high, 0)]
    out["value_per_week"] = round(float(pd.Series(real * right, index=log.index).groupby(log["week"]).sum().mean()), 1)
    return out


def show1(a):
    print("1  how much each column changed, all orders against the three reference weeks")
    print("   week   biggest check   column                  average score")
    for r in a["biggest_check_by_week"]:
        print(f"   {r['week']:4d}   {r['check']:13.4f}   {r['column']:22s}  {r['mean_score']:.4f}")
    print(f"   the average score of the reference weeks is {a['mean_score_reference']:.4f}")


def show2(a):
    print("2  in which slice")
    print("   week   column                  worst slice                       its check   all orders")
    for r in a["worst_slice_by_week"]:
        print(f"   {r['week']:4d}   {r['column']:22s}  {r['slice']:12s} ({r['slice_column']:15s})  {r['check']:9.4f}   {r['all_orders']:.4f}")


def show3(a):
    print("3  how big before somebody is woken up")
    print(f"   alarm level of order_value for all orders {a['alarm_level_order_value']:.4f}, which is {MARGIN} times the biggest of {REPS} weeks in which nothing changed")
    cells = "  ".join(f"{w}: {n}" for w, n in a["alarm_cells_by_week"].items())
    print(f"   checks in alarm, by week   {cells}")
    print("   changes that last, a column in a slice in alarm in two weeks in a row")
    for f in a["findings"]:
        print(f"      {f['column']:22s} {f['slice']:12s} ({f['slice_column']:15s}) weeks {f['first_week']} to {f['last_week']}, {f['ratio']} times its alarm level")
    print(f"   first alarm in a column that the choice of orders uses, week {a['first_alarm_week']}")
    print(f"   the average score moved by {a['score_change']:+.4f} from {a['mean_score_reference']:.4f} in the reference weeks")


def show4(a):
    print("4  what it cost, in pounds a week, made against right")
    print("   " + "  ".join(f"{w}: {v:.0f}" for w, v in a["lost_by_week"].items()))
    print(f"   lost in all {a['total_lost']:.1f} pounds, 95 per cent interval {a['total_lost_interval'][0]:.0f} to {a['total_lost_interval'][1]:.0f}")
    print(f"   worst week {a['worst_week']}, {a['worst_week_loss']:.1f} pounds, against {a['value_per_week']:.1f} pounds a week that the fit check is worth")
    print(f"   a weekly check, acted on at once, would have saved {a['saved']:.1f} pounds, 95 per cent interval {a['saved_interval'][0]:.0f} to {a['saved_interval'][1]:.0f}")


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
