"""Plot this experiment from the saved designs and measurements."""

from pathlib import Path
import csv, json
import numpy as np
import matplotlib as mpl

mpl.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.patches import Circle, Polygon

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


from walk import original, mechanism

heading(0.034, "A    Jansen leg at stance")
heading(0.426, "B    Horizontal foot drift")
rows = read("curves.csv")
ax = panel(0.034, 0.139, 0.348, 0.696, True)
a = panel(0.51, 0.181, 0.45, 0.565)
for stage, label, col in [(0, "Uniform drive", rust), (2, "Two radial slots", teal)]:
    t, theta, x, y, error = np.array(
        [
            [float(q[k]) for k in ("input", "crank", "x", "y", "error")]
            for q in rows
            if int(q["stages"]) == stage
        ]
    ).T
    mask = (290 <= t) & (t <= 440)
    a.plot(t[mask] - 290, -error[mask], lw=2.2, color=col, ls="--" if not stage else "-")
    note(
        0.505 + stage * 0.118,
        0.832,
        f"{label}   {np.ptp(error[mask]):.3f} mm",
        col,
        10.9,
        bold=True,
    )
a.set(
    xlim=(0, 150),
    ylim=(-0.41, 3.23),
    xticks=[0, 30, 60, 90, 120, 150],
    xlabel="Input angle from stance onset (°)",
    ylabel="Foot shift (mm)",
)
pts = mechanism(original, theta[t == 310])[0][:, 0]
q = np.c_[-pts.real, pts.imag]
for seg in ([1, 3, 5], [4, 6, 7]):
    ax.add_patch(Polygon(q[seg], fc=ice, ec="none"))
ax.add_patch(Circle(q[0], 15, ec=soft, fc="none", ls=":", lw=1))
for i, j in [
    (0, 1),
    (2, 3),
    (2, 4),
    (1, 3),
    (1, 4),
    (1, 5),
    (3, 5),
    (5, 6),
    (4, 6),
    (6, 7),
    (4, 7),
    (0, 2),
]:
    ax.plot(*q[[i, j]].T, c="white", lw=5)
    ax.plot(*q[[i, j]].T, c=ink if i == 0 else blue, lw=3.1)
ax.scatter(*q.T, fc="white", ec=ink, s=48, zorder=5)
ax.scatter(*q[:2].T, fc=ink, ec="white", s=64, zorder=6)
ax.plot(-x, y, c=soft, ls=":", lw=1.4)
ax.plot(-x[mask], y[mask], c=teal, lw=2.6)
ax.scatter(*q[-1], fc=teal, ec="white", s=65, zorder=7)
ax.set(xlim=(-29, 105), ylim=(-102, 42))
note(0.205, 0.081, "56.13 mm stride, 15 mm crank", teal, align="center")

fig.savefig(root / "figure.png", dpi=240)
