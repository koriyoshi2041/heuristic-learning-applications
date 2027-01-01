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


heading(0.029, "A    A late carry at row 144")
heading(0.531, "B    Shared carry shaft")
trace = [r for r in read("traces.csv") if r["case"] == "table"]
for step in [1, 2]:
    part = [r for r in trace if int(r["turn"]) == step]
    height = 0.82 - 0.355 * (step - 1)
    note(0.038, height, f"Pass {step}", bold=True)
    note(
        0.47,
        height,
        f"{int(part[-1]['digits31']):,}",
        rust if step == 1 else teal,
        bold=True,
        align="right",
    )
    for row in range(2):
        key = ["lower", "upper"][row]
        y = height - 0.097 - 0.091 * row
        note(0.038, y, ["C1–15", "C16–30"][row], soft, 10.2)
        for j, r in enumerate([r for r in part if r["event"] == "poll"]):
            x = 0.132 + j * 0.0235
            pending = step == 1 and row and j == 0
            carried = r[key] == "carry"
            col = rust if pending else (blue if step == 1 else teal) if carried else pale
            fig.add_artist(
                Circle(
                    (x * 10, y * 4.75),
                    0.064,
                    transform=fig.dpi_scale_trans,
                    fc="white" if pending else col,
                    ec=col,
                    lw=1.5,
                )
            )
    note(
        0.038,
        height - 0.266,
        "C15 triggers C16 after its slot." if step == 1 else "C16 carries into the next digit.",
        rust if step == 1 else teal,
        10.8,
    )
a = panel(0.615, 0.181, 0.349, 0.56)
data = read("table.csv")
x = np.arange(len(data) + 1) / 1000
delta = [2 + bool(int(r["even_mask"])) + bool(int(r["odd_mask"])) for r in data]
for y, name, col, sty in [
    (x * 4, "Two passes", rust, "--"),
    (np.r_[0, np.cumsum(delta)] / 1000, "C16 latch", teal, "-"),
]:
    a.plot(x, y, color=col, lw=2, ls=sty)
    a.text(x[-1], y[-1] + 2, f"{int(y[-1] * 1000):,}", ha="right", color=col, weight="bold")
note(0.615, 0.83, "Two passes", rust, bold=True)
note(0.817, 0.83, "C16 latch", teal, bold=True)
a.set(
    xlim=(0, 10.2),
    ylim=(0, 46),
    xlabel="Polynomial rows (thousands)",
    ylabel="Shaft turns (thousands)",
)
note(
    0.04, 0.063, "Filled dots indicate carries. The open circle marks a pending carry.", soft, 10.4
)

fig.savefig(root / "figure.png", dpi=240)
