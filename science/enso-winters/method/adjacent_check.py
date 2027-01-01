"""Evaluate an already saved forecast table using the new ERSSTv6 outcomes."""

import sys
from pathlib import Path
from hashlib import sha256
from base import D, corr
import numpy as np
import pandas as pd


def run():
    output = Path("adjacent_sealed.csv")
    assert (
        sha256(output.read_bytes()).hexdigest()
        == Path("adjacent_sealed.sha256").read_text().split()[0]
    )
    d = pd.read_csv(output)
    assert len(d) == 24 and d.lead.tolist() == [19] * 8 + [20] * 8 + [21] * 8
    sys.path.insert(0, "../../work/lib")
    import xarray as xr

    s = xr.open_dataset(D / "sst.nc", engine="h5netcdf")
    lat = s.lat.values
    lon = s.lon.values
    region = (np.abs(lat[:, None]) <= 5) & (lon[None, :] >= 190) & (lon[None, :] <= 240)
    assert np.array_equal(
        pd.DatetimeIndex(s.time.values).to_period("M"),
        pd.period_range("1850-01", "2026-11", freq="M"),
    )
    # Use only the calendar portion needed for the new targets and lagged climatology.
    origin = 1988
    temp = s.sst.isel(time=slice((origin - 1850) * 12, None)).values[:, region]
    s.close()
    y = []
    for r in d.itertuples():
        when = pd.Period(r.issue, freq="M")
        centre = when + r.lead
        assert centre.year == r.year and centre.month == r.start + 1
        j = (r.year - origin) * 12 + r.start - 1 + np.arange(3)
        history = j[:, None] - 12 * np.arange(2, 32)[None, :]
        assert (
            history.min() >= 0
            and history.max() < (when.year - origin) * 12 + when.month - 1
        )
        assert np.isfinite(temp[j]).all() and np.isfinite(temp[history]).all()
        y.append(temp[j].mean() - temp[history].mean())
    d["truth"] = y
    d.to_csv("adjacent_realized.csv", index=False)
    rows = []
    for l, v in d.groupby("lead"):
        target = v.truth.to_numpy(dtype=float)
        for name in ["ind", "bare", "original", "both", "winter_formula"]:
            q = v[name].to_numpy()
            metric = corr(q, target)
            leave = np.array(
                [corr(np.delete(q, i), np.delete(target, i)) for i in range(len(q))]
            )
            rows.append(
                [
                    l,
                    name,
                    metric,
                    int(np.sum(q * target > 0)),
                    np.sqrt(np.mean((q - target) ** 2)),
                    leave.min(),
                    leave.max(),
                    leave[5],
                ]
            )
    tab = pd.DataFrame(
        rows,
        columns=[
            "lead",
            "method",
            "corr",
            "sign",
            "rmse",
            "min_drop_one",
            "max_drop_one",
            "drop_2024",
        ],
    )
    tab.to_csv("adjacent_metrics.csv", index=False)
    print(tab.round(5).to_string(index=False))
    print(tab.query("lead<=20").groupby("method").agg({"corr": "mean", "sign": "sum"}))
    print(
        d[["year", "start", "truth", "ind", "bare", "original"]]
        .round(3)
        .to_string(index=False)
    )


if __name__ == "__main__":
    run()
