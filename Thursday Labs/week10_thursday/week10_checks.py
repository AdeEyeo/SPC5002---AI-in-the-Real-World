"""
week10_checks.py

The checks of the four tasks of the Thursday notebook. Each one says what is still wrong, or prints that the task is done
with the result. Reading this file gives some answers away, so do the task first.
"""

import numpy as np

from week10_helpers import ACTION_COST, ASSUMED_EFFECT, CAPACITY, cost_of_return


def _array(x, name, n=None):
    assert x is not None, f"fill in the TODO line for {name} first"
    x = np.asarray(x)
    assert x.ndim == 1, f"{name} should be one number for each order, or for each bin"
    if n is not None:
        assert len(x) == n, f"{name} should hold {n} numbers and holds {len(x)}"
    return x


def task1(df, benefit, flag):
    p, value = df["p_raw"].to_numpy(), df["order_value"].to_numpy()
    benefit = _array(benefit, "benefit", len(df))
    want = p * ASSUMED_EFFECT * cost_of_return(value) - ACTION_COST
    assert np.allclose(benefit, want), (
        "the benefit of an order should be the probability times the effect times the cost of its return, less the cost of "
        f"the fit check, which is {want[0]:.4f} for the first order and you have {benefit[0]:.4f}")
    flag = _array(flag, "flag", len(df)).astype(bool)
    assert np.array_equal(flag, want > 0), "flag should be True where the benefit is above zero and False everywhere else"
    real = df["returned"].to_numpy() * ASSUMED_EFFECT * cost_of_return(value) - ACTION_COST
    print(f"Task 1 done. {int(flag.sum())} of {len(df)} orders are worth acting on, and acting on them would have earned "
          f"{real[flag].sum():.2f} pounds.")


def task2(df, mean_p, rate):
    p, y = df["p_raw"].to_numpy(), df["returned"].to_numpy()
    groups = np.array_split(np.argsort(p, kind="stable"), 10)
    mean_p, rate = _array(mean_p, "mean_p", 10), _array(rate, "rate", 10)
    assert np.allclose(mean_p, [p[g].mean() for g in groups]), "mean_p should be the mean of p over each of the ten groups, lowest scores first"
    assert np.allclose(rate, [y[g].mean() for g in groups]), "rate should be the share of returned orders in each of the ten groups, lowest scores first"
    worst = int(np.argmax(np.abs(mean_p - rate)))
    print(f"Task 2 done. The model's average score in the top bin is {mean_p[9]:.3f} and {rate[9]:.3f} of those orders came back, "
          f"and the largest gap in any bin is {abs(mean_p[worst] - rate[worst]):.3f}.")


def task3(df, top, value_of_choice):
    p, y, value = df["p"].to_numpy(), df["returned"].to_numpy(), df["order_value"].to_numpy()
    benefit = p * ASSUMED_EFFECT * cost_of_return(value) - ACTION_COST
    top = _array(top, "top_benefit", CAPACITY)
    best = np.argsort(-benefit, kind="stable")[:CAPACITY]
    assert set(top) == set(best), (
        f"top_benefit should hold the positions of the {CAPACITY} orders with the highest benefit, and np.argsort(-benefit) puts the highest first")
    assert np.allclose(benefit[top], benefit[best]), "top_benefit should list the order with the highest benefit first, then the next, and so on down"
    real = y * ASSUMED_EFFECT * cost_of_return(value) - ACTION_COST
    assert value_of_choice is not None, "fill in the TODO line for value_of_choice first"
    assert abs(float(value_of_choice) - real[top].sum()) < 0.01, "value_of_choice should be the sum of real over those orders"
    by_p = np.argsort(-p, kind="stable")[:CAPACITY]
    by_value = np.argsort(-value, kind="stable")[:CAPACITY]
    print(f"Task 3 done. The {CAPACITY} orders with the highest benefit are worth {real[top].sum():.1f} pounds, the {CAPACITY} with the "
          f"highest probability {real[by_p].sum():.1f}, and the {CAPACITY} with the highest order value {real[by_value].sum():.1f}.")


def task4(n_arm, years, base, effect):
    assert n_arm is not None and years is not None, "fill in the two TODO lines first"
    delta = base * effect
    p_bar = base - delta / 2
    want_n = 2 * (1.96 + 0.84) ** 2 * p_bar * (1 - p_bar) / delta ** 2
    assert abs(n_arm - want_n) / want_n < 0.01, (
        f"n_arm should be 2 * (1.96 + 0.84) ** 2 * p_bar * (1 - p_bar) / delta ** 2, which is {want_n:.0f} here, and you have {n_arm:.0f}")
    assert abs(years - 2 * n_arm / CAPACITY) < 0.01, (
        f"years should be the {int(np.ceil(2 * n_arm))} orders of both arms divided by the {CAPACITY} orders that the table supplies in a year")
    print(f"Task 4 done. A test of an effect of {100 * effect:.0f} per cent needs {int(np.ceil(n_arm))} orders in each arm, "
          f"which is {int(np.ceil(2 * n_arm))} orders in all, and at {CAPACITY} a year the table would take {years:.1f} years to supply them.")
