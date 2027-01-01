from base import *
from north import north


def library():
    x = {
        f"trial/{k}": p
        for k, p in np.load("trial.npz").items()
        if k.endswith("_CMIP") or k.endswith("_SODA")
    }
    x.update(
        {f"phase/{k}": p[:, :, 16:19].mean(-1) for k, p in np.load("phase.npz").items()}
    )
    x.update(
        {f"neural/{k}": p.mean(0)[:, :, 17] for k, p in np.load("neural.npz").items()}
    )
    x.update({f"north/{k}": p[0] for k, p in north("GODAS")[0].items()})
    x.update(
        {
            f"atlas/{k}": p
            for k, p in np.load("interact.npz").items()
            if k.split("_")[0] in ["S", "C", "median"] and k.split("_")[1] == "1"
        }
    )
    x.update(
        {
            f"background/{k}": p
            for k, p in np.load("background.npz").items()
            if k.split("_")[2] == "1" and k.endswith("world")
        }
    )
    return x


def trend(x, months):
    x = x.reshape(-1, x.shape[-1])
    c = np.concatenate([x[:1] * 0, x.cumsum(0)])
    q = np.arange(1, len(c))
    p = np.maximum(q - months, 0)
    return ((c[q] - c[p]) / (q - p)[:, None]).reshape(-1, 12, x.shape[-1])


def score(x, y):
    c = corr(x, y[..., None])
    return np.array([c[-1], c.mean(0)]).T


def scores(x, y):
    return np.column_stack(
        [score(x[2:18], y[2:18]), score(x[19:28], y[19:28]), score(x[2:28], y[2:28])]
    )


def run():
    d = library()
    y = labels("GODAS")
    x = np.stack(list(d.values()), axis=-1)
    items = {}
    for w in [0, 24, 36, 48, 72, 96]:
        a = trend(x, w) if w else np.zeros_like(x)
        for k in [0.5, 1.0, 1.5] if w else [1.0]:
            p = x - a * k
            items.update({f"{w}/{k}/{name}": p[:, :, i] for i, name in enumerate(d)})
    a = np.stack(list(items.values()), axis=-1)
    t = pd.DataFrame(
        scores(a, y), columns=["D1", "A1", "D2", "A2", "D", "A"], index=list(items)
    )
    t.to_csv("feedback_dev.csv")
    np.savez_compressed("feedback.npz", keys=np.array(list(items)), values=a)
    print(t.sort_values("D", ascending=False).head(8).round(3))
    print(t.sort_values("A", ascending=False).head(8).round(3))
    print(t.groupby(t.index.str.split("/").str[0]).mean().round(3))
    print(t.groupby(t.index.str.split("/").str[2]).mean().round(3))


if __name__ == "__main__":
    run()
