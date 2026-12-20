"""
week11_helpers.py

Supplied with the notebook. It holds the numbers of the retailer's case, loads the log of the twelve live weeks that the
demonstrations and the tasks use, and has the check of Task 2 as a function, the care team's weekly choice and the pricing
of the weeks that Demonstration 2 shows. Nothing in it is yours to change.
"""

from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent

# The business case of Week 10, with a week as the unit. A return costs 3.50 pounds and 18 per cent of the order value,
# a fit check costs 1.50 pounds, the retailer believes that a fit check stops 25 per cent of the returns, and the care
# team can do 125 fit checks a week.
RETURN_COST_FIXED = 3.50
RETURN_COST_SHARE = 0.18
ACTION_COST = 1.50
ASSUMED_EFFECT = 0.25
CAPACITY = 125
REFERENCE_WEEKS = [1, 2, 3]       # the weeks that everything is compared with, in which nothing is known to be wrong


def cost_of_return(order_value):
    """What one return of an order costs the retailer, in pounds."""
    return RETURN_COST_FIXED + RETURN_COST_SHARE * np.asarray(order_value, dtype=float)


def load_log():
    """What the system saw in twelve weeks, one row for every order, with the score that the model gave it."""
    return pd.read_csv(HERE / "live_demo.csv")


def psi_of(reference_values, week_values):
    """The check of Task 2 as a function. A number is cut into bins at the deciles of the reference values, with open
    ends, and the check is the population stability index of the week against the reference, with half a value added to
    every bin so that an empty bin does not make it jump."""
    ref = np.asarray(reference_values, dtype=float)
    new = np.asarray(week_values, dtype=float)
    edges = np.concatenate([[-np.inf], np.unique(np.quantile(ref, np.linspace(0.1, 0.9, 9))), [np.inf]])
    a, b = np.histogram(ref, edges)[0], np.histogram(new, edges)[0]
    p, q = (a + 0.5) / (a.sum() + 0.5 * len(a)), (b + 0.5) / (b.sum() + 0.5 * len(b))
    return float(np.sum((q - p) * np.log(q / p)))


def weekly_choice(week, score, order_value):
    """1 for the orders that the care team acts on and 0 for the rest. Each week it is the CAPACITY orders with the
    highest expected benefit, and none whose benefit is below zero."""
    week = np.asarray(week)
    benefit = np.asarray(score, dtype=float) * ASSUMED_EFFECT * cost_of_return(order_value) - ACTION_COST
    flag = np.zeros(len(benefit), dtype=int)
    for w in np.unique(week):
        position = np.flatnonzero(week == w)
        best = position[np.argsort(-benefit[position], kind="stable")][:CAPACITY]
        flag[best[benefit[best] > 0]] = 1
    return flag


def corrected_values(log):
    """The order value and the score that each order of the log would have had if nothing had been wrong in the feeds."""
    return pd.read_csv(HERE / "demo_corrected.csv").set_index("order_id").loc[log["order_id"]]


def choices(log):
    """The care team's choice made from what the system saw, and the choice that the corrected values would have made,
    each as an array of 1 for an order that is checked and 0 for one that is not."""
    fixed = corrected_values(log)
    made = weekly_choice(log["week"], log["score"], log["order_value"])
    right = weekly_choice(log["week"], fixed["score"], fixed["order_value"])
    return made, right


def price_weeks(log):
    """The care team's choice made from what the system saw, against the choice that the corrected values would have
    made, each worked out in pounds from what really happened to the orders. It gives a table with a row for every
    week, and the loss of each order, which is what the interval is made from."""
    outcomes = pd.read_csv(HERE / "demo_outcomes.csv").set_index("order_id")
    y = outcomes.loc[log["order_id"], "returned"].to_numpy()
    real = y * ASSUMED_EFFECT * cost_of_return(corrected_values(log)["order_value"].to_numpy()) - ACTION_COST
    made, right = choices(log)
    gain = real * (right - made)
    table = pd.DataFrame({"made": real * made, "right": real * right, "lost": gain}).groupby(log["week"].to_numpy()).sum()
    return table, gain


def loss_interval(gain, seed=0, reps=2000):
    """A 95 per cent interval for the total of the losses, from drawing them again with replacement, as in Week 10."""
    rng = np.random.default_rng(seed)
    gain = np.asarray(gain, dtype=float)
    totals = [rng.choice(gain, size=len(gain), replace=True).sum() for _ in range(reps)]
    return float(np.percentile(totals, 2.5)), float(np.percentile(totals, 97.5))
