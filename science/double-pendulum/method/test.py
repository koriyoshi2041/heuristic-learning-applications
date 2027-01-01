from improve import *
import csv


def derivative(q, f):
    a, b, u, v = q.T
    B = f["v²"]
    D = f["cos(a)"]
    E = f["cos(b)"]
    C = f.get("uv*cos(a-b)", 0)
    c = f.get("uv", 0) + C * np.cos(a - b)
    rhs1 = D * np.sin(a) - C * v * v * np.sin(a - b)
    rhs2 = E * np.sin(b) + C * u * u * np.sin(a - b)
    det = 4 * B - c * c
    assert (det > 0).all()
    return np.stack(
        [u, v, (2 * B * rhs1 - c * rhs2) / det, (2 * rhs2 - c * rhs1) / det], axis=1
    )


def step(q, dt, f):
    k1 = derivative(q, f)
    k2 = derivative(q + k1 * dt * 0.5, f)
    k3 = derivative(q + k2 * dt * 0.5, f)
    k4 = derivative(q + k3 * dt, f)
    return q + (k1 + 2 * k2 + 2 * k3 + k4) * dt / 6.0


def predict(a, f, horizon=0.25):
    t = a[:, 1]
    k = np.abs(t[None, :] - t[:, None] - horizon)
    j = k.argmin(axis=1)
    i = np.flatnonzero(k.min(axis=1) <= 0.006)
    j = j[i]
    q = a[i, 2:6].copy()
    dt = (t[j] - t[i])[:, None]
    if f is not None:
        steps = int(horizon * 500)
        for _ in range(steps):
            q = step(q, dt / steps, f)
    else:
        q[:, :2] += q[:, 2:] * dt
    err = np.abs(np.angle(np.exp(1j * (q[:, :2] - a[j, 2:4])))) * 180 / np.pi
    return i, j, q, err


def run():
    allresults = []
    raw = []
    parameters = {}
    for dataset in ["real_double_pend_h_1", "double_pend_h_1"]:
        tr, te = parts(dataset)
        fs = models(tr)
        changes_ranked = refine(tr, fs["separate"])
        if dataset.startswith("real"):
            with open("moves.json", "w") as out:
                json.dump(changes_ranked, out, indent=2, ensure_ascii=False)
            print(diagnose(tr, fs["separate"]))
        fs["revision"] = changes_ranked[0][3]
        if dataset.startswith("double"):
            fs["real_coefficients"] = parameters["real_double_pend_h_1"]["revision"]
        parameters[dataset] = fs
        for r, a in enumerate(te):
            print(dataset, r, "holdout rows", len(a), "time range", a[0, 1], a[-1, 1])
            for name, f in dict(constant=None, **fs).items():
                v = evaluate(a, f) if f else np.nan
                if f is not None and not (
                    set(f) <= set(["u²", "v²", "cos(a)", "cos(b)", "uv", "uv*cos(a-b)"])
                    and "v²" in f
                    and "cos(a)" in f
                    and "cos(b)" in f
                ):
                    print(name, "energy only", round(v, 4))
                    continue
                i, j, q, err = predict(a, f)
                print(name, round(v, 4), len(i), round(err.mean(), 4))
                allresults.append(
                    [
                        dataset,
                        r,
                        name,
                        len(a),
                        len(i),
                        v,
                        err.mean(),
                        np.median(err.mean(axis=1)),
                    ]
                )
                if dataset.startswith("real"):
                    for ii, jj, qq, ee in zip(i, j, q, err):
                        raw.append(
                            [
                                r,
                                name,
                                ii,
                                jj,
                                a[ii, 1],
                                a[jj, 1],
                                *a[ii, 2:6],
                                *a[jj, 2:4],
                                *qq[:2],
                                *ee,
                            ]
                        )
    with open("coefficients.json", "w") as f:
        json.dump(parameters, f, indent=2, ensure_ascii=False)
    for name, head, rows in [
        (
            "results.csv",
            "dataset,run,model,n_rows,n_pairs,normalized_drift,mean_deg,median_deg",
            allresults,
        ),
        (
            "forecasts.csv",
            "run,model,i,j,t0,t1,a,b,u,v,end_a,end_b,pred_a,pred_b,err_a,err_b",
            raw,
        ),
    ]:
        with open(name, "w") as f:
            w = csv.writer(f)
            w.writerow(head.split(","))
            w.writerows(rows)


if __name__ == "__main__":
    run()
