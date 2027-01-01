"""Prospective predictive mixture. The bank sees the current display and all previous observations only."""

from fdata import *
from scipy.special import expit, softmax
from scipy.stats import qmc


def params(j=13, seed=97):
    x = qmc.Sobol(20, seed=seed).random_base2(j)

    def pick(i, l):
        return np.asarray(l)[(len(l) * x[:, i]).astype(int)]

    def normal(i, s):
        from scipy.special import ndtri

        return s * ndtri(x[:, i])

    return dict(
        alpha=pick(0, [0.12, 0.25, 0.42, 0.64, 0.85, 0.99]),
        beta=pick(1, [1, 2, 3, 4, 5.5, 7.5, 10, 14]),
        asym=pick(2, [-0.36, -0.15, 0, 0, 0, 0.15, 0.36]),
        forget=pick(3, [0.0, 0.0, 0.025, 0.065, 0.15, 0.3]),
        lapse=pick(4, [0.008, 0.015, 0.035, 0.08, 0.15]),
        stay=normal(5, 0.85) + 0.45,
        always=normal(6, 0.36),
        pos=normal(7, 0.31),
        key=normal(8, 0.44),
        stick=normal(9, 0.6) + 0.4,
        reward=normal(10, 0.7),
        frac=pick(11, [0, 0.25, 0.6, 0.85, 1.0, 1.0, 1.0, 1.0]),
        mode=pick(12, [0, 0, 0, 1, 2, 3]),
        pv=pick(13, [0.15, 0.4, 0.8]),
        common=normal(14, 0.45),
        transfer=normal(15, 0.45),
        prior=pick(16, [0.25, 0.5, 0.5, 0.5, 0.65, 0.8]),
        side2=normal(17, 0.4),
        prate=pick(18, [0.1, 0.3, 0.7]),
        loss=normal(19, 0.55),
    )


def make(t, j=13, seed=97, ablate=""):
    o = params(j, seed)
    if ablate == "nosecond":
        o["frac"] *= 0
    if ablate == "nowin":
        o["reward"] *= 0
    if ablate == "nokey":
        o["key"] *= 0
        o["pos"] *= 0
        o["side2"] *= 0
    if ablate == "nodecay":
        o["forget"] *= 0
    if ablate == "norepeat":
        o["stay"] *= 0
        o["stick"] *= 0
    y = []
    flag = []
    z = []
    d = 2**j
    values = np.tile(o["prior"], (3, 2, 1))
    past = [0] * 3
    freq = [np.zeros(d) for _ in range(3)]
    rprev = [0.0] * 3
    prev_side = 0
    prevstate = 0
    frequent = 0
    prev_dest = 0

    def observe(g, left, correction, dv, choice):
        side = 2 * left - 1
        a = (
            o["beta"] * dv
            + o["stay"] * past[g]
            + o["stick"] * freq[g]
            + o["always"]
            + correction
        )
        a += o["reward"] * rprev[g] * past[g] + o["loss"] * past[g] * (rprev[g] < 0)
        if g:
            a += o["side2"] * (2 * g - 3) + o["key"] * side * prev_side
        else:
            a += o["pos"] * side + o["key"] * side * prev_side
        p = o["lapse"] * 0.5 + (1 - o["lapse"]) * expit(a)
        y.append(choice)
        flag.append(int(g > 0))
        z.append(np.log(p if choice else 1 - p).astype("f"))
        past[g] = 2 * choice - 1
        freq[g] = freq[g] * (1 - o["prate"]) + o["prate"] * past[g]

    for left, a, s, l, b, r in t:
        vv = values[1:]
        local = vv.max(1)
        local = np.where(o["mode"] == 1, vv.mean(1), local)
        local = np.where(
            o["mode"] == 2, vv[np.arange(2), [(x + 1) // 2 for x in past[1:]]], local
        )
        local = np.where(o["mode"] == 3, (vv**2).sum(1) / (vv.sum(1) + 0.001), local)
        dv = o["frac"] * (local[1] - local[0]) + (1 - o["frac"]) * (
            values[0, 1] - values[0, 0]
        )
        correction = o["common"] * prev_dest * rprev[0] + o["transfer"] * prev_dest
        observe(0, left, correction, dv, a)
        prev_side = (2 * left - 1) * (2 * a - 1)
        if s < 0:
            continue
        g = s + 1
        dv = values[g, 1] - values[g, 0]
        observe(g, l, 0, dv, b)
        for k, h in [(0, a), (g, b)]:
            old = values[k, h].copy()
            values[k, h] = old + (o["alpha"] + (2 * r - 1) * o["asym"]).clip(
                0.01, 1.0
            ) * (r - old)
            rprev[k] = 2 * r - 1
            values[k, 1 - h] += o["forget"] * (o["prior"] - values[k, 1 - h])
        prev_dest = 2 * s - 1
    return np.array(z), np.array(flag)


def sequential(z, flag, gamma=0.99, share=0.0, power=1.0):
    w = np.zeros((2, z.shape[1]), dtype="f")
    out = []
    for row, f in zip(z, flag):
        p = softmax((w[f] + share * w[1 - f]) * power)
        out.append(-np.log(p @ np.exp(row)))
        w[f] = w[f] * gamma + row
    return np.asarray(out)


if __name__ == "__main__":
    print(ref.query("participant<=4").groupby("stage").mean().to_string())
    data = [make(t) for t in T[:4]]
    m = np.concatenate([d[1] for d in data])
    for g in [0.965, 0.99, 0.998, 1.0]:
        for sh in [0, 0.3, 0.7]:
            z = [sequential(*d, g, sh) for d in data]
            zz = np.concatenate(z)
            print(
                g,
                sh,
                np.round(
                    [zz.mean(), zz[m == 0].mean(), zz[m == 1].mean()]
                    + [x.mean() for x in z],
                    5,
                ),
            )
