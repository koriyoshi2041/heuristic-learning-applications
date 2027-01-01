from aggregate import *

# Independently reconstruct the rule with raw ratios to audit each prediction.
df = read()
ref = pd.read_csv(root / "test_predictions.csv").set_index("task")
rows = []
for domain, g in df.groupby("domain_id"):
    dev = g[g.split == "dev"].copy()
    dev["ratio"] = dev.answer / dev.correct_answer
    dev["log_ratio"] = np.log(dev.ratio)
    stats = dev.groupby("user_id").log_ratio.agg(
        [
            "size",
            lambda r: r.abs().mean(),
            "median",
            lambda r: (r - r.median()).abs().median(),
        ]
    )
    stats.columns = ["n_dev", "err", "bias", "spread"]
    for task, q in g[g.split == "test"].groupby("task_id"):
        ranked = (
            stats.query("n_dev >= 5")
            .join(q.set_index("user_id").answer, how="inner")
            .sort_values("err", kind="stable")
        )
        a = ranked.iloc[0]
        uid = a.name
        dev_ratios = dev[dev.user_id == uid].sort_values("task_id")
        ratios = " ".join(
            f"{t}:{r:.4f}" for t, r in zip(dev_ratios.task_id, dev_ratios.ratio)
        )
        factor = np.exp(a.bias)
        raw = ranked.answer.iloc[:3].to_numpy()
        value = a.answer / factor if a.spread <= 0.1 else np.median(raw)
        assert np.isclose(ref.loc[task, "stable"], value)
        rows.append(
            dict(
                domain=domains[domain],
                task=task,
                n_dev=int(a.n_dev),
                calibration_ratios=ratios,
                factor=factor,
                spread=a.spread,
                top1=raw[0],
                top2=raw[1],
                top3=raw[2],
                action="divide" if a.spread <= 0.1 else "median3",
                estimate=value,
                reference=ref.loc[task, "truth"],
            )
        )
pd.DataFrame(rows).to_csv(root / "trace.csv", index=False)
