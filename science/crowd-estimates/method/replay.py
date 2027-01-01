from aggregate import *
import warnings


def resplit(reps=500):
    rng = np.random.default_rng(19070307)
    data = read()
    rows = []
    for d, g in data.groupby("domain_id"):
        ids, x, y, c = table(g)
        for i in range(reps + 1):
            dev = (ids % 2 == 0) if i == 0 else rng.permutation(20) < 10
            h = x[dev]
            b = h - y[dev, None]
            count = np.isfinite(b).sum(0)
            b[:, count == 0] = 0
            err = np.where(count >= 5, np.nanmean(abs(b), axis=0), np.inf)
            bias = np.nanmedian(b, axis=0)
            spread = np.nanmedian(abs(b - bias), axis=0)
            test = x[~dev]
            order = np.argsort(
                np.where(np.isfinite(test), err[None, :], np.inf), axis=1, kind="stable"
            )
            best = np.take_along_axis(test, order, axis=1)
            pick = order[:, 0]
            corrected = best[:, 0] - bias[pick]
            three = np.median(best[:, :3], axis=1)
            rule = np.where(spread[pick] <= 0.1, corrected, three)
            medabs = np.where(count >= 5, np.nanmedian(abs(b), axis=0), np.inf)
            v = np.argsort(
                np.where(np.isfinite(test), medabs[None, :], np.inf), axis=1
            )[:, :5]
            alt = np.median(np.take_along_axis(test - bias, v, axis=1), axis=1)
            if i == 0:
                ref = pd.read_csv(root / "test_predictions.csv").query(
                    "domain==@name", local_dict={"name": domains[d]}
                )
                assert np.allclose(np.exp(rule), ref.stable)
            row = {"domain": domains[d], "iteration": i}
            for name, z in [
                ("rule", rule),
                ("mad_5_1", alt),
                ("best1", best[:, 0]),
                ("best3", three),
                ("best5", np.median(best[:, :5], 1)),
                ("always_correct", corrected),
                ("median", np.log(np.nanmedian(np.exp(test), 1))),
            ]:
                row[name] = np.mean(abs(z - y[~dev]))
            rows.append(row)
    results = pd.DataFrame(rows)
    results.to_csv(root / "replay.csv", index=False)
    z = results[results.iteration != 0].groupby("iteration").mean(numeric_only=True)
    print(z.mean())
    print(z.gt(z.rule, axis=0).sum())


if __name__ == "__main__":
    resplit()
