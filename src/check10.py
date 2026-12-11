"""
src/check10.py

The scoreboard of the Week 10 lab. This file is supplied and is not yours to change.

    python src/check10.py

It says for each of six parts whether the part is done and, when it is not, what is still missing, and it writes
the same lines to outputs/check10_report.txt, which goes into your hand-in. It never judges a score, because what you
conclude is yours. It never believes your code about itself either, so it calls each function that you wrote on small
cases whose answers it works out by hand and on the real table, and it recomputes the numbers that your memo quotes from
your own functions, so a memo cannot quote a number that no run of yours produced.
"""

import importlib
import json
import re
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

REPORT = ROOT / "outputs" / "check10_report.txt"
MEMO = ROOT / "memo.md"
TEMPLATE = ROOT / "docs" / "memo_template.md"
SUBMISSION = ROOT / "week10_submission.zip"
IN_THE_ZIP = ["memo.md", "src/decide.py", "outputs/answers.json", "outputs/check10_report.txt"]


class Fail(Exception):
    """A part that is not done yet, with the reason in words."""


def decide():
    try:
        import decide as module
        return importlib.reload(module)
    except SystemExit as e:
        raise Fail(str(e.code))
    except Exception as e:
        raise Fail(f"src/decide.py could not be loaded ({type(e).__name__}, {e}).")


def call(function, *args, **kwargs):
    """Calls one of your functions, and turns a message that says a TODO is empty, or a crash, into a reason."""
    try:
        return function(*args, **kwargs)
    except SystemExit as e:
        raise Fail(str(e.code))
    except Exception as e:
        raise Fail(f"{function.__name__} stopped on a small case ({type(e).__name__}, {e}).")


def close(a, b, tol=1e-6):
    return bool(np.allclose(np.asarray(a, dtype=float), np.asarray(b, dtype=float), atol=tol, rtol=0))


# ---------------------------------------------------------------- 1 are the probabilities honest

def part1():
    d = decide()
    y = np.array([0, 0, 1, 1, 0, 1, 1, 1])
    p = np.array([0.1, 0.2, 0.3, 0.4, 0.6, 0.7, 0.8, 0.9])
    t = call(d.reliability_table, y, p, bins=2)
    if not (list(t["n"]) == [4, 4] and close(t["mean_p"], [0.25, 0.75]) and close(t["rate"], [0.5, 0.75])):
        raise Fail("reliability_table gives the wrong rows for eight orders in two bins. The scores are 0.1, 0.2, 0.3, 0.4, 0.6, 0.7, 0.8 and 0.9 and the answers "
                   "are 0, 0, 1, 1, 0, 1, 1 and 1, so the bins should have a mean score of 0.25 and 0.75 and a share returned of 0.5 and 0.75, "
                   f"and yours has {list(np.round(t['mean_p'], 3))} and {list(np.round(t['rate'], 3))}.")
    rng = np.random.default_rng(3)
    p = rng.uniform(0.02, 0.6, 600)
    y = (rng.random(600) < p).astype(int)
    t = call(d.reliability_table, y, p, bins=10)
    groups = np.array_split(np.argsort(p, kind="stable"), 10)
    if not (close(t["mean_p"], [p[g].mean() for g in groups]) and close(t["rate"], [y[g].mean() for g in groups])):
        raise Fail("reliability_table does not agree with the ten bins that the scoreboard makes from 600 scores, so the mean score or the share returned of some bin is wrong.")
    # a score that is too sure of itself, calibrated, has to come out in step with what happened
    p_fit = np.linspace(0.05, 0.95, 800)
    y_fit = (rng.random(800) < p_fit ** 2).astype(int)
    new = np.array([0.1, 0.3, 0.5, 0.7, 0.9])
    got = np.asarray(call(d.calibrate, p_fit, y_fit, new), dtype=float)
    if got.shape != new.shape or not (np.all(got > 0) and np.all(got < 1)):
        raise Fail("calibrate should give one probability between 0 and 1 for every new score.")
    if np.any(np.diff(got) <= 0):
        raise Fail("calibrate should give a higher probability for every higher score, and it gives the same or a lower one somewhere.")
    if abs(np.mean(call(d.calibrate, p_fit, y_fit, p_fit)) - y_fit.mean()) > 0.02:
        raise Fail("calibrate does not bring the average probability to the share of orders that were returned in the data that it was fitted on.")
    orders = d.load_orders()
    y = orders["returned"].to_numpy()
    raw, balanced = d.oof_probabilities(orders), d.oof_probabilities(orders, weighting="balanced")
    fixed = call(d.calibrated, raw, y)
    before = d.calibration_error(call(d.reliability_table, y, raw))
    after = d.calibration_error(call(d.reliability_table, y, fixed))
    if not after < before:
        raise Fail(f"after calibrating, the average gap between score and outcome is {after:.4f}, which is not below the {before:.4f} that it was before.")
    fixed_b = call(d.calibrated, balanced, y)
    after_b = d.calibration_error(call(d.reliability_table, y, fixed_b))
    if after_b > 0.06:
        raise Fail(f"after calibrating the scores of the model with balanced weights, the average gap is still {after_b:.4f}, and it should be small.")
    return (f"the average gap between score and outcome falls from {before:.4f} to {after:.4f}, and from "
            f"{d.calibration_error(call(d.reliability_table, y, balanced)):.4f} to {after_b:.4f} for the model with balanced weights")


# ---------------------------------------------------------------- 2 which orders to act on

def part2():
    d = decide()
    p, v = np.array([0.3, 0.1, 0.5]), np.array([100.0, 40.0, 10.0])
    got = np.asarray(call(d.expected_benefit, p, v), dtype=float)
    want = p * 0.25 * (3.5 + 0.18 * v) - 1.5
    if not close(got, want):
        raise Fail("expected_benefit gives the wrong pounds for three orders with probabilities 0.3, 0.1 and 0.5 and values of 100, 40 and 10 pounds. It should be the "
                   f"probability times the effect times the cost of a return, less the cost of a fit check, which is {want[0]:.4f} for the first order and yours is {got[0]:.4f}.")
    if not close(call(d.expected_benefit, p, v, 0.5), p * 0.5 * (3.5 + 0.18 * v) - 1.5):
        raise Fail("expected_benefit ignores the effect that it is given, and it should use it in place of the assumed 25 per cent.")
    b = np.array([-1.0, 5.0, 3.0, 4.0, 0.5])
    got = list(call(d.choose, b, 3))
    if got != [1, 3, 2]:
        raise Fail("choose gives the wrong orders for the benefits -1, 5, 3, 4 and 0.5 with room for three. It should give the positions 1, 3 and 2, "
                   f"the orders with the highest benefit, best first, and yours gives {got}.")
    got = list(call(d.choose, b, 10))
    if got != [1, 3, 2, 4]:
        raise Fail("choose gave the wrong orders for the same benefits with room for ten. The order with a benefit below zero should be left out, so it should give the "
                   f"positions 1, 3, 2 and 4, and yours gives {got}.")
    real = np.asarray(call(d.realised_value, np.array([1, 0]), np.array([100.0, 40.0])), dtype=float)
    if not close(real, [0.25 * (3.5 + 18) - 1.5, -1.5]):
        raise Fail("realised_value is wrong for two orders of 100 and 40 pounds, the first returned and the second not. A returned order is worth the effect times "
                   "the cost of its return, less the cost of the fit check, which is 3.875 here, and an order that was not returned is worth minus the cost "
                   f"of the fit check, and yours gives {list(np.round(real, 3))}.")
    orders = d.load_orders()
    y, value = orders["returned"].to_numpy(), orders["order_value"].to_numpy()
    p = call(d.calibrated, d.oof_probabilities(orders), y)
    chosen = call(d.choose, call(d.expected_benefit, p, value), d.CAPACITY)
    if len(chosen) > d.CAPACITY or len(set(chosen)) != len(chosen):
        raise Fail(f"choose gave {len(chosen)} orders, and the team can do {d.CAPACITY}, each once.")
    worth = float(call(d.realised_value, y, value)[chosen].sum())
    by_p = float(call(d.realised_value, y, value)[d.top_k(p, d.CAPACITY)].sum())
    if worth <= by_p:
        raise Fail(f"your choice is worth {worth:.1f} pounds and choosing by probability alone is worth {by_p:.1f}, so something in the benefit is "
                   "wrong, because it should beat a choice that ignores what an order costs.")
    return f"{len(chosen)} orders chosen by expected benefit are worth {worth:.0f} pounds, against {by_p:.0f} for the highest probabilities"


# ---------------------------------------------------------------- 3 how much doubt

def part3():
    d = decide()
    values = np.arange(1.0, 101.0)
    lo, hi = call(d.bootstrap_interval, values, 0)
    if hi - lo < 1e-9:
        raise Fail("bootstrap_interval gives an interval of width zero for the values 1 to 100, so every resample is the same, and drawing with "
                   "replacement should give a different set of values each time.")
    if not lo < values.sum() < hi:
        raise Fail(f"bootstrap_interval gives {lo:.0f} to {hi:.0f}, which does not contain the sum of the values 1 to 100, which is 5050.")
    width = hi - lo
    if not 0.7 * 1132 < width < 1.3 * 1132:
        raise Fail(f"bootstrap_interval is {width:.0f} wide for the values 1 to 100, and resampling with replacement should give about 1130.")
    if call(d.bootstrap_interval, values, 0) != (lo, hi):
        raise Fail("bootstrap_interval gives a different answer when it is run twice with the same seed.")
    gain = np.asarray(call(d.gain_over_rule, np.array([2.0, -1.0, 3.0]), np.array([1, 1, 0]), np.array([0, 1, 1])), dtype=float)
    if not close(gain, [2.0, 0.0, -3.0]):
        raise Fail("gain_over_rule is wrong for three orders worth 2, -1 and 3 pounds, with the model acting on the first two and the rule on the last two. It should be "
                   f"2, 0 and -3, the value of an order where only the model acts less its value where only the rule acts, and yours is {list(np.round(gain, 3))}.")
    a = call(d.analyse, 3)
    lo, hi = a["value_model_interval"]
    if not lo <= a["value_model"] <= hi:
        raise Fail("the interval for the value of your choice does not contain the value of your choice.")
    glo, ghi = a["gain_over_rule_interval"]
    return (f"the choice is worth {a['value_model']:.0f} pounds with an interval of {lo:.0f} to {hi:.0f}, and its gain over the order value rule "
            f"is {a['gain_over_rule']:.0f} pounds with an interval of {glo:.0f} to {ghi:.0f}")


# ---------------------------------------------------------------- 4 what the pilot showed

def part4():
    d = decide()
    balance = pd.DataFrame({"p": [1.4, 0.03, 0.01, -1.5], "order_value": [0.1, 0.1, 0.5, 0.0], "prior_orders": [2.0, 0.05, 0.02, 0.1]}, index=[1, 2, 3, 4])
    got = call(d.randomised_weeks, balance)
    if got != [2]:
        raise Fail("randomised_weeks gives the wrong weeks for a balance table of four weeks, in which week 1 differs by 1.4, week 3 by 0.5 and week 4 by minus 1.5 "
                   f"on one column and week 2 on none. It should keep only week 2, the one in which every column is within 0.2 of zero in either direction, and yours gives {got}.")
    pilot = pd.DataFrame({"week": [1, 1, 2, 2, 2, 2], "arm": ["treated", "control", "treated", "treated", "control", "control"],
                          "returned": [0, 1, 1, 0, 1, 1]})
    rate_t, rate_c = call(d.return_rates, pilot, [2])
    if not (close(rate_t, 0.5) and close(rate_c, 1.0)):
        raise Fail("return_rates gives the wrong shares for a pilot of six orders in which the treated orders of week 2 were returned 1 time in 2 and the control orders "
                   f"2 times in 2, so they should be 0.5 and 1.0, and yours are {rate_t:.3f} and {rate_c:.3f}.")
    a = call(d.analyse, 4)
    if a["random_weeks"] != [3, 4, 5, 6]:
        raise Fail(f"the weeks that your function keeps are {a['random_weeks']}, and the weeks in which the treated and the control orders look alike "
                   "on every column are the four in which the balance table shows nothing beyond 0.2 in either direction.")
    lo, hi = a["effect_interval"]
    return (f"weeks {a['random_weeks'][0]} to {a['random_weeks'][-1]} say that the fit check stops {100 * a['effect']:.1f} per cent of returns, "
            f"with an interval of {100 * lo:.1f} to {100 * hi:.1f}, and weeks 1 and 2 alone would have said {100 * a['effect_weeks_1_and_2']:.1f}")


# ---------------------------------------------------------------- 5 the memo

def strip_comments(text):
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def numbers_in(text):
    return [float(x.replace(",", "")) for x in re.findall(r"(?<![\w.])\d[\d,]*(?:\.\d+)?", text)]


def part5():
    if not MEMO.exists():
        raise Fail("memo.md is not in the folder. It should be next to README_week10.txt, and docs/memo_template.md is the page to start from.")
    text = MEMO.read_text(encoding="utf-8")
    body = strip_comments(text)
    if TEMPLATE.exists() and body.split() == strip_comments(TEMPLATE.read_text(encoding="utf-8")).split():
        raise Fail("memo.md is still the template. Write the five parts, and the comments in it say what each one holds.")
    if len(re.findall(r"^##\s+[1-5]\.", body, flags=re.M)) < 5:
        raise Fail("the memo has fewer than five numbered parts, and the template has the five headings.")
    words = len([w for w in body.split() if re.search(r"\w", w)])
    if not 350 <= words <= 800:
        raise Fail(f"the memo has {words} words outside the comments, and between 350 and 800 are asked for, headings included.")
    try:
        a = call(decide().analyse)
    except Fail as e:
        raise Fail(f"finish the earlier parts first, because the memo quotes their numbers. {e}")
    seen = numbers_in(re.sub(r"^#.*$", "", body, flags=re.M))       # the numbers of the headings do not count

    def quoted(target, tol):
        return any(abs(x - target) <= tol for x in seen)
    wanted = {
        "the value of your choice": (a["value_model"], 2.0),
        "the low end of the interval of that value": (a["value_model_interval"][0], 3.0),
        "the high end of the interval of that value": (a["value_model_interval"][1], 3.0),
        "the low end of the interval of the model's gain over the rule": (abs(a["gain_over_rule_interval"][0]), 3.0),
        "the high end of the interval of the model's gain over the rule": (abs(a["gain_over_rule_interval"][1]), 3.0),
        "the effect of the fit check in per cent": (100 * a["effect"], 0.3),
        "the low end of the interval of the effect": (100 * a["effect_interval"][0], 0.4),
        "the high end of the interval of the effect": (100 * a["effect_interval"][1], 0.4),
        "the break-even effect in per cent": (100 * a["break_even_effect"], 0.2),
    }
    missing = [k for k, (target, tol) in wanted.items() if not quoted(target, tol)]
    have = len(wanted) - len(missing)
    if have < 5:
        raise Fail(f"the memo quotes {have} of the {len(wanted)} numbers that it can quote, and 5 are asked for. It does not yet quote " + ", ".join(missing[:3])
                   + (" or the others in README_week10.txt" if len(missing) > 3 else "") + ". They are in outputs/answers.json.")
    return f"a memo of {words} words with the five parts, which quotes {have} of your numbers"


# ---------------------------------------------------------------- 6 the hand-in

def part6():
    if "--before-zip" in sys.argv:
        return "week10_submission.zip is being made from these files now"
    if not SUBMISSION.exists():
        raise Fail("week10_submission.zip does not exist yet. Run python src/make_submission.py when the other parts say done.")
    with zipfile.ZipFile(SUBMISSION) as z:
        names = set(z.namelist())
    missing = [n for n in IN_THE_ZIP if n not in names]
    if missing:
        raise Fail(f"week10_submission.zip does not hold {missing[0]}. Run python src/make_submission.py again.")
    newest = max((ROOT / n).stat().st_mtime for n in ("memo.md", "src/decide.py") if (ROOT / n).exists())
    if SUBMISSION.stat().st_mtime < newest:
        raise Fail("memo.md or src/decide.py has changed since week10_submission.zip was made. Run python src/make_submission.py again.")
    return f"week10_submission.zip holds your {len(IN_THE_ZIP)} files and is newer than your work, so it is the one to upload"


PARTS = [
    ("1  are the probabilities honest", part1),
    ("2  which orders to act on", part2),
    ("3  how much doubt", part3),
    ("4  what the pilot showed", part4),
    ("5  the memo", part5),
    ("6  the hand-in", part6),
]


def main():
    lines = ["SPC5002 Week 10, the decision check", ""]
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
