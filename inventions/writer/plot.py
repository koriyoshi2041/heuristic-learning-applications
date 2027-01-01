"""Plot this experiment from the saved designs and measurements."""

from pathlib import Path
import csv, json
import numpy as np
import matplotlib as mpl

mpl.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.patches import Circle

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


heading(0.032, "A    Roller-compensated cams for B")
heading(0.505, "B    Pen-down error across 26 letters")
cam = read("precise/B.csv")
ax = panel(0.02, 0.40, 0.46, 0.42, True)
for j, key in enumerate(("x_radius_mm", "y_radius_mm")):
    r = np.array([float(x[key]) for x in cam])
    theta = -np.deg2rad([float(x["angle_deg"]) for x in cam])
    xo = 230 * j
    color = [blue, teal][j]
    ax.fill(xo + r * np.cos(theta), r * np.sin(theta), ec=color, fc=[ice, aqua][j], lw=1.7)
    ax.add_patch(Circle((xo, 0), 90, fill=False, ec=color, ls="--", lw=0.85))
    ax.add_patch(Circle((xo, 0), 7, fc="white", ec=ink, lw=1.1))
    ax.text(xo, 34, ["X", "Y"][j], color=color, weight="bold", ha="center", fontsize=14)
    ax.plot([xo, xo + r[0]], [0, 0], color=color, lw=1.5)
ax.set(xlim=(-120, 350), ylim=(-122, 120))
note(0.25, 0.338, "1,440 radius samples per cam", soft, align="center")
from machine import contact

radii = np.array([[float(t[k]) for k in ("x_radius_mm", "y_radius_mm")] for t in cam])
pts = contact(radii)
ax = panel(0.065, 0.044, 0.14, 0.246, True)
ax.plot(*pts.T, lw=2, c=teal)
note(0.208, 0.214, "Simulated pen trace", teal, bold=True)
note(0.208, 0.133, "40 mm letter, 4 mm roller", soft)
ax = panel(0.575, 0.174, 0.39, 0.624)
rows = read("isolate.csv")
modes = ["000", "011", "111", "101"]
labels = ["Radius only", "Envelope + smoothing", "Add corner slowdown", "Keep sharp corners"]
for j, (key, label, col) in enumerate(zip(modes, labels, [rust, soft, blue, teal])):
    values = [
        1000 * float(r["rms"]) for r in rows if r["slow"] + r["smoothing"] + r["envelope"] == key
    ]
    mean = np.mean(values)
    ax.plot([0.2, mean], [3 - j] * 2, c=col, lw=3, solid_capstyle="round")
    ax.scatter(mean, 3 - j, s=55, fc=col, ec="white", lw=0.8, zorder=3)
    ax.text(0.2, 3 - j + 0.21, label, color=col, weight="bold")
    ax.text(mean * 1.22, 3 - j, f"{mean:.2f}", color=col, va="center")
ax.set(
    xscale="log",
    xlim=(0.2, 400),
    ylim=(-0.33, 3.78),
    yticks=[],
    xticks=[0.2, 1, 10, 100],
    xticklabels=["0.2", "1", "10", "100"],
    xlabel="Mean RMS error (µm, log scale)",
)
ax.spines["left"].set_visible(False)
ax.minorticks_off()

fig.savefig(root / "figure.png", dpi=240)
