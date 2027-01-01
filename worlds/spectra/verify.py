"""Independent arithmetic from the archived coefficients/mixtures, no optimizer required."""

from pathlib import Path
import json, csv
import numpy as np

D = Path(__file__).resolve().parent


def rows(filename):
    return list(csv.DictReader((D / filename).open()))


def main():
    from engine import N as nm, A as sp, X as wn

    assert (
        np.isfinite(sp).all()
        and np.min(sp) >= 0
        and np.max(sp) <= 1 + 1e-8
        and len(set(nm)) == len(sp)
    )
    lib = dict(zip(nm, sp))
    v = lib["UV|Maple_Leaves_DW92-1_BECKa"]

    def mix(z, tag):
        for n, x in z.items():
            assert x >= 0 and n[:2] in tag
        return sum((x * lib[n] for n, x in z.items()), start=np.zeros_like(v))

    audit = json.loads((D / "audit.json").read_text())
    for rid, ex in audit.items():
        tag = {"UM"} if rid.startswith("original_") else {"UM", "EM", "ER"}
        m = sp[[s[:2] in tag for s in nm]]
        b = np.searchsorted(wn, ex["channels"])
        f = ex["maple"]
        assert (
            abs(sum(ex["left"].values()) - 1) < 1e-7
            and abs(sum(ex["right"].values()) + f - 1) < 1e-7
        )
        x = mix(ex["left"], tag)
        y = mix(ex["right"], tag) + f * v
        assert np.allclose(x, ex["fake"], atol=1e-8, rtol=0) and np.allclose(
            y, ex["true"], atol=1e-8, rtol=0
        )
        assert abs(x[b] - y[b]).max() <= 0.0050001
        w = np.array(ex["weights"])
        s = m[:, b] @ w
        val = v[b] @ w
        assert val > s.min()
        bound = (np.ptp(s) + 0.005 * abs(w).sum()) / (val - s.min())
        assert abs(bound - f) < 1e-6
    print("All archived maple mixtures meet their certified upper bounds.")
    assert len(rows("pairs.csv")) == 1178
    assert min(float(s["hidden"]) for s in rows("pairs.csv")) == float(
        rows("pairs.csv")[0]["hidden"]
    )
    t = rows("transfer.csv")
    assert len(t) == 556
    assert abs(np.median([float(s["pair"]) for s in t]) - 0.507847) < 1e-6
    a = rows("index.csv")
    assert min(float(s["frozen"]) - float(s["pair"]) for s in a) > -1e-6
    yy = rows("follow.csv")
    hh = rows("after700.csv")
    cc = rows("decision.csv")
    assert len(hh) == len(cc) == 4436
    assert sum(int(s["700+740"]) for s in yy if s["set"] == "test" and s["initial"] == "0") == 1725
    assert sum(int(s["690+720"]) for s in yy if s["set"] == "test" and s["initial"] == "0") == 1618
    for s, r in zip(hh, cc):
        y = yy[int(s["row_follow_csv_1based_including_header"]) - 2]
        assert (
            y["vegetation"] == r["veg"]
            and y["background"] == r["rock"]
            and y["fraction"] == r["coverage"]
        )
        assert s[s["cross"]] == r["outcome_first3"] and s[r["choice_first2"]] == r["outcome_first2"]
        assert s["730"] == r["fixed730"]
        assert s["740"] == y["700+740"] and s["750"] == y["700+750"]
    assert [
        sum(int(s[x]) for s in cc) for x in ("outcome_first3", "outcome_first2", "fixed730")
    ] == [1767, 1762, 1743]
    print("All paired decisions and scores agree.")


if __name__ == "__main__":
    main()
