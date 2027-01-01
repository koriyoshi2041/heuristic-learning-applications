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
    "Which fragments enter the next generation?",
    "576 synthetic tasks across 24 curricula   /   The library holds at most five new fragments per stage.",
)
for k, label, c, m, ls in [
    ("original", "Original", gray, "o", "--"),
    ("early", "Move earlier", teal, "^", "-."),
    ("late", "Move later", red, "s", ":"),
    ("merged", "Pool rewrites", blue, "o", "-"),
]:
    y = np.array([r["results"][k]["queries"] for r in d]).sum(axis=(0, 1))
    a.plot(
        range(1, 5), y, marker=m, ms=7, lw=2, ls=ls, c=c, label=f"{label}  ({y[-1]})"
    )
a.set(xticks=range(1, 5), xlabel="Answers requested", ylabel="Tasks solved out of 576")
a.legend(loc="upper left", bbox_to_anchor=(1.02, 0.97))
a.figure.subplots_adjust(right=0.70)

plt.savefig(HERE / "figure.png", dpi=180, facecolor="white")
