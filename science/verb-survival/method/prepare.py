from pathlib import Path
import json, re
import pandas as pd, numpy as np
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parent
S = ROOT / "source"
O = ROOT / "data"


def source():
    d = pd.read_csv(S / "3_ESM.txt", sep="\t").iloc[:, :7]
    d.columns = "word count y mid old old_src mid_src".split()
    d = d[d.old == 1].copy().reset_index(drop=True)
    d["f"] = d["count"] / 1775933
    assert len(d) == 177 and d.mid.sum() == 145 and d.y.sum() == 98
    d["train"] = 1
    d.loc[np.random.default_rng(3817).choice(len(d), 60, replace=False), "train"] = 0
    ph = {"slink": "S L IH1 NG K", "shrive": "SH R AY1 V", "smite": "S M AY1 T"}
    wanted = set(d.word)
    for line in open(S / "cmudict.dict"):
        w, *p = line.split("#")[0].split()
        if w in wanted:
            ph[w] = " ".join(p)

    def pronounce(w):
        z = ph[w].split()
        a = [i for i, v in enumerate(z) if "1" in v]
        idx = a[-1] if a else [i for i, v in enumerate(z) if v[-1].isdigit()][-1]
        vow = re.sub("[012]", "", " ".join(z[idx:])).split()
        return [
            ph[w],
            vow[0],
            "-".join(vow[1:]) or "_",
            "-".join(vow),
            vow[-1],
            len(z),
            sum(p[-1].isdigit() for p in z),
        ]

    d["phone vowel coda rhyme last length syllables".split()] = [
        pronounce(w) for w in d.word
    ]
    return d


def reproduce(d, year=1100):
    f = d.f.to_numpy()
    edges = np.linspace(np.log10(min(f) * 0.99), np.log10(max(f)) + 0.001, 7)
    c = (edges[:-1] + edges[1:]) / 2
    mat = np.column_stack(
        [np.histogram(np.log10(f[d[k] == 1]), edges)[0] for k in ["old", "mid", "y"]]
    )
    log = np.log10(mat[:4])
    decay = -np.polyfit([800, year, 2000], log.T, 1)[0]
    exp = [
        np.polyfit(c[:4], np.log10(v), 1)[0]
        for v in [log[:, 0] - log[:, 2], log[:, 1] - log[:, 2], decay]
    ]
    return mat, c, exp


def ll(y, h):
    return np.where(y == 1, h, -np.log(-np.expm1(-h)))


def fit(f, y, fixed=None):
    x = np.log(f / 0.0001)

    def score(a):
        return ll(y, np.exp(a[0] - (fixed if fixed is not None else a[1]) * x)).sum()

    return minimize(
        score,
        [0.0] if fixed is not None else [0.0, 0.5],
        method="L-BFGS-B",
        bounds=[(-10, 10)] if fixed is not None else [(-10, 10), (-2, 3)],
    ).x


def prob(f, par):
    return np.exp(-np.exp(par[0]) * (f / 0.0001) ** (-par[1]))


if __name__ == "__main__":
    d = source()
    d.to_csv(O / "dictionary.csv", index=False)
    mat, c, exp = reproduce(d)
    print(mat, exp, "with 1200 for Middle", reproduce(d, 1200)[2])
    pd.DataFrame(
        np.column_stack([10**c, mat]), columns="freq old middle modern".split()
    ).to_csv(O / "bins.csv", index=False)
    tr = d[d.train == 1].copy()
    k = fit(tr.f.to_numpy(), tr.y.to_numpy(), 0.5)[0]
    tr["estimate"] = prob(tr.f.to_numpy(), [k, 0.5])
    tr["residual"] = tr.y - tr.estimate
    tr.sort_values("residual").to_csv(O / "dev-errors.csv", index=False)
    for z in ["rhyme", "vowel", "coda", "last", "syllables"]:
        t = tr.groupby(z).agg(
            n=("word", "size"),
            res=("residual", "sum"),
            members=("word", lambda s: ",".join(s)),
        )
        print(
            t[t.n >= 3]
            .sort_values("res", key=abs, ascending=False)
            .head(7)
            .to_string(max_colwidth=75)
        )
    print(
        tr.loc[
            tr.residual.abs() > 0.72, "word count y rhyme residual".split()
        ].to_string(index=False)
    )
