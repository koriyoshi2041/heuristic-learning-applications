"""Independent full-circle reconstruction using signed circle intersections."""

import os, csv

for k in "OPENBLAS_NUM_THREADS VECLIB_MAXIMUM_THREADS MKL_NUM_THREADS OMP_NUM_THREADS".split():
    os.environ[k] = "1"
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / "sources"


def data(key):
    return np.load(
        SOURCE / "reference.npz"
        if key == "old"
        else (ROOT if key == "tiny" else ROOT.parent) / (key + ".npz"),
        allow_pickle=False,
    )


def cross(a, b):
    return (a.conjugate() * b).imag


def table(file, rows):
    with open(ROOT / file, "w") as s:
        w = csv.DictWriter(s, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


class Arm:
    def __init__(self, d, k):
        self.k = k
        self.raw = np.load(SOURCE / "reference.npz", allow_pickle=False)["targets"][
            list(data("old")["letters"]).index(k)
        ].astype(float)
        self.A = d[k + "_A"].astype(bool)
        self.fixed = d[k + "_node_types"].ravel().astype(bool)
        self.x = d[k + "_x0"].astype(float) @ np.array([1, 1j])
        self.angles = d[k + "_angles"].astype(float)
        self.edges = [(int(i), int(j)) for i, j in zip(*np.where(np.triu(self.A, 1)))]
        self.lengths = np.array([abs(self.x[i] - self.x[j]) for i, j in self.edges])
        self.levels = data("old")[k + "_levels"]
        self.n = len(self.x)
        self.steps = []
        assert (self.A == self.A.T).all() and not any(self.A.diagonal())
        assert self.fixed[0] and not self.fixed[1] and self.fixed[2] and self.edges[0] == (0, 1)
        for t in range(2, self.n):
            ns = np.flatnonzero(self.A[t, :t])
            if self.fixed[t]:
                assert len(ns) == 0
                continue
            i, j = map(int, ns)
            h = np.sign(cross(self.x[j] - self.x[i], self.x[t] - self.x[i]))
            assert h != 0
            self.steps.append((t, i, j, h, self.edges.index((i, t)), self.edges.index((j, t))))
        assert 1 + 2 * len(self.steps) == len(self.lengths)

    def solve(self, u, lengths=None):
        if lengths is None:
            lengths = self.lengths
        m = []
        x = [v + 0 * u for v in self.x]
        x[1] = x[0] + lengths[0] * np.exp(1j * u)
        for k, i, j, h, p, q in self.steps:
            a, b = lengths[p], lengths[q]
            v = x[j] - x[i]
            d = np.abs(v)
            gap = np.minimum(a + b - d, d - abs(a - b))
            w = (a + b - d) * (a + b + d) * (d - abs(a - b)) * (d + abs(a - b))
            angle = np.degrees(np.arctan2(np.sqrt(np.maximum(w, 0)), abs(a * a + b * b - d * d)))
            m.append((k, gap, angle))
            with np.errstate(invalid="ignore", divide="ignore"):
                x[k] = x[i] + v * (d**2 + a * a - b * b + 1j * h * np.sqrt(w)) / (2 * d**2)
        return np.array(x), m

    def scale(self):
        # Use the same scale convention as 40 mm shape scores: center then match RMS radii.
        def radius(z):
            closed = self.k in "ABDOQP"
            if closed:
                z = np.r_[z, z[0]]
            s = np.r_[0, np.cumsum(abs(np.diff(z)))]
            y = np.interp(np.linspace(0, s[-1], 2000, endpoint=not closed), s, z)
            return np.sqrt(np.mean(abs(y - y.mean()) ** 2))

        pen = self.solve(np.linspace(*self.angles, 2000))[0][-1]
        z = (self.raw @ np.array([1, 1j])) * 40 / np.ptp(self.raw, axis=0).max()
        return radius(z) / radius(pen)


def audit(key, n=65536):
    d = data(key)
    rows = []
    details = []
    for k in sorted(d["letters"]):
        a = Arm(d, k)
        u = np.linspace(0, 2 * np.pi, n + 1)
        x, mm = a.solve(u)
        s = a.scale()
        for j, g, b in mm:
            if np.isnan(g).all():
                continue
            ig = np.nanargmin(g)
            ib = np.nanargmin(b)
            details.append(
                dict(
                    letter=k,
                    joint=j,
                    gap_mm=g[ig] * s,
                    gap_phase_deg=np.degrees(u[ig]),
                    interior_deg=b[ib],
                    near_phase_deg=np.degrees(u[ib]),
                )
            )
        lr = max(np.nanmax(abs(abs(x[j] - x[i]) - r)) for (i, j), r in zip(a.edges, a.lengths))
        seg = [r for r in details if r["letter"] == k]
        gmin = min(seg, key=lambda r: r["gap_mm"])
        amin = min(seg, key=lambda r: r["interior_deg"])
        valid = np.isfinite(x).all(0)
        rows.append(
            dict(
                letter=k,
                links=len(a.edges),
                fixed=sum(a.fixed),
                levels=max(a.levels) + 1,
                intervals=n,
                ink_angle_deg=np.degrees(np.ptp(a.angles)),
                mm_per_unit=s,
                max_span_mm=s * max(np.nanmax(b) - np.nanmin(b) for b in (x.real, x.imag)),
                bad_samples=sum(~valid),
                length_residual_mm=lr * s,
                loop_mm=np.max(abs(x[:, 0] - x[:, -1])) * s,
                nearest_joint=amin["joint"],
                interior_deg=amin["interior_deg"],
                near_phase_deg=amin["near_phase_deg"],
                gap_joint=gmin["joint"],
                gap_mm=gmin["gap_mm"],
            )
        )
        print(
            k,
            "invalid",
            sum(~valid),
            "gap",
            round(gmin["gap_mm"], 5),
            "deg",
            round(amin["interior_deg"], 4),
            "joint",
            amin["joint"],
            "span",
            round(rows[-1]["max_span_mm"], 1),
            flush=True,
        )
    table(key + "_motion.csv", rows)
    table(key + "_joints.csv", details)


if __name__ == "__main__":
    import sys

    audit(sys.argv[1] if len(sys.argv) > 1 else "old")
