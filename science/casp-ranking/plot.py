"""Rebuild figure.png from the checked-in tables (NumPy and Matplotlib)."""

from pathlib import Path
import csv
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

here = Path(__file__).resolve().parent


def rows(file):
    with (here / "tables" / f"{file}.csv").open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def v(data, k):
    return np.array([float(r[k]) for r in data])


blue = "#095aa3"
teal = "#00857f"
red = "#c05425"
gray = "#59697b"
ink = "#182e45"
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


def compare(ax, x, y, ref, method, better=1):
    a = min(min(x), min(y))
    b = max(max(x), max(y))
    pad = (b - a) * 0.055
    lim = (a - pad, b + pad)
    ax.plot(lim, lim, "--", color="#8a9bad", lw=1.3)
    ax.set(xlim=lim, ylim=lim, xlabel=ref, ylabel=method)
    ax.grid(color="#e2e9ef", lw=0.8)
    ax.set_aspect("equal", adjustable="box")
    ax.xaxis.set_major_locator(MaxNLocator(5))
    ax.yaxis.set_major_locator(MaxNLocator(5))
    ax.scatter(
        x,
        y,
        s=34,
        alpha=0.8,
        c=np.where(
            (y - x) * better > 1e-9, blue, np.where(abs(y - x) < 1e-9, gray, red)
        ),
        edgecolors="white",
        linewidths=0.45,
    )


d = rows("both_detail")
axes = start(
    "Ranking penalties on shared CASP16 targets",
    "Twenty-one targets under the repository scoring convention   /   Lower penalties are better.",
    2,
)


def values(k):
    return v(
        sorted(
            [r for r in d if r["method"] == k and r["target"] != "T1226"],
            key=lambda r: r["target"],
        ),
        "penalty",
    )


for a, k, name in zip(
    axes, ["count", "team443"], ["Count-based penalty", "Team 443 penalty"]
):
    compare(a, values(k), values("independent"), name, "Independent vote penalty", -1)

plt.savefig(here / "figure.png", dpi=180, facecolor="white")
plt.close()
