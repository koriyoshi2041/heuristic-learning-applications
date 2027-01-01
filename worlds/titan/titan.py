"""Run python3 titan.py (NumPy only). Indices in the paper are 1-based PDS sample numbers."""

from pathlib import Path
import csv
import numpy as np

here = Path(__file__).resolve().parent
data = np.loadtxt(here / "profile.csv", delimiter=",", skiprows=1)
local_ids = data[:, 0].astype(int)
assert np.array_equal(local_ids, np.arange(69, 160))
unit = 2.054
x = (local_ids - 47) * 0.46
f = unit * data[:, 1]
assert np.allclose(data[:, 2], x) and np.allclose(data[:, 3], f)
s, e = 2, 89  # Samples 71 to 157, inclusive
n = e - s


def median(y, k):
    return np.median(
        np.lib.stride_tricks.sliding_window_view(np.pad(y, k // 2, mode="edge"), k),
        axis=1,
    )


def scan(y, start=s, end=e):
    rows = []
    for count in range(2, end - start + 1):
        v = np.lib.stride_tricks.sliding_window_view(y[start:end], count)
        q = np.arange(count) * 0.46
        q -= q.mean()
        weights = q / (q @ q)
        slopes = np.sum(v * weights, axis=1)
        k = start + np.argmax(slopes)
        b = slopes.max()
        # Maximum possible slope if each sample is moved by <= half an ADC step
        rows.append(
            (
                count,
                (count - 1) * 0.46,
                local_ids[k],
                local_ids[k + count - 1],
                x[k],
                x[k + count - 1],
                slopes.min(),
                b,
                b + unit * 0.5 * np.sum(abs(weights)),
            )
        )
    return np.array(rows)


r = scan(f)
np.savetxt(
    here / "windows.csv",
    r,
    delimiter=",",
    header="samples,span_mm,peak_start_id,peak_end_id,from_mm,to_mm,min_N_per_mm,max_N_per_mm,worst_rounding_max",
    comments="",
    fmt="%.8g",
)
print("window size, span, strongest rise location, min, max, worst rounded max")
print(np.round(r[[10, 14, 18, 22, 36, 37, 47, 48, -1]], 4))
for title, y, lo, hi in [
    ("raw", f, s, e),
    ("3-pt median", median(f, 3), s, e),
    ("5-pt median", median(f, 5), s, e),
    ("trim 5 both", f, s + 5, e - 5),
    ("trim 10 both", f, s + 10, e - 10),
]:
    v = scan(y, lo, hi)
    print(
        title,
        "slope",
        round(v[-1, 7], 4),
        "first span from which all slopes negative",
        v[np.where(v[:, 7] >= 0)[0][-1] + 1, 1],
    )
print("raw half-step robustness", r[np.where(r[:, 8] >= 0)[0][-1] + 1, 1])
# Mask single consecutive runs. Slope including the same half-step uncertainty.
d = []
for k in range(23):
    I = np.arange(n - k + 1)[:, None]
    C = np.arange(n)[None, :]
    M = (C < I) | (C >= I + k)
    Z = (x[s:e] - np.sum(x[s:e] * M, axis=1, keepdims=True) / (n - k)) * M
    b = ((Z * f[s:e]).sum(axis=1) + unit * 0.5 * np.abs(Z).sum(axis=1)) / (Z**2).sum(
        axis=1
    )
    d.append((b.max(), k, int(local_ids[b.argmax() + s])))
print("worst after omitting 0..22 points + rounding risk", max(d))
# Refit on each fold. Compare one knot chosen by training RSS, line, convex/concave quadratic,
# constant, and interpolation. Two extra points on either side removed, never scored.
z = x[s:e]
y = f[s:e]
hinges = np.maximum(z[:, None] - z[None, 8:-8], 0).T
results = []
for block in (4, 8, 12):
    preds = {}
    for i in range(0, n, block):
        train = (np.arange(n) < i - 2) | (np.arange(n) >= i + block + 2)
        test = slice(i, i + block)

        def add(name, p):
            preds.setdefault(name, np.zeros(n))[test] = p[test]

        def project(A, values):
            return A @ np.linalg.lstsq(A[train], values[train], rcond=None)[0]

        A = np.stack((np.ones(n), z), axis=1)
        base = project(A, y)
        add("flat", np.full(n, y[train].mean()))
        add("line", base)
        add("quadratic", project(np.column_stack((A, z * z)), y))
        add("linear_interpolation", np.interp(z, z[train], y[train]))
        # Residualize each hinge column against constant + linear terms (Frisch-Waugh-Lovell).
        H = hinges - project(A, hinges.T).T
        M = H[:, train]
        denom = (M * M).sum(axis=1)
        b = np.divide(
            (M * (y - base)[train]).sum(axis=1),
            denom,
            out=np.zeros_like(denom),
            where=denom > 1e-9,
        )
        k = np.argmax(b * b * denom)
        add("one_bend", base + b[k] * H[k])
    for name, pred in preds.items():
        results.append(
            (
                block,
                name,
                round(np.mean(abs(pred - y)), 4),
                round(np.mean((pred - y) ** 2) ** 0.5, 4),
            )
        )
        print(*results[-1])
with (here / "predictions.csv").open("w", newline="") as out:
    w = csv.writer(out)
    w.writerow(("block_samples", "model", "mae_N", "rmse_N"))
    w.writerows(results)


# Stress test the searched knot. The set of admissible knots changes as the end is trimmed.
def best_bend(z, y):
    def score(h):
        A = np.column_stack((np.ones(len(z)), z, np.maximum(z - h, 0)))
        c = np.linalg.lstsq(A, y, rcond=None)[0]
        return np.mean((A @ c - y) ** 2), h, c[1], sum(c[1:]), A @ c

    return min(map(score, z[8:-8]), key=lambda a: a[0])


for k in (0, 2, 4, 6, 8, 10, 12):
    m = n - k
    print(
        "trim end",
        k,
        "max possible knot",
        z[m - 9],
        "optimal knot and slopes",
        np.round(best_bend(z[:m], y[:m])[1:4], 4),
    )
# After eliminating the largest isolated spike, does the local rise remain?
loc = (z >= 33.10) & (z < 41.87)
assert sum(loc) == 20
for drop in [False, True]:
    use = loc.copy()
    if drop:
        use[np.where(loc)[0][y[loc].argmax()]] = False
    q = z[use] - z[use].mean()
    print(
        "drop local maximum",
        drop,
        "local slope",
        q @ y[use] / (q @ q),
        "half-step lower bound",
        (q @ y[use] - np.sum(abs(q)) * unit * 0.5) / (q @ q),
    )
# Kargl et al. 2005, Eq 2, pp 8-9. Decay envelope for a free second-order filter transient.
for fc, a1, b1 in [
    (4733.4, 1.3332, 1.4622),
    (4823.7743, 1.3369, 1.5532),
    (4733.4231, 1.3655, 1.5349),
]:
    decay = np.pi * fc * a1 / b1
    print(
        "filter corner, 1/e in ms, normalized envelope after 0.4 ms",
        fc,
        1000 / decay,
        np.exp(-decay * 0.0004),
    )
# Approximate the local residual as a free response after sample 129 on a constant input.
# Fit its two initial conditions exactly at 128,129 and extrapolate to 132..138.

pre = f[(local_ids >= 120) & (local_ids <= 127)].mean()
post = f[(local_ids >= 132) & (local_ids <= 138)].mean()
fc, a1, b1 = 4733.4, 1.3332, 1.4622
decay = np.pi * fc * a1 / b1
phase = np.sqrt((2 * np.pi * fc) ** 2 / b1 - decay**2) * 0.0001
rho = np.exp(-0.0001 * decay)
tail = [f[128 - 69] - pre, f[129 - 69] - pre]
for i in range(9):
    tail.append(2 * rho * np.cos(phase) * tail[-1] - rho**2 * tail[-2])
print(
    "observed pre/post, simple free transient predicted post",
    pre,
    post,
    pre + np.mean(tail[4:]),
)
use = loc & ((local_ids[s:e] < 128) | (local_ids[s:e] > 131))
q = z[use] - z[use].mean()
print("slope after excluding spike and 3 samples", q @ y[use] / (q @ q))
