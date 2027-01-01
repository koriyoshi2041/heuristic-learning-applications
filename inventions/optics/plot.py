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


from lens import bundle, score

heading(0.028, "A    Ray intercepts at 1.3°")
heading(0.494, "B    Spot radius across the field")
lenses = load("lenses.json")
rows = [r for r in read("fields.csv") if r["case"] == "fresh"]
a = panel(0.572, 0.179, 0.395, 0.55)
for j, (key, col, label) in enumerate([("catalog", rust, "Catalog"), ("rounded", teal, "Revised")]):
    item = lenses[key]
    c = 1 / np.array(item["radii"])
    B = bundle(tuple(item["glass"]), tuple(np.arange(445, 700, 20)), (1.3,), 8, 16)
    _, x, y = score(c, item["t"], B, item["plane"], True, True)
    rms = np.sqrt(np.sum((x * x + y * y) * B[-1]))
    ax = panel(0.017 + 0.23 * j, 0.229, 0.223, 0.54, True)
    for u, v in zip(x[0], y[0]):
        ax.scatter(np.r_[u, u], np.r_[v, -v], s=1.8, fc=col, ec="none", alpha=0.6)
    ax.add_patch(Circle((0, 0), rms, fill=False, ec=ink, lw=1.2, ls=(0, (2, 2))))
    ax.plot([5, 10], [-12, -12], color=ink, lw=1.4)
    ax.text(7.5, -14, "5 µm", ha="center", va="top", fontsize=10)
    ax.set(xlim=(-17, 17), ylim=(-19, 18))
    note(0.127 + 0.23 * j, 0.772, label, col, bold=True, align="center")
    note(0.127 + 0.23 * j, 0.219, f"RMS  {rms:.2f} µm", col, align="center")
    angles = sorted(set(float(r["angle_deg"]) for r in rows))
    vals = [
        np.sqrt(
            np.mean(
                [
                    float(r["rms_to_joint_centroid_um"]) ** 2
                    for r in rows
                    if float(r["angle_deg"]) == ang and r["design"] == key
                ]
            )
        )
        for ang in angles
    ]
    a.plot(angles, vals, c=col, lw=1.9, marker="o", ms=5, ls="--" if not j else "-")
    note(
        0.54 + j * 0.221,
        0.825,
        f"{label}   {np.sqrt(np.mean(np.square(vals))):.3f} µm",
        col,
        11.2,
        bold=True,
    )
a.set(
    xlim=(0, 2),
    ylim=(0, None),
    xticks=[0, 0.5, 1, 1.5, 2],
    xlabel="Field angle (°)",
    ylabel="RMS spot radius (µm)",
)
note(0.24, 0.085, "13 wavelengths from 445 to 685 nm", soft, align="center")

fig.savefig(root / "figure.png", dpi=240)
