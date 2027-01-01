"""Replay pinned LInK and cam mechanisms, then compare their 40 mm shapes."""

import csv, json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from circles import solve

ROOT = Path(__file__).resolve().parent
N = 2000


def sample(x, closed):
    assert np.isfinite(x).all()
    if closed:
        x = np.vstack([x, x[0]])
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(x, axis=0), axis=1))]
    u = np.linspace(0.0, s[-1], N, endpoint=not closed)
    return np.interp(u, s, x[:, 0]) + 1j * np.interp(u, s, x[:, 1])


def rms(x):
    return np.sqrt(np.mean(abs(x) ** 2))


def aligned(t, y, closed):
    t, y = t - t.mean(), y - y.mean()
    y *= rms(t) / rms(y)
    choices = []
    for z in (y, y[::-1]):
        if closed:
            c = np.fft.ifft(np.fft.fft(t) * np.conj(np.fft.fft(z)))
            z = np.roll(z, abs(c).argmax())
        r = np.vdot(z, t)
        choices.append(z * (r / abs(r)))
    return t, min(choices, key=lambda z: rms(z - t))


def metrics(t, y):
    def tree(z):
        return cKDTree(np.column_stack([z.real, z.imag]))

    a, b = tree(t), tree(y)
    f, g = a.query(b.data)[0], b.query(a.data)[0]
    return dict(
        CD_mm=f.mean() + g.mean(), ordered_RMS_mm=rms(t - y), Hausdorff_mm=max(f.max(), g.max())
    )


def continuous(y, down):
    idx = np.flatnonzero(down)
    return [y[s] for s in np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1)]


def main():
    demo = np.load(ROOT / "reference.npz", allow_pickle=False)
    targets = demo["targets"]
    letters = json.loads((ROOT.parent / "letters.json").read_text())
    rows = []
    for l, raw in zip(demo["letters"].tolist(), targets):
        data = letters[l]
        t = np.array(data["target"])
        assert np.allclose(
            t,
            (raw - (raw.max(0) + raw.min(0)) / 2) * 40 / np.ptp(raw, axis=0).max(),
            atol=0.00000501,
            rtol=0,
        )
        closed = np.linalg.norm(raw[0] - raw[-1]) <= 1.1 * np.linalg.norm(raw[0] - raw[1])
        assert closed == (l in "ABDOQP")
        strokes = np.split(t, np.flatnonzero(np.linalg.norm(np.diff(t, axis=0), axis=1) > 3) + 1)
        assert len(strokes) == 1 + (l == "E")
        curves = {}
        if l != "E":
            a, x, b, angles = [demo[l + "_" + k] for k in ("A", "x0", "node_types", "angles")]
            assert bool(np.isclose(np.ptp(angles), 2 * np.pi)) == closed
            curves["LInK"] = [solve(a[None], x[None], b[None], np.linspace(*angles, N))[0, -1]]
        for key in ("base", "new"):
            y = np.array(data[key]["xy"])
            down = np.array(data[key]["down"], bool)
            assert y.shape == (1440, 2) and bool(down.all()) == closed
            curves[key] = continuous(y, down)
        for method, paths in curves.items():
            assert len(strokes) == len(paths)
            for i, (target, xy) in enumerate(zip(strokes, paths)):
                u, v = sample(target, closed), sample(xy, closed)
                group = "closed" if closed else "open"
                if l == "E":
                    group = "E_fixed"
                else:
                    u, v = aligned(u, v, closed)
                rows.append(
                    dict(
                        letter=l,
                        group=group,
                        stroke=i + 1,
                        method=method,
                        n_input=len(xy),
                        **metrics(u, v),
                    )
                )
    with (ROOT / "replay.csv").open("w") as fp:
        w = csv.DictWriter(fp, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    summary = {}
    for group, n in [("closed", 6), ("open", 19), ("all", 25)]:
        sub = [r for r in rows if r["group"] == group or (group == "all" and r["letter"] != "E")]
        summary[group] = {}
        for metric in ("CD_mm", "ordered_RMS_mm", "Hausdorff_mm"):
            a, b, c = [
                np.array([r[metric] for r in sub if r["method"] == m])
                for m in ("LInK", "base", "new")
            ]
            assert len(a) == len(b) == len(c) == n
            summary[group][metric] = dict(
                LInK=a.mean(),
                base=b.mean(),
                new=c.mean(),
                new_lt_LInK=int((c < a).sum()),
                new_lt_base=int((c < b - 1e-10).sum()),
                tied_base=int((abs(c - b) <= 1e-10).sum()),
            )
            print(
                group,
                metric,
                *[f"{x:.6f}" for x in (a.mean(), b.mean(), c.mean())],
                (c < a).sum(),
                (c < b - 1e-10).sum(),
            )
    (ROOT / "replay_summary.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
