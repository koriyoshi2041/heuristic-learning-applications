from base import *
from trial import get


def north(name):
    x, y = get(name)
    q = x.mean(3)
    A = q[..., 0, 18]
    B = q[..., 0, 19]
    C = q[..., 1, 18]
    D = q[..., 1, 19]
    # Pacific dipole. No cross-year normalization.
    pred = dict(
        SST=A,
        sub=C,
        dipp=A - B,
        deep=C - D,
        mix=(A - B) + (C - D),
        cross=A - D,
        west=A + C,
    )
    return pred, y


def take(dev):
    out = []
    for n, a, b in [
        ("SODA", 0, None),
        ("CMIP5", 0, None),
        ("GODAS", 2, 18),
        ("GODAS", 19, 28),
    ]:
        pred, y = north(n)
        for k, v in pred.items():
            i = slice(a, b)
            s = metrics(v[:, i].reshape(-1, 12), y[:, i].reshape(-1, 12))
            out.append([n, a, k, *s])
    if dev:
        z = pd.DataFrame(
            out, columns=["source", "start", "name", "DJF", "avg12", "pool"]
        )
        z.to_csv("north_dev.csv", index=False)
        print(
            z.pivot(index="name", columns=["source", "start"], values=["DJF", "avg12"])
            .round(3)
            .to_string()
        )


if __name__ == "__main__":
    take(True)
