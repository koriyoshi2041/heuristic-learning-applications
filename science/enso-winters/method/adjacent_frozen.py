"""Make a forecast file before accessing the new target values."""

from final import *
import pandas as pd
from base import D
from atlas import flatten
from hashlib import sha256


def estimate_maps():
    # One model at a time. We reuse the existing dynamics. Only the calendar of the older training maps moves.
    z = np.load(D / "CMIP5_compact.npz")
    t = z["t300"]
    Y = labels("CMIP5").reshape(21, 141, 12)
    scores = {lead: [] for lead in (19, 20, 21)}
    for k, raw in enumerate(t):
        f = uniform_filter(raw, size=(1, 3, 5), mode=("nearest", "nearest", "wrap"))[
            :, 3:20, ::2
        ]
        for lead in scores:
            q = cut(f[None], lead)[0]
            r = np.stack([q.mean(2), q[:, :, 2] - q[:, :, 0]], axis=2)
            scores[lead].append(
                co(r.reshape(1, 141, 12, -1).astype(float), Y[k : k + 1], 2)
            )
    return {l: np.mean(m, axis=0) for l, m in scores.items()}


def adapted(base, lead, C):
    h = dict(base, lead=lead)
    A = cut(field("SODA"), lead)[0]
    y = labels("SODA")
    P = np.stack([project(A[:, m], m, h) for m in range(12)], axis=1)
    r = y - P * ((y * P).sum() / (P * P).sum())
    U = maps(A.reshape(-1, 3, 2, 24, 72)).reshape(*P.shape, -1)
    h["mu"] = U.mean((0, 1))
    h["sd"] = U.std((0, 1)).clip(0.05, None)
    X = (U - h["mu"]) / h["sd"]
    lat = np.tile(np.repeat(np.arange(-40, 41, 5), 36), 4)
    lon = np.tile(np.arange(0, 360, 10), 17 * 4)
    sub = np.repeat(np.arange(4), 612) % 2 == 1
    V = co(X[None], r[None], 2)
    a = np.zeros_like(V)
    a[:, sub] = V[:, sub] * (V[:, sub] * C > 0)
    a *= (lon >= 280) * (np.abs(lat) <= 30)
    chunks = [
        co(X[i : i + 25][None], r[i : i + 25][None], 0) for i in range(0, 100, 25)
    ]
    i = np.median(chunks, axis=0) * (lon >= 30) * (lon <= 110) * (np.abs(lat) <= 30)
    for k, W in [("atl", a), ("ind", i)]:
        h[k] = W * P.std() / (X * W).sum(-1).std()
    return h


def run():
    hist = dict(np.load("learned18.npz"))
    z = np.load("transfer_fields.npz")
    mraw = z["X"]
    years = z["years"] + 1
    assert np.array_equal(years, np.arange(2019, 2027))
    cm = estimate_maps()
    records = []
    for lead in [19, 20, 21]:
        m = lead - 19
        h = adapted(hist, lead, cm[lead])
        # Reconfirm agreement with the previously frozen predictions on the old GODAS calendars.
        old = issue(cut(field("GODAS"), lead)[0, :, m], m, h)
        prev = np.load(f"forecast{lead}.npz")
        for key in ["bare", "atl", "ind", "rule"]:
            np.testing.assert_allclose(old[key], prev[key][:, m], atol=1e-6)
        d = issue(mraw, m, h)
        assert np.array_equal(d["rule"], d["atl"])
        for i, year in enumerate(years):
            t = pd.Period(f"{year - 2}-07", freq="M")
            assert t + lead == pd.Period(year=year, month=m + 2, freq="M")
            records.append(
                [
                    str(t),
                    lead,
                    year,
                    m + 1,
                    d["ind"][i],
                    d["bare"][i],
                    d["rule"][i],
                    d["ind"][i] + d["atl"][i] - d["bare"][i],
                    d["fourth"][i] + d["ind"][i] - d["bare"][i],
                ]
            )
        print("forecast checked", lead, flush=True)
    output = Path("adjacent_sealed.csv")
    pd.DataFrame(
        records,
        columns=[
            "issue",
            "lead",
            "year",
            "start",
            "ind",
            "bare",
            "original",
            "both",
            "winter_formula",
        ],
    ).to_csv(output, index=False)
    Path("adjacent_sealed.sha256").write_text(
        sha256(output.read_bytes()).hexdigest() + "  " + output.name + "\n"
    )


if __name__ == "__main__":
    run()
