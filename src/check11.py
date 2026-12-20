"""
src/check11.py

The scoreboard of the Week 11 lab. This file is supplied and is not yours to change.

    python src/check11.py

It says for each of six parts whether the part is done and, when it is not, what is still missing, and it writes the
same lines to outputs/check11_report.txt, which goes into your hand-in. It never judges what you conclude, because that
is yours. It never believes your code about itself either, so it calls each function that you wrote on small cases whose
answers it works out by hand, on the log of the lab, and on a second log with other changes in it that you have not seen,
and it recomputes the numbers that your report quotes from your own functions, so a report cannot quote a number that no
run of yours produced. The whole scoreboard takes about ten seconds.
"""

import importlib
import json
import re
import sys
import traceback
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

REPORT = ROOT / "outputs" / "check11_report.txt"
FAILURE_REPORT = ROOT / "report.md"
SUBMISSION = ROOT / "week11_submission.zip"
IN_THE_ZIP = ["report.md", "src/monitor.py", "outputs/answers.json", "outputs/check11_report.txt"]
TEMPLATE_BODY = """# Failure report, the fit check after launch
## 1. What happened
## 2. How it was found
## 3. What it cost
## 4. Who has to act
## 5. What stays switched on"""


class Fail(Exception):
    """A part that is not done yet, with the reason in words."""


FILE = Path(__file__).resolve().parent / "monitor.py"
OWN = {"psi", "slice_checks", "alarm_level", "lost_per_order", "loss_by_week", "saved_by_checking"}   # the functions that hold lines of yours


def where(error):
    """The line of src/monitor.py at which a crash happened, in words, so that the message points at your own code. When the
    crash is deep inside a function that is supplied, it is the last line of yours that led to it."""
    frames = [f for f in traceback.extract_tb(error.__traceback__) if Path(f.filename).resolve() == FILE]
    mine = [f for f in frames if f.name in OWN] or frames
    if not mine:
        return ""
    text = re.sub(r"\s+#.*$", "", (mine[-1].line or "").strip())
    text = text if len(text) <= 90 else text[:87].rstrip() + "..."
    return f", at line {mine[-1].lineno} of src/monitor.py, which reads {text}"


def plain(x):
    """A number, or a dictionary of numbers, as plain Python values, so that a message shows 3.0 and not np.float64(3.0)."""
    if isinstance(x, dict):
        return {plain(k): plain(v) for k, v in x.items()}
    if isinstance(x, np.generic):
        x = x.item()
    return round(x, 3) if isinstance(x, float) else x


_SCANS = {}


def remembered(scan):
    """The scoreboard asks for the same scan more than once, so a scan of a log that it has seen is kept."""
    def wrapper(log, reference_weeks=None, seed=0):
        key = (int(pd.util.hash_pandas_object(log, index=False).sum()), None if reference_weeks is None else tuple(reference_weeks), seed)
        if key not in _SCANS:
            _SCANS[key] = scan(log, reference_weeks, seed)
        return _SCANS[key].copy()
    return wrapper


def monitor():
    try:
        import monitor as module
        module = importlib.reload(module)
    except SystemExit as e:
        raise Fail(str(e.code))
    except Exception as e:
        raise Fail(f"src/monitor.py could not be loaded ({type(e).__name__}, {e}).")
    module.scan = remembered(module.scan)
    return module


def call(function, *args, **kwargs):
    """Calls one of your functions, and turns a message that says a TODO is empty, or a crash, into a reason."""
    try:
        return function(*args, **kwargs)
    except SystemExit as e:
        raise Fail(str(e.code))
    except Exception as e:
        reason = f" ({e})" if str(e) else ""
        raise Fail(f"{function.__name__} stopped with {type(e).__name__}{reason}{where(e)}.")


def close(a, b, tol=1e-6):
    return bool(np.allclose(np.asarray(a, dtype=float), np.asarray(b, dtype=float), atol=tol, rtol=0))


# ------------------------------------------------------------------ the scoreboard's own working, for the small cases

def psi_by_hand(reference_counts, week_counts):
    a, b = np.asarray(reference_counts, dtype=float), np.asarray(week_counts, dtype=float)
    p, q = (a + 0.5) / (a.sum() + 0.5 * len(a)), (b + 0.5) / (b.sum() + 0.5 * len(b))
    return float(np.sum((q - p) * np.log(q / p)))


def check_by_hand(reference_values, week_values, numeric=True):
    """The same check as the lab's, written out again, for a number cut into ten bins or for a category."""
    ref, new = pd.Series(reference_values), pd.Series(week_values)
    if numeric:
        edges = np.concatenate([[-np.inf], np.unique(np.quantile(ref.astype(float), np.linspace(0, 1, 11)[1:-1])), [np.inf]])
        return psi_by_hand(np.histogram(ref.astype(float), edges)[0], np.histogram(new.astype(float), edges)[0])
    cats = list(ref.dropna().unique())
    ref_counts = np.array([(ref == c).sum() for c in cats] + [0])
    new_counts = np.array([(new == c).sum() for c in cats] + [(~new.isin(cats)).sum()])
    return psi_by_hand(ref_counts, new_counts)


def level_by_hand(values, n, seed, reps=500, margin=1.5):
    rng = np.random.default_rng(seed)
    values = np.asarray(values, dtype=float)
    edges = np.concatenate([[-np.inf], np.unique(np.quantile(values, np.linspace(0, 1, 11)[1:-1])), [np.inf]])
    ref_counts = np.histogram(values, edges)[0]
    return margin * max(psi_by_hand(ref_counts, np.histogram(rng.choice(values, size=n, replace=True), edges)[0]) for _ in range(reps))


def analysis(upto):
    return call(monitor().analyse, upto)


# ---------------------------------------------------------------- 1 a number for how much a column changed

def part1():
    m = monitor()
    same = call(m.psi, [25, 25, 25, 25], [25, 25, 25, 25])
    if abs(same) > 1e-9:
        raise Fail(f"psi should be 0 when the week has exactly the counts of the reference, and yours is {same:.6f} for 25, 25, 25 and 25 values in four bins both times. "
                   "Each share is the count plus a half, divided by the total of its own counts plus half a value for every bin.")
    want = psi_by_hand([25, 25, 25, 25], [0, 0, 0, 100])
    got = call(m.psi, [25, 25, 25, 25], [0, 0, 0, 100])
    if abs(got - want) > 1e-6:
        raise Fail("psi gives the wrong number for a reference with 25 values in each of four bins and a week with none in the first three and 100 in the last. "
                   f"After half a value is added to every bin the index should be {want:.4f}, and yours is {got:.4f}.")
    want = psi_by_hand([50, 30, 20], [20, 30, 50])
    got = call(m.psi, [50, 30, 20], [20, 30, 50])
    if abs(got - want) > 1e-6:
        raise Fail(f"psi gives {got:.4f} for a reference with 50, 30 and 20 values in three bins and a week with 20, 30 and 50, and it should give {want:.4f}.")
    log = m.load_log()
    reference = log[log["week"].isin(m.REFERENCE_WEEKS)]
    for week, column, numeric in ((6, "quantity", True), (10, "customer_region", False), (5, "discount_pct", True)):
        part = log[log["week"] == week]
        got = call(m.column_check, reference[column], part[column], column)
        want = check_by_hand(reference[column], part[column], numeric)
        if abs(got - want) > 1e-6:
            raise Fail(f"the check of {column} in week {week} against the reference weeks should be {want:.4f}, and your functions give {got:.4f}.")
    return "psi agrees with the scoreboard's own working on three small cases, and the checks of a number, a category and a column with many ties agree on the log"


# ---------------------------------------------------------------- 2 in which slice

def part2():
    m = monitor()
    ref = pd.DataFrame({"category": ["apparel"] * 60 + ["home"] * 60 + ["beauty"] * 10,
                        "order_value": list(np.linspace(10, 100, 60)) + list(np.linspace(20, 200, 60)) + list(np.linspace(30, 60, 10))})
    week = pd.DataFrame({"category": ["apparel"] * 60 + ["home"] * 60 + ["beauty"] * 5,
                         "order_value": list(np.linspace(60, 150, 60)) + list(np.linspace(20, 200, 60)) + list(np.linspace(30, 60, 5))})
    checks, worst = call(m.slice_checks, ref, week, "order_value", "category")
    if not isinstance(checks, dict):
        raise Fail("slice_checks should give a dictionary from each value of the slicing column to its check.")
    if sorted(checks) != ["apparel", "home"]:
        raise Fail("slice_checks gives the slices " + str(sorted(checks)) + " for a table with apparel and home orders in good number and five beauty orders in the week. "
                   "It should give apparel and home and leave beauty out, because MIN_ROWS is 20.")
    want = {"apparel": check_by_hand(ref.loc[ref["category"] == "apparel", "order_value"], week.loc[week["category"] == "apparel", "order_value"]),
            "home": check_by_hand(ref.loc[ref["category"] == "home", "order_value"], week.loc[week["category"] == "home", "order_value"])}
    if not close([checks["apparel"], checks["home"]], [want["apparel"], want["home"]]):
        raise Fail(f"slice_checks gives {checks['apparel']:.4f} for apparel and {checks['home']:.4f} for home, and the checks should be {want['apparel']:.4f} and {want['home']:.4f}. "
                   "The home values of the week are exactly those of the reference, and the apparel values are all higher.")
    if worst != "apparel":
        raise Fail(f"slice_checks names {worst} as the slice with the biggest check, and it is apparel, whose values of the week are all higher than the reference's.")
    log = m.load_log()
    reference = log[log["week"].isin(m.REFERENCE_WEEKS)]
    part = log[log["week"] == 7]
    for slice_column, column in (("category", "quantity"), ("customer_region", "customer_prior_orders")):
        got, _ = call(m.slice_checks, reference, part, column, slice_column)
        values = [v for v in sorted(reference[slice_column].unique()) if (part[slice_column] == v).sum() >= m.MIN_ROWS]
        if sorted(got) != values:
            raise Fail(f"slice_checks for {column} by {slice_column} in week 7 gives the slices {sorted(got)}, and the scoreboard counts {values}.")
        for v in values:
            w = check_by_hand(reference.loc[reference[slice_column] == v, column], part.loc[part[slice_column] == v, column])
            if abs(got[v] - w) > 1e-6:
                raise Fail(f"the check of {column} for {v} in week 7 should be {w:.4f} and slice_checks gives {got[v]:.4f}.")
    return "the checks of every slice agree with the scoreboard's own, on a small table and on two ways of slicing the log"


# ---------------------------------------------------------------- 3 how big before somebody is woken up

def hidden_log(real_log):
    """A second log, with three other changes in other columns, slices and weeks, that nobody is shown."""
    base = real_log[real_log["week"] <= 3].reset_index(drop=True)
    rng = np.random.default_rng(77)
    frames = []
    for week in range(1, 10):
        part = base.iloc[rng.choice(len(base), size=800, replace=True)].reset_index(drop=True).copy()
        part["week"] = week
        if week >= 5:
            part.loc[part["category"] == "home", "quantity"] = 1
        if week >= 6:
            part.loc[part["customer_region"] == "London", "customer_prior_orders"] = 0
        if week >= 8:
            part["category"] = part["category"].replace({"sports": "sport"})
        frames.append(part)
    return pd.concat(frames, ignore_index=True), {"quantity": 5, "customer_prior_orders": 6, "category": 8}


def part3():
    m = monitor()
    values = np.arange(100.0)
    want = level_by_hand(values, 50, 5)
    got = call(m.alarm_level, pd.Series(values), "order_value", 50, np.random.default_rng(5))
    if not 0.65 * want < got < 1.35 * want:
        raise Fail(f"alarm_level gives {got:.4f} for the values 0 to 99 and weeks of 50, and the scoreboard, drawing the weeks in the same way, gets about {want:.4f}. "
                   "The alarm should be MARGIN times the biggest check that came out of the imagined weeks in which nothing had changed.")
    small = call(m.alarm_level, pd.Series(values), "order_value", 20, np.random.default_rng(5))
    large = call(m.alarm_level, pd.Series(values), "order_value", 200, np.random.default_rng(5))
    if not small > large:
        raise Fail(f"alarm_level is {small:.4f} for weeks of 20 values and {large:.4f} for weeks of 200, and a small week wobbles more than a big one, so the first has to be the bigger.")
    a = analysis(3)
    log = m.load_log()
    hidden, planted = hidden_log(log)
    alarms = call(m.scan, hidden)
    hot = alarms[alarms["alarm"]]
    found = [c for c, start in planted.items() if ((hot["column"] == c) & hot["week"].between(start, start + 1)).any()]
    other = hot[~hot.apply(lambda r: r["column"] in planted and r["week"] >= planted[r["column"]], axis=1)] if len(hot) else hot
    if len(found) < 2:
        raise Fail(f"on a second log with three planted changes that you have not seen, your checks raised an alarm for {len(found)} of the three within a week of their start. "
                   "Look at the alarm level, which may be too high, and at the checks, which may not be counting every value.")
    if len(other) > 4:
        raise Fail(f"on a second log with three planted changes that you have not seen, your checks raised {len(other)} alarms where nothing had changed. "
                   "Look at the alarm level, which may be too low for the number of checks that are made.")
    return (f"the alarm level of order_value for all orders is {a['alarm_level_order_value']:.4f}, the checks find {a['n_findings']} changes that last, and on a second log "
            f"they find {len(found)} of 3 planted changes with {len(other)} alarms where nothing had changed")


# ---------------------------------------------------------------- 4 what it cost

def part4():
    m = monitor()
    gain = call(m.lost_per_order, np.array([10.0, -1.5, 5.0, 2.0]), np.array([1, 1, 0, 0]), np.array([0, 1, 1, 0]))
    if not close(gain, [10.0, 0.0, -5.0, 0.0]):
        raise Fail("lost_per_order is wrong for four orders worth 10, -1.5, 5 and 2 pounds, where the right choice acts on the first two and the choice that was made acts on the second and third. "
                   f"It should give 10, 0, -5 and 0, the value where only the right choice acts less the value where only the choice that was made acts, and yours gives {np.round(np.asarray(gain, dtype=float), 3).tolist()}.")
    log = pd.DataFrame({"week": [1, 1, 2, 2, 3]})
    by_week = call(m.loss_by_week, log, pd.Series([1.0, 2.0, 3.0, 4.0, 5.0]))
    if not close([by_week.get(1, np.nan), by_week.get(2, np.nan), by_week.get(3, np.nan)], [3.0, 7.0, 5.0]):
        raise Fail(f"loss_by_week should add up the losses of each week, which are 3, 7 and 5 for the losses 1 and 2, 3 and 4, and 5 in weeks 1, 2 and 3, and yours gives {plain(dict(by_week))}.")
    saved = call(m.saved_by_checking, by_week, 2)
    if abs(saved - 5.0) > 1e-9:
        raise Fail(f"saved_by_checking should add up the weeks after week 2, which is 5 for the losses 3, 7 and 5, and yours gives {plain(saved)}.")
    a = analysis(4)
    lo, hi = a["total_lost_interval"]
    if not lo <= a["total_lost"] <= hi:
        raise Fail("the interval for the pounds lost does not contain the pounds lost.")
    if abs(sum(a["lost_by_week"].values()) - a["total_lost"]) > 0.5:
        raise Fail("the pounds lost in all should be the sum of the pounds lost in each week.")
    return (f"the faults cost {a['total_lost']:.0f} pounds with an interval of {lo:.0f} to {hi:.0f}, and a weekly check, acted on at once, would have saved {a['saved']:.0f}")


# ---------------------------------------------------------------- 5 the report

def strip_comments(text):
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def numbers_in(text):
    return [float(x.replace(",", "")) for x in re.findall(r"(?<![\w.])\d[\d,]*(?:\.\d+)?", text)]


def part5():
    if not FAILURE_REPORT.exists():
        raise Fail("report.md is not in the folder. It should be next to README_week11.txt.")
    body = strip_comments(FAILURE_REPORT.read_text(encoding="utf-8"))
    if body.split() == TEMPLATE_BODY.split():
        raise Fail("report.md is still the template. Write the five parts, and the comments in it say what each one holds.")
    if len(re.findall(r"^##\s+[1-5]\.", body, flags=re.M)) < 5:
        raise Fail("the report has fewer than five numbered parts, and the template has the five headings.")
    words = len([w for w in body.split() if re.search(r"\w", w)])
    if not 350 <= words <= 750:
        raise Fail(f"the report has {words} words outside the comments, and between 350 and 750 are asked for, headings included.")
    try:
        a = call(monitor().analyse)
    except Fail as e:
        raise Fail(f"finish the earlier parts first, because the report quotes their numbers. {e}")
    seen = numbers_in(re.sub(r"^#.*$", "", body, flags=re.M))      # the numbers of the headings do not count

    def quoted(target, tol):
        return any(abs(x - target) <= tol for x in seen)
    wanted = {
        "the alarm level of order_value for all orders": (a["alarm_level_order_value"], 0.01),
        "the week of the first alarm in a column that the choice of orders uses": (a["first_alarm_week"], 0.0),
        "the number of changes that last": (a["n_findings"], 0.0),
        "the pounds lost in all": (a["total_lost"], 5.0),
        "the low end of the interval of the pounds lost": (a["total_lost_interval"][0], 10.0),
        "the high end of the interval of the pounds lost": (a["total_lost_interval"][1], 10.0),
        "the pounds that a weekly check would have saved": (a["saved"], 5.0),
        "the pounds lost in the worst week": (a["worst_week_loss"], 5.0),
        "how far the average score moved": (abs(a["score_change"]), 0.0015),
    }
    missing = [k for k, (target, tol) in wanted.items() if not quoted(target, tol)]
    have = len(wanted) - len(missing)
    if have < 5:
        raise Fail(f"the report quotes {have} of the {len(wanted)} numbers that it can quote, and 5 are asked for. It does not yet quote " + ", ".join(missing[:3])
                   + (" or the others in README_week11.txt" if len(missing) > 3 else "") + ". They are in outputs/answers.json.")
    return f"a report of {words} words with the five parts, which quotes {have} of your numbers"


# ---------------------------------------------------------------- 6 the hand-in

def part6():
    if "--before-zip" in sys.argv:
        return "week11_submission.zip is being made from these files now"
    if not SUBMISSION.exists():
        raise Fail("week11_submission.zip does not exist yet. Run python src/make_submission.py when the other parts say done.")
    with zipfile.ZipFile(SUBMISSION) as z:
        names = set(z.namelist())
    missing = [n for n in IN_THE_ZIP if n not in names]
    if missing:
        raise Fail(f"week11_submission.zip does not hold {missing[0]}. Run python src/make_submission.py again.")
    newest = max((ROOT / n).stat().st_mtime for n in ("report.md", "src/monitor.py") if (ROOT / n).exists())
    if SUBMISSION.stat().st_mtime < newest:
        raise Fail("report.md or src/monitor.py has changed since week11_submission.zip was made. Run python src/make_submission.py again.")
    return f"week11_submission.zip holds your {len(IN_THE_ZIP)} files and is newer than your work, so it is the one to upload"


PARTS = [
    ("1  how much a column changed", part1),
    ("2  in which slice", part2),
    ("3  how big before an alarm", part3),
    ("4  what it cost", part4),
    ("5  the failure report", part5),
    ("6  the hand-in", part6),
]


def main():
    lines = ["SPC5002 Week 11, the monitoring check", ""]
    done = 0
    for label, check in PARTS:
        try:
            ok, msg = True, check()
        except Fail as e:
            ok, msg = False, str(e)
        except SystemExit as e:
            ok, msg = False, str(e.code)
        except Exception as e:
            ok, msg = False, f"the check could not run ({type(e).__name__}, {e})"
        done += ok
        lines += [f"  {label:36s} {'done' if ok else 'not yet'}", f"     {msg}"]
    lines += ["", f"{done} of {len(PARTS)} done"]
    text = "\n".join(lines)
    print(text)
    (ROOT / "outputs").mkdir(exist_ok=True)
    REPORT.write_text(text + "\n", encoding="utf-8")
    sys.exit(0 if done == len(PARTS) else 1)


if __name__ == "__main__":
    main()
