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


heading(0.031, "A    Symmetric Hoeken linkage")
heading(0.453, "B    Departure from a straight line")
data = read("trajectory.csv")
dim = next(r for r in read("dimensions.csv") if r["work_deg"] == "120" and r["design"] == "formula")
ax = panel(0.015, 0.159, 0.395, 0.67, True)
for angle in [120, 240, 180]:
    q = next(r for r in data if r["design"] == "formula" and float(r["angle_deg"]) == angle)
    O = np.zeros(2)
    D = np.array([float(dim["OD_mm"]), 0])
    P = np.array([float(q["x_mm"]), float(q["y_mm"])])
    A = float(dim["OA_mm"]) * np.array([np.cos(np.deg2rad(angle)), np.sin(np.deg2rad(angle))])
    B = (A + P) / 2
    for left, right, col in [(O, D, ink), (D, B, blue), (A, P, teal), (O, A, rust)]:
        ax.plot(
            *np.array([left, right]).T,
            lw=3.2 if angle == 180 else 1.4,
            c=col if angle == 180 else pale,
        )
    ax.scatter(
        *np.stack([O, D, A, B, P]).T, s=40, fc="white", ec=ink if angle == 180 else soft, zorder=5
    )
ax.plot([P[0] - 50, P[0] + 50], [P[1]] * 2, c=teal, ls="--", lw=1.5)
ax.text(P[0], P[1] + 13, "Pen path", color=teal, ha="center", weight="bold")
ax.set(xlim=(-58, 153), ylim=(-48, 215))
note(0.206, 0.085, "100 mm stroke over 120°", soft, align="center")
a = panel(0.53, 0.185, 0.43, 0.546)
for i, (name, col, label) in enumerate(
    [("Norton", rust, "Norton"), ("formula", teal, "Equal ripple")]
):
    x, y = np.array([[float(r["x_mm"]), float(r["y_mm"])] for r in data if r["design"] == name]).T
    z = 1000 * (y - y[len(y) // 2])
    a.plot(x.max() - x, z, color=col, ls="--" if not i else "-", lw=1.9)
    note(0.515 + i * 0.227, 0.824, f"{label}   {np.ptp(z):.3f} µm", col, bold=True, size=10.7)
a.set(
    xlim=(0, 100),
    ylim=(-3, 10),
    xticks=[0, 25, 50, 75, 100],
    yticks=[-2, 0, 2, 4, 6, 8, 10],
    xlabel="Distance along stroke (mm)",
    ylabel="Height from midpoint (µm)",
)

fig.savefig(root / "figure.png", dpi=240)
