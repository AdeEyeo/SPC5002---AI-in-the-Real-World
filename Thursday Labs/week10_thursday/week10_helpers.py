"""
week10_helpers.py

Plain helpers for the Week 10 Thursday notebook, which imports them so that its cells can stay short. Nothing in this
file is a task, and reading it gives nothing away that the slides do not show.

load puts the orders and three sets of scores into one table, p_raw from the model of Week 8, p_balanced from the same
model fitted with class_weight balanced, and p, the raw score calibrated by a fit that did not see the order. The
business case is the one that the lab uses. A return costs the retailer 3.50 pounds and 18 per cent of the order value,
one fit check costs 1.50 pounds, the retailer believes that a fit check stops 25 per cent of the returns that would have
happened, and the care team can do 250 of them for the orders of the table. simulate_pilot makes a made-up pilot of the
fit check in which the truth is known, so that a way of reading a pilot can be compared with the truth.
"""

from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RETURN_COST_FIXED = 3.50
RETURN_COST_SHARE = 0.18
ACTION_COST = 1.50
ASSUMED_EFFECT = 0.25
CAPACITY = 250


def load():
    """The orders, one row each, with p_raw, p_balanced and p beside the column returned."""
    return pd.read_csv(HERE / "orders_clean.csv").merge(pd.read_csv(HERE / "scores.csv"), on="order_id")


def cost_of_return(order_value):
    """What one return of an order costs the retailer, in pounds."""
    return RETURN_COST_FIXED + RETURN_COST_SHARE * np.asarray(order_value, dtype=float)


def simulate_pilot(df, design, n=3000, true_effect=0.20, seed=0):
    """A made-up pilot of the fit check on n orders drawn from those that are worth acting on, in which the fit check
    really stops true_effect of the returns. A regular customer, one with an earlier order, returns less than the model
    says. With design set to coin an order is treated when a coin comes up heads, and with design set to agents the care
    team treats the regular customers and leaves the first-time customers alone."""
    rng = np.random.default_rng(seed)
    worth = df["p"] * ASSUMED_EFFECT * cost_of_return(df["order_value"]) - ACTION_COST > 0
    pool = df[worth].reset_index(drop=True)
    pick = pool.iloc[rng.choice(len(pool), n, replace=True)].reset_index(drop=True)
    regular = (pick["customer_prior_orders"] >= 1).to_numpy()
    treated = rng.random(n) < 0.5 if design == "coin" else regular
    q = pick["p"].to_numpy() * np.where(regular, 0.65, 1.0) * (1 - true_effect * treated)
    pick["treated"] = treated
    pick["came_back"] = (rng.random(n) < q).astype(int)
    return pick
