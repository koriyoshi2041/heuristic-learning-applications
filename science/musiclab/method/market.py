"""Cross-world MusicLab forecasts. Only dev worlds 1–4 and control 9 used by fit()."""

import argparse, csv, itertools, json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
DEV = (1, 2, 3, 4)
TEST = (5, 6, 7, 8)


def load(worlds):
    with (ROOT / "orders.csv").open() as f:
        return {
            (int(e), int(w)): np.fromstring(s, sep=" ", dtype=int)
            for e, w, s in list(csv.reader(f))[1:]
            if int(w) in worlds
        }


def counts(seq):
    assert min(seq) >= 1 and max(seq) <= 48
    return np.bincount(seq, minlength=49)[1:]


def norm(x):
    return x / x.sum()


def tv(x, y):
    return float(np.abs(norm(x) - norm(y)).sum() * 50)


def ranks(x):
    d = x[:, None] - x[None, :]
    return 1 + (d < 0).sum(axis=1) + ((d == 0).sum(axis=1) - 1) / 2


def features(dev, e, w, prefix):
    # No data from the scored suffix are passed here. Development episodes exclude self.
    h = norm(sum(counts(dev[e, i]) for i in DEV if i != w))
    q = norm(counts(dev[e, 9]))
    x = counts(prefix)
    z = np.column_stack(
        [
            np.ones(48),
            q,
            h,
            norm(counts(prefix[: len(prefix) // 2])),
            norm(counts(prefix[len(prefix) // 2 :])),
        ]
    )
    return x, q, h, ranks(x), z


def predict(f, method, params=()):
    x, q, h, r, z = f
    if method == "early":
        return norm(x)
    if method == "independent":
        return q
    if method == "archive":
        return h
    if method == "two_windows":
        return norm(np.maximum(z @ params, 0))
    a, b, c = params
    if method == "linear":
        return norm(a * norm(x) + b * q + c * h)
    if method == "power_count":
        return norm((x + 1.0) ** a * q**b * h**c)
    return norm(q**b * h**c / r**a)


def grid(cases, method):
    if method == "linear":
        grid = (
            (i / 20, j / 20, (20 - i - j) / 20)
            for i in range(21)
            for j in range(21 - i)
        )
    elif method == "power_count":
        grid = itertools.product(np.arange(0, 1.51, 0.25), repeat=3)
    else:
        grid = itertools.product(np.arange(0, 1.01, 0.25), repeat=3)
    return list(
        map(
            float,
            min(
                grid, key=lambda p: sum(tv(predict(f, method, p), y) for f, y in cases)
            ),
        )
    )


def fit(dev):
    assert set(w for _, w in dev) == set(DEV + (9,))
    samples = {
        e: [
            (features(dev, e, w, dev[e, w][:100]), counts(dev[e, w][100:600]))
            for w in DEV
        ]
        for e in (1, 2)
    }
    shared = grid(samples[1] + samples[2], "rank")
    params = {}
    for e, cases in samples.items():
        p = {k: [] for k in ("early", "independent", "archive")}
        for k in ("linear", "power_count", "rank"):
            p[k] = grid(cases, k)
        p["two_windows"] = np.linalg.lstsq(
            np.vstack([f[-1] for f, _ in cases]),
            np.concatenate([norm(y) for _, y in cases]),
            rcond=None,
        )[0].tolist()
        p["shared_rank"] = shared
        p["drop_rank"] = [0.0] + p["rank"][1:]
        params[e] = p
    for e in (1, 2):
        params[e]["swap_rank_exponent"] = [params[3 - e]["rank"][0]] + params[e][
            "rank"
        ][1:]
    assert params[1]["rank"] == [0.25, 0.25, 0.5] and params[2]["rank"] == [
        0.5,
        0.75,
        0.25,
    ]
    return params


def write(name, rows):
    with (ROOT / name).open("w") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def run(dev, params, data, subset, split):
    rows = []
    detail = []
    for n in [100] if split == "dev" else [100, 50, 150]:
        for e in (1, 2):
            for w in subset:
                seq = data[e, w]
                assert len(seq) >= n + 500
                f = features(dev, e, w, seq[:n])
                estimates = {k: predict(f, k, p) for k, p in params[e].items()}
                y = counts(seq[n : n + 500])
                row = dict(prefix=n, experiment=e, world=w)
                row.update({k: round(tv(v, y), 7) for k, v in estimates.items()})
                rows.append(row)
                if n == 100:
                    x, q, h, r, _ = f
                    for i in range(48):
                        detail.append(
                            dict(
                                experiment=e,
                                world=w,
                                song=i + 1,
                                early_count=x[i],
                                midrank=r[i],
                                future_count=y[i],
                                future_pct=y[i] / 5,
                                **{
                                    k: round(v[i] * 100, 6)
                                    for k, v in estimates.items()
                                },
                            )
                        )
    write(split + "_worlds.csv", rows)
    write(split + "_songs.csv", detail)
    summary = []
    for n in sorted(set(a["prefix"] for a in rows)):
        for e in [1, 2, "all"]:
            sel = [
                a
                for a in rows
                if a["prefix"] == n and (a["experiment"] == e or e == "all")
            ]
            summary.append(
                dict(
                    prefix=n,
                    experiment=e,
                    **{
                        k: round(float(np.mean([a[k] for a in sel])), 5)
                        for k in params[1]
                    },
                )
            )
    write(split + "_mean.csv", summary)
    print((ROOT / (split + "_mean.csv")).read_text())


def replicate(data):
    # Original paper SOM pp. 10–11. Independent participants with no downloads are zero rows.
    rng = np.random.default_rng(1121066)

    def gini(x):
        return np.abs(x[:, None] - x[None, :]).mean() / (2 * x.mean())

    rows = []
    for e, size in ((1, 1441), (2, 1446)):
        blind = np.zeros((size, 48), dtype=int)
        for j, line in enumerate((ROOT / f"blinds_{e}.txt").read_text().splitlines()):
            blind[j] = counts(list(map(int, line.split())))
        total = blind.sum(axis=0)
        assert np.array_equal(total, counts(data[e, 9]))
        social = [norm(counts(data[e, w])) for w in DEV + TEST]
        g0, u0 = [], []
        for _ in range(1000):
            a = blind[rng.permutation(size)[: size // 2]].sum(axis=0)
            g0.append(gini(a))
            u0.append(np.abs(norm(a) - norm(total - a)).mean())
        u = [np.abs(a - b).mean() for a, b in itertools.combinations(social, 2)]
        rows.append(
            dict(
                experiment=e,
                independent_gini=np.mean(g0),
                social_gini=np.mean(list(map(gini, social))),
                independent_U_pct=100 * np.mean(u0),
                social_U_pct=100 * np.mean(u),
            )
        )
    write("original_figures.csv", rows)
    print((ROOT / "original_figures.csv").read_text())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--test",
        action="store_true",
        help="score held-out worlds and recompute original results",
    )
    args = parser.parse_args()
    dev = load(DEV + (9,))
    params = fit(dev)
    (ROOT / "parameters.json").write_text(json.dumps(params, indent=2) + "\n")
    run(dev, params, dev, DEV, "dev")
    if args.test:
        data = load(TEST)
        run(dev, params, data, TEST, "test")
        replicate({**dev, **data})
