"""Single-vintage forecast. Coefficients come exclusively from simulations and SODA."""

import numpy as np
from scipy.ndimage import uniform_filter
from base import labels, field, regions, cut, corr, metrics
from phase import pack, cycle
from calibrate import climate
from atlas import co
from pathlib import Path


def state(x):
    # x is N x 3 x 2 x 24 x 72, only issue-month data
    r = regions(x.astype("f4"))
    return (
        np.concatenate([r[:, -1], 0.5 * (r[:, -1] - r[:, 0])], axis=1)
        .reshape(len(x), -1)
        .astype(float)
    )


def maps(x):
    b = uniform_filter(
        x.astype("f4"),
        size=(1, 1, 1, 3, 5),
        mode=("nearest", "nearest", "nearest", "nearest", "wrap"),
    )[:, :, :, 3:20, ::2]
    return (
        np.concatenate([b.mean(1), b[:, 2] - b[:, 0]], axis=1)
        .reshape(len(x), -1)
        .astype(float)
    )


def solve(lead=18):
    x, y = pack("CMIP5", 24)
    w = climate(y)
    B = np.stack([cycle(x, y, m, 0.15, 3.0, 2) for m in range(12)])
    return dict(B=B, w=w, lead=lead)


def project(x, m, h):
    lead = int(h["lead"])
    t0 = (25 - lead + m) % 12
    idx = np.nonzero(h["w"] > 0)[0]
    active = h["w"][idx]
    A = h["B"][:, idx]
    v = np.broadcast_to(state(x), (len(idx), len(x), 96))
    z = 0.0
    for j in range(lead + 1):
        q = np.stack(
            [v[:, :, i] * v[:, :, k] for i in range(4) for k in range(i, 4)], axis=-1
        )
        v = np.clip(v + np.concatenate([v, q], axis=-1) @ A[(t0 + j) % 12], -4, 4)
        if j >= lead - 2:
            z += active @ ((v[:, :, 2] + 0.2 * (v[:, :, 1] + v[:, :, 3])) / 1.4) / 3
    return z


def fit(lead=18):
    h = solve(lead)
    S = cut(field("SODA"), lead)[0]
    Y = labels("SODA")
    # Synthetic target is the Nino3.4 weighted regional approximation, then residual calibration.
    P = np.stack([project(S[:, m], m, h) for m in range(12)], axis=1)
    r = Y - P * ((Y * P).sum() / (P * P).sum())
    F = maps(S.reshape(-1, 3, 2, 24, 72)).reshape(*P.shape, -1)
    h["mu"] = F.mean((0, 1))
    h["sd"] = F.std((0, 1)).clip(0.05, None)
    X = (F - h["mu"]) / h["sd"]
    lat = np.tile(np.repeat(np.arange(-40, 41, 5), 36), 4)
    lon = np.tile(np.arange(0, 360, 10), 17 * 4)
    c = np.repeat(np.arange(4), 612)
    # CMIP correlation map. This cache is prepared by atlas.py from CMIP5 only.
    if lead == 18:
        C = np.load("CMIP5_map.npy")[1]
    else:
        from atlas import data, flatten

        # Auxiliary leads use the same spatial preprocessing, shifted calendar, original CMIP5 labels.
        a = field("CMIP5")
        u = uniform_filter(
            a,
            size=(1, 1, 1, 3, 5),
            mode=("nearest", "nearest", "nearest", "nearest", "wrap"),
        )[:, :, :, 3:20, ::2]
        b = cut(u, lead)
        K = np.concatenate([b.mean(3), b[:, :, :, 2] - b[:, :, :, 0]], axis=3)
        C = co(flatten(K.astype(float)), labels("CMIP5").reshape(21, 141, 12), 2)
    V = co(X[None], r[None], 2)
    direct = V * (V * C > 0) * (lon >= 280) * (np.abs(lat) <= 30) * (c % 2 == 1)
    chunks = [
        co(X[i : i + 25][None], r[i : i + 25][None], 0) for i in range(0, 100, 25)
    ]
    median = (
        np.median(chunks, axis=0) * (lon >= 30) * (lon <= 110) * (np.abs(lat) <= 30)
    )
    for k, W in [("atl", direct), ("ind", median)]:
        h[k] = W * P.std() / (X * W).sum(-1).std()
    return h


def issue(x, m, h):
    assert x.shape[1:] == (3, 2, 24, 72) and 0 <= m < 12
    v = project(x, m, h)
    q = (maps(x) - h["mu"]) / h["sd"]
    a = q @ h["atl"][m]
    i = q @ h["ind"][m]
    a4 = np.sign(a) * np.abs(a) ** 0.25
    return dict(
        bare=v,
        atl=v + a,
        ind=v + i,
        both=v + a + (i if m == 11 else 0),
        fourth=v + a4 + (i if m == 11 else 0),
        rule=v + (i + a4 if m == 11 else a),
    )


def apply(h):
    g = cut(field("GODAS"), int(h["lead"]))[0]
    d = [issue(g[:, m], m, h) for m in range(12)]
    return {k: np.stack([z[k] for z in d], axis=1) for k in d[0]}


def run(lead=18):
    h = fit(lead)
    np.savez_compressed(f"learned{lead}.npz", **h)
    preds = apply(h)
    if lead == 18:
        z = np.load("anatomy.npz")
        p = np.load("transfer.npz")["base"]
        np.testing.assert_allclose(preds["bare"], p, atol=1e-6)
        np.testing.assert_allclose(preds["atl"], p + z["Atl_all_sub"], atol=1e-6)
        np.testing.assert_allclose(preds["ind"], p + z["Ind_all_all"], atol=1e-6)
    np.savez_compressed(f"forecast{lead}.npz", **preds)
    print("generated", lead, flush=True)


if __name__ == "__main__":
    run()
