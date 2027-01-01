"""Plot this experiment from the saved designs and measurements."""

from pathlib import Path
import csv, json
import matplotlib as mpl

mpl.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.patches import Rectangle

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


heading(0.032, "A    SawNest B01")
heading(0.523, "B    Reordered guillotine cuts")
plans = [load("sources/layout.json")["B01"][0], load("plans.json")["B01"]["plans"][0]]
labels = {
    "Cabinet side": "Side",
    "Top stretcher": "Stretcher",
    "Adjustable shelf": "Shelf",
    "Bottom": "Bottom",
}
for j, (plan, col) in enumerate(zip(plans, [rust, teal])):
    ax = panel(0.023 + 0.49 * j, 0.225, 0.464, 0.532, True)
    ax.set(xlim=(-0.8, 96.8), ylim=(48.8, -0.8))
    ax.add_patch(Rectangle((0, 0), 96, 48, fc="white", ec=ink, lw=1.25))
    for item in plan["parts"]:
        x, y, w, h = [item[k] for k in ("y", "x", "height", "width")]
        tag = labels[item["label"]]
        ax.add_patch(
            Rectangle(
                (x, y), w, h, fc=ice if tag in ("Side", "Shelf") else "#C6DCE9", ec=blue, lw=0.86
            )
        )
        ax.text(
            x + w / 2,
            y + h / 2,
            tag,
            ha="center",
            va="center",
            color=ink,
            fontsize=9.9 if tag == "Stretcher" else 11,
            rotation=90 if w < 10 else 0,
        )
    largest = max(plan["free"], key=lambda r: r[2] * r[3])
    for part in plan["free"]:
        y, x, h, w = part
        main = part == largest
        ax.add_patch(
            Rectangle(
                (x, y),
                w,
                h,
                fc=[clay, aqua][j] if main else "#E9EDF0",
                ec=col if main else pale,
                lw=1.1 if main else 0.5,
            )
        )
        if main:
            ax.text(
                x + w / 2,
                y + h / 2 - 0.2,
                f"{w * h:.1f} in²",
                ha="center",
                va="center",
                weight="bold",
                color=col,
            )
            if j:
                assert w >= 30 and h >= 18
                ax.add_patch(
                    Rectangle(
                        (x + (w - 30) / 2, y + (h - 18) / 2),
                        30,
                        18,
                        fc="none",
                        ec=teal,
                        lw=1,
                        ls="--",
                    )
                )
    count = len(plan["cuts"])
    note(
        0.032 + j * 0.49,
        0.819,
        f"{count} cuts   ·   Largest offcut {largest[2] * largest[3]:.1f} in²",
        col,
        bold=True,
    )
    note(0.255 + 0.49 * j, 0.176, f"{largest[2]:.3f} × {largest[3]:.3f} in", col, align="center")
note(
    0.5,
    0.064,
    "Seven parts on a 48 × 96 in sheet    •    1/8 in kerf    •    Dashed outline shows an 18 × 30 in door",
    soft,
    align="center",
)

fig.savefig(root / "figure.png", dpi=240)
