"""Huygens SSP ACC-E. Run alongside profile.csv and windows.csv.
Uses public mission telemetry and the window scan produced by titan.py.
Filter model from Kargl et al., 2005, Huygens data calibration report, pp. 8–9.
"""

from pathlib import Path
import numpy as np
import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt

navy = "#1B324B"
blue = "#215DB3"
water = "#188C86"
orange = "#DC602C"
gray = "#8695A5"
mpl.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
        "font.size": 13.5,
        "axes.labelsize": 15,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.linewidth": 1.0,
        "axes.labelpad": 7,
        "axes.edgecolor": "#26313F",
        "text.color": "#1C2E42",
        "axes.labelcolor": "#1C2E42",
        "xtick.color": "#23374B",
        "ytick.color": "#23374B",
        "xtick.major.size": 4,
        "ytick.major.size": 4,
        "xtick.major.pad": 5,
        "ytick.major.pad": 5,
        "xtick.major.width": 1,
        "ytick.major.width": 1,
        "mathtext.fontset": "dejavusans",
        "axes.unicode_minus": True,
        "legend.frameon": False,
        "svg.fonttype": "none",
        "path.simplify": False,
        "lines.solid_capstyle": "round",
    }
)
here = Path(__file__).resolve().parent
d = here
a = np.loadtxt(d / "profile.csv", delimiter=",", skiprows=1)
w = np.loadtxt(d / "windows.csv", delimiter=",", skiprows=1)
idx = a[:, 0].astype(int)
force = a[:, 1] * 2.054
depth = (idx - 47) * 0.46
use = (idx >= 71) & (idx <= 157)
sel = (idx >= 119) & (idx <= 138)


def fit(mask):
    x = depth[mask]
    y = force[mask]
    b, c = np.polyfit(x, y, 1)
    return x, b * x + c, b


x, fit_all, slope = fit(use)
xx, fit_loc, rise = fit(sel)
assert abs(rise - w[w[:, 0] == 20, 7][0]) < 1e-6
f = plt.figure(figsize=(10, 5.625), dpi=130, facecolor="white")
m = f.add_axes([0.078, 0.163, 0.472, 0.709])
m.set(
    xlim=(9.5, 52),
    ylim=(23, 72),
    xticks=[10, 20, 30, 40, 50],
    yticks=[30, 40, 50, 60, 70],
    xlabel="Estimated penetration depth (mm)",
    ylabel="Penetration force (N)",
)
m.set_title("Titan   ·   Huygens ACC-E", fontsize=16, pad=15)
m.axvspan(xx.min(), xx.max(), color=orange, alpha=0.069, lw=0)
m.plot(x, force[use], "-o", color=blue, lw=1.35, ms=3.4, mec="white", mew=0.35)
m.plot(xx, force[sel], "-o", color=orange, lw=1.45, ms=3.8, mec="white", mew=0.35)
m.plot(x, fit_all, "--", color=navy, lw=1.55, dashes=(4, 3))
m.plot(xx, fit_loc, color=orange, lw=2.05)
m.text(
    xx.mean(), 68.2, "Local   +%.2f N/mm" % rise, ha="center", fontsize=13, color=orange
)
m.annotate(
    "Overall   −%.2f N/mm" % abs(slope),
    xy=(31.3, np.interp(31.3, x, fit_all)),
    xytext=(15.2, 37),
    fontsize=13,
    color=navy,
    arrowprops=dict(arrowstyle="-", color=navy, lw=0.85, shrinkB=4),
)
# A digital recurrence samples the free response of the analog anti-aliasing filter.
base = force[(idx >= 120) & (idx <= 127)].mean()
fc, a1, b1 = 4733.4, 1.3332, 1.4622
decay = np.pi * fc * a1 / b1
phase = np.sqrt((2 * np.pi * fc) ** 2 / b1 - decay**2) * 0.0001
rho = np.exp(-0.0001 * decay)
tail = [force[128 - 69] - base, force[129 - 69] - base]
for i in range(9):
    tail.append(2 * rho * np.cos(phase) * tail[-1] - rho**2 * tail[-2])
tail = np.array(tail) + base
r = f.add_axes([0.664, 0.612, 0.305, 0.288])
r.set_title("After the local peak", fontsize=13, pad=9)
r.set(
    xlim=(-0.03, 1.04),
    ylim=(40, 66),
    xticks=[0, 0.2, 0.4, 0.6, 0.8, 1],
    yticks=[40, 50, 60],
)
r.set_xticklabels(["0", "0.2", "0.4", "0.6", "0.8", "1.0"])
r.tick_params(labelsize=11)
r.set_xlabel("Time since peak (ms)", fontsize=12, labelpad=3)
r.set_ylabel("Force (N)", fontsize=12, labelpad=5)
t = np.arange(11) * 0.1
r.plot(
    t,
    force[(idx >= 128) & (idx <= 138)],
    "-o",
    color=orange,
    lw=1.55,
    ms=4.5,
    mec="white",
    mew=0.45,
    zorder=2,
)
r.plot(t, tail, "--", color=water, lw=1.8, dashes=(3, 2), zorder=3)
r.text(0.985, 60.4, "Measured", color=orange, ha="right", fontsize=11.5)
r.text(0.985, 41.6, "Filter ringing alone", color=water, ha="right", fontsize=11.5)
# The rightmost non-negative slope defines the reversal scale.
s = f.add_axes([0.664, 0.13, 0.305, 0.288])
s.set_title("Maximum slope by window size", fontsize=13, pad=9)
s.set(xlim=(4.3, 40.5), ylim=(-0.79, 2.7), xticks=[5, 10, 20, 30, 40], yticks=[0, 1, 2])
s.tick_params(labelsize=11)
s.set_xlabel("Window span (mm)", fontsize=12, labelpad=3)
s.set_ylabel("Max. slope (N/mm)", fontsize=12, labelpad=5)
s.axhline(0, color="#ACBBCB", lw=0.9, ls=(0, (3, 3)))
a = w[w[:, 1] >= 5]
for col, c, style, desc in [
    (7, blue, "-", "Measured"),
    (8, water, "--", "Rounding limit"),
]:
    k = np.where(a[:, col] >= 0)[0][-1] + 1
    s.plot(a[:, 1], a[:, col], style, color=c, lw=1.65, label=desc)
    s.plot(a[k, 1], a[k, col], "o", color=c, ms=4.5, mec="white", mew=0.55)
    s.vlines(
        a[k, 1], a[k, col], 0.56 if col == 8 else -0.48, color=c, lw=0.8, alpha=0.6
    )
    s.text(
        a[k, 1] + (0.52 if col == 8 else -0.52),
        0.46 if col == 8 else -0.57,
        f"{a[k,1]:.2f}",
        color=c,
        fontsize=10.5,
        ha="left" if col == 8 else "right",
    )
s.legend(
    loc="upper right",
    fontsize=10.7,
    handlelength=2,
    borderaxespad=0.12,
    handletextpad=0.6,
    labelspacing=0.45,
)
f.savefig(
    here / "figure.png",
    dpi=240,
    metadata={"Title": "Huygens ACC-E measurements on Titan"},
)
plt.close(f)
