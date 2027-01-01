from fit import *
import json
import pandas as pd
from scipy.special import softmax


def scores(p, x):
    y = x[:, :, -1]
    pred = p.reshape(-1, 1400, 3).clip(1e-10)
    loss = -np.log(np.take_along_axis(pred, y[:, :, None], axis=-1)[:, :, 0])
    repeat = x[:, :, 2] > 0
    return [
        float(loss.mean()),
        float(loss[~repeat].mean()),
        float(loss[repeat].mean()),
        float((y == pred.argmax(-1)).mean()),
    ]


def cases(x):
    # Canonical grouping by the three initial multisets. A key is defined before any voluntary choice.
    context = np.zeros((len(x), 1400, 3, 3), "i4")
    for j, row in enumerate(x):
        last = {}
        count = {}
        for i, a in enumerate(row):
            if a[2] == 0:
                vals = a[5:8] * 10000 + a[8:11] * 100 + a[14:17]
                # use sample count, sum, and maximum. Store outcome after predicting.
                key = tuple(sorted(vals))
                sig = (key, a[1])
                options = tuple(vals)
            for f, ctx in enumerate([(sig, int(a[2])), (key, int(a[2])), (sig, 0)]):
                if ctx in last:
                    vote = last[ctx]
                    context[j, i, :, f] = vals == vote
            old = vals[a[-1]]
            last[(key, int(a[2]))] = last[(sig, int(a[2]))] = old
    return context


def prep(x):
    n, s, l, h, f = np.split(x[:, :, 5:-1].astype("f"), 5, axis=2)
    val = (s + 1.1) / (n + 0.2)
    prev = x[:, :, 3, None] == np.arange(3)
    late = x[:, :, 2, None] > 0
    top = val == val.max(-1, keepdims=True)
    prior = cases(x)
    return np.stack(
        [
            prev,
            top,
            n == 0,
            prev & (x[:, :, 1, None] <= 2),
            prev & top,
            prev & ~top,
            prev & (x[:, :, 4, None] >= 5),
            f == 0,
            n == 1,
            prior[:, :, :, 0],
            prior[:, :, :, 1],
        ],
        -1,
    ).astype("f")


def adapt(p, x, feat, lr=0.1, temperature=1.0, decay=0.995):
    phi = feat.transpose(1, 0, 2, 3)
    weights = np.zeros((len(x), 3, feat.shape[3]), "f")
    prelog = np.log(p.reshape(-1, 1400, 3).clip(1e-9)).transpose(1, 0, 2)
    y = np.eye(3, dtype="f")[x[:, :, -1]].transpose(1, 0, 2)
    state = np.where(x[:, :, 2] > 0, 2, (x[:, :, 1] == 6).astype(int)).T
    out = []
    for i in range(1400):
        ids = np.arange(len(x))
        w = weights[ids, state[i]]
        a = prelog[i] * temperature + np.einsum("ijk,ik->ij", phi[i], w)
        prob = softmax(a, axis=1)
        out.append(prob)
        weights[ids, state[i]] = w * decay + lr * np.einsum(
            "ij,ijk->ik", y[i] - prob, phi[i]
        )
    return np.stack(out, axis=1)


def infer(keys, x):
    feats = [torch.tensor(z.reshape(-1, *z.shape[2:])) for z in allfeats(x)]
    ret = {}
    for sp in keys:
        net = model(sp)
        net.load_state_dict(
            torch.load(sp + ".pt", map_location="cpu", weights_only=True)
        )
        ret[sp] = predict(net.eval(), feats).reshape(-1, 1400, 3)
    return ret


def dev(keys):
    x = np.load("train.npy")[-50:]
    feat = prep(x)
    v = np.array([np.load(key + "_valid.npy").reshape(-1, 1400, 3) for key in keys])
    p = v.mean(0)
    base = scores(p, x)
    print("raw", base)
    rows = []
    for lr in (0.0, 0.005, 0.015, 0.04, 0.08):
        for temp in (0.96, 0.98, 1.0, 1.02):
            pr = adapt(p, x, feat, lr, temp)
            rows.append([lr, temp, *scores(pr, x)])
    print("best", sorted(rows, key=lambda r: r[2])[:4])
    pd.DataFrame(rows, columns=["lr", "temp", "loss", "first", "later", "top1"]).to_csv(
        "dev-" + str(len(keys)) + ".csv", index=False
    )


if __name__ == "__main__":
    dev(sys.argv[1:])
