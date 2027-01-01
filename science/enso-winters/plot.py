"""Regenerate the figure from the released tables."""

import csv, math
from statistics import mean
from pathlib import Path

here = Path(__file__).resolve().parent


def rows(k):
    with (here / "tables" / (str(k) + ".csv")).open(
        encoding="utf-8-sig", newline=""
    ) as f:
        return list(csv.DictReader(f))


import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ink = "#182e45"
blue = "#095aa3"
red = "#c05425"
gray = "#59697b"
teal = "#00857f"
plt.rcParams.update(
    {
        "font.size": 12,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#91a0ac",
        "axes.labelcolor": ink,
        "text.color": ink,
        "axes.labelpad": 9,
        "xtick.color": gray,
        "ytick.color": gray,
        "xtick.labelsize": 11,
        "ytick.labelsize": 11,
        "lines.linewidth": 2.3,
        "legend.frameon": False,
        "legend.fontsize": 11,
        "axes.axisbelow": True,
        "axes.titleweight": "bold",
        "axes.titlepad": 10,
    }
)


def start(title, subtitle, n=1):
    fig, axes = plt.subplots(1, n, figsize=(10, 5.9))
    fig.subplots_adjust(left=0.115, right=0.96, bottom=0.16, top=0.74, wspace=0.32)
    fig.text(0.07, 0.89, title, color=ink, size=19, weight="bold")
    fig.text(0.07, 0.815, subtitle, color=gray, size=12)
    for a in np.atleast_1d(axes):
        a.grid(axis="y", color="#dfe7eb", lw=0.8)
        a.tick_params(length=3)
    return axes


axes = start(
    "When the Indian Ocean correction helps",
    "Eight July forecasts per season   /   Niño 3.4 anomalies verified against ERSSTv6.",
    2,
)
d = rows("new_winters")
years = [int(r["year"]) for r in d]
for k, c, l in [
    ("y", ink, "Observed"),
    ("bare", red, "Base"),
    ("ind", blue, "Corrected"),
]:
    axes[0].plot(
        years, [float(r[k]) for r in d], color=c, label=l, marker="o", ms=4, lw=1.9
    )
axes[0].axhline(0, c=gray, lw=0.7)
axes[0].set(
    xlabel="December year",
    ylabel="Winter anomaly (°C)",
    xticks=[2018, 2020, 2022, 2024],
)
axes[0].legend(
    ncols=3,
    loc="lower left",
    bbox_to_anchor=(-0.04, 1),
    fontsize=10,
    handlelength=1.4,
    columnspacing=1,
)
x = np.arange(4)
for k, c, dx, label in [("bare", red, -0.18, "Base"), ("ind", blue, 0.18, "Corrected")]:
    vals = [
        float(r["corr"])
        for f in ["new_scores", "adjacent_metrics"]
        for r in rows(f)
        if r["method"] == k
    ]
    axes[1].bar(x + dx, vals, width=0.34, color=c, label=label)
axes[1].set(
    xticks=x,
    xticklabels=["DJF", "JFM", "FMA", "MAM"],
    xlabel="Three-month target season",
    ylabel="Pearson correlation",
    ylim=(0, 0.9),
)
axes[1].legend(ncols=2, loc="lower left", bbox_to_anchor=(-0.04, 1), fontsize=10)

plt.savefig(here / "figure.png", dpi=180, facecolor="white")
