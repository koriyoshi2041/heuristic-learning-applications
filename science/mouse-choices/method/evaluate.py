"""Out-of-mouse test, all sessions reset. No feedback other than past choices."""

from task import read
from score import cases, fit, measure, base_predictions, adjust
from dev_compact import stream
from scipy.special import expit
import numpy as np, pandas as pd
import rl


def evaluate(split="test"):
    weights = fit(list(cases("dev")))
    rl_logits = rl.run(np.loadtxt("rl_dev.txt"), split)
    dfs = []
    variants = {
        "compact": {},
        "compact_fixed": {"mode": "fixed"},
        "compact_shared": {"mode": "shared"},
        "no_trace": {"weight": 0},
        "no_bonus": {"bonus": 0},
        "feedback_only": {"mode": "feedback_only"},
    }
    for s, (m, d, j, a, b), rlogit in zip(
        cases(split), read(split), rl_logits, strict=True
    ):
        assert (s["mouse"], s["date"]) == (m, d)
        k = s["k"]
        y = s["stayed"]
        t = s["t"]
        scores = dict(s["rules"])
        for tag, logit in [
            ("logistic", base_predictions(s, weights)),
            ("rl", k * rlogit),
        ]:
            scores[tag] = expit(logit)
            scores[tag + "_online"] = adjust(logit, y, k, 0.1, 0.1)
        for label, params in variants.items():
            scores[label] = stream(a, b, **params)
        frame = pd.DataFrame(
            dict(
                mouse=m,
                date=d,
                trial=s["trial"],
                t=t,
                adjacent=j[t] == j[t - 1] + 1,
                dry_side=k,
                stayed=y,
                **scores,
            )
        )
        dfs.append(frame)
    df = pd.concat(dfs, ignore_index=True)
    df.to_csv("predictions.csv", index=False, float_format="%.8f")
    rows = []
    for who, f in [("all", df), ("adjacent", df[df.adjacent]), *df.groupby("mouse")]:
        for tag in scores:
            acc, brier = measure(f[tag].values, f.stayed.values)
            rows.append(
                [
                    who,
                    tag,
                    len(f),
                    round(acc * len(f)),
                    acc,
                    brier if tag not in s["rules"] else None,
                ]
            )
    results = pd.DataFrame(
        rows, columns=["subset", "method", "trials", "correct", "accuracy", "brier"]
    )
    results.to_csv("summary.csv", index=False, float_format="%.9f")
    print(results[results.subset == "all"].to_string(index=False))
    print(
        results.pivot(index="subset", columns="method", values="brier")[
            [
                "logistic",
                "rl",
                "rl_online",
                "logistic_online",
                "compact_fixed",
                "compact_shared",
                "compact",
            ]
        ]
    )
    print(
        results.pivot(index="subset", columns="method", values="accuracy")[
            [
                "logistic",
                "rl",
                "rl_online",
                "logistic_online",
                "compact_fixed",
                "compact_shared",
                "compact",
            ]
        ]
    )
    print(df.groupby("two_back").stayed.agg(["sum", "size", "mean"]))
    print("Changes (static→online)")
    diff = (df.compact >= 0.5) != (df.compact_fixed >= 0.5)
    print(
        "Changed",
        sum(diff),
        "corrected",
        sum(diff & ((df.compact >= 0.5) == df.stayed)),
    )
    print("Test sessions:", len(dfs))
    return df


if __name__ == "__main__":
    evaluate()
