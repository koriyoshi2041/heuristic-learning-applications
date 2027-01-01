from pairs import matrices
from models import *
from geometry import bounds
from sklearn.base import clone
from scipy.special import expit
from xgboost import XGBClassifier
from lightgbm import LGBMClassifier
from sklearn.metrics import roc_curve

Q = ROOT / "round2"


def bank():
    common = dict(
        n_jobs=1, random_state=371, n_estimators=120, learning_rate=0.06, verbosity=0
    )
    return {
        "RF": classifiers()["RF"],
        "Extra": classifiers()["Extra"],
        "GB": classifiers()["GB"],
        **{f"SVM{k}": make_pipeline(StandardScaler(), SVC(C=k)) for k in [1, 10, 100]},
        **{
            f"XGB{k}": XGBClassifier(max_depth=k, tree_method="hist", **common)
            for k in [2, 4, 6]
        },
        **{
            f"LGB{k}": LGBMClassifier(
                max_depth=k,
                min_child_samples=6,
                num_leaves=12,
                **dict(common, verbosity=-1),
            )
            for k in [2, 4]
        },
    }


def base(d):
    return fvec(d)


def extra(d):
    t = d.gold.to_numpy()
    m = d.mu.to_numpy()
    a = d.a
    b = d.b
    x = d.x
    return np.column_stack(
        [
            fvec(d),
            bounds(m, t, np.zeros(len(d))),
            a / x,
            t - 1,
            m - 0.414,
            (1 - t) * (t - 0.8),
            a - b,
            (a - b) / x,
            d.na / a**2,
            d.nb / b**2,
            (a + x) / (b + x) ** 2,
            b / a,
            x / b,
            d.na / d.nb,
        ]
    )


def run(models, X, Z, y):
    out = {}
    for name, f in models.items():
        fit = clone(f).fit(X, (y > 0).astype(int))
        out[name] = (
            2 * fit.predict_proba(Z)[:, 1] - 1
            if hasattr(fit, "predict_proba")
            else np.tanh(fit.decision_function(Z))
        )
    return out


def endpoints(d, raw, z, mode):
    t = d.copy()
    r = np.minimum(raw.rB1, raw.rB2) if z == 0 else np.maximum(raw.rB1, raw.rB2)
    t.b = r if mode == "full" else (t.b + r) / 2
    return encode(t)


def experiment():
    d = read()
    tr = d[d.train == 1]
    te = d[d.train == -1]
    dd, raw, P, v = matrices()
    blocks = [te, dd] + [
        endpoints(dd, raw, i, k) for k in ["half", "full"] for i in [0, 1]
    ]
    g = pd.concat(blocks, ignore_index=True)
    R = []
    y = dd.y.to_numpy()
    table = te[["formula", "y"]].reset_index(drop=True)
    dt = dd[["formula", "y"]].copy()
    for name, func in [("base", base), ("plus", extra)]:
        scores = run(bank(), func(tr), func(g), tr.y.to_numpy())
        scores["Tau"] = np.tanh(3 * g.margin.to_numpy())
        for method, q in scores.items():
            label = name + "_" + method
            test = q[: len(te)]
            table[label] = test
            R.append(["original", label, "mean", *stats(te.y.to_numpy(), test)])
            x, l, h, u, w = q[len(te) :].reshape(5, -1)
            for how, s in {
                "mean": x,
                "halfmin": np.minimum(l, h),
                "fullmin": np.minimum(u, w),
                "halfavg": (l + h) / 2,
                "fullavg": (u + w) / 2,
                "halfpool": (x + l + h) / 3,
                "fullpool": (x + u + w) / 3,
                "halfsmall": l,
                "halflarge": h,
                "fullsmall": u,
                "fulllarge": w,
                "halfsym": np.minimum(l, h) * 0.5 + x * 0.5,
            }.items():
                R.append(["transfer", label, how, *stats(y, s)])
                dt[label + "_" + how] = s
    table.to_csv(Q / "official-scores.csv", index=False)
    dt.to_csv(Q / "transfer-scores.csv", index=False)
    r = pd.DataFrame(R, columns="task model mode correct acc tpr tnr bal auc".split())
    r.to_csv(Q / "sweep.csv", index=False)
    for t in ["original", "transfer"]:
        print(t)
        for mode in ["bal", "auc"]:
            print(
                r[r.task == t]
                .sort_values(mode, ascending=False)
                .head(6)
                .round(4)
                .to_string(index=False)
            )
    print(
        r.query("task=='transfer' and mode=='mean'")
        .sort_values("auc", ascending=False)
        .head(7)
        .round(4)
        .to_string(index=False)
    )


if __name__ == "__main__":
    experiment()
