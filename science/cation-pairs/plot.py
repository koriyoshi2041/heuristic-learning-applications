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


d = rows("pair-cv")
a = start(
    "Separate and averaged ionic descriptors",
    "ROC curves for 918 double perovskites   /   Five folds grouped by 383 cation pairs.",
)
for k, label, c in [("Extra_mean", "Averaged", red), ("Extra_split", "Separate", blue)]:
    s = v(d, k)
    y = v(d, "y") > 0
    i = np.argsort(-s)
    t = np.r_[np.diff(s[i]) != 0, True]
    x = np.r_[0, np.cumsum(~y[i])[t] / sum(~y)]
    z = np.r_[0, np.cumsum(y[i])[t] / sum(y)]
    auc = np.sum(np.diff(x) * (z[1:] + z[:-1]) / 2)
    a.plot(x, z, c=c, lw=2.4, label=f"{label}   AUROC {auc:.4f}")
a.plot([0, 1], [0, 1], ls="--", c="#acbac5", lw=1.4)
a.legend(loc="lower right")
a.set(
    xlim=(0, 1),
    ylim=(0, 1.02),
    xlabel="False positive rate",
    ylabel="True positive rate",
)

plt.savefig(here / "figure.png", dpi=180, facecolor="white")
plt.close()
