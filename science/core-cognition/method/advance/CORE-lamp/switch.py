"""Adaptive mix, selected on four-fold training predictions. Exploratory after the first test."""

from compete import *
from scipy.special import softmax


def specialist(rows, stage):
    # Jeffreys online frequencies for 5 simple habits. Always score before seeing the action.
    out = np.full((len(rows), 150, 5), 0.5)
    for i, (_, _, t) in enumerate(rows):
        wins = np.zeros(5)
        tot = np.zeros(5)
        last = np.zeros(3)
        reward = np.zeros(3)
        lastdest = 0
        common = 0
        for j, (l, a, s, k, b, r) in enumerate(t):
            if a < 0:
                continue
            if stage == 0:
                sign = np.array(
                    [1, 2 * l - 1, last[0], last[0] * reward[0], lastdest * reward[0]]
                )
                out[i, j] = 0.5 + sign * ((wins + 0.5) / (tot + 1) - 0.5)
                wins += sign == (2 * a - 1)
                tot += sign != 0
            last[0] = 2 * a - 1
            if b < 0:
                continue
            g = s + 1
            if stage == 1:
                sign = np.array([1, 2 * k - 1, last[g], last[g] * reward[g], last[0]])
                out[i, j] = 0.5 + sign * ((wins + 0.5) / (tot + 1) - 0.5)
                wins += sign == (2 * b - 1)
                tot += sign != 0
            last[g] = 2 * b - 1
            reward[g] = 2 * r - 1
            reward[0] = 2 * r - 1
            lastdest = 2 * s - 1
    return out


def experts(mats, rows, stage, cross=True):
    keys, a, scale = prior_keys(mats, stage)
    if cross:
        pcv = dict(np.load(f"linear_cv{stage}.npz"))
        qcv = dict(np.load(f"meta_cv{stage}.npz"))
        p = np.mean([pcv[str(k)] for k in keys], 0)
        q = 0.65 * qcv["adapt"] + 0.35 * qcv["aux"]
        x, h, y, v = mats
        order = np.random.default_rng(2027).permutation(85)
        groups = np.array_split(order, 4)
        ids = np.arange(85)
        d = mats
    else:
        te = matrices(rows)[stage]
        d = tuple(np.concatenate(z) for z in zip(mats, te))
        ids = np.arange(85, 94)
        groups = [ids]
        x, h, y, v = te
        p = np.full(y.shape, 0.5)
        q = np.full(y.shape, 0.5)
        for r in pd.read_csv("forecast.csv").itertuples():
            if r.stage != stage:
                continue
            i = next(i for i, t in enumerate(rows) if t[0] == r.id)
            p[i, r.trial] = r.adaptive
            q[i, r.trial] = r.meta
        assert np.max(abs(np.where(v, p - 0.5, 0))) > 0.0
    inverse = np.zeros_like(p)
    for valid in groups:
        train = np.setdiff1d(np.arange(85), valid)
        params = estimate(d, train, 5.0)
        xx = d[0].copy()
        if stage == 0:
            xx[:, :, [23, 24, *range(28, 36)]] *= -1
        else:
            xx[:, :, [4, 8, 10, 13, 14, 15, 16, 17]] *= -1
        fallback = adapt((xx, *d[1:]), valid, params, 0.8, 0.005, 0.997)
        inverse[valid if cross else np.arange(9)] = fallback
    spec = specialist(rows, stage)
    return np.concatenate([np.stack([p, q, inverse], -1), spec], -1), y, v


def prior(a, b, small):
    return np.array(
        [(1 - b - small) * (1 - a), (1 - b - small) * a, b, *([small / 5] * 5)]
    )


def mix(experts, y, v, w, gain, tau):
    likelihood = np.where(y[:, :, None] == 1, experts, 1 - experts)
    logp = np.log(likelihood) * v[:, :, None]
    logweight = np.log(np.maximum(w, 1e-25)) + gain * np.pad(
        np.cumsum(logp, axis=1)[:, :-1], ((0, 0), (1, 0), (0, 0))
    )
    return expit(logit((softmax(logweight, axis=2) * experts).sum(-1)) * tau)


def select_mix(inp):
    # Fix 5% outside the two main experts as an invitation to switch strategy.
    rows = []
    for a in [0.1, 0.3, 0.5]:
        for gain in [0.1, 0.3, 0.6, 1.0]:
            for tau in [1.0, 1.05, 1.1]:
                w = prior(a, 0.025, 0.025)
                z = mix(*inp, w, gain, tau)
                rows.append((nll(z, *inp[1:]), a, gain, tau))
    return min(rows)


def run2(test):
    train = load()
    mats = matrices(train)
    plans = []
    for stage, d in enumerate(mats):
        xp = experts(d, train, stage)
        best = select_mix(xp)
        print("cross validation", stage, best, flush=True)
        plans.append(best)
    if not test:
        return
    te = load(True)
    series = []
    for stage, (d, (_, a, gain, tau)) in enumerate(zip(mats, plans)):
        inp = experts(d, te, stage, False)
        for key, w in [
            ("dynamic", prior(a, 0.025, 0.025)),
            ("no_inverse", prior(a, 0, 0.025)),
            ("base_mix", prior(a, 0, 0)),
        ]:
            p = mix(*inp, w, gain, tau)
            for j, (pid, kind, t) in enumerate(te):
                for i in np.nonzero(inp[2][j])[0]:
                    series.append(
                        dict(id=pid, stage=stage, trial=i, method=key, p=p[j, i])
                    )
    df = (
        pd.DataFrame(series)
        .pivot(index=["id", "stage", "trial"], columns="method", values="p")
        .reset_index()
    )
    df = pd.read_csv("forecast.csv").merge(
        df, on=["id", "stage", "trial"], validate="one_to_one"
    )
    assert len(df) == 2681
    df.to_csv("second_forecast.csv", index=False)
    out = df.copy()
    for k in df.columns[5:]:
        out[k] = -np.log(np.where(df.y == 1, df[k], 1 - df[k]))
    out.to_csv("second_loss.csv", index=False)
    print("averages", out.iloc[:, 5:].mean().round(7).to_string())
    print(out.groupby("id").mean().round(6).to_string())


if __name__ == "__main__":
    run2("test" in sys.argv)
