"""Plot this experiment from the saved designs and measurements."""

from pathlib import Path
import csv, json
import numpy as np
import matplotlib as mpl

mpl.use("Agg")
from matplotlib import pyplot as plt

root = Path(__file__).resolve().parent


def read(path):
    with (root / path).open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def load(path):
    return json.loads((root / path).read_text(encoding="utf-8"))


ink = "#142F41"
blue = "#196390"
teal = "#006C62"
rust = "#BE4B1D"
soft = "#526E80"
pale = "#D7E1E7"
ice = "#E1EEF5"
aqua = "#CBE7E1"
clay = "#F9E3D6"
mpl.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
        "font.size": 11.4,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.linewidth": 0.8,
        "axes.labelpad": 6,
        "xtick.major.size": 3,
        "ytick.major.size": 3,
        "text.color": ink,
        "axes.edgecolor": ink,
        "axes.labelcolor": ink,
        "xtick.color": ink,
        "ytick.color": ink,
        "legend.frameon": False,
        "path.simplify": False,
    }
)
fig = plt.figure(figsize=(10, 4.75), facecolor="white")


def note(x, y, text, col=ink, size=11.7, bold=False, align="left"):
    fig.text(
        x,
        y,
        text,
        color=col,
        weight="bold" if bold else "normal",
        va="center",
        ha=align,
        fontsize=size,
    )


def panel(x, y, w, h, diagram=False):
    ax = fig.add_axes([x, y, w, h])
    if diagram:
        ax.set_aspect("equal")
        ax.axis("off")
    else:
        ax.set_axisbelow(True)
        ax.grid(axis="y", ls=(0, (2, 2)), color=pale, lw=0.75)
    return ax


def heading(x, name):
    note(x, 0.935, name, size=13.4, bold=True)


heading(0.032, "A    Torque at lock release")
heading(0.517, "B    Reverse torque under misalignment")
a = panel(0.1, 0.204, 0.36, 0.558)
cycle = [r for r in read("cycle.csv") if float(r["theta_deg"]) <= 9]
for key, col, label, ls, y in [
    ("nominal_Nm", rust, "Unassisted", "--", 4.61),
    ("design_Nm", teal, "Spring cam", "-", 2.27),
]:
    x = [float(r["theta_deg"]) for r in cycle]
    z = [float(r[key]) for r in cycle]
    a.plot(x, z, c=col, ls=ls, lw=2.2)
    a.text(
        6.27 if key == "nominal_Nm" else 4.35,
        y,
        label,
        c=col,
        ha="center",
        weight="bold",
        fontsize=10.7,
    )
a.set(
    xlim=(0, 9),
    ylim=(0, 5.25),
    xticks=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
    xlabel="Main shaft angle (°)",
    ylabel="Main shaft torque (N·m)",
)
b = panel(0.605, 0.204, 0.361, 0.558)
trials = read("fresh.csv")
for preload, col in [(60, rust), (28, teal)]:
    z = np.sort([float(r["min_Nm"]) for r in trials if int(r["preload_N"]) == preload])
    assert len(z) == 1024
    b.plot(z, np.arange(1, len(z) + 1) / len(z) * 100, lw=2.2, c=col)
    b.text(
        -0.8,
        85 if preload == 60 else 70,
        f"{preload} N    {sum(z < 0)} reversals",
        c=col,
        weight="bold",
        fontsize=10.9,
    )
b.axvspan(-0.9, 0, color=clay, zorder=-1, alpha=0.44)
b.axvline(0, c=soft, lw=1, ls=":")
b.set(
    xlim=(-0.9, 1),
    ylim=(0, 105),
    xticks=[-0.8, -0.4, 0, 0.4, 0.8],
    xlabel="Minimum torque (N·m)",
    ylabel="Cumulative share (%)",
)
note(0.099, 0.835, "Nominal model, 60 N preload", soft)
note(0.605, 0.835, "1,024 paired load and offset trials", soft)

fig.savefig(root / "figure.png", dpi=240)
