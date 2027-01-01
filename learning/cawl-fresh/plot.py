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


a, b = start(
    "Testing equivalent rewrites on new curricula",
    "48 paired curricula   /   24 tasks each   /   Pooling rewrites solved 123 more tasks in total.",
    2,
)
keys = ["merged", "random", "early", "original", "late"]
names = ["Pooled", "Random", "Early", "Original", "Late"]
counts = [sum(sum(r["results"][k]["scores"]) for r in d) for k in keys]
a.grid(False)
a.grid(axis="x", color="#dfe7eb")
a.barh(range(5), counts, color=[blue, gray, gray, red, gray], height=0.58)
a.set_yticks(range(5), names)
a.invert_yaxis()
a.set(xlabel="Tasks solved out of 1,152", xlim=(0, 860))
for y, n in enumerate(counts):
    a.text(n + 12, y, str(n), va="center", fontsize=10)
g = np.array(
    [
        sum(r["results"]["merged"]["scores"]) - sum(r["results"]["original"]["scores"])
        for r in d
    ]
)
x = np.arange(len(g))
b.axhline(0, color=gray, lw=0.8)
b.vlines(x, 0, g, color=np.where(g > 0, blue, red), lw=2)
b.scatter(
    x, g, c=np.where(g > 0, blue, np.where(g < 0, red, "#93a5b3")), s=22, zorder=4
)
b.set(ylim=(-25, 25), xlabel="Curriculum ID", ylabel="Pooled minus original (tasks)")

plt.savefig(HERE / "figure.png", dpi=180, facecolor="white")
