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


heading(0.026, "A    Reinforced bridge deck")
note(0.965, 0.935, "1,382 filled cells on a 144 × 24 grid", soft, align="right")
firm = np.loadtxt(root / "layouts/firm.csv", delimiter=",")
guard = np.loadtxt(root / "layouts/guarded.csv", delimiter=",")
ax = panel(0.025, 0.55, 0.95, 0.33, True)
mask = np.zeros(firm.shape, dtype=int)
mask[(firm == 1) & (guard == 1)] = 1
mask[firm > guard] = 2
mask[firm < guard] = 3
ax.imshow(
    mask,
    cmap=mpl.colors.ListedColormap(["white", ink, "#0CA68D", "#E87D43"]),
    interpolation="nearest",
    vmin=0,
    vmax=3,
)
note(0.3, 0.528, "Retained", ink, 10.5, bold=True)
note(0.455, 0.528, "Added", teal, 10.5, bold=True)
note(0.59, 0.528, "Removed", rust, 10.5, bold=True)
a = panel(0.087, 0.126, 0.53, 0.289)
data = read("check/fine_positions.csv")
summary = read("check/fine_summary.csv")
for j, (name, col, label) in enumerate(
    [("guarded", rust, "End posts"), ("firm", teal, "Reinforced")]
):
    vals = [r for r in data if r["refine"] == "4" and r["layout"] == name and r["load"] == "pad"]
    x, z = np.array([[float(r["x"]), float(r["compliance"])] for r in vals]).T
    a.plot(x, z, c=col, lw=1.8, ls="--" if not j else "-")
    note(0.667, 0.315 - j * 0.095, label, col, 10.6, True)
    for i, loadtype in enumerate(["pad", "axles"]):
        v = next(
            float(r["continuous_peak"])
            for r in summary
            if r["refine"] == "4" and r["layout"] == name and r["load"] == loadtype
        )
        note(0.886 + i * 0.086, 0.315 - j * 0.095, f"{v:.2f}", col, 10.8, True, "right")
note(0.034, 0.461, "B    Moving pad, fourfold mesh refinement", bold=True, size=12.5)
a.set(
    xlim=(0, 144),
    xticks=[0, 24, 48, 72, 96, 120, 144],
    xlabel="Pad position (original cells)",
    ylabel="Compliance",
)
note(0.666, 0.461, "C    Continuous peaks", bold=True, size=12.5)
note(0.886, 0.394, "Pad", soft, 10.4, False, "right")
note(0.972, 0.394, "Axles", soft, 10.4, False, "right")
note(0.665, 0.118, "Lower values indicate a stiffer bridge.", soft, 10.4)

fig.savefig(root / "figure.png", dpi=240)
