"""Compute weekly repricing, benchmark minima and changes across model generations."""
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent / "data"


def repricing():
    """Compare both components of the price pair on adjacent Mondays only."""
    data = pd.read_csv(DATA / "weekly.csv.gz", parse_dates=["week"])
    keys = ["host", "model_key"]
    prices = ["input_usd_per_m", "output_usd_per_m"]
    rows = []
    for rule, panel in data.groupby("rule"):
        for age in (6, 120):
            recent = panel[panel.staleness_days <= age]
            # Some identifiers have multiple posted names on the same Monday.
            weekly = recent.groupby(keys + ["week"], as_index=False)[prices].min()
            previous = weekly.groupby(keys).shift()
            adjacent = weekly.week.sub(previous.week).eq(pd.Timedelta(days=7))
            changed = weekly[prices].ne(previous[prices]).any(axis=1)
            n = int(adjacent.sum())
            count = int((adjacent & changed).sum())
            rows.append((rule, age, n, count, 100 * count / n))
    return pd.DataFrame(rows, columns=["rule", "days", "comparisons", "changes", "percent"])


def minima(cutoff=129.05):
    """Lowest price per million tokens, with three input tokens per output token."""
    offers = pd.read_csv(DATA / "offers.csv.gz")
    eligible = offers.loc[offers.eci >= cutoff].copy()
    eligible["price"] = (3 * eligible.pin + eligible.pout) / 4
    return eligible.groupby(["week", "channel"]).price.min().unstack()


def equal_price_pairs():
    pairs = pd.read_csv(DATA / "successions.csv")
    same = pairs[pairs.input_ratio == 1].copy()
    same["score_change"] = same.eci_new - same.eci_old
    return same[["old", "new", "score_change"]]


if __name__ == "__main__":
    print("Weekly repricing")
    print(repricing().round(2).to_string(index=False))
    series = minima().tracked.dropna()
    print("\nNew minimum prices at the May 2024 GPT-4o threshold (USD per million tokens)")
    print(series[series.ne(series.shift())].to_string())
    print("\nDecline factors by scenario (first price divided by last price)")
    scenarios = pd.read_csv(DATA / "endpoints.csv")
    scenarios["factor"] = (scenarios.first_price / scenarios.last_price).round(2)
    print(scenarios[["variant", "first_week", "last_week", "factor"]].to_string(index=False))
    print("\nSuccessors with the same input price")
    print(equal_price_pairs().round(2).to_string(index=False))
