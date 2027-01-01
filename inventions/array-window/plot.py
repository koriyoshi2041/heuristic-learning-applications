"""Plot this experiment from the saved designs and measurements."""

from pathlib import Path
import csv
import numpy as np
import matplotlib as mpl

mpl.use("Agg")
from matplotlib import pyplot as plt

root = Path(__file__).resolve().parent


def read(path):
    with (root / path).open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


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
fig = plt.figure(figsize=(10.4, 6.4), facecolor="white")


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


heading(0.036, "A    Amplitudes and nominal peak")
heading(0.526, "B    Paired trials with channel errors")
note(0.041, 0.869, "Best mirror", rust, bold=True)
note(0.232, 0.869, "Asymmetric", teal, bold=True)
note(0.529, 0.869, "Amplitude SD 2%    ·    Phase SD 2°", soft)
nominal = read("nominal.csv")
paired = read("paired.csv")
for j, threshold in enumerate([0.96, 0.90]):
    y = 0.545 - 0.382 * j
    base, alt = [r for r in nominal if float(r["X_min"]) == threshold]
    edges = [
        np.rad2deg(np.arcsin(2 * np.arccos(float(base[col])) / np.pi))
        for col in ("X_max", "X_min")
    ]
    note(
        0.04,
        y + 0.249,
        f"Sector edge   {edges[0]:.3f}° to {edges[1]:.3f}°",
        size=11.8,
        bold=True,
    )
    ax = panel(0.088, y, 0.364, 0.188)
    for i, (rec, col) in enumerate([(base, rust), (alt, teal)]):
        v = np.asarray(list(map(int, rec["weights"])))
        ax.bar(
            np.arange(1, 17) + (-0.205 if not i else 0.205), v, width=0.36, color=col
        )
        note(
            0.294 + 0.096 * i,
            y + 0.248,
            f"{float(rec['peak_dB']):.2f}",
            col,
            11.7,
            bold=True,
        )
    note(0.466, y + 0.248, "dB", soft, size=10.3)
    ax.set(
        xlim=(0.3, 16.7),
        ylim=(0, 7.34),
        xticks=(1, 4, 7, 10, 13, 16),
        yticks=(0, 2, 4, 6, 7),
        ylabel="Level",
    )
    if j:
        ax.set_xlabel("Element number")
    vals = np.asarray(
        [
            float(r["asymmetric_dB"]) - float(r["mirror_dB"])
            for r in paired
            if float(r["x"]) == threshold
        ]
    )
    hist = panel(0.598, y, 0.367, 0.188)
    max_abs = 5
    assert np.max(np.abs(vals)) < max_abs
    bins = np.arange(-25, 26) * 0.2
    counts, _ = np.histogram(vals, bins=bins)
    hist.bar(
        bins[:-1] + 0.1,
        counts,
        color=[teal if x < 0 else soft for x in bins[:-1]],
        width=0.18,
    )
    hist.axvline(0, ls=":", lw=1, color=ink)
    hist.set(xlim=(-3.15, max_abs), xticks=(-2, 0, 2, 4), ylabel="Trials")
    if j:
        hist.set_xlabel("Peak change, asymmetric − mirror (dB)")
    note(
        0.547,
        y + 0.249,
        f"Lower in {int((vals<0).sum())} of 512 trials",
        teal,
        bold=True,
        size=11.65,
    )
    note(
        0.966,
        y + 0.249,
        f"Mean {vals.mean():+.3f} dB".replace("-", "−"),
        ink,
        11.65,
        align="right",
    )
note(
    0.034,
    0.035,
    "16 in-phase elements    ·    Half-wavelength spacing    ·    Peak response relative to broadside",
    soft,
    size=10.7,
)
fig.savefig(root / "figure.png", dpi=240)
