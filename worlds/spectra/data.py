"""Extract only the spectral values needed for the experiment. No unpickling."""

from pathlib import Path
import hashlib, json, zipfile, sys
import numpy as np
import gzip, csv

D = Path(__file__).resolve().parent
URL = {
    "usgs.zip": "https://codeload.github.com/Skylar-TyZhang/EX-spec/zip/06598564cd6cb19cfd3663cb732f759c821bd83c",
    "ecostress_spectra.json": "https://raw.githubusercontent.com/vclab/spectrum-text-data/637d6eede67afac6518e14ac9b244dd539ba06d3/data/ecostress_spectra.json",
}
X = np.arange(450, 1001, 10)


def integrate(x, y):
    reg = (x >= 416) & (x <= 1034) & (y > 0) & (y <= 1)
    x, y = x[reg], y[reg]
    if x.size < 2 or x[0] > 440 or x[-1] < 1010 or np.diff(x).max() > 22:
        return None
    # integrate the piecewise linear interpolant exactly over each flat passband
    u = np.unique(np.r_[x, X[0] - 10, X, X[-1] + 10])
    z = np.interp(u, x, y)
    a = np.r_[0, np.cumsum((z[:-1] + z[1:]) * np.diff(u) * 0.5)]
    return (a[np.searchsorted(u, X + 10)] - a[np.searchsorted(u, X - 10)]) / 20


def build(src):
    data = {}
    hashes = {}
    for fn, url in URL.items():
        p = src / fn
        if not p.exists():
            raise FileNotFoundError(f"Place the input from {url} at {p}")
        hashes[fn] = hashlib.sha256(p.read_bytes()).hexdigest()
    with zipfile.ZipFile(src / "usgs.zip") as z:
        files = [f for f in z.namelist() if "/ASCIIdata_splib07a/" in f]

        def read(n):
            return np.fromstring(z.read(n).split(b"\n", 1)[1].decode("ascii"), sep=" ")

        wl = {
            spec: read(next(f for f in files if "_Wavelengths_" + spec in f)) * 1000
            for spec in ["ASD", "BECK"]
        }
        for f in sorted(files):
            if not f.endswith("_AREF.txt") or "/Chapter" not in f:
                continue
            chapter = f.split("/Chapter")[1][0]
            name = f.rsplit("/", 1)[1].replace("splib07a_", "").replace("_AREF.txt", "")
            if chapter not in "MV" and not name.startswith("Basalt_"):
                continue
            for i in wl:
                if name.split("_")[-1].startswith(i):
                    t = integrate(wl[i], read(f))
                    if t is not None:
                        data["U" + chapter + "|" + name] = t
    for name, y in sorted(json.loads((src / "ecostress_spectra.json").read_text()).items()):
        cat = name.split(".")[0]
        if cat not in ("vegetation", "mineral", "rock", "soil"):
            continue
        y = np.asarray(y, dtype=float)
        if (
            y.shape != (211,)
            or np.any(~np.isfinite(y[4:62]))
            or (y[4:62] <= 0).any()
            or (y[4:62] > 1).any()
        ):
            continue
        t = integrate(np.arange(400, 2501, 10), y)
        if t is not None:
            data["E" + cat[0].upper() + "|" + name] = t
    n = np.array(list(data))
    a = np.array(list(data.values()))
    print(hashes, np.unique([s[:2] for s in n], return_counts=True))
    with gzip.open(D / "bands.csv.gz", "wt", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["sample", *X])
        for name, row in zip(n, a):
            writer.writerow([name, *row])
    (D / "sources.json").write_text(json.dumps(dict(urls=URL, sha256=hashes), indent=2) + "\n")


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("cache")
    root.mkdir(parents=True, exist_ok=True)
    build(root)
