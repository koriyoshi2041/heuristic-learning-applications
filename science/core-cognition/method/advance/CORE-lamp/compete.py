from linear import *
from meta_cv import model, tensor
from pathlib import Path
from scipy.special import logit
from scipy.optimize import minimize
from functools import lru_cache
import ast, pandas as pd, sys


def prior_keys(mat, stage):
    alg = dict(np.load(f"linear_cv{stage}.npz"))
    neural = dict(np.load(f"meta_cv{stage}.npz"))
    scores = sorted((nll(v, *mat[-2:]), k) for k, v in alg.items())
    keys = [k for _, k in scores[:8]]
    adaptive = np.mean([alg[k] for k in keys], 0)
    network = neural["adapt"] * 0.65 + neural["aux"] * 0.35
    chosen = (1e10,)
    for weight in [0.0, 0.15, 0.3, 0.45, 0.6]:
        p = adaptive * (1 - weight) + network * weight
        for scale in [0.9, 0.95, 1.0, 1.05, 1.1, 1.15, 1.2]:
            loss = nll(expit(scale * logit(p)), *mat[-2:])
            chosen = min(chosen, (loss, weight, scale))
    print("4-fold", stage, "best", chosen, "top8", keys, flush=True)
    return [ast.literal_eval(k) for k in keys], chosen[1], chosen[2]


def fit_predict(mat, nt, keys, weight, scale):
    a = np.arange(nt)
    b = np.arange(nt, len(mat[-1]))

    @lru_cache
    def fitprior(reg):
        return estimate(mat, a, reg)

    probs = [adapt(mat, b, fitprior(r), s, d, c) for r, s, d, c in keys]
    p1 = np.mean(probs, 0)
    data = tensor(mat)
    neural = {
        mode: np.mean([model(data, a, b, seed, mode) for seed in (7, 37, 107)], axis=0)
        for mode in ("adapt", "aux")
    }
    p2 = neural["adapt"] * 0.65 + neural["aux"] * 0.35
    final = expit(scale * logit(p1 * (1 - weight) + p2 * weight))
    # Suppress personal adaptation in the same fitted population prior.
    pri = fitprior(keys[0][0])
    x, h, y, v = mat
    fixed = expit(
        np.einsum("ntd,nd->nt", x[b], np.stack([pri[k][0] for k in h[b, :, 0].max(1)]))
    )
    return dict(main=final, adaptive=p1, meta=p2, fixed=fixed)


def run(score=False):
    tr = load()
    mats = matrices(tr)
    plan = [prior_keys(mat, stage) for stage, mat in enumerate(mats)]
    if not score:
        return
    te = load(True)
    assert len({r[0] for r in tr + te}) == 94
    x = matrices(te)
    scores = []
    for stage, (mat, evalmat) in enumerate(zip(mats, x)):
        d = tuple(np.concatenate(z) for z in zip(mat, evalmat))
        preds = fit_predict(d, len(tr), *plan[stage])
        for j, (pid, kind, t) in enumerate(te):
            for i in np.nonzero(evalmat[-1][j])[0]:
                scores.append(
                    dict(
                        id=pid,
                        condition=kind,
                        stage=stage,
                        trial=i,
                        y=evalmat[2][j, i],
                        **{name: float(p[j, i]) for name, p in preds.items()},
                    )
                )
    df = pd.DataFrame(scores).sort_values(["id", "trial", "stage"])
    assert len(df) == 2681
    df.to_csv("forecast.csv", index=False)
    evaluate(df)


def evaluate(df):
    out = df[["id", "condition", "stage", "trial"]].copy()
    for k in df.columns[5:]:
        out[k] = -np.log(np.where(df.y == 1, df[k], 1 - df[k]))
    out.to_csv("loss.csv", index=False)
    print(out.groupby(["condition", "stage"]).mean().round(5).to_string())
    print(out.groupby("id").mean().round(5).to_string())
    print(out[["main", "adaptive", "meta", "fixed"]].mean().round(7).to_string())
    print("CORE-phoneme", 1248.2467 / 2681, "CORE-bpe", 1204.1178 / 2681)


if __name__ == "__main__":
    run("test" in sys.argv)
