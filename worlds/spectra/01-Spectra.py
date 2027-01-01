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
r = json.loads((src / "audit.json").read_text())
w = np.arange(450, 1001, 10)
ex = r["extended_690"]
p = np.array(ex["true"])
m = np.array(ex["fake"])
a = f.add_axes([0.08, 0.231, 0.495, 0.59])
a.set(
    xlim=(440, 1000),
    ylim=(0, 0.795),
    xticks=np.arange(450, 1000, 100),
    yticks=[0, 0.2, 0.4, 0.6, 0.8],
    xlabel="Wavelength (nm)",
    ylabel="Surface reflectance",
)
a.plot(w, p, color=blue, lw=2.1, zorder=2)
a.plot(w, m, color=orange, lw=2.05, ls=(0, (4, 2)), zorder=3)
for v in (670, 690, 850):
    a.axvspan(v - 10, v + 10, color="#E0E8F0", lw=0)
    y = np.searchsorted(w, v)
    a.plot(v, p[y], "o", color=blue, markersize=7, mec="white", mew=0.7, zorder=5)
    a.plot(v, m[y], "o", mfc="white", mec=orange, ms=4.5, mew=1.35, zorder=6)
for spectrum, c, txt, ht in [
    (p, blue, "95.9% maple leaves + 4.1% howlite", 0.70),
    (m, orange, "87.2% stibnite + 12.8% basalt", 0.605),
]:
    a.plot([461, 490], [ht, ht], c=c, lw=2, ls="-" if c == blue else (0, (4, 2)))
    a.text(501, ht, txt, fontsize=10.8, ha="left", va="center", color=c)
idx = np.searchsorted(w, 720)
a.annotate(
    "",
    xy=(720, m[idx]),
    xytext=(720, p[idx]),
    arrowprops=dict(arrowstyle="<->", lw=1.15, color=navy, shrinkA=0, shrinkB=0),
)
a.text(790, 0.14, "ΔR = 0.227\nat 720 nm", color=navy, ha="left", va="center", fontsize=10.5)
f.text(0.32, 0.92, "Two model surfaces, three matching bands", fontsize=14.5, ha="center")
f.text(
    0.32,
    0.055,
    "Matched to within 0.005 at 670, 690 and 850 nm",
    fontsize=11.2,
    ha="center",
    color=navy,
)
b = f.add_axes([0.690, 0.59, 0.275, 0.289])
ks = ["anchors", "690", "720", "pair"]
vals = [r["extended_" + s]["maple"] * 100 for s in ks]
b.set(ylim=(-0.56, 3.55), xlim=(0, 104))
b.set_xticks([0, 25, 50, 75, 100])
b.set_yticks([3, 2, 1, 0], ["None", "690", "720", "Both"])
b.set_ylabel("Added (nm)", fontsize=10.5, labelpad=2)
b.tick_params(labelsize=10)
for y, (v, c) in enumerate(zip(vals, [gray, gray, orange, blue])):
    b.barh(3 - y, v, height=0.61, color=c)
    b.text(
        v - 2.3,
        3 - y,
        f"{v:.1f}%",
        color="white",
        fontsize=10.2,
        fontweight="bold",
        ha="right",
        va="center",
    )
b.set_title("Maximum hidden leaf cover", fontsize=12.6, pad=9)
b.text(
    0.5,
    -0.225,
    "Starting bands   ·   670 and 850 nm",
    ha="center",
    va="center",
    transform=b.transAxes,
    fontsize=10.5,
)
rows = list(csv.DictReader((src / "cap.csv").open()))
c = f.add_axes([0.690, 0.133, 0.275, 0.285])
for key, col, mk, name in [
    ("pair", blue, "o", "670 / 690 / 720 / 850"),
    ("GB", orange, "s", "670 / 700 / 740 / 780"),
]:
    t = (
        np.array([[float(row["cap"]), float(row["hidden"])] for row in rows if row["name"] == key])
        * 100
    )
    c.plot(t[:, 0], t[:, 1], marker=mk, color=col, lw=1.65, ms=3, mfc="white", mew=0.95, label=name)
c.set(xlim=(-1, 102), ylim=(15, 62), yticks=[20, 30, 40, 50, 60], xticks=[0, 25, 50, 75, 100])
c.tick_params(labelsize=10)
c.set_xlabel("Mineral cap on bare ground (%)", fontsize=11.2)
c.set_ylabel("Hidden cover (%)", fontsize=10.8, labelpad=4)
c.text(53, 57, "670 / 700 / 740 / 780", ha="right", fontsize=9.7, color=orange)
c.text(101, 29, "670 / 690 / 720 / 850", ha="right", fontsize=9.7, color=blue)
c.plot(12.6022, 30.07085, "o", mec=navy, mfc="white", mew=1, ms=5)
c.annotate(
    "12.6%",
    (12.6, 30.07),
    xytext=(5, 43),
    ha="left",
    fontsize=9.5,
    arrowprops=dict(arrowstyle="-", color=navy, lw=0.8),
)
f.savefig(d / "01-Spectra.png", dpi=240)
f.savefig(d / "01-Spectra.svg", dpi=240)
if len(sys.argv) > 1:
    f.savefig(sys.argv[1], dpi=100)
