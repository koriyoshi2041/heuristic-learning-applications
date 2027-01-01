"""Rebuild both files next to the script using the local results."""

import csv
from pathlib import Path
import numpy as np
import matplotlib as mpl

mpl.use("Agg")
from matplotlib import pyplot as plt
from matplotlib import patches as mp
from matplotlib import colors as mc

OUT = Path(__file__).resolve().parent
DATA = OUT


def read(name):
    with (DATA / name).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


rows = {
    int(r["faces"]): r
    for r in read("results.csv")
    if r["name"] == "Enceladus" and r["flow_mm_s"] == "0.1"
}
w = np.array([float(r["sim_mm_s"]) for r in read("settling.csv")]) * 1000
speed = 100.0  # micrometers per second
navy = "#1B324B"
blue = "#215DB3"
water = "#188C86"
orange = "#DC602C"
gray = "#8695A5"
pale = "#BCCFDD"
mpl.rcParams.update(
    {
        "font.family": "Arial",
        "font.size": 13.5,
        "axes.labelsize": 15,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.linewidth": 1.0,
        "axes.labelpad": 6,
        "axes.edgecolor": navy,
        "text.color": navy,
        "axes.labelcolor": navy,
        "xtick.color": navy,
        "ytick.color": navy,
        "xtick.major.size": 4,
        "ytick.major.size": 4,
        "xtick.major.pad": 5,
        "ytick.major.pad": 5,
        "xtick.major.width": 1,
        "ytick.major.width": 1,
        "legend.frameon": False,
        "svg.fonttype": "none",
        "path.simplify": False,
        "lines.solid_capstyle": "round",
        "svg.hashsalt": "Enceladus",
    }
)
fig = plt.figure(figsize=(10, 5.625), dpi=120, facecolor="white")


def T(x, y, s, size=14, c=navy, ha="center"):
    fig.text(x, y, s, ha=ha, va="center", fontsize=size, color=c)


def mix(c, a):
    return (1 - a) * np.ones(3) + a * np.array(mc.to_rgb(c))


def facets(n):
    return np.pi / 2 + np.arange(n) * 2 * np.pi / n


def crown(n, c, y):
    # Top view of equal-area rectangular apertures, each given the same radial height.
    # Outward normals point radially outward and down. The flow comes from the left.
    # Dark blue/orange surfaces are exposed. Pale surfaces are on the far side.
    # The navy surfaces with open circles are edge-on.
    a = fig.add_axes([0.018, y, 0.331, 0.345], frameon=False)
    a.set(xlim=(-1.94, 1.63), ylim=(-1.28, 1.28), aspect="equal")
    a.axis("off")
    for y0 in np.arange(-1.0, 1.1, 0.25):
        a.plot([-1.9, 1.53], [y0, y0], color="#DAE6F0", lw=0.85, zorder=0)
        a.arrow(
            -1.74,
            y0,
            0.27,
            0,
            color="#95B5D2",
            width=0.008,
            head_length=0.087,
            head_width=0.058,
            length_includes_head=True,
            lw=0.5,
            zorder=0.2,
        )
    a.add_patch(mp.Circle((0, 0), 0.978, fill=False, ls=(0, (2, 3)), color="#A6B7CA", lw=0.86))
    for p in facets(n):
        unit = np.array([np.cos(p), np.sin(p)])
        side = np.array([-np.sin(p), np.cos(p)])
        h = 0.36 * np.cos(np.radians(float(rows[n]["tilt_deg"])))
        L = 2.22 / n
        edge = abs(unit[0]) < 1e-8
        col = c if unit[0] < -1e-8 else (navy if edge else mix(c, 0.36))
        center = 0.978 * unit
        # Supporting rays. Each screen is an aperture split into thin radial slats.
        for lam in np.linspace(-1, 1, 7):
            pos = center + side * L * lam - unit * h
            a.plot(
                [0, pos[0]],
                [0, pos[1]],
                lw=0.74 if lam != 0 else 1.6,
                color=mix(col, 0.52 if lam != 0 else 0.95),
                zorder=1,
            )
        verts = np.array(
            [center + s * side * L + u * unit * h for s, u in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
        )
        a.add_patch(
            mp.Polygon(
                verts, facecolor=mix(col, 0.18), edgecolor=col, lw=1.15, joinstyle="round", zorder=2
            )
        )
        for lam in np.linspace(-1, 1, 13):
            line = center + lam * side * L + np.array([[-h], [h]]) * unit
            a.plot(*line.T, color=col, lw=0.60, zorder=3)
        a.plot(*verts[[2, 3]].T, lw=2.35, color=col, zorder=4)
        if edge:
            # Parallel to the flow, its front face has zero cross section.
            a.scatter([center[0]], [center[1]], s=27, c="white", edgecolor=navy, lw=1.4, zorder=5)
    a.add_patch(mp.Circle((0, 0), 0.094, facecolor="white", edgecolor=navy, lw=1.65, zorder=6))
    a.add_patch(mp.Circle((0, 0), 0.034, facecolor=navy, edgecolor="none", zorder=7))


T(0.191, 0.954, "Enceladus model", 15)
T(0.191, 0.895, "Top view    ·    Flow at 100 µm/s", 12)
crown(5, blue, 0.535)
crown(6, orange, 0.103)
T(0.191, 0.513, "5 filters   ·   1 edge-on", 14, blue)
T(0.191, 0.064, "6 filters   ·   2 edge-on", 14, orange)

ax = fig.add_axes([0.433, 0.617, 0.536, 0.285])
T(0.701, 0.954, "Response to horizontal flow", 15)
phi = np.linspace(0, 180, 1801)
for n, c in [(6, orange), (5, blue)]:
    # Inflow is measured from the left. Left/right reflection gives identical
    # summed flux for these top-bottom aligned rings.
    alpha = np.radians(float(rows[n]["tilt_deg"]))
    proj = speed * np.sin(alpha) * np.cos(np.radians(phi[:, None]) - facets(n)[None, :])
    flux = np.maximum(proj[:, :, None] - w * np.cos(alpha), 0).mean((1, 2))
    ax.plot(phi, flux, color=c, lw=2.05)
ax.set(
    xlim=(0, 180), xticks=np.arange(0, 181, 30), ylim=(26.45, 31.35), yticks=[27, 28, 29, 30, 31]
)
ax.set_xlabel("Flow azimuth (°)", fontsize=14)
ax.set_ylabel("Encounter speed (µm/s)", fontsize=12.4)
ax.tick_params(labelsize=11.5)
ax = fig.add_axes([0.433, 0.135, 0.536, 0.269])
T(0.701, 0.454, "Minimum across horizontal and rising flows", 14.5)
ns = [3, 4, 5, 6, 8, 12, 24]
points = np.arange(len(ns))
score = np.array([float(rows[n]["crown_est"]) * 1e3 for n in ns])
ax.set(xlim=(-0.52, 6.45), ylim=(22.75, 30.2), xticks=points, yticks=[23, 25, 27, 29])
ax.set_xticklabels(ns)
ax.set_xlabel("Number of filters at fixed total area", fontsize=14)
ax.set_ylabel("Encounter speed (µm/s)", fontsize=12.4)
ax.tick_params(labelsize=11.5)
bound = float(rows[5]["any_fixed_upper"]) * 1000
sphere = float(rows[5]["sphere"]) * 1000
ax.axhline(bound, color=water, ls=(0, (3, 3)), lw=1.15)
ax.axhline(sphere, color=gray, ls=(0, (3, 3)), lw=1.05)
ax.text(
    -0.18,
    bound + 0.15,
    "Upper bound for fixed filters",
    ha="left",
    va="bottom",
    fontsize=11,
    color=water,
)
ax.text(
    6.34,
    sphere + 0.23,
    "Isotropic surface",
    ha="right",
    va="bottom",
    fontsize=11,
    color="#607287",
    bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.5},
)
for k, (n, s) in enumerate(zip(ns, score)):
    c = {5: blue, 6: orange}.get(n, navy)
    ax.plot([k, k], [sphere, s], lw=1.65, color=mix(c, 0.50 if n in (5, 6) else 0.22))
    ax.plot([k], [s], marker="o", ms=8.6 if n in (5, 6) else 6.7, color=c, mec="white", mew=0.85)
    if n in (5, 6):
        ax.text(
            k,
            s - 0.56,
            f"{s:.2f}",
            ha="center",
            va="top",
            fontsize=11.8,
            color=c,
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.4},
        )
for ext in ["png", "svg"]:
    fig.savefig(
        OUT / ("03-Enceladus." + ext),
        dpi=240,
        metadata={"Title": "Enceladus model — directional response of stationary filters"},
    )
