"""Source figure. Rebuild with Python, NumPy, Matplotlib and Arial or Liberation Sans."""

import matplotlib as mpl

mpl.use("Agg")
from matplotlib import pyplot as plt
from matplotlib import ticker
from pathlib import Path
import numpy as np
import csv, json, sys

d = Path(__file__).resolve().parent
src = d
navy = "#1B324B"
blue = "#215DB3"
water = "#188C86"
orange = "#DC602C"
gray = "#8695A5"
mpl.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
        "font.size": 11,
        "axes.labelsize": 12,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.linewidth": 1.0,
        "axes.labelpad": 5,
        "axes.edgecolor": "#26313F",
        "text.color": "#1C2E42",
        "axes.labelcolor": "#1C2E42",
        "xtick.color": "#23374B",
        "ytick.color": "#23374B",
        "xtick.major.size": 3,
        "ytick.major.size": 3,
        "xtick.major.pad": 4,
        "ytick.major.pad": 4,
        "xtick.major.width": 1,
        "ytick.major.width": 1,
        "legend.frameon": False,
        "svg.fonttype": "none",
        "path.simplify": False,
        "lines.solid_capstyle": "round",
    }
)
f = plt.figure(figsize=(10, 5.625), dpi=130, facecolor="white")
from engine import N as n, A as y, X as x

table = list(csv.DictReader((src / "grain.csv").open()))
a = f.add_axes([0.081, 0.199, 0.415, 0.605])
b = f.add_axes([0.616, 0.199, 0.344, 0.605])
f.text(0.038, 0.913, "A", weight="bold", fontsize=15)
f.text(0.080, 0.913, "One mineral, three grain sizes", fontsize=14.3)
f.text(0.561, 0.913, "B", weight="bold", fontsize=15)
f.text(0.61, 0.913, "Minimum vegetation in the fit", fontsize=14.3)
for v in [670, 700, 730, 850]:
    a.axvspan(v - 10, v + 10, color="#E5EAF0", lw=0)
for v in [450, 480]:
    a.axvspan(v - 10, v + 10, color="#FFDECE", lw=0)
for grain, col in [("fine", gray), ("medium", blue), ("coarse", orange)]:
    z = np.array([a0 for a0, s in zip(y, n) if ".ts-10a." in s and "." + grain + "." in s])
    a.plot(x, z[0], color=col, lw=2.25)
    a.plot(x, z[1], color=col, lw=1.3, ls="--")
    a.text(
        582,
        z[:, 13].max() + 0.040,
        grain.capitalize(),
        fontsize=10.9,
        ha="center",
        color=col if col != gray else navy,
    )
a.set(
    xlim=(437, 1006),
    ylim=(0.17, 0.88),
    xticks=np.arange(450, 1000, 100),
    yticks=np.arange(0.2, 0.9, 0.2),
    xlabel="Wavelength (nm)",
    ylabel="Surface reflectance",
)
f.text(
    0.285,
    0.051,
    "Shaded bands show the initial four (gray) and added two (orange).",
    fontsize=9,
    ha="center",
)
b.set(
    xlim=(-0.35, 1.43),
    ylim=(-2, 32),
    xticks=[0, 1],
    xticklabels=["Four bands", "Add 450 + 480 nm"],
    yticks=range(0, 31, 5),
    ylabel="Minimum vegetation fraction (%)",
)
b.grid(axis="y", color="#E1E7ED", lw=0.65)
b.set_axisbelow(True)
for k, (label, col) in enumerate(
    [("no TS-10A", orange), ("fine + medium", blue), ("other coarse + fine + medium", water)]
):
    for i, sensor in enumerate(["Beckman", "Perkin"]):
        vals = [
            100
            * float(
                next(
                    t["minimum_plant_at_005"]
                    for t in table
                    if t["library"] == label and t["instrument"] == sensor and t["added_nm"] == q
                )
            )
            for q in ["", "450+480"]
        ]
        b.plot(
            [0, 1],
            vals,
            color=col,
            marker="o" if i == 0 else "s",
            ls="-" if i == 0 else "--",
            mfc=col if i == 0 else "white",
            mew=1.35,
            lw=1.9,
            ms=4.0 if i else 5.5,
            clip_on=False,
        )
        if k != 2 or i == 0:
            b.text(1.07, vals[1], f"{vals[1]:.1f}%", va="center", color=col, fontsize=10.3)
for t, col, at in [
    ("TS-10A omitted", orange, 29.1),
    ("Fine + medium", blue, 25.5),
    ("Coarse included", water, 21.9),
]:
    b.plot([-0.30, -0.21], [at, at], lw=2.2, color=col)
    b.text(-0.16, at, t, color=navy, va="center", fontsize=9.4)
f.text(0.787, 0.051, "Solid lines show Beckman, dashed lines show Perkin.", fontsize=9, ha="center")
f.savefig(d / "05-Sodalite.png", dpi=240)
f.savefig(d / "05-Sodalite.svg", dpi=240)
if len(sys.argv) > 1:
    f.savefig(sys.argv[1], dpi=100)
