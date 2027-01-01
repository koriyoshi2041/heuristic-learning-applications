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


a = start(
    "Two candidate signatures, three geometric holdouts",
    "Fewer misses mean better coverage. Each model fits on the other volume groups.",
)
d = {r["split"]: r for r in rows("candidate_sets")}
for k, c, label, offset in [
    ("shortest", blue, "Short geodesics  (9,536)", 8),
    ("low_volume", teal, "Low volume  (7,087)", 8),
    ("high_volume", red, "High volume  (7,085)", -15),
]:
    y = [int(d[k][n + "_miss"]) for n in ("fit_slope", "two_terms", "four")]
    x = [1, 2, 3]
    a.plot(x, y, marker="o", c=c, label=label, ms=7)
    for ix, iy in zip(x, y):
        dy = (
            -17
            if (k, ix) in [("shortest", 3), ("low_volume", 2), ("high_volume", 1)]
            else 8
        )
        dx = 18 if k == "low_volume" and ix == 3 else 0
        a.annotate(
            str(iy),
            (ix, iy),
            xytext=(dx, dy),
            textcoords="offset points",
            color=c,
            ha="center",
            size=11,
        )
a.set(
    xticks=x,
    xticklabels=["Fitted slope", "Two terms", "Four terms"],
    ylabel="Missed signatures",
    ylim=(0, 145),
    xlim=(0.86, 3.14),
)
a.legend(loc="upper right")

plt.savefig(here / "figure.png", dpi=180, facecolor="white")
