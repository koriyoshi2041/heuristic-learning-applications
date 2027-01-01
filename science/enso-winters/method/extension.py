from final import *
from grib import load_grib, reduce
from fetch import years, manifest
import pandas as pd


def all_fields():
    d = Path("godas")
    data = {}
    for year in years:
        for month in [5, 6, 7]:
            dt = year * 100 + month
            raw = d / f"{dt}.grb"
            out = d / f"{dt}.npy"
            if not out.exists() and raw.exists():
                tm, f = load_grib(raw)
                assert tm == dt
                np.save(out, reduce(f))
            if out.exists():
                data[dt] = np.load(out)
    return data


def offset(data):
    old = field("GODAS")[0]
    mask = np.any(old[:12] != 0, axis=0)
    calibration = years[:3]
    observations = {}
    plus = {}
    diag = []
    for month in [5, 6, 7]:
        remain = [y for y in calibration if 100 * y + month in data]
        if len(remain) < 3:
            return None
        initial = np.stack([data[y * 100 + month] for y in remain])
        truth = np.stack([old[12 * (y - 1980) + month - 1] for y in remain])
        diff = truth - initial
        plus[month] = diff.mean(0)
        for i, year in enumerate(remain):
            est = initial[i] + (diff.sum(0) - diff[i]) * 0.5
            for j, var in enumerate(["sst", "t300"]):
                good = mask[j] & np.isfinite(est[j])
                target = truth[i, j][good]
                v = est[j][good]
                diag.append(
                    [
                        year,
                        month,
                        var,
                        int(good.sum()),
                        corr(v, target),
                        np.sqrt(((v - target) ** 2).mean()),
                    ]
                )
    pd.DataFrame(diag, columns=["year", "month", "field", "n", "r", "RMSE"]).to_csv(
        "grid_check.csv", index=False
    )
    for year in years[3:]:
        if any(100 * year + m not in data for m in [5, 6, 7]):
            continue
        x = np.stack([data[100 * year + m] + plus[m] for m in [5, 6, 7]])
        observations[year] = np.where(mask, np.nan_to_num(x), 0.0)
    return observations


def run():
    data = all_fields()
    print(f"NOAA grids ready: {len(data)} / 33", flush=True)
    if len(data) < 33:
        return
    manifest()
    h = np.load("learned18.npz")
    g = offset(data)
    yr = np.array(sorted(g.keys())) + 1
    assert np.array_equal(yr, np.arange(2018, 2026))
    X = np.array([g[k - 1] for k in yr], dtype="f4")
    np.savez_compressed("transfer_fields.npz", X=X, years=yr)
    preds = issue(X, 11, h)
    # Strictly read the anomaly arrays; this archive is prepared from NOAA ERSSTv6.
    d = np.load("../century/results/sst_fields.npz")
    y = d["Y"][np.searchsorted(d["years"], yr)]
    tbl = pd.DataFrame(dict(year=yr, y=y, **preds))
    tbl.to_csv("new_winters.csv", index=False)
    print(tbl.round(3).to_string(index=False))
    rows = []
    for k, p in preds.items():
        rows.append(
            [k, corr(p, y), int(((p * y) > 0).sum()), np.sqrt(((p - y) ** 2).mean())]
        )
    tab = pd.DataFrame(rows, columns=["method", "corr", "correct_sign", "rmse"])
    tab.to_csv("new_scores.csv", index=False)
    print(tab.round(4).to_string(index=False))
    print(pd.read_csv("grid_check.csv").groupby("field").mean())


if __name__ == "__main__":
    run()
