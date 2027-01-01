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
    "One harmless swap can change the next generation",
    "25 of 333 swaps changed test outcomes. Each trial starts from an original first-stage solution.",
)
s = sorted(t["after"] - t["before"] for r in d for t in r["swaps"] if t["flip"])
x = np.arange(1, len(s) + 1)
c = [blue if v > 0 else red for v in s]
a.axhline(0, color=gray, lw=1)
a.vlines(x, 0, s, color=c, lw=2.6)
a.scatter(x, s, c=c, s=45)
a.set(
    ylabel="Change in tasks solved out of 24",
    xlabel="Swaps with an effect, ordered by score change",
    ylim=(-26, 25),
    xticks=[1, 5, 10, 15, 20, 25],
)

plt.savefig(HERE / "figure.png", dpi=180, facecolor="white")
