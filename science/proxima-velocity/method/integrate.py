from compare import *
from scipy.special import softmax


def integrate(d):
    result = []
    methods = [
        "rule_gp",
        "rule_evidence",
        "rule_ou80",
        "rule_phase",
        "rule_ou20",
        "rule_adaptive",
        "qp_gp",
        "qp_phase",
    ]
    # Decide whether activity is drifting: estimate previous excess loss of a rotation model over a short-memory one.
    for key, z in d.groupby("subset"):
        p = z.pivot(index="t", columns="model", values="pred")
        frame = z[z.model == "rule_gp"].sort_values("t")
        y = frame.truth.to_numpy()
        assert p.shape[0] == len(y)
        a = p[methods].to_numpy()
        gp = p.rule_gp.to_numpy()
        phase = p.rule_phase.to_numpy()
        prior = p.rule_prior.to_numpy()
        ou = p.rule_ou80.to_numpy()
        cum = np.zeros(len(methods))
        prev = []
        v = 1.0
        score = 0.0
        for i, truth in enumerate(y):
            r = softmax(-cum / 4)
            # favor a smooth physical model if it predicts the history better; shrink back toward faster adaptation after surprises
            confidence = 1 / (1 + np.exp(-np.clip(score, -30, 30)))
            damped = confidence * gp[i] + (1 - confidence) * prior[i]
            consensus = a[i] @ r
            drift = 0.7 * prior[i] + 0.3 * phase[i]
            slow = confidence * gp[i] + (1 - confidence) * drift
            for name, pr in [
                ("experts", consensus),
                ("switch", damped),
                ("mix", slow),
                ("split", drift),
            ]:
                result.append(
                    [key.split("_")[0], key, name, p.index[i], truth, pr, truth - pr]
                )
            delta = (a[i] - truth) ** 2
            score = 0.95 * score + np.clip(
                ((prior[i] - truth) ** 2 - (gp[i] - truth) ** 2) / max(v, 0.3),
                -2.0,
                2.0,
            )
            cum = 0.95 * cum + np.minimum(delta / max(v, 0.3), 10.0)
            v = 0.9 * v + 0.1 * np.median(delta)
    return pd.DataFrame(
        result, columns=["set", "subset", "model", "t", "truth", "pred", "res"]
    )


if __name__ == "__main__":
    z = pd.read_csv("compare_all.csv")
    v = integrate(z)
    score(v, "integrate")
    all_ = pd.concat([v, z])
    out = []
    for key, subset in all_.groupby("set"):
        p = subset.pivot(
            index=["subset", "t"], columns="model", values="res"
        ).sort_index()
        t = p.index.get_level_values("t").to_numpy()
        block = (t - t.min()) // 28
        for a, b in [
            ("mix", "rule_gp"),
            ("rule_phase", "rule_gp"),
            ("rule_prior", "rule_gp"),
            ("rule_prior", "rule_ou80"),
            ("rule_phase", "rule_ou80"),
        ]:
            df = (
                pd.DataFrame(
                    dict(
                        block=block, r=p[a].to_numpy() ** 2, s=p[b].to_numpy() ** 2, n=1
                    )
                )
                .groupby("block")
                .sum()
                .to_numpy()
            )
            q = df[
                np.random.default_rng(7).integers(len(df), size=(25000, len(df)))
            ].sum(1)
            delta = np.sqrt(q[:, 0] / q[:, 2]) - np.sqrt(q[:, 1] / q[:, 2])
            out.append(
                [
                    key,
                    a,
                    b,
                    len(df),
                    np.sqrt(df[:, 0].sum() / df[:, 2].sum())
                    - np.sqrt(df[:, 1].sum() / df[:, 2].sum()),
                    *np.quantile(delta, [0.025, 0.975]),
                ]
            )
    pd.DataFrame(
        out, columns=["set", "new", "ref", "blocks", "delta", "lo", "hi"]
    ).to_csv("uncertainty.csv", index=False)
