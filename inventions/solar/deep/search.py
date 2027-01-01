"""Continuous scalar cost only. Same solver and initial patterns for all even sizes."""

import sys

sys.path.insert(0, "..")
import numpy as np, json, csv
from scipy.optimize import minimize
from film import Film, original
from pathlib import Path


class Record:
    def __init__(self, n):
        self.n = n
        self.count = 0
        self.budget = n * 500
        self.f = Film(layers=n)
        self.best = (1e9, None)
        self.rows = []

    def __call__(self, x):
        if self.count >= self.budget:
            raise Stop
        self.count += 1
        assert min(x) >= 30 and max(x) <= 250
        val = float(self.f(x))
        if val < self.best[0]:
            self.best = (val, x.copy())
            self.rows.append([self.count, self.stage, val, *x])
        return val

    def optimize(self, x, tag):
        self.stage = tag
        return minimize(
            self,
            x,
            method="L-BFGS-B",
            bounds=[(30.0, 250.0)] * self.n,
            options={"maxiter": 100, "ftol": 5e-14, "gtol": 1e-10, "eps": 1e-5, "maxcor": 24},
        )


class Stop(Exception):
    pass


def seed(n, optical, edges=True):
    x = np.tile(optical / np.sqrt([2.0, 3.0]), n // 2)
    if edges:
        x[:2], x[-2:] = [84, 96], [95, 72]
    return x


def run(n):
    obj = Record(n)
    res = {}
    # Interior fills optical thickness around 200 nm; one pair on each boundary is thinner.
    try:
        for d in [200, 212, 194, 220]:
            ans = obj.optimize(seed(n, d), "opt" + str(d))
            res[obj.stage] = [float(ans.fun), int(ans.nfev)]
            print(n, obj.stage, ans.fun, ans.nfev)
        # Transfer a short patch of two pairs along the stack.
        for i in range(n // 2 - 1):
            k = 2 + ((i * 6) % (n - 4))
            x = obj.best[1].copy()
            x[k : k + 2] = np.clip(x[k : k + 2] + [46, 34], 30, 250)
            ans = obj.optimize(x, "patch" + str(k))
            print(n, obj.stage, ans.fun, ans.nfev)
    except Stop:
        pass
    val, x = obj.best
    with open("trace%d.csv" % n, "w") as f:
        w = csv.writer(f)
        w.writerow(["call", "stage", "cost"] + ["x" + str(j + 1) for j in range(n)])
        w.writerows(obj.rows)
    orig = 1 - float(original(x)[0])
    assert abs(val - orig) < 1e-11
    a = dict(
        layers=n,
        budget=obj.budget,
        calls=obj.count,
        first_best=obj.rows[-1][0],
        cost=val,
        original=orig,
        x=x.tolist(),
        local=res,
    )
    print("selected", n, val, obj.rows[-1][0])
    Path("best%d.json" % n).write_text(json.dumps(a, indent=2) + "\n")


if __name__ == "__main__":
    for n in (20, 32):
        run(n)
