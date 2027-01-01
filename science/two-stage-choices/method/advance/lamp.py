from two import *
from pathlib import Path


def rockets():
    rows = []
    for path in sorted(Path("external/results/spaceship/choices").glob("*.csv")):
        a = pd.read_csv(path)
        a = a[(a.slow == 0) & (a.choice1 >= 0) & (a.choice2 >= 0)]
        left = (a.symbol0 != a.symbol1).astype(int)
        carpet = left ^ a.choice1
        assert ((carpet == a.final_state) == (a.common == 1)).all()
        rows.append(
            np.c_[
                left, carpet, a.final_state, np.zeros(len(a)), a.choice2, a.reward
            ].astype(int)
        )
    return rows


def prior(t):
    # Old, untouched grid from the previous comparison, expressed using integer actions.
    import itertools

    rate, weight, sticky, model, side = np.array(
        list(
            itertools.product(
                [0.15, 0.45, 0.85],
                [1.0, 3.0, 6.0, 10.0],
                [-0.5, 0.5, 1.5, 3.0, 5.0],
                [0, 0.5, 1.0],
                [-0.5, 0, 1.0],
            )
        )
    ).T
    q = np.full((3, 2, len(rate)), 0.5)
    prev = np.zeros(3)
    w = np.zeros((2, len(rate)))
    out = []
    flags = []
    for left, a, state, l, b, r in t:
        for g, seen, act in [(0, left, a)] + (
            [(state + 1, l, b)] if state >= 0 else []
        ):
            dv = q[g, 1] - q[g, 0]
            if g == 0:
                dv = (1 - model) * dv + model * (q[2].max(0) - q[1].max(0))
            p = 0.025 + 0.95 * expit(
                weight * dv + sticky * prev[g] + side * (2 * seen - 1)
            )
            f = int(g > 0)
            flags.append(f)
            v = p if act else 1 - p
            out.append(-np.log(softmax(w[f]) @ v))
            w[f] = 0.985 * w[f] + np.log(v)
            prev[g] = 2 * act - 1
        if state >= 0:
            q[0, a] += rate * (r - q[0, a])
            q[1 + state, b] += rate * (r - q[1 + state, b])
    return np.array(out), np.array(flags)


def transfer(t, raw, mode="role"):
    n = np.zeros((3, 2))
    s = n.copy()
    last = [-1] * 3
    w = np.zeros((3, 3))
    out = []
    for left, a, state, l, b, r in t:
        for g, seen, act in [(0, left, a)] + (
            [(state + 1, l, b)] if state >= 0 else []
        ):
            f = int(g > 0)
            mean = np.divide(s[g], n[g], where=n[g] > 0, out=np.full(2, -1.0))
            v = np.stack(
                [n[g] == 0, mean == mean.max(), np.arange(2) == last[g]], 1
            ).astype(float)
            if mode == "key":
                v = np.eye(3)[:2]
            # The previous binary predictor issues a distribution, raw is its logged loss on the true action.
            truth = np.exp(-raw[len(out)])
            base = np.array([1 - truth, 1 - truth])
            base[act] = truth
            p = softmax(np.log(base) + v @ w[g])
            out.append(-np.log(p[act]))
            w[g] += 0.2 * (v[act] - p @ v)
            last[g] = act
        if state >= 0:
            n[0, a] += 1
            n[state + 1, b] += 1
            s[0, a] += r
            s[state + 1, b] += r
    return np.asarray(out)


def new(t, mode="", d=13, seed=97):
    g, stage = make(t, d, seed, mode)
    return sequential(g, stage, 0.99, 0.3)


def evaluate(t, j, exp="carpet", checks=False):
    old, flags = prior(t)
    if exp == "carpet":
        r = ref[ref.participant == j + 1]
        assert np.max(abs(old - r.reward_model.to_numpy())) < 1e-10
    pr = [new(t, seed=seed) for seed in (97, 55, 122, 389)]
    ensemble = -np.log(np.exp(-np.array(pr)).mean(0))
    outputs = dict(
        stage=flags,
        old=old,
        keys=transfer(t, old, "key"),
        roles=transfer(t, old),
        single=pr[0],
        mixture=ensemble,
        adapt=transfer(t, ensemble),
    )
    if checks:
        for k in ["nokey", "nowin", "norepeat", "nodecay", "nosecond"]:
            outputs[k] = new(t, k)
    if exp == "carpet":
        outputs.update(Centaur=r.Centaur70B.values, C8=r.other.values)
    data = pd.DataFrame(outputs)
    data.insert(0, "id", j + 1)
    return data


if __name__ == "__main__":
    if len(sys.argv) == 1:
        z = pd.concat([evaluate(t, j, checks=True) for j, t in enumerate(T[:4])])
        print(z.groupby("stage").mean().round(4).to_string(), flush=True)
        print(z.mean().round(5))
    else:
        series = rockets() if sys.argv[1] == "space" else T
        frames = []
        for j, t in enumerate(series):
            frames.append(evaluate(t, j, sys.argv[1], True))
            print(j, flush=True)
        z = pd.concat(frames)
        z.to_csv(sys.argv[1] + ".csv", index=False)
        if sys.argv[1] == "carpet":
            z = z[z.id > 4]
        print(z.groupby("stage").mean().round(4).to_string())
        print(z.mean().round(5))
