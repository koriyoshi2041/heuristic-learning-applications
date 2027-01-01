from records import *
from xgboost import XGBRegressor, XGBClassifier
from sklearn.metrics import mean_absolute_error


def features(d, beta=None):
    x = d.drop(columns="signature").copy()
    s = slope(d)
    g = np.where(s >= 0, 1, -1)
    h = d.short_geodesic_real_part.to_numpy()
    t = d.short_geodesic_imag_part.to_numpy() * g
    u = d.meridinal_translation_real.to_numpy() * g
    v = d.meridinal_translation_imag.to_numpy()
    l = d.longitudinal_translation.to_numpy()
    V = d.volume.to_numpy()
    cs = d.chern_simons.to_numpy() * g
    r = 2 * d.injectivity_radius.to_numpy()
    C = d.cusp_volume.to_numpy()
    b = (formula(d) if beta is None else simple(d) @ beta) * g
    x["short_geodesic_imag_part"] = t
    x["meridinal_translation_real"] = u
    x["chern_simons"] = cs
    x["s"] = abs(s)
    x["score"] = b
    x["drift"] = t / (h * h + t * t)
    x["logterm"] = t * np.log(h)
    more = pd.DataFrame(
        dict(
            gap=h - r,
            has=(h - r > 1e-5).astype(float),
            abs_t=abs(t),
            volume_ratio=C / V,
            cusp_tilt=l / v,
            u_norm=np.hypot(u, v),
            image=l * v / (u * u + v * v),
            cusp_height=C / (u * u + v * v),
            volume_loss=V - C,
            area=l * v / C,
            sn=abs(s) / V,
            reciprocal=h / (h * h + t * t),
            cos_t=np.cos(t),
            sint=np.sin(t),
            normalized_u=u / v,
            vol_norm=V / (u * u + v * v),
            cs_phase=np.sin(cs * 4 * np.pi),
            cs_magnitude=abs(cs),
            angle=np.arctan2(v, u),
            cs_sign=np.sign(cs),
            real_n=u * l,
            real_v=u * v,
            adj_count=d.hyperbolic_adjoint_torsion_degree.to_numpy() / V,
            degree_count=d.hyperbolic_torsion_degree.to_numpy() / V,
        )
    )
    return np.asarray(x), more.values, g, b


def evaluate(a, b):
    x, u, g, z = features(a)
    v, t, h, q = features(b)
    y = a.signature.to_numpy() * g
    test = b.signature.to_numpy() * h
    for name, pair in [("orient", (x, v)), ("more", (np.c_[x, u], np.c_[v, t]))]:
        X, T = pair
        for target in ["raw", "residual", "ceil", "parity"]:
            kw = dict(
                max_depth=6,
                n_estimators=400,
                learning_rate=0.1,
                n_jobs=2,
                tree_method="hist",
                reg_lambda=1,
                min_child_weight=5,
            )
            if target in ("raw", "residual"):
                model = XGBRegressor(**kw).fit(X, y if target == "raw" else y - z)
                p = model.predict(T) + (0 if target == "raw" else q)
                pred = np.rint(p / 2) * 2
            else:
                if target == "ceil":
                    lo = np.floor(z / 2) * 2
                    yt = (y > lo).astype(int)
                    X = np.c_[X, z - lo]
                    T = np.c_[T, q % 2]
                    model = XGBClassifier(**kw).fit(X, yt)
                    pred = np.floor(q / 2) * 2 + 2 * model.predict(T)
                else:
                    yt = ((y / 2) % 2).astype(int)
                    X = np.c_[X, np.cos(np.pi * z / 2)]
                    T = np.c_[T, np.cos(np.pi * q / 2)]
                    model = XGBClassifier(**kw).fit(X, yt)
                    k = model.predict(T) * 2
                    pred = 4 * np.rint((q - k) / 4) + k
            print(name, target, round(float(np.mean(pred == test)), 6), flush=True)


if __name__ == "__main__":
    evaluate(*data()[:2])
