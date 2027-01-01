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


years = list(range(1859, 1980, 30))
a = start(
    "Thirty-year forecasts of past-tense usage",
    "Each point uses 50 years of prior data. Lower error means a closer estimate of future usage shares.",
)
for k, c, label, marker in [
    ("BwSmc", gray, "BwS Monte Carlo", "^"),
    ("GB", red, "Gradient boosting", "s"),
    ("rareGLM", blue, "Blended rule", "o"),
]:
    y = []
    for t in years:
        d = rows("w" + str(t))
        y.append(np.sqrt(np.mean((v(d, k) - v(d, "target")) ** 2)))
    a.plot(years, y, c=c, label=label, marker=marker, lw=2)
a.set(xticks=years, xlabel="Last year of input window", ylabel="RMSE of usage share")
a.legend(ncols=3, loc="lower left", bbox_to_anchor=(0, 1))
a.figure.subplots_adjust(top=0.67)

plt.savefig(here / "figure.png", dpi=180, facecolor="white")
plt.close()
