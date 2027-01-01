"""Redraw the figure from the stored synthetic experiment."""

from pathlib import Path
import json
from collections import Counter

HERE = Path(__file__).resolve().parent
d = json.loads((HERE / "tables" / "records.json").read_text())
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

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
        "axes.labelpad": 8,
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
    "Recovering a lost operation in curriculum 12",
    "Exploratory intervention   /   Each stage has 24 tasks. The final test uses new inputs.",
)


def line(r, label, color, marker, ls):
    y = [t["n"] for t in r["trace"]] + [sum(x[-1] for x in r["hits"])]
    a.plot(range(1, 7), y, label=label, color=color, ls=ls, marker=marker, lw=2.4, ms=7)


line(d[0]["repairs"]["restore2"], "Restore before stage 2", blue, "s", "-")
line(d[0]["transfers"]["child"], "Transfer before stage 3", teal, "o", "--")
line(d[0]["transfers"]["altered"], "After the swap", red, "^", ":")
a.set(
    xticks=range(1, 7),
    xticklabels=["1", "2", "3", "4", "5", "Test"],
    ylim=(-1, 26),
    xlabel="Stage",
    ylabel="Tasks solved",
)
a.axvline(5.5, color=gray, ls="--", lw=0.9)
a.legend(loc="lower left", fontsize=11)

plt.savefig(HERE / "figure.png", dpi=180, facecolor="white")
