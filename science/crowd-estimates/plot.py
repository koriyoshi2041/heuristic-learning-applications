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


def paired(ax, names, old, new, labels, measure, left=0.23):
    y = np.arange(len(names))[::-1]
    ax.figure.subplots_adjust(left=left, top=0.675)
    ax.grid(False)
    ax.grid(axis="x", color="#dfe7eb", lw=0.8)
    ax.hlines(y, old, new, lw=2.5, color="#afc0ce")
    ax.scatter(
        old,
        y,
        marker="s",
        s=68,
        c="white",
        edgecolors=red,
        linewidths=1.8,
        label=labels[0],
        zorder=4,
    )
    ax.scatter(new, y, s=44, c=blue, label=labels[1], zorder=5)
    ax.set_yticks(y, names)
    ax.set_xlabel(measure)
    ax.set_ylim(-0.55, len(names) - 0.45)
    ax.margins(x=0.08)
    ax.legend(loc="lower left", ncols=2, bbox_to_anchor=(-0.02, 1.005))


d = rows("test_predictions")
names = sorted(set(r["domain"] for r in d))


def error(k):
    return [
        np.mean(
            [
                abs(np.log(float(r[k]) / float(r["truth"])))
                for r in d
                if r["domain"] == name
            ]
        )
        for name in names
    ]


a = start(
    "Calibrating individual estimates",
    "Fifty held-out questions   /   Lower error indicates a closer estimate.",
)
paired(
    a,
    [x.title() for x in names],
    error("best5"),
    error("stable"),
    ["Median of top five", "Selective bias correction"],
    "Mean absolute log error",
)

plt.savefig(here / "figure.png", dpi=180, facecolor="white")
plt.close()
