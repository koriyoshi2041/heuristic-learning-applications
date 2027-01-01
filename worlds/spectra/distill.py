"""Freeze index coefficients, test transfer. Replace four weights by a chord residual."""

from engine import *
import csv, json
from limits import capLP, rock, pure, methods


def diagnose():
    u = json.loads((D / "audit.json").read_text())["original_pair"]
    b = u["channels"]
    assert b == [670, 850, 690, 720]
    q = ix(b)
    plants = A[select("EV")]
    m = A[EXT]
    rows = list(csv.DictReader((D / "transfer.csv").open()))
    assert list(N[select("EV")]) == [r["spectrum"] for r in rows]
    original = np.array([float(r["pair"]) for r in rows])
    baselines = np.array([[float(r[name]) for r in rows] for name in ("edge", "refit", "pair")])
    for name, w in [
        ("frozen", np.array(u["weights"])),
        ("integer", np.array([17, -1, -29, 13])),
        ("curvature", np.array([3, 0, -5, 2])),
        ("rise", np.array([-1, 1, 0, 0])),
    ]:
        values = m[:, q] @ w
        lo = values.min()
        hi = values.max()
        offset = 0.005 * abs(w).sum()

        def limit(x):
            return np.minimum(1, (hi - lo + offset) / np.maximum(1e-8, x[:, q] @ w - lo))

        ceilings = limit(plants)
        assert np.min(ceilings - original) > -1e-6
        print(
            name,
            "lo hi tolerance maple",
            lo,
            hi,
            offset,
            limit(MAPLE[None, :])[0],
            "EV median",
            np.median(ceilings),
            "paired gap",
            np.median(ceilings - original),
            "certified wins versus edge refit pair",
            (ceilings + 1e-6 < baselines).sum(axis=1),
        )
        print("highest", N[EXT][np.argmax(values)], "lowest", N[EXT][np.argmin(values)])
        z = A[DEV][:, q] @ w
        print(
            "previous lo hi, new records above old hi by more than tolerance",
            z.min(),
            z.max(),
            (values > z.max() + offset + 1e-9).sum(),
        )
        for row, val in zip(rows, ceilings):
            row[name] = val
    with (D / "index.csv").open("w") as h:
        t = csv.DictWriter(h, fieldnames=rows[0].keys())
        t.writeheader()
        t.writerows(rows)
    j = np.unique(plants, axis=0, return_index=True)[1]
    print("dedup", len(j), np.median(baselines[:, j], axis=1))


def cross():
    sol = {key: capLP(rock, pure, MAPLE, b) for key, b in methods.items()}
    from scipy.optimize import brentq

    for key in ["edge", "GB", "refit", "M+"]:
        c = brentq(lambda c: sol[key](c) - sol["pair"](c), 0, 1, xtol=1e-7)
        print("equal mineral cap", key, c, sol[key](c))
    for key in ["edge", "GB", "refit", "M+"]:
        if (sol[key](1, 0.025) - sol["pair"](1, 0.025)) < 0:
            c = brentq(lambda c: sol[key](1, c) - sol["pair"](1, c), 0.005, 0.025, xtol=1e-7)
            print("equal eps", key, c, sol[key](1, c))


if __name__ == "__main__":
    diagnose()
    cross()
