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


d = rows("ablation_kepler")
a = start(
    "A narrow frequency band drives the Kepler ranking",
    "The same 570 curves include five positive labels. Shifted controls move the replaced bands by 40 bins.",
)
a.figure.subplots_adjust(left=0.31)
x = v(d, "ap")
y = np.arange(4)[::-1]
a.grid(False)
a.grid(axis="x", color="#dfe7eb", lw=0.8)
a.barh(y, x, height=0.48, color=[blue, red, teal, teal])
for i, z in zip(y, x):
    a.text(z + 0.014, i, f"{z:.4f}", va="center", fontsize=11)
a.set_yticks(
    y,
    [
        "Intact spectrum",
        "12 samples + harmonics",
        "Control +40 bins",
        "Control −40 bins",
    ],
)
a.set(xlabel="Average precision", xlim=(0, 1.07))

plt.savefig(here / "figure.png", dpi=180, facecolor="white")
plt.close()
