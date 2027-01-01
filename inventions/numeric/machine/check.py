"""Run locally with python3 check.py [path/to/programs.json]. No files outside machine/ are written."""

import os
import sys
from pathlib import Path

for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"
sys.dont_write_bytecode = True
try:
    if os.getpriority(os.PRIO_PROCESS, 0) < 12:
        os.setpriority(os.PRIO_PROCESS, 0, 12)
except (PermissionError, AttributeError):
    pass
import csv
import ctypes as ct
import json
import platform
import subprocess
import tempfile
import hashlib
import random
from mpmath import mp
import numpy as np

ROOT = Path(__file__).resolve().parent
program_file = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT.parent / "programs.json"
program_bytes = program_file.read_bytes()
programs = json.loads(program_bytes)
mp.dps = 100
S = 1 << 19
BLOCK = 32768
SEED = 20270101
REPS = 192
RUNS = 13
BATCH = 8192
cc = os.environ.get("CXX", "c++")
flags = "-std=c++17 -O3 -ffp-contract=off -fno-fast-math -fno-vectorize -fno-slp-vectorize -fno-builtin-exp2".split()
temps = tempfile.TemporaryDirectory(dir=ROOT, prefix=".machine-")
cache = Path(temps.name)
lib_file = cache / "bench.so"
subprocess.run(
    [cc, *flags, "-shared", "-fPIC", str(ROOT / "kernel.cpp"), "-o", str(lib_file)],
    check=True,
    env={**os.environ, "TMPDIR": str(cache)},
)
lib = ct.CDLL(str(lib_file))
vec = np.ctypeslib.ndpointer(dtype="float64", flags="C_CONTIGUOUS")
lib.oracle.argtypes = [ct.c_size_t, vec, vec, vec, vec]
lib.oracle.restype = None
lib.run.argtypes = [ct.c_int, ct.c_size_t, vec, vec, vec, ct.c_int]
lib.run.restype = ct.c_double
lib.overflow_example.argtypes = [ct.c_int, vec]
lib.overflow_example.restype = ct.c_int


def csvout(name, rows):
    with (ROOT / name).open("w", newline="", encoding="utf8") as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def get_cpu():
    if platform.system() == "Darwin":
        return subprocess.check_output(
            ["sysctl", "-n", "machdep.cpu.brand_string"], text=True
        ).strip()
    return platform.processor() or platform.machine()


coef = {}
for row in programs:
    name = row["name"]
    assert row["p"] in (1, 2, 4, 8) and name not in coef and len(row["c"]) == 5
    coef[name] = int(row["p"]), np.array([float(k) for k in row["c"]])
assert "exp2" not in coef
coef["exp2"] = 0, np.zeros(5)
csvout(
    "coefficients.csv",
    [
        dict(
            program=k,
            p=p,
            overflow_at_min_subnormal=lib.overflow_example(p, c),
            **{"c%d_hex" % i: v.hex() for i, v in enumerate(c)},
        )
        for k, (p, c) in coef.items()
        if p
    ],
)

aliases = {}
for key in list(coef):
    if key.startswith("binaryRef"):
        ref = "ref" + key[len("binaryRef") :]
        if (
            ref in coef
            and coef[ref][0] == coef[key][0]
            and coef[ref][1].tobytes() == coef[key][1].tobytes()
        ):
            aliases[key] = ref
            del coef[key]


def series():
    tr = []
    for n in range(29):
        t = mp.ln2**n / mp.factorial(n)
        u = float(t)
        tr.extend((u, float(t - u)))
    return np.array(tr)


T = series()


def sample_groups():
    yield "grid", np.arange(S + 1, dtype=float) / S
    yield "random", np.random.Generator(np.random.PCG64(SEED)).random(S)
    # Smallest / largest inputs, dyadic breakpoints, and neighborhoods of
    # extremal real-arithmetic errors. Deduplicate within this group only.
    ones = np.float64(1.0).view(np.uint64)
    idx = np.arange(4096, dtype=np.uint64)
    pow2 = np.ldexp(1.0, -np.arange(1, 1075, dtype=np.int32))
    samples = [idx, ones - idx]
    for k in (-1, 0, 1):
        samples.append((pow2.view(np.int64) + k).astype(np.uint64))
    peaks = ROOT.parent / "peaks.csv"
    if peaks.exists():
        for row in csv.DictReader(peaks.open()):
            x = float(row["x"])
            n = int(np.float64(x).view(np.uint64))
            if 0 < x < 1:
                samples.append(
                    np.arange(max(n - 512, 0), min(n + 513, int(ones) + 1), dtype=np.uint64)
                )
    vals = np.unique(np.concatenate(samples)).view(np.float64)
    assert np.all((vals >= 0) & (vals <= 1))
    yield "edges", vals


def evaluate(x):
    p = len(x)
    hi, lo = np.empty(p), np.empty(p)
    lib.oracle(p, x, T, hi, lo)
    return hi, lo


def simulate(x, p, c):
    # Python binary64 interpreter, with exactly the specified parentheses.
    c0, c1, c2, c3, c4 = map(float, c)
    y = c4
    if x != 0:
        t = x + c0 / x
        y = c4 + c3 / (c2 + (t + c1 / t))
    while p > 1:
        y *= y
        p //= 2
    return y


def audit(x, hi, lo):
    # Subtract 1 first for tiny x; expm1 retains the tiny exact positive increment.
    dy = mp.expm1(mp.ln2 * mp.mpf(float(x)))
    oracle_delta = abs((mp.mpf(float(hi)) - 1) + mp.mpf(float(lo)) - dy)
    assert oracle_delta < mp.mpf("3e-30"), oracle_delta
    return dy, oracle_delta


def errors():
    rows = []
    witness = []
    checks = []
    extra = []
    count = 0
    for group, values in sample_groups():
        n = len(values)
        count += n
        stat = {
            k: dict(
                program=k,
                group=group,
                n=n,
                max_rel=-1.0,
                rms_rel=0.0,
                max_abs=0.0,
                max_ulp=0.0,
                x_max=0.0,
                exact_rounds=0,
            )
            for k in coef
        }
        points = {}
        take = np.unique(np.linspace(0, n - 1, 401).astype(int))
        for start in range(0, n, BLOCK):
            x = values[start : start + BLOCK]
            hi, lo = evaluate(x)
            y = np.empty_like(x)
            test = take[(take >= start) & (take < start + len(x))] - start
            for i in test:
                _, delta = audit(x[i], hi[i], lo[i])
                checks.append(
                    dict(
                        group=group,
                        x_hex=x[i].hex(),
                        hi_hex=hi[i].hex(),
                        lo_hex=lo[i].hex(),
                        absolute_oracle_error=mp.nstr(delta, 10),
                    )
                )
            for name, (p, c) in coef.items():
                lib.run(p, len(x), x, c, y, 1)
                assert np.isfinite(y).all(), name
                if p:
                    for i in test:
                        assert y[i] == simulate(float(x[i]), p, c), (name, x[i])
                # Correct the signed difference first; avoid rounding 2**x before subtraction.
                err = (y - hi) - lo
                rel = err / hi
                i = int(abs(rel).argmax())
                s = stat[name]
                if abs(rel[i]) > s["max_rel"]:
                    s["max_rel"] = abs(rel[i])
                    s["x_max"] = x[i]
                    points[name] = (x[i], hi[i], lo[i], y[i])
                s["rms_rel"] += float(np.sum(rel * rel))
                for metric, score in (
                    ("max_abs", abs(err)),
                    ("max_ulp", abs(err) * np.where(x == 1.0, 2.0**51, 2.0**52)),
                ):
                    j = int(score.argmax())
                    if score[j] > s[metric] or (name, metric) not in points:
                        s[metric] = float(score[j])
                        points[name, metric] = (x[j], hi[j], lo[j], y[j])
                s["exact_rounds"] += int(np.count_nonzero(y == hi))
        for name, s in stat.items():
            x, hi, lo, y = points[name]
            dy, delta = audit(x, hi, lo)
            true_rel = (mp.mpf(float(y)) - 1 - dy) / (1 + dy)
            assert abs(abs(true_rel) - s["max_rel"]) < mp.mpf("5e-16") * abs(true_rel) + mp.mpf(
                "3e-30"
            )
            witness.append(
                dict(
                    program=name,
                    group=group,
                    x_hex=x.hex(),
                    x=x,
                    y_hex=y.hex(),
                    y=y,
                    reference=mp.nstr(1 + dy, 43),
                    signed_relative=mp.nstr(true_rel, 28),
                    absolute_oracle_error=mp.nstr(delta, 10),
                )
            )
            s["rms_rel"] = float(np.sqrt(s["rms_rel"] / n))
            rows.append(s)
            for metric in ("max_abs", "max_ulp"):
                x, hi, lo, y = points[name, metric]
                dy, delta = audit(x, hi, lo)
                value = abs(mp.mpf(float(y)) - 1 - dy)
                if metric == "max_ulp":
                    value *= 2 ** (51 if x == 1 else 52)
                assert abs(value - s[metric]) < mp.mpf("5e-16") * value + mp.mpf("1e-29")
                extra.append(
                    dict(
                        program=name,
                        group=group,
                        metric=metric,
                        x_hex=x.hex(),
                        x=x,
                        y_hex=y.hex(),
                        y=y,
                        reference=mp.nstr(1 + dy, 43),
                        value=mp.nstr(value, 28),
                        absolute_oracle_error=mp.nstr(delta, 10),
                    )
                )
    csvout("witness_extra.csv", extra)
    csvout("accuracy.csv", rows)
    csvout("witness.csv", witness)
    csvout("reference_checks.csv", checks)
    return rows, count, checks


def benchmark():
    x = np.random.Generator(np.random.PCG64(SEED + 1)).random(BATCH)
    x[0] = 0.0
    x[1] = 1.0
    y = np.empty_like(x)
    rng = random.Random(SEED + 2)
    names = list(coef)
    records = []
    for trial in range(-2, RUNS):
        rng.shuffle(names)
        for pos, key in enumerate(names):
            p, c = coef[key]
            ns = lib.run(p, BATCH, x, c, y, REPS)
            if trial >= 0:
                records.append(
                    dict(
                        program=key,
                        trial=trial + 1,
                        position=pos + 1,
                        n=BATCH * REPS,
                        elapsed_ns=int(ns),
                        ns_per_value=ns / (BATCH * REPS),
                        million_values_per_s=1000 * BATCH * REPS / ns,
                        checksum_hex=float(y.sum()).hex(),
                    )
                )
    csvout("timings.csv", records)
    return records


def summarise(rows, timing):
    stats = []
    for name, (p, c) in coef.items():
        r = {g["group"]: g for g in rows if g["program"] == name}
        peak = max(r.values(), key=lambda x: x["max_rel"])
        times = [t["ns_per_value"] for t in timing if t["program"] == name]
        q1, median, q3 = np.percentile(times, [25, 50, 75])
        assert len({t["checksum_hex"] for t in timing if t["program"] == name}) == 1
        stats.append(
            dict(
                program=name,
                p=p,
                sampled_max_relative=peak["max_rel"],
                worst_group=peak["group"],
                worst_x=peak["x_max"],
                sampled_max_absolute=max(t["max_abs"] for t in r.values()),
                sampled_max_ulp=max(t["max_ulp"] for t in r.values()),
                rms_random=r["random"]["rms_rel"],
                ns_per_eval=median,
                q1_ns=q1,
                q3_ns=q3,
                million_evals_per_s=1000 / median,
            )
        )
    csvout("summary.csv", stats)
    return stats


def main():
    rows, count, checks = errors()
    timing = benchmark()
    stats = summarise(rows, timing)
    assert program_file.read_bytes() == program_bytes
    meta = dict(
        cpu=get_cpu(),
        system=platform.platform(),
        python=platform.python_version(),
        compiler=subprocess.check_output([cc, "--version"], text=True).splitlines()[0],
        flags=flags,
        nice=os.getpriority(os.PRIO_PROCESS, 0),
        numpy=np.__version__,
        programs_sha256=hashlib.sha256(program_bytes).hexdigest(),
        duplicates=aliases,
        sample_count=count,
        group_sizes={r["group"]: r["n"] for r in rows},
        peaks_sha256=hashlib.sha256((ROOT.parent / "peaks.csv").read_bytes()).hexdigest()
        if (ROOT.parent / "peaks.csv").is_file()
        else None,
        seed=SEED,
        n_trials=RUNS,
        n_repeats=REPS,
        batch=BATCH,
        max_reference_discrepancy=max(float(s["absolute_oracle_error"]) for s in checks),
    )
    (ROOT / "platform.json").write_text(json.dumps(meta, indent=2) + "\n")
    for r in stats:
        print(
            "%-12s %.8e  %.3f ns  %.2f M/s"
            % (r["program"], r["sampled_max_relative"], r["ns_per_eval"], r["million_evals_per_s"])
        )
    temps.cleanup()


if __name__ == "__main__":
    main()
