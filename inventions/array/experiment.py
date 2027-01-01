"""Recompute constructions, nominal metrics and paired tests. Run certify.py first."""

import os

for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"
import csv, json, warnings
from pathlib import Path
import numpy as np
from scipy.signal.windows import chebwin
from scipy.optimize import brentq, minimize_scalar

ROOT = Path(__file__).resolve().parent
N = 16
X = 0.93
U = 2 / np.pi * np.arccos(X)
AT = 20 * np.log10(np.cosh((N - 1) * np.arccosh(1 / X)))


def phased(u):
    return np.exp(1j * np.pi * np.outer(np.arange(N) - (N - 1) / 2, u))


def angle(u):
    return np.rad2deg(np.arcsin(u))


def db(a):
    return 20 * np.log10(np.abs(a))


def line(w):
    return "".join(str(int(t)) for t in w)


def write(name, rows):
    with (ROOT / (name + ".csv")).open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def measure(w):
    # Independent from the rational proof. Direct complex field summation.
    w = np.array(w, dtype=float)
    g = w / np.sqrt(w @ w)

    def amp(t):
        return abs((g @ phased(t))[0]) / g.sum()

    grid = np.linspace(U, 1, 4001)
    e = np.abs(g @ phased(grid)) / g.sum()
    i = np.argmax(e)
    t = grid[i]
    if i and i < len(grid) - 1:
        t = minimize_scalar(
            lambda t: -amp(t), bounds=(grid[i - 1], grid[i + 1]), method="bounded"
        ).x
    fine = np.linspace(0, 1, 129)
    dips = np.flatnonzero(abs(g @ phased(fine)) / g.sum() <= np.sqrt(0.5))
    width = (
        2 * angle(brentq(lambda t: amp(t) - np.sqrt(0.5), 0, fine[dips[0]])) if len(dips) else None
    )
    return dict(
        peak_dB=db(amp(t)),
        peak_deg=angle(t),
        hpbw_deg=width,
        efficiency=g.sum() ** 2 / N,
        broadside_dBi=db(g.sum()),
        raw_sum=w.sum(),
        raw_squares=w @ w,
    )


def construct():
    # Hypothesis tested after inspecting the exhaustive search:
    # an integer trapezoid plus a single unit at just one end.
    records = []
    for a in range(1, 8):
        for b in range(a, N - a + 2):
            trap = np.convolve(np.ones(a, int), np.ones(b, int))
            for edge in range(min(2, N - len(trap)) + 1):
                w = np.r_[[1] * (edge >= 1), trap, [1] * (edge == 2)]
                w = np.r_[np.zeros(N - len(w), int), w].astype(int)
                records.append(dict(a=a, b=b, extra_ones=edge, weights=line(w), **measure(w)))
    write("constructions", records)
    for name, test in [
        ("plain", lambda r: r["extra_ones"] == 0),
        ("both", lambda r: r["extra_ones"] == 2),
        ("all_on", lambda r: "0" not in r["weights"]),
        ("free", lambda r: True),
    ]:
        print(name, min(filter(test, records), key=lambda r: r["peak_dB"]))


def stress(W):
    # Freeze the designs before testing. Same complex gain errors for all variants.
    rng = np.random.default_rng(20270101)
    matrix = np.stack(list(W.values()))
    matrix = matrix / np.linalg.norm(matrix, axis=1, keepdims=True)
    u = np.linspace(U, 1, 2049)
    A = phased(np.r_[-u[::-1], u])
    rows = []
    errors = []
    for k in range(512):
        da = rng.normal(0, 0.02, N)
        dp = rng.normal(0, 2, N)
        e = (1 + da) * np.exp(1j * np.deg2rad(dp))
        g = matrix * e
        p = db(abs(g @ A).max(1) / abs(g.sum(1)))
        rows.append(dict(trial=k, **dict(zip(W, p))))
        errors.append(
            dict(
                trial=k,
                **{f"gain_delta_{i}": x for i, x in enumerate(da)},
                **{f"phase_deg_{i}": x for i, x in enumerate(dp)},
            )
        )
    write("perturbations", errors)
    write("paired", rows)
    for v in W:
        p = np.array([r[v] for r in rows])
        print(v, np.quantile(p, [0.5, 0.95]), "free wins", sum(r["free"] < r[v] for r in rows))
    refined = phased(np.r_[-np.linspace(U, 1, 8193)[::-1], np.linspace(U, 1, 8193)])
    delta = []
    for k in range(0, len(rows), 16):
        r = errors[k]
        g = (
            matrix
            * (1 + np.array([r[f"gain_delta_{i}"] for i in range(N)]))
            * np.exp(1j * np.deg2rad([r[f"phase_deg_{i}"] for i in range(N)]))
        )
        p = db(abs(g @ refined).max(1) / abs(g.sum(1)))
        delta.extend(abs(p - [rows[k][n] for n in W]))
    print("grid check max difference dB", max(delta))


def mechanism():
    # A common centre for all three steering vectors keeps the complex
    # numbers directly comparable. Exactly sin(theta)=2/3 gives a null.
    rows = []
    for u in [np.sin(np.deg2rad(15.424245921976448)), np.sin(np.deg2rad(37.42204160983941)), 2 / 3]:
        for edges, code in enumerate(["0123456666543210", "1123456666543210", "1123456666543211"]):
            w = np.array(list(map(int, code)))
            field = (w @ phased(u))[0]
            rows.append(
                dict(
                    extra_ones=edges,
                    weights=code,
                    angle_deg=angle(u),
                    field_real=field.real,
                    field_imag=field.imag,
                    normalizer=w.sum(),
                    dB=float("-inf") if abs(field) < 1e-12 else db(field / w.sum()),
                )
            )
    write("mechanism", rows)


def main():
    with warnings.catch_warnings():
        warnings.filterwarnings(
            "ignore", message="This window is not suitable for spectral analysis.*"
        )
        w = 7 * chebwin(16, AT)
    cert = json.loads((ROOT / "certificate.json").read_text())
    W = {"continuous": w, "rounded": w.round()}
    for name, key in cert["winners"].items():
        W[name] = np.array(list(map(int, key[0])))
    print("angle", angle(U), "at", AT)
    summary = []
    for k, w in W.items():
        v = measure(w)
        print(k, v)
        summary.append(dict(method=k, weights=" ".join(map(str, w)), **v))
        if k in cert["winners"]:
            ref = 10 * np.log10(cert["survivors"][line(w)]["power_mid"])
            assert abs(ref - v["peak_dB"]) < 1e-6
    write("nominal", summary)
    construct()
    mechanism()
    stress(W)


if __name__ == "__main__":
    main()
