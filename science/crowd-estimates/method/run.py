from aggregate import *
import openpyxl, statistics as st


def historical():
    a = [
        r[0]
        for r in openpyxl.load_workbook(
            root / "galton_data.xlsx", data_only=True
        ).active.values
    ]
    assert len(a) == 787 and a == sorted(a)
    y = 10 * 112 + 2 * 28 + 21
    p = {
        "n": len(a),
        "truth": y,
        "sum": sum(a),
        "mean": st.mean(a),
        "median": st.median(a),
        "geomean": st.geometric_mean(a),
        "trim": st.mean(a[78:-78]),
    }
    print(p)
    pd.DataFrame([p]).to_csv(root / "ox.csv", index=False)


def test():
    df = read()
    assert (
        df.task_id.nunique() == 100
        and ((df.task_id % 2 == 0) == (df.split == "dev")).all()
    )
    for suffix, z in [("dev", df.query('split=="dev"')), ("test", df), ("strict", df)]:
        if suffix == "strict":
            a = z.query('split=="dev"').copy()
            a["precise"] = np.abs(np.log(a.answer / a.correct_answer)) <= 0.01
            c = a.groupby(["domain_id", "user_id"]).precise.agg(["mean", "size"])
            banned = c[(c["mean"] >= 0.5) & (c["size"] >= 5)].reset_index()
            print(banned.groupby("domain_id").size())
            z = z.merge(
                banned[["domain_id", "user_id"]],
                on=["domain_id", "user_id"],
                how="left",
                indicator=True,
            ).query('_merge=="left_only"')
        out = cv(z, suffix != "dev")
        err = errors(out)
        summary = (
            err.groupby(out.domain)
            .mean()
            .T.assign(overall=err.mean(), within_25pct=(err <= np.log(1.25)).sum())
        )
        show = [
            "mean",
            "median",
            "geom",
            "trim",
            "conf",
            "topconf",
            "inverse",
            "best1",
            "best3",
            "best5",
            "best10",
            "personal",
            "always_correct",
            "no_adjust",
            "stable",
            "mad_5_1",
        ]
        print(suffix, summary.loc[show].round(4).to_string())
        summary.to_csv(root / f"{suffix}_summary.csv")
        out = out[["domain", "task", "truth"] + show]
        out.iloc[:, 2:] = np.exp(out.iloc[:, 2:])
        out.to_csv(root / f"{suffix}_predictions.csv", index=False)


if __name__ == "__main__":
    historical()
    test()
