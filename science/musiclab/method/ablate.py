"""After main run, revisit priors and repeat comparison for all 4-vs-4 splits."""

from market import DEV, TEST, counts, grid, load, norm, predict, ranks, tv, write
from itertools import combinations
import numpy as np


def test_all():
    data = load(DEV + TEST + (9,))
    detail = []
    for e in (1, 2):
        q = norm(counts(data[e, 9]))
        for train in combinations(range(1, 9), 4):
            total = sum(counts(data[e, i]) for i in train)
            h = norm(total)
            cases = []
            for j in train:
                x = counts(data[e, j][:100])
                cases.append(
                    (
                        (x, q, norm(total - counts(data[e, j])), ranks(x), None),
                        counts(data[e, j][100:600]),
                    )
                )
            params = {m: grid(cases, m) for m in ("rank", "linear", "power_count")}
            alpha = min(
                np.arange(0, 1.51, 0.25),
                key=lambda a: sum(tv(f[3] ** (-a), y) for f, y in cases),
            )
            losses = []
            for w in range(1, 9):
                if w in train:
                    continue
                seq = data[e, w]
                x = counts(seq[:100])
                y = counts(seq[100:600])
                r = ranks(x)
                f = x, q, h, r, None
                losses.append(
                    {
                        **{
                            m: tv(predict(f, m, params[m]), y)
                            for m in ("rank", "linear", "power_count")
                        },
                        "rank_only": tv(r ** (-alpha), y),
                    }
                )
            detail.append(
                dict(
                    experiment=e,
                    archive_worlds="".join(map(str, train)),
                    rank_only_exponent=alpha,
                    **{
                        m: round(float(np.mean([a[m] for a in losses])), 6)
                        for m in losses[0]
                    },
                )
            )
        rows = [t for t in detail if t["experiment"] == e]
        print(rows[0])
        print("mean", {m: np.mean([t[m] for t in rows]) for m in losses[0]})
        print(
            "vs power",
            sum(t["rank"] < t["power_count"] for t in rows),
            "vs linear",
            sum(t["rank"] < t["linear"] for t in rows),
        )
    write("resplit.csv", detail)


if __name__ == "__main__":
    test_all()
