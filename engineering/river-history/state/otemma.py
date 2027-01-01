"""Join 2 minute seismic estimates with 10 minute discharge. Both source archives are CC BY 4.0."""

from pathlib import Path
from hashlib import md5
from zipfile import ZipFile
from io import BytesIO
import pandas as pd, numpy as np, subprocess


def source(p, doi, filename, check):
    p = Path(p)
    if not p.exists():
        subprocess.run(
            [
                "curl",
                "-fsSL",
                "--retry",
                "4",
                "--retry-delay",
                "5",
                f"https://zenodo.org/records/{doi}/files/{filename}?download=1",
                "-o",
                str(p),
            ],
            check=True,
        )
    assert md5(p.read_bytes()).hexdigest() == check
    return ZipFile(p)


def raw():
    checks = {
        2020: "28be08be298efa011ffe6901c849c733",
        2021: "582742bf9665e681ee33d152a09c51af",
    }
    q = source("flow.zip", 6202732, "data.zip", "ea46c67ca9b0206dd1f66a0f60e85926")
    flow = ZipFile(BytesIO(q.read("discharge/Discharge_2020_2021.zip")))
    out = []
    for yr in [2020, 2021]:
        file = Path(f"Data_{yr}_FINALE.txt")
        if not file.exists():
            subprocess.run(
                [
                    "curl",
                    "-fsSL",
                    "--retry",
                    "4",
                    "--retry-delay",
                    "5",
                    f"https://zenodo.org/records/23339060/files/{file.name}?download=1",
                    "-o",
                    str(file),
                ],
                check=True,
            )
        assert md5(file.read_bytes()).hexdigest() == checks[yr]
        m = pd.read_csv(
            file, sep="\t", skiprows=7, names=["JD", "s1", "b1", "s2", "b2"]
        )
        m.index = pd.Timestamp(f"{yr}-01-01") + pd.to_timedelta(
            np.rint((m.JD - 1) * 1440), unit="min"
        )
        assert m.index.to_series().diff().dropna().eq(pd.Timedelta(minutes=2)).all()
        d = pd.read_csv(
            BytesIO(flow.read(f"Discharge{yr}_10T.csv")), parse_dates=["dateUTC"]
        )
        for site in [1, 2]:
            h = d[d.station.eq("Station" + str(site))].set_index("dateUTC").discharge
            b = m[f"b{site}"].resample("10min")
            g = pd.DataFrame(
                {
                    "flux": b.mean().where(b.count().eq(5)) * 1000 / 120,
                    "Q": h.reindex(b.mean().index),
                    "Qlocal": h.reindex(b.mean().index - pd.Timedelta(hours=2)).values,
                }
            )
            g["station"] = "GS" + str(site)
            g.index.name = "clock"
            out.append(g.reset_index())
            print(
                site,
                yr,
                len(g),
                g.flux.isna().sum(),
                g.Q.isna().sum(),
                (g.flux == 0).sum(),
                g.Q.quantile([0.05, 0.5, 0.95]).round(2).values,
                round(g.Q.corr(g.flux), 3),
                round(g.Qlocal.corr(g.flux), 3),
            )
    pd.concat(out, ignore_index=True).to_csv(
        "series.csv.gz",
        index=False,
        float_format="%.11g",
        compression={"method": "gzip", "mtime": 0},
    )


st = {"GS1": (10.0, 0.08, 0.03), "GS2": (8.0, 0.04, 0.02)}


def blocks(src, site, offset=0, span=6):
    W, D, s = st[site]
    qcrit = 0.065 * 1.65**1.67 * np.sqrt(9.81) * D**1.5 * np.tan(s) ** (-1.12) * W
    lst = []
    for year, d in src[src.station.eq(site)].groupby(src.clock.dt.year):
        a = d.set_index("clock")
        q = a.Qlocal if offset else a.Q
        cut = (q - qcrit).clip(lower=0)
        a = a.assign(
            water=600 * q,
            extra=600 * cut,
            variation=np.log(q).diff().abs().fillna(0),
            mass=600 * a.flux,
        )
        h = a[["water", "extra", "variation", "mass"]].resample(f"{span}h")
        g = h.sum().where(h.count().eq(6 * span))
        g["year"] = year
        g["qc"] = qcrit
        g["Q"] = g.water / (3600 * span)
        g["R"] = g.extra * 1.5 * np.tan(s) ** 1.5 * 2650
        g["M"] = g.mass
        g["floor"] = 0.001 * W * 3600 * span
        lst.append(g.reset_index())
    return pd.concat(lst, ignore_index=True)


def paired():
    src = pd.read_csv("series.csv.gz", parse_dates=["clock"])
    parts = [
        blocks(src, site).set_index(["clock", "year"]).add_prefix(site + "_")
        for site in st
    ]
    result = pd.concat(parts, axis=1).reset_index()
    result.to_csv("paired6h.csv", index=False)
    print("Six-hour intervals:", len(result))


if __name__ == "__main__":
    raw()
    paired()
