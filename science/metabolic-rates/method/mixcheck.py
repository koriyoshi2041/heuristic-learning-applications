from adaptive import *


def grouped(d):
    return {
        "order": d.order.to_numpy(),
        "family": d.family.to_numpy(),
        "genus": d.name.str.split().str[0].to_numpy(),
        "author": d.reference.fillna("_")
        .str.strip()
        .str.split(r"[ ,(&]")
        .str[0]
        .str.lower()
        .to_numpy(),
    }


def specs(t):
    p = (0, 0.25, 1, 3, 0.15) if t else (1, 0.5, 1, 10, 0)
    prior, scale, w, reg, rob = p
    models = {
        "mixed": p,
        "noRaw": (prior, 0, w, reg, rob),
        "noMassEffect": (prior, scale, 0, reg, rob),
        "noRobust": (prior, scale, w, reg, 0),
        "noPrior": (0, scale, w, reg, rob),
    }
    for strength in [1, 3, 10, 30]:
        for robust in [0, 0.15]:
            models[f"raw/{strength}/{robust}"] = (0, 1, 0, strength, robust)
            models[f"traits/{strength}/{robust}"] = (0, 0, 0, strength, robust)
    return models


def predictions(d, z, t, F):
    results = {
        "Nature": predict(z, F, "curve", "none", "plain", 1),
        "thermo": thermo(z, F),
    }
    results["stage2"] = predict(
        z, F, "shrink", "traits", "size" if t else "joint", 3 if t else 10
    )
    base_noview = (*z[:3], dict(z[3], traits=z[3]["traits"][:, :0]), z[4])
    for k, params in specs(t).items():
        use = base_noview if k.startswith("raw/") else z
        results[k] = joint(d, use, F, *params)
    return results


def run():
    scores = []
    ci = []
    for t in [1, 0]:
        d = getset(t)
        z = arrays(d, t)
        for axis, g in grouped(d).items():
            pred = {}
            rms = {}
            frames = []
            for seed in range(871, 883):
                F = list(
                    GroupKFold(5, shuffle=True, random_state=seed).split(d, groups=g)
                )
                assert all(not set(g[i]) & set(g[j]) for i, j in F)
                P = predictions(d, z, t, F)
                frame = pd.DataFrame(P)
                frame.insert(0, "seed", seed)
                frame.insert(0, "name", d.name)
                frames.append(frame)
                for k, s in P.items():
                    rms.setdefault(k, []).append((s - z[2]) ** 2)
            pd.concat(frames).to_csv(
                D / f"mix-{axis}-{t}.csv.gz",
                index=False,
                compression={"method": "gzip", "mtime": 1},
            )
            ids = np.unique(g, return_inverse=True)[1]
            l = ids.max() + 1
            W = np.random.default_rng(3217).multinomial(l, np.full(l, 1 / l), size=5000)
            n = W @ np.bincount(ids)

            def boot(k):
                return np.sqrt((W @ np.bincount(ids, np.mean(rms[k], axis=0))) / n)

            ref = boot("mixed")
            for k, v in rms.items():
                x = np.asarray(v)
                r = np.sqrt(x.mean(1))
                scores.append(
                    [
                        t,
                        axis,
                        k,
                        x.mean() ** 0.5,
                        np.sqrt(x).mean(),
                        r.min(),
                        r.max(),
                        sum(x.mean(1) > np.mean(rms["mixed"], axis=1)),
                    ]
                )
                ci.append([t, axis, k, *np.quantile(boot(k) - ref, [0.025, 0.975])])
            tab = pd.DataFrame(
                scores, columns="temp axis model rmse mae min max wins_for_mix".split()
            )
            tab.to_csv(D / "mix-results.csv", index=False)
            pd.DataFrame(ci, columns="temp axis model lo hi".split()).to_csv(
                D / "mix-ci.csv", index=False
            )
            r = tab.query("temp==@t and axis==@axis").sort_values("rmse")
            print(
                t,
                axis,
                r.head(4)[["model", "rmse"]].round(5).values.tolist(),
                flush=True,
            )


if __name__ == "__main__":
    run()
