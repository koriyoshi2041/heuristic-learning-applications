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
    "Reproducing the published verb fits",
    "315 verb–resolution pairs   /   Both effective sizes and the selection coefficient must agree.",
)
d = rows("mesh-full") + rows("mesh40-full")
names = ["COHA10", "COHA20", "COHA40", "DATAGB5", "DATAGB10", "DATAGB20", "DATAGB40"]


def rates(k):
    g = [[r for r in d if r["source"] == f and r["mesh"] == k] for f in names]
    return np.array(
        [
            100
            * mean(
                r["both_n_1pct"] == "True" and r["s_within_0005"] == "True" for r in t
            )
            for t in g
        ]
    )


x = rates("default")
y = rates("coarse")
p = np.arange(len(x))[::-1]
a.figure.subplots_adjust(left=0.245, top=0.67)
a.grid(False)
a.grid(axis="x", color="#dfe7eb")
a.hlines(p, x, y, lw=2.3, color="#a2b9ca")
a.scatter(
    x,
    p,
    edgecolors=red,
    facecolors="white",
    linewidths=1.8,
    s=64,
    marker="s",
    label="Width 0.0001",
)
a.scatter(y, p, c=blue, s=45, label="Width 0.001")
a.set_yticks(
    p,
    [
        s.replace("COHA", "COHA  ·  ").replace("DATAGB", "Books  ·  ") + " years"
        for s in names
    ],
)
a.set(
    xlim=(0, 104), ylim=(-0.55, 6.55), xlabel="Rows matching all three parameters (%)"
)
a.legend(ncols=2, loc="lower left", bbox_to_anchor=(-0.02, 1))

plt.savefig(here / "figure.png", dpi=180, facecolor="white")
