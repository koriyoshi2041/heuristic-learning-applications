"""Absolute vs. relative error, using the same checked double-double reference kernel."""

from mpmath import mp
import csv, json, ctypes as ct
import numpy as np
from pathlib import Path
import tempfile, subprocess

mp.dps = 80
root = Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as tmp:
    so = tmp + "/ref.so"
    subprocess.run(
        [
            "c++",
            "-O3",
            "-std=c++17",
            "-shared",
            "-fPIC",
            "-fno-fast-math",
            "-ffp-contract=off",
            str(root / "machine/kernel.cpp"),
            "-o",
            so,
        ],
        check=True,
    )
    lib = ct.CDLL(so)
    passarray = np.ctypeslib.ndpointer(dtype="float64", flags="C_CONTIGUOUS")
    lib.oracle.argtypes = [ct.c_size_t] + [passarray] * 4
    lib.oracle.restype = None
t = []
for i in range(29):
    c = mp.ln2**i / mp.factorial(i)
    t.extend([float(c), float(c - float(c))])
t = np.array(t)


def run(xs, params, label):
    vals = {k: np.zeros(4) for k in params}
    for x in xs:
        hi = np.empty_like(x)
        lo = np.empty_like(x)
        lib.oracle(len(x), x, t, hi, lo)
        for name, (a, b, d, f, g) in params.items():
            with np.errstate(divide="ignore", over="ignore"):
                r = x + a / x
                y = g + f / (d + (r + b / r))
            y *= y
            y *= y
            y *= y
            e = np.abs((y - hi) - lo)
            ix = (e / hi).argmax()
            ia = e.argmax()
            m = vals[name]
            if e[ix] / hi[ix] > m[0]:
                m[:2] = [e[ix] / hi[ix], x[ix]]
            if e[ia] > m[2]:
                m[2:] = [e[ia], x[ia]]
    for k, (r, x, a, z) in vals.items():
        print(label, k, "rel", round(1e15 * r, 4), "abs", round(1e15 * a, 4))
        rows.append([label, k, r, x, a, z])


rows = []
base = {
    r["name"]: list(map(float, r["c"]))
    for r in json.load(open(root / "programs.json"))
    if r["name"] in ("ref10", "rounded10")
}
p = json.loads((root / "sweep.json").read_text())
run([np.arange(2**17 + 1, dtype=float) / 2**17], {**base, **p}, "grid")
fout = root / "stress.csv"


def save():
    with fout.open("w") as f:
        w = csv.writer(f)
        w.writerow(["set", "program", "rel", "x_rel", "abs", "x_abs"])
        w.writerows(rows)


save()
# One fixed compromise tested on a separate random sample.
rng = np.random.default_rng(8210141)
run((rng.random(32768) for _ in range(96)), {**base, "3-0.82": p["3-0.82"]}, "holdout")
save()
