"""Draw a projection of the real 3D lattice and two register traces."""

from pathlib import Path
import os, sys, csv, json

base = Path(__file__).resolve().parent
default = base.parent
repo = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else default
os.environ.setdefault("MPLCONFIGDIR", str(base / ".mpl"))
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import StrMethodFormatter
from matplotlib.lines import Line2D

T = "#007C79"
B = "#355891"
O = "#C95326"
N = "#142C43"
G = "#506579"
L = "#D4E0E4"
g = json.loads((repo / "field16x8.json").read_text())
paths = g["paths"]
assert len(paths) == 240
raw = np.genfromtxt(base / "snapshot.csv", delimiter=",", skip_header=1, dtype=np.int64)
# Every recorded point belongs to a single snapshot of the 24th instruction.
times, counts = np.unique(raw[:, 0], return_counts=True)
stamp = times[counts.argmax()]


def cloud(az=0.65, inc=0.45, zmax=0.76, soft=2500, t=stamp):
    # A camera projection with an invertible vertical compression for long delay lines.
    def project(xyz):
        x, y, z = np.array(xyz).T
        x = x / 3712
        y = y * 0.82 / 964
        z = zmax * np.arcsinh(z / soft) / np.arcsinh(238204 / soft)
        return np.column_stack(
            (
                x * np.cos(az) - y * np.sin(az),
                z + (x * np.sin(az) + y * np.cos(az)) * inc,
            )
        )

    wires = [project(p["xyz"]) for p in paths]
    r = raw[raw[:, 0] == t]
    spot = project(r[:, 1:4])
    vertices = project([p["xyz"][0] for p in paths])
    colors = [
        B
        if e["b"] in ["A", "B", "C", "P", "P1", "P2"]
        else T
        if e["b"] in ["E", "K"] or e["b"][0] in "SLJ"
        else G
        for e in paths
    ]
    return wires, r, spot, vertices, colors


def circuit(ax, az, inc, zmax, soft, t, width=1):
    wires, r, spot, vertices, colors = cloud(az, inc, zmax, soft, t=t)
    on = set(r[:, 4])
    for i, (p, w, c) in enumerate(zip(paths, wires, colors)):
        c1 = c if c != G else "#7797A9"
        lw = 1.65 if c != G else 0.83
        opacity = 0.75 if c != G else 0.42
        if i in on:
            opacity = 0.96
            lw = 2.1
            c1 = T if c != B else B
        ax.plot(
            *w.T,
            lw=lw * width,
            c=c1,
            alpha=opacity,
            zorder=3 if i in on else (2 if c != G else 1),
        )
    ax.scatter(
        *vertices.T,
        s=7 * width**2,
        color=N,
        edgecolors="white",
        linewidths=width * 0.42,
        zorder=4,
    )
    ax.scatter(
        *spot.T,
        s=40 * width**2,
        color=O,
        edgecolors="white",
        linewidths=width * 1.1,
        zorder=6,
    )
    ax.margins(0.024, 0.025)
    ax.set_axis_off()
    return len(spot)


def draw():
    plt.rcParams.update(
        {
            "font.family": "Arial",
            "font.size": 36,
            "text.color": N,
            "axes.labelcolor": N,
            "xtick.color": G,
            "ytick.color": G,
            "lines.solid_capstyle": "round",
        }
    )
    w, h = 2240, 1260
    fig = plt.figure(figsize=(w / 72, h / 72), dpi=72, facecolor="white")

    def txt(x, y, s, sz=40, color=N, bold=False, align="left"):
        return fig.text(
            x / w,
            1 - y / h,
            s,
            va="center",
            ha=align,
            fontsize=sz,
            color=color,
            weight="bold" if bold else "normal",
        )

    def axis(x, y, wi, he):
        return fig.add_axes([x / w, 1 - (y + he) / h, wi / w, he / h])

    txt(83, 95, "A Fibonacci computer with its own clock", 74, N, True)
    txt(
        85,
        191,
        "All 2,890,403 circuit cells return to their starting values after 98,304 instructions.",
        47,
        G,
    )
    # Fields are captured from the 24th instruction, before the overflow.
    t = 11190912
    q = axis(54, 283, 1178, 794)
    count = circuit(q, -0.64, -0.61, 0.78, 980, t, 1.78)
    print("Snapshot:", t, count)
    txt(100, 1159, "16-bit circuit", 40, N, True)
    fig.add_artist(
        Line2D(
            [385 / w, 385 / w],
            [1 - 1159 / h] * 2,
            transform=fig.transFigure,
            linestyle="none",
            marker="o",
            ms=21,
            markerfacecolor=O,
            markeredgecolor="white",
            markeredgewidth=1.3,
        )
    )
    txt(410, 1159, f"{count} pulses at update {t:,}", 39, G)
    with open(base / "raw.csv") as stream:
        d = list(csv.DictReader(stream))[::16]
    registers = np.array([[int(r[k]) for k in ["A", "B"]] for r in d])
    summary = json.loads((repo / "cycle16x8.json").read_text())
    assert summary["instructions"] == 98304 and summary["cells"] == 2890403
    assert summary["steps"] == 47789899776 and not summary["differences"]
    assert summary["selected"][-1] == [98304, 0, 1, 0]
    assert all(
        tuple(registers[i]) == (a, b) for i, a, b, _ in summary["selected"] if i <= 24
    )
    assert count == 73 and np.all(raw[:, 0] == t)
    if (base / "registers.csv").exists():
        long = np.loadtxt(base / "registers.csv", delimiter=",", skiprows=1, dtype=int)
        assert long.shape == (98305, 4) and np.array_equal(long[:25, 1:3], registers)
        assert np.array_equal(long[0, 1:], long[-1, 1:])
    # Readouts are consecutive Fibonacci state pairs after each instruction.
    a = axis(1382, 356, 740, 640)
    a.grid(axis="y", color="#d7e0e6", lw=2)
    for spine in a.spines.values():
        spine.set_visible(False)
    a.spines["bottom"].set_visible(True)
    a.spines["bottom"].set_linewidth(2)
    a.spines["bottom"].set_color("#aabdc8")
    a.set_axisbelow(True)
    a.set_xlim(11.6, 24.6)
    a.set_ylim(-1500, 51600)
    a.tick_params(axis="both", labelsize=38, length=0, pad=16)
    a.set_xticks(range(12, 25, 2))
    a.set_yticks(range(0, 50001, 10000))
    a.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    a.set_xlabel("Instruction", labelpad=29, fontsize=41)
    for k, (color, shape) in enumerate([(B, "s"), (T, "o")]):
        x = np.arange(12, 25)
        y = registers[x, k]
        a.plot(
            x,
            y,
            c=color,
            marker=shape,
            lw=6,
            ms=16,
            markeredgecolor="white",
            markeredgewidth=2,
            label=["Register A", "Register B"][k],
        )
    a.legend(
        loc="lower left",
        bbox_to_anchor=(-0.1, 1.02),
        borderaxespad=0,
        handlelength=1.4,
        handletextpad=0.44,
        ncols=2,
        frameon=False,
        columnspacing=1.25,
        fontsize=38,
    )
    a.scatter([24], [9489], s=330, color=O, zorder=8, edgecolors="white", linewidths=2)
    a.annotate(
        "46,368",
        (23, 46368),
        xytext=(-24, -2),
        textcoords="offset points",
        ha="right",
        va="center",
        fontsize=37,
        color=T,
        weight="bold",
    )
    a.annotate(
        "First overflow",
        xy=(24, 9489),
        xytext=(23.95, 4300),
        ha="right",
        va="center",
        fontsize=37,
        color=O,
        weight="normal",
    )
    a.annotate(
        "9,489",
        (24, 9489),
        xytext=(-20, 0),
        textcoords="offset points",
        ha="right",
        va="center",
        fontsize=38,
        color=O,
        weight="bold",
    )
    a.annotate(
        "28,657",
        (22, 28657),
        xytext=(-15, 10),
        textcoords="offset points",
        ha="right",
        va="center",
        fontsize=35,
        color=T,
        weight="normal",
    )
    fig.savefig(repo / "01-life.png", dpi=72)


if __name__ == "__main__":
    draw()
