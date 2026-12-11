"""
src/returns_model.py

The returns model of Weeks 5 and 8 in one small file, so that this lab starts from the same numbers for
everybody, whether or not your own earlier work is finished. Nothing in it is yours to change.

load_orders reads data/orders_clean.csv, the cleaned table of Week 4 with 1,979 orders, of which 19 per cent
were returned. oof_probabilities gives every order the probability of being returned that a model assigns
without having seen that order, because the model is fitted five times on four fifths of the orders and each
order is scored by the fit that left it out. With weighting set to balanced the model is fitted with
class_weight balanced, as in Week 6, which is the same model with another idea of how often a return happens.
"""

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[1]
NUMERIC = ["item_price", "discount_pct", "customer_prior_orders", "delivery_days", "order_value", "quantity"]
CATEGORICAL = ["channel", "category", "payment_method", "customer_region"]


def load_orders():
    """The cleaned orders table, one row for every order, with the column returned as the answer."""
    return pd.read_csv(ROOT / "data" / "orders_clean.csv")


def build_pipeline(class_weight=None):
    """The pipeline of Week 8, a scaler for the numbers, one-hot columns for the categories and a logistic regression."""
    parts = [
        ("num", Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler())]), NUMERIC),
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
    ]
    return Pipeline([("features", ColumnTransformer(parts)),
                     ("model", LogisticRegression(max_iter=2000, class_weight=class_weight))])


def oof_probabilities(orders, weighting="plain", seed=0):
    """The probability of a return for every order, from the fit of five that did not see it."""
    weight = "balanced" if weighting == "balanced" else None
    X, y = orders[NUMERIC + CATEGORICAL], orders["returned"].to_numpy()
    p = np.zeros(len(orders))
    for fit, new in StratifiedKFold(5, shuffle=True, random_state=seed).split(X, y):
        p[new] = clone(build_pipeline(weight)).fit(X.iloc[fit], y[fit]).predict_proba(X.iloc[new])[:, 1]
    return p
