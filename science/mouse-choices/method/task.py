import csv
import numpy as np
from pathlib import Path


def read(split):
    with Path("observations.csv").open() as f:
        rows = list(csv.DictReader(f))
    test = sorted({r["mouse"] for r in rows})[2::3]
    for r in rows:
        if (r["mouse"] in test) != (split == "test"):
            continue
        a = np.array([int(j) for j in r["choices"]])
        b = np.array([int(j) for j in r["rewards"]])
        valid = np.flatnonzero(a <= 2)
        yield r["mouse"], r["date"], valid, 3 - 2 * a[valid], b[valid]


if __name__ == "__main__":
    import pandas as pd

    rows = []
    for m, d, j, a, b in read("dev"):
        for i in range(10, len(a)):
            if not b[i - 1]:
                recent = a[i - 10 : i][b[i - 10 : i] > 0]
                k = a[i - 1]
                rows.append(
                    dict(
                        m=m,
                        same=int(a[i] == k),
                        prev=int(a[i - 2] == k),
                        rew=int(k * recent[-1]) if len(recent) else 0,
                        margin=int(k * sum(recent)),
                        last2=int(b[i - 2]),
                    )
                )
    df = pd.DataFrame(rows)
    for group in [["m"], ["rew", "prev"], ["prev", "last2"], ["margin"]]:
        print(df.groupby(group).same.agg(["mean", "size"]))
    print(df.same.mean(), len(df))
