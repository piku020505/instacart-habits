"""Static charts for the README and memo. Run after analysis.py."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

ROOT = Path(__file__).resolve().parents[1]
OUT, CH = ROOT / "outputs", ROOT / "charts"
INK, INK2, GRID, MUTED = "#191919", "#666666", "#e6e6e6", "#b8b8b8"
GREEN, AQUA = "#008a17", "#00b894"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": MUTED,
                     "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2})


def signals():
    s = pd.read_csv(OUT / "early_signals.csv")
    titles = {"gap_1_to_2": "Days from 1st to 2nd order", "first_basket_items": "Items in 1st basket",
              "first_basket_fresh_share": "Fresh share of 1st basket", "second_basket_repeat_share": "2nd basket repeats from 1st"}
    fig, axes = plt.subplots(1, 4, figsize=(12, 4.6), dpi=200, sharey=True,
                             gridspec_kw={"width_ratios": [6, 5, 4, 5]})
    for ax, (k, t) in zip(axes, titles.items()):
        d = s[s["signal"] == k]
        col = GREEN if k == "gap_1_to_2" else MUTED
        ax.bar(range(len(d)), d["weekly_pct"], color=col, width=0.7)
        for i, v in enumerate(d["weekly_pct"]):
            ax.text(i, v + 1.2, f"{v:.0f}", ha="center", fontsize=8.5, color=INK)
        ax.set_xticks(range(len(d)), d["bucket"], rotation=35, ha="right", fontsize=8.5)
        ax.set_title(t, fontsize=10, color=INK, loc="left")
        ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True); ax.tick_params(length=0)
        for sp in ["top", "right", "left"]:
            ax.spines[sp].set_visible(False)
    axes[0].set_ylabel("Became weekly regulars, %"); axes[0].set_ylim(0, 60)
    fig.suptitle("How fast the second order comes matters far more than what's in the first basket",
                 x=0.01, ha="left", fontsize=12.5, color=INK, weight="bold")
    fig.text(0.01, 0.905, "206,209 Instacart users. Weekly regular = median gap of 7 days or less from the 4th order on.",
             fontsize=9, color=INK2)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.savefig(CH / "1-early-signals.png")


def replenish():
    r = pd.read_csv(OUT / "replenishment_top_products.csv").sort_values("median_days", ascending=False)
    fig, ax = plt.subplots(figsize=(8, 7.5), dpi=200)
    y = np.arange(len(r))
    ax.hlines(y, r["p25_days"], r["p75_days"], color="#9fe3d3", lw=6)
    ax.scatter(r["median_days"], y, color=AQUA, s=40, zorder=3, edgecolor="white", linewidth=1.5)
    for i, (m, p75) in enumerate(zip(r["median_days"], r["p75_days"])):
        ax.text(p75 + 0.8, i, f"{m:.0f}d", va="center", fontsize=8.5, color=INK)
    ax.set_yticks(y, r["product_name"], fontsize=9)
    ax.set_xlim(0, 52); ax.set_xlabel("Days between a user's purchases of the same product")
    ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True); ax.tick_params(length=0)
    for sp in ["top", "right", "left"]:
        ax.spines[sp].set_visible(False)
    fig.suptitle("Bananas and milk come back about every 10 days, garlic every 25",
                 x=0.02, ha="left", fontsize=12.5, color=INK, weight="bold")
    ax.set_title("25 most-bought products. Dot: median. Bar: middle half of repurchases.",
                 loc="left", fontsize=8.5, color=INK2)
    fig.tight_layout()
    fig.savefig(CH / "2-replenishment.png")


def timing():
    t = pd.read_csv(OUT / "order_timing_dow_hour.csv", index_col=0)
    cmap = LinearSegmentedColormap.from_list("g", ["#f2fbf8", "#9fe3d3", "#00b894", "#00664f"])
    fig, ax = plt.subplots(figsize=(10, 3.6), dpi=200)
    im = ax.imshow(t.values, cmap=cmap, aspect="auto")
    ax.set_yticks(range(7), [f"Day {d}" for d in t.index]); ax.set_xticks(range(24), [str(h) for h in range(24)], fontsize=8)
    ax.set_xlabel("Hour of day")
    ax.set_xticks(np.arange(-.5, 24), minor=True); ax.set_yticks(np.arange(-.5, 7), minor=True)
    ax.grid(which="minor", color="white", lw=1.5); ax.tick_params(which="both", length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    cb = fig.colorbar(im, ax=ax, shrink=0.8, pad=0.01); cb.set_label("% of all orders", color=INK2); cb.outline.set_visible(False)
    fig.suptitle("Orders cluster from 10am to 4pm, and on days 0 and 1",
                 x=0.02, ha="left", fontsize=12.5, color=INK, weight="bold")
    ax.set_title("3.4M orders by weekday and hour. Instacart did not publish which weekday is day 0.", loc="left", fontsize=8.5, color=INK2)
    fig.tight_layout()
    fig.savefig(CH / "3-order-timing.png")


if __name__ == "__main__":
    CH.mkdir(exist_ok=True)
    signals(); replenish(); timing()
