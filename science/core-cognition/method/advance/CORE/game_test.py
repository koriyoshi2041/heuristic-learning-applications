from games_core import *
import pandas as pd
from scipy.optimize import minimize

if __name__ == "__main__":
    d = np.load("game_dev.npz")
    x, y, v = d["x"], d["y"], d["v"]

    # weights from grouped cross-validation, regularized toward uniform
    def score(w):
        return loss(y, (v @ w)[:, None]).mean() + 0.001 * np.square(w).sum()

    w = minimize(
        score,
        np.ones(7) / 7,
        bounds=[(0, 1)] * 7,
        constraints=[dict(type="eq", fun=lambda a: a.sum() - 1)],
        tol=1.0e-10,
    ).x
    best = np.argmin(loss(y, v).mean(0))
    print("train", best, w, score(w))
    xt, yt = data(False)
    p = np.stack([m.fit(x, y).predict_proba(xt)[:, 1] for m in models()], 1)
    pt = np.column_stack([p, p.mean(1), p @ w])
    lv = np.column_stack([v, v.mean(1), v @ w])
    res = pd.DataFrame(
        dict(
            model=[
                "log01",
                "log05",
                "log25",
                "log1",
                "hist7",
                "hist11",
                "hist17",
                "avg",
                "grouped",
            ],
            cv=loss(y, lv).mean(0),
            test=loss(yt, pt).mean(0),
            total=loss(yt, pt).sum(0),
            acc=(yt[:, None] == (pt > 0.5)).mean(0),
        )
    )
    res.to_csv("game.csv", index=False)
    print(res.to_string(index=False))
    np.savez("game.npz", x=xt, y=yt, p=pt, w=w)
