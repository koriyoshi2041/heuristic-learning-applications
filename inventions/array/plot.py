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


heading(0.032, "A    Eight amplitude levels")
heading(0.425, "B    Response outside the main beam")
data = {r["method"]: r for r in read("nominal.csv")}
direction = np.linspace(0, 90, 7201)
plot = panel(0.515, 0.18, 0.454, 0.566)
threshold = float(data["continuous"]["peak_deg"])
plot.axvspan(0, threshold, color=ice, alpha=0.63)
plot.axvline(threshold, color=soft, ls=":", lw=1.15)
for i, (k, col, label) in enumerate(
    [("symmetric", rust, "Best symmetric"), ("free", teal, "Asymmetric optimum")]
):
    rec = data[k]
    v = np.asarray([int(a) for a in rec["weights"].split()])
    note(0.038, 0.814 - 0.36 * i, label, col, bold=True)
    note(0.386, 0.814 - 0.36 * i, f"{float(rec['peak_dB']):.2f} dB", col, align="right")
    a = panel(0.059, 0.534 - 0.36 * i, 0.319, 0.214)
    a.bar(range(1, 17), v, width=0.76, color=col)
    a.set(xlim=(0.35, 16.65), ylim=(0, 7.3), yticks=[0, 3, 7], xticks=[1, 4, 8, 12, 16])
    if i:
        a.set_xlabel("Element number")
    e = np.exp(1j * np.pi * np.outer(np.arange(16), np.sin(np.deg2rad(direction))))
    response = 20 * np.log10(np.maximum(1e-7, abs(v @ e) / v.sum()))
    plot.plot(direction, response, c=col, lw=1.65, ls="--" if not i else "-")
    plot.scatter(float(rec["peak_deg"]), float(rec["peak_dB"]), s=55, c=col, zorder=3, ec="white")
note(0.514, 0.829, "Stop region begins at 13.864°", soft)
plot.set(
    xlim=(0, 90),
    ylim=(-56, 1),
    xticks=[0, 15, 30, 45, 60, 75, 90],
    yticks=[-50, -40, -30, -20, -10, 0],
    xlabel="Angle from broadside (°)",
    ylabel="Normalized response (dB)",
)

fig.savefig(root / "figure.png", dpi=240)
