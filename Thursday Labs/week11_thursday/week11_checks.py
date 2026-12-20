"""
week11_checks.py

The checks of the four tasks of the Thursday notebook. Each one says what is still wrong, naming the common slips, or
prints that the task is done with the result. Reading this file gives some answers away, so do the task first.
"""

import numpy as np
import pandas as pd

from week11_helpers import REFERENCE_WEEKS, psi_of


def _series(x, name, weeks):
    assert x is not None, f"fill in the TODO line for {name} first"
    assert np.ndim(x) == 1, (f"{name} should hold one number for each week, and yours is a single number or a table. "
                             "Group the column by week first, as the worked example does")
    x = pd.Series(x)
    assert len(x) == len(weeks), f"{name} should hold one number for each of the {len(weeks)} weeks and holds {len(x)}"
    assert list(x.sort_index().index) == list(weeks), (
        f"{name} should have the week as its index, as the result of a groupby on week has, and yours has the index {list(x.index)[:3]} and so on")
    x = x.sort_index().astype(float)
    assert x.max() <= 1, f"{name} holds counts and should hold shares, so take the mean of the True and False values and not their sum"
    return x


def task1(log, zero_share, unseen):
    weeks = sorted(log["week"].unique())
    zero_share, unseen = _series(zero_share, "zero_share", weeks), _series(unseen, "unseen", weeks)
    want = log.groupby("week")["discount_pct"].apply(lambda s: (s == 0).mean()).sort_index()
    assert not np.allclose(zero_share.to_numpy(), 1 - want.to_numpy()), (
        "zero_share is the share of orders whose discount is not 0, so compare the discount with 0 using ==")
    assert np.allclose(zero_share.to_numpy(), want.to_numpy()), (
        f"zero_share should be the share of the orders of each week with discount_pct equal to 0, which is {want.iloc[0]:.3f} in week 1, and yours is {zero_share.iloc[0]:.3f}")
    known = set(log.loc[log["week"].isin(REFERENCE_WEEKS), "category"])
    want = log.groupby("week")["category"].apply(lambda s: (~s.isin(known)).mean()).sort_index()
    assert not np.allclose(unseen.to_numpy(), 0), (
        "unseen is 0 in every week, which happens when known holds categories that came later, as it does when known is taken from the "
        "whole log. known should hold the categories of the reference weeks only, as the line that the cell gives you does")
    assert not np.allclose(unseen.to_numpy(), 1 - want.to_numpy()), (
        "this is the share of orders whose category is known. Put ~ in front of isin to get the share whose category is not known")
    assert np.allclose(unseen.to_numpy(), want.to_numpy()), (
        "unseen should be the share of the orders of each week whose category is not among the categories of the reference weeks, which is "
        f"{want.iloc[-1]:.3f} in the last week, and yours is {unseen.iloc[-1]:.3f}")
    first_zero = int(zero_share.index[(zero_share > 0.9).to_numpy()][0])
    first_new = int(unseen.index[(unseen > 0).to_numpy()][0])
    print(f"Task 1 done. The share of orders with no discount is {zero_share.iloc[:3].mean():.2f} in the reference weeks and {zero_share.iloc[-1]:.2f} from week {first_zero}, "
          f"and the share of orders with a category that the reference never had is {unseen.iloc[-1]:.3f} from week {first_new}.")


def task2(terms, psi_value, p, q, log):
    assert terms is not None and psi_value is not None, "fill in the two TODO lines first"
    reference = log[log["week"].isin(REFERENCE_WEEKS)]
    week5 = log[log["week"] == 5]["discount_pct"]
    edges = np.concatenate([[-np.inf], np.unique(np.quantile(reference["discount_pct"], np.linspace(0.1, 0.9, 9))), [np.inf]])
    a, b = np.histogram(reference["discount_pct"], edges)[0], np.histogram(week5, edges)[0]
    assert np.ndim(terms) == 1, "terms should hold one number for each bin, and their sum belongs in psi_value"
    terms = np.asarray(terms, dtype=float)
    assert terms.shape == np.shape(p), f"terms should hold one number for each of the {len(p)} bins and holds {terms.size}"
    right = (q - p) * np.log(q / p)
    if not np.allclose(terms, right):
        with np.errstate(all="ignore"):
            slips = [((q - p) * np.log(q - p), "you took the log of the difference q - p, and the formula takes the log of the ratio q / p"),
                     (np.log(q / p), "the factor q - p is missing, so each of your terms is only log(q / p)"),
                     ((p - q) * np.log(q / p), "the sign is turned round, so the factor is q - p and not p - q"),
                     ((b - a) * np.log(b / a), "you used the counts a and b, and the formula uses the shares p and q"),
                     ((q - p) * np.log10(q / p), "log in this formula is the natural log, np.log, and not np.log10")]
        for wrong, message in slips:
            assert not np.allclose(terms, wrong, equal_nan=True), message
        raise AssertionError(
            "each term should be the share of the week minus the share of the reference, times the log of the share of the week over the share of the reference, "
            f"which is {right[1]:.4f} for the second bin and you have {terms[1]:.4f}")
    assert np.ndim(psi_value) == 0 and abs(float(psi_value) - terms.sum()) < 1e-9, f"psi_value should be one number, the sum of the terms, which is {terms.sum():.4f}"
    quiet = psi_of(reference["discount_pct"], log[log["week"] == 2]["discount_pct"])
    print(f"Task 2 done. The check of discount_pct in week 5 against the reference weeks is {float(psi_value):.3f}, and for week 2, which is part of the reference itself, "
          f"the same function gives {quiet:.3f}, so the number is small when nothing differs.")


def task3(log, by_channel, worst):
    reference, week = log[log["week"].isin(REFERENCE_WEEKS)], log[log["week"] == 8]
    assert by_channel is not None and worst is not None, "fill in the two TODO lines first"
    assert isinstance(by_channel, dict), "by_channel should be a dictionary with the keys web and phone, built as the worked example builds one"
    assert sorted(by_channel) == ["phone", "web"], f"by_channel should have the two channels as keys, web and phone, and it has {sorted(by_channel)}"
    channels = ("web", "phone")
    want = {c: psi_of(reference.loc[reference["channel"] == c, "order_value"], week.loc[week["channel"] == c, "order_value"]) for c in channels}
    yours = np.array([by_channel[c] for c in channels], dtype=float)
    whole_reference = [psi_of(reference["order_value"], week.loc[week["channel"] == c, "order_value"]) for c in channels]
    whole_week = [psi_of(reference.loc[reference["channel"] == c, "order_value"], week["order_value"]) for c in channels]
    assert not np.allclose(yours, whole_reference), (
        "you compared the week of each channel with the reference of all the orders, which asks how different the channel is from everybody. "
        "Take the reference rows of the same channel too")
    assert not np.allclose(yours, whole_week), (
        "you compared all the orders of week 8 with the reference of one channel. Take the week 8 rows of that channel too")
    for c in channels:
        assert abs(by_channel[c] - want[c]) < 1e-9, (
            f"the check of order_value in week 8 for the {c} orders should be {want[c]:.4f}, which is psi_of for the rows of the reference and of week 8 that have that channel, and you have {by_channel[c]:.4f}")
    assert isinstance(worst, str), ("worst should be the name of a channel and yours is a number. The biggest value is not its key, "
                                    "and the worked example shows how to get the key")
    assert worst == max(want, key=want.get), f"worst should be the channel with the biggest check, which is {max(want, key=want.get)}"
    everything = psi_of(reference["order_value"], week["order_value"])
    print(f"Task 3 done. In week 8 the check of order_value is {everything:.3f} for all orders, {want['web']:.3f} for the web orders and {want['phone']:.2f} for the phone orders, "
          f"so the change is in the {worst} orders.")


def task4(log, wobble, level):
    assert wobble is not None and level is not None, "fill in the two TODO lines first"
    reference = log[log["week"].isin(REFERENCE_WEEKS)]
    phone = reference.loc[reference["channel"] == "phone", "order_value"].to_numpy()
    n = len(phone) // len(REFERENCE_WEEKS)
    assert np.ndim(wobble) == 1 and len(wobble) == 500 and np.min(wobble) >= 0, "wobble should hold 500 checks, one for each imagined week"
    wobble = np.asarray(wobble, dtype=float)
    assert abs(level - 1.5 * wobble.max()) < 1e-9, f"level should be 1.5 times the biggest value in wobble, which is {1.5 * wobble.max():.3f}, and you have {level:.3f}"

    def draws(size, replace):
        rng = np.random.default_rng(0)
        return np.array([psi_of(phone, rng.choice(phone, size=size, replace=replace)) for _ in range(500)])

    expected = draws(n, True)
    want = 1.5 * expected.max()
    if not np.allclose(wobble, expected):
        without = ("your imagined weeks are drawn without replacement, so no order can come twice, the weeks vary less than new weeks would "
                   "and the alarm lands too low. Draw them with replace=True")
        assert not np.allclose(wobble, draws(n, False)), without
        rng = np.random.default_rng(0)
        assert not np.allclose(wobble, [psi_of(phone, rng.permutation(phone)[:n]) for _ in range(500)]), without
        assert not np.allclose(wobble, draws(len(phone), True)), (
            f"each of your imagined weeks has {len(phone)} orders, as many as all the phone orders of the reference, and a week has about n of them, which is {n}")
        assert level < 2 * want, (f"the alarm level is {level:.2f}, far above what weeks drawn from the reference give. Draw from phone, the phone orders "
                                  "of the reference, and not from a later week or from other orders")
    assert 0.65 * want < level < 1.35 * want, (
        f"the alarm level is {level:.2f}, and drawing the imagined weeks from the reference with replacement, {n} phone orders at a time, should give about {want:.2f}")
    above, below = [], []
    for week in range(4, 13):
        part = log[(log["week"] == week) & (log["channel"] == "phone")]["order_value"]
        (above if psi_of(phone, part) > level else below).append(week)
    print(f"Task 4 done. The alarm level of order_value for phone orders is {level:.2f}, and the check is above it in weeks {', '.join(map(str, above))} "
          f"and below it in weeks {', '.join(map(str, below))}.")
