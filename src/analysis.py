"""Turning early grocery orders into a weekly habit: what the data says a CRM team should do.

Data: Instacart Online Grocery Shopping Dataset 2017 (3.4M orders, 206k users).
Run:  python src/analysis.py data/
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
FRESH_DEPTS = {4, 16}  # produce, dairy eggs
TOP_PRODUCTS = 25
WEEKLY = 7             # median gap (days) from order 4 onward at or under this = weekly regular
Z_A, Z_B = 1.96, 0.84  # 5% two-sided, 80% power


def load(folder):
    f = Path(folder)
    orders = pd.read_csv(f / "orders.csv", dtype={"order_id": "int32", "user_id": "int32", "order_number": "int16",
                                                  "order_dow": "int8", "order_hour_of_day": "int8",
                                                  "days_since_prior_order": "float32"})
    items = pd.read_csv(f / "order_products__prior.csv",
                        dtype={"order_id": "int32", "product_id": "int32", "add_to_cart_order": "int16", "reordered": "int8"})
    products = pd.read_csv(f / "products.csv")
    items = items.merge(products[["product_id", "department_id"]], on="product_id")
    return orders.sort_values(["user_id", "order_number"]), items, products


def ci(p, n):
    se = np.sqrt(p * (1 - p) / n)
    return p - 1.96 * se, p + 1.96 * se


def user_table(orders, items):
    """One row per user: what their first three orders looked like, and how often they
    ordered from order 4 onward. Every user in this dataset has at least 4 orders."""
    later = orders[orders["order_number"] >= 4].groupby("user_id")["days_since_prior_order"].median()
    gaps = orders[orders["order_number"].isin([2, 3])].pivot(index="user_id", columns="order_number",
                                                              values="days_since_prior_order")
    early = items.merge(orders.loc[orders["order_number"] <= 3, ["order_id", "user_id", "order_number"]], on="order_id")
    first = early[early["order_number"] == 1]
    u = pd.DataFrame({
        "gap_1_to_2": gaps[2], "gap_2_to_3": gaps[3],
        "first_basket_items": first.groupby("user_id").size(),
        "first_basket_fresh_share": first["department_id"].isin(FRESH_DEPTS).groupby(first["user_id"]).mean(),
        "second_basket_repeat_share": early[early["order_number"] == 2].groupby("user_id")["reordered"].mean(),
        "later_median_gap": later,
        "orders": orders.groupby("user_id")["order_number"].max(),
    })
    u["weekly_regular"] = u["later_median_gap"] <= WEEKLY
    u["cadence"] = pd.cut(u["later_median_gap"], [-1, 7, 14, 29, 30],
                          labels=["Weekly (7 days or less)", "Every 1-2 weeks", "Every 2-4 weeks", "30+ days"])
    return u


def early_signals(u):
    specs = {
        "gap_1_to_2": ([-1, 3, 7, 14, 21, 29, 30], ["0-3 days", "4-7 days", "8-14 days", "15-21 days", "22-29 days", "30+ days"]),
        "first_basket_items": ([0, 4, 8, 12, 20, 1000], ["1-4", "5-8", "9-12", "13-20", "21+"]),
        "first_basket_fresh_share": ([-0.01, 0.2, 0.4, 0.6, 1], ["0-20%", "21-40%", "41-60%", "61-100%"]),
        "second_basket_repeat_share": ([-0.01, 0, 0.25, 0.5, 0.75, 1], ["0%", "1-25%", "26-50%", "51-75%", "76-100%"]),
    }
    rows = []
    for col, (bins, labels) in specs.items():
        g = u.groupby(pd.cut(u[col], bins, labels=labels), observed=True)["weekly_regular"].agg(["mean", "size"])
        for lab, r in g.iterrows():
            lo, hi = ci(r["mean"], r["size"])
            rows.append({"signal": col, "bucket": lab, "users": int(r["size"]), "weekly_pct": 100 * r["mean"],
                         "low_pct": 100 * lo, "high_pct": 100 * hi})
    t = pd.DataFrame(rows)
    spread = t.groupby("signal")["weekly_pct"].agg(lambda s: s.max() - s.min()).rename("spread_pts")
    return t, spread


def replenishment(orders, items, products):
    """For the most-bought products: days between a user's consecutive purchases, and
    whether the user's own history predicts the next one better than the product average."""
    o = orders[orders["eval_set"] == "prior"].copy()
    o["day"] = o.groupby("user_id")["days_since_prior_order"].cumsum().fillna(0)
    top = items["product_id"].value_counts().head(TOP_PRODUCTS).index
    x = (items[items["product_id"].isin(top)][["order_id", "product_id"]]
         .merge(o[["order_id", "user_id", "order_number", "day"]], on="order_id")
         .sort_values(["user_id", "product_id", "order_number"]))
    grp = x.groupby(["user_id", "product_id"])["day"]
    x["interval"] = x["day"] - grp.shift()
    x = x.dropna(subset=["interval"])
    g2 = x.groupby(["user_id", "product_id"])["interval"]
    x["prev1"], x["prev2"], x["prev3"] = g2.shift(1), g2.shift(2), g2.shift(3)
    q = x.groupby("product_id")["interval"].quantile([0.25, 0.5, 0.75]).unstack()
    q.columns = ["p25_days", "median_days", "p75_days"]
    q["repurchases"] = x.groupby("product_id").size()
    q = q.join(products.set_index("product_id")["product_name"]).reset_index().sort_values("median_days")
    y = x.dropna(subset=["prev3"]).copy()
    y["own"] = y[["prev1", "prev2", "prev3"]].median(axis=1)
    y["generic"] = y["product_id"].map(q.set_index("product_id")["median_days"])
    pred = pd.DataFrame([
        {"method": "Same timer for everyone (product median)",
         "mean_abs_error_days": (y["interval"] - y["generic"]).abs().mean(),
         "median_abs_error_days": (y["interval"] - y["generic"]).abs().median(),
         "within_3_days_pct": 100 * ((y["interval"] - y["generic"]).abs() <= 3).mean()},
        {"method": "Personal timer (median of the user's last three gaps)",
         "mean_abs_error_days": (y["interval"] - y["own"]).abs().mean(),
         "median_abs_error_days": (y["interval"] - y["own"]).abs().median(),
         "within_3_days_pct": 100 * ((y["interval"] - y["own"]).abs() <= 3).mean()},
    ])
    pred["repurchases_tested"] = len(y)
    capped = 100 * (x["interval"] >= 30).mean()
    return q, pred, capped


def order_timing(orders):
    t = pd.crosstab(orders["order_dow"], orders["order_hour_of_day"], normalize="all") * 100
    return t


def sample_size(p1, lift_pts):
    p2 = p1 + lift_pts / 100
    return int(np.ceil((Z_A + Z_B) ** 2 * (p1 * (1 - p1) + p2 * (1 - p2)) / (p2 - p1) ** 2))


def main(folder):
    OUT.mkdir(exist_ok=True)
    orders, items, products = load(folder)
    u = user_table(orders, items)
    sig, spread = early_signals(u)
    sig.to_csv(OUT / "early_signals.csv", index=False, float_format="%.3f")
    cad = u["cadence"].value_counts().sort_index().rename_axis("cadence").reset_index(name="users")
    cad["share_pct"] = 100 * cad["users"] / cad["users"].sum()
    cad.to_csv(OUT / "cadence_segments.csv", index=False, float_format="%.2f")
    rep, pred, capped = replenishment(orders, items, products)
    rep.to_csv(OUT / "replenishment_top_products.csv", index=False, float_format="%.1f")
    pred.to_csv(OUT / "personal_vs_generic_timer.csv", index=False, float_format="%.3f")
    timing = order_timing(orders)
    timing.to_csv(OUT / "order_timing_dow_hour.csv", float_format="%.4f")

    within7 = (u["gap_1_to_2"] <= 7).mean()
    tests = pd.DataFrame([{"metric": "Second order within 7 days", "baseline_pct": 100 * within7,
                           "lift_pts": l, "users_per_arm": sample_size(within7, l)} for l in [2, 3, 5]])
    tests.to_csv(OUT / "experiment_sizes.csv", index=False, float_format="%.2f")

    fast = u[u["gap_1_to_2"] <= 7]["weekly_regular"].mean()
    slow = u[u["gap_1_to_2"] >= 30]["weekly_regular"].mean()
    by_hour = orders["order_hour_of_day"].value_counts(normalize=True).sort_index() * 100
    by_dow = orders["order_dow"].value_counts(normalize=True).sort_index() * 100
    summary = {
        "users": int(len(u)), "orders": int(len(orders)), "prior_items": int(len(items)),
        "weekly_regular_pct": 100 * u["weekly_regular"].mean(),
        "second_order_within_7_pct": 100 * within7,
        "weekly_if_second_within_7_pct": 100 * fast,
        "weekly_if_second_30plus_pct": 100 * slow,
        "ratio_fast_vs_slow": fast / slow,
        "signal_spread_pts": spread.round(1).to_dict(),
        "intervals_at_30_cap_pct": capped,
        "orders_10am_to_4pm_pct": float(by_hour.loc[10:16].sum()),
        "orders_day0_day1_pct": float(by_dow.loc[[0, 1]].sum()),
        "busiest_hour": int(by_hour.idxmax()),
    }
    summary = {k: (round(v, 2) if isinstance(v, float) else v) for k, v in summary.items()}
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2))
    pd.set_option("display.width", 200)
    print(json.dumps(summary, indent=2))
    for t in [sig, cad, rep.head(8), pred, tests]:
        print(t.round(2).to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ROOT / "data")
