"""Canopy optics. Run with Python 3, NumPy and Matplotlib. Arial is preferred."""

from pathlib import Path
import numpy as np
import matplotlib as mpl

mpl.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.patches import Polygon, Circle, FancyArrowPatch
from matplotlib.colors import to_rgb

mpl.rcParams.update(
    {
        "font.family": ["Arial", "DejaVu Sans"],
        "font.size": 13.5,
        "text.color": "#1C2E42",
        "svg.fonttype": "none",
        "svg.hashsalt": "canopy",
        "path.simplify": False,
        "lines.solid_capstyle": "round",
    }
)
navy = "#1B324B"
blue = "#215DB3"
water = "#188C86"
orange = "#DC602C"
gray = "#8695A5"
out = Path(__file__).resolve().parent
sin = lambda a: np.sin(np.deg2rad(a))
cos = lambda a: np.cos(np.deg2rad(a))
f = lambda z: z / (1 + z)
alpha = 15.0
c = sin(alpha) / 0.75
tau = np.tan(np.deg2rad(alpha))
flat = np.rad2deg(np.arcsin(c)) - alpha
vleft = -alpha - np.rad2deg(np.arcsin((np.sqrt(5 * (1 + 4 * (1 - 2 * c))) - 1) / 4))
d = (0.5 - c) / cos(alpha)


def geometry(lengths, angles):
    l = np.array(lengths)
    x = np.r_[0, np.cumsum(l * cos(angles))]
    z = np.r_[0, np.cumsum(l * sin(angles))]
    return np.column_stack([x - x[-2], z - z[-2]])


A, B, C = [geometry([0.5, 0.5], z) for z in ([flat, flat], [flat, 75], [vleft, 75])]
D = geometry([0.5 - d, d, 0.5], [-33, -90, 75])
proj = lambda points: points @ np.array([sin(alpha), cos(alpha)])


def optics(shape, bound):
    # Incident light moves left to right. All previous copies cast a
    # half-line shadow. Each panel also screens part of the following panel.
    p = proj(shape)
    value = 0
    parts = []
    for i, (a, b) in enumerate(zip(p[:-1], p[1:])):
        cuts = np.unique(np.clip((np.r_[bound, p[: i + 1], b] - a) / (b - a), 0, 1))
        for lo, hi in zip(cuts[:-1], cuts[1:]):
            p0, p1 = shape[i : i + 2]
            x = p0 + (p1 - p0) * lo
            y = p0 + (p1 - p0) * hi
            middle = proj((x + y) / 2)
            lit = middle > bound and not (min(p[: i + 1]) <= middle <= max(p[: i + 1]))
            length = np.linalg.norm(y - x)
            if length < 1e-10:
                continue
            if lit:
                value += length * f(4 * abs(proj(y - x)) / length)
            parts.append((x, y, lit))
    return parts, value


fig = plt.figure(figsize=(10, 5.625), facecolor="white")
ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 1000), ylim=(562.5, 0), aspect="equal")
ax.set_axis_off()


def line(a, b, col, lw=1, z=3, alpha=1, ls="-"):
    ax.plot(*np.array([a, b]).T, color=col, linewidth=lw, zorder=z, alpha=alpha, ls=ls)


def txt(x, y, s, size=13.5, col=navy, align="center", weight="normal"):
    ax.text(x, y, s, ha=align, va="center", fontsize=size, color=col, weight=weight, zorder=8)


def blade(shape, bound, x, y, scale, clr, clip, ray_count=9):
    parts, value = optics(shape, bound)

    def xy(p):
        return np.array([x + scale * p[0], y - scale * p[1]])

    for start, end, lit in parts:
        a, b = xy(start), xy(end)
        if lit:
            r0, r1 = proj(start), proj(end)
            for pp in (np.arange(-32, 33) + 0.5) * c / ray_count:
                t = (pp - r0) / (r1 - r0)
                if 0 < t < 1:
                    tip = a + t * (b - a)
                    length = min((tip[1] - clip[1]) / tau, tip[0] - clip[0])
                    if length > 0:
                        line(tip - [length, length * tau], tip, orange, 0.8, z=1, alpha=0.65)
        line(a, b, clr if lit else "#BAC6D3", 4.3 if scale < 160 else 5.3, z=5 if lit else 4)
    ax.add_patch(Circle((x, y), 3.2, facecolor="white", edgecolor=navy, linewidth=1.2, zorder=6))
    return value


# A focal leaf changes shape in an otherwise shallow stand.
txt(35, 31, "One raised leaf", 15, navy, "left")
ax.add_patch(
    FancyArrowPatch(
        (341, 25),
        (384, 36.52),
        arrowstyle="-|>",
        mutation_scale=12,
        linewidth=1.15,
        color=orange,
        shrinkA=0,
        shrinkB=0,
    )
)
txt(396, 31, "Direct light at 15°", 12.7, navy, "left")
for pos, col, name in [(590, blue, "Lit"), (688, water, "Focal leaf"), (848, "#BAC6D3", "Shaded")]:
    line((pos, 31), (pos + 26, 31), col, 4)
    txt(pos + 39, 31, name, 12.7, navy, "left")
centers = 500 + np.arange(-2, 3) * 184
y0 = 170
S = 138


# The darker wedge is the extra area blocked by the raised right wing.
def xy(p):
    return np.array([500 + S * p[0], y0 - S * p[1]])


e = xy(B[-1])
e0 = xy(A[-1])
neighbor = lambda p: xy(p) + np.array([184, 0])
edge = neighbor(A[0] + (A[-1] - A[0]) * (0.5 - c / 2) / c)
near = neighbor(A[0])
shadow = np.array([[500, y0], e, edge, near, e0])
ax.add_patch(
    Polygon(
        shadow,
        closed=True,
        facecolor="#DBE5F0",
        alpha=0.61,
        edgecolor="none",
        zorder=0.5,
        clip_on=True,
    )
)
line(e, edge, gray, 0.8, 2, 0.95, (0, (3, 3)))
for i, x in enumerate(centers):
    col = water if i == 2 else blue
    line((x, y0), (x, y0 + 32), "#9BADC0", 1.1)
    value = blade(B if i == 2 else A, (0.5 if i == 3 else c / 2) - c, x, y0, S, col, (33, 67), 10)
    txt(x, 226, f"{value:.3f}", 14.2, water if i == 2 else navy)
txt(500, 259, "Normalized gain per leaf", 12.5)
line([35, 285], [965, 285], "#D2DCE5", 0.8)
txt(35, 317, "Uniform canopies", 15, navy, "left")
txt(963, 317, "Equal leaf area and spacing", 12.5, navy, "right")
for j, (shape, label) in enumerate(
    zip([A, B, C, D], ["Shallow", "Raised", "V-shaped", "Three segments"])
):
    x = 134 + 244 * j
    value = blade(
        shape, max(proj(shape)) - c, x, 433 if j == 0 else 447, 180, blue, (x - 108, 348), 10
    )
    txt(x, 488, label, 13)
    txt(x, 525, f"{value:.3f}", 14.2)
fig.savefig(out / "02-Canopy.png", dpi=240)
fig.savefig(out / "02-Canopy.svg", dpi=240, metadata={"Date": None})
