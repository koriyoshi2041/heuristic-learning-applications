from pathlib import Path
import requests, concurrent.futures, hashlib, time, json

d = Path("godas")
d.mkdir(exist_ok=True)
years = [2007, 2011, 2015] + list(range(2017, 2025))


def dl(m):
    out = d / f"{m}.grb"
    if out.exists():
        return
    url = f"https://ftp.cpc.ncep.noaa.gov/godas/monthly/godas.M.{m}.grb"
    for i in range(3):
        try:
            t = time.time()
            with requests.get(
                url, headers={"Range": "bytes=0-5799999"}, stream=True, timeout=48
            ) as r:
                r.raise_for_status()
                raw = b""
                for b in r.iter_content(262144):
                    raw += b
                    if len(raw) >= 5800000:
                        break
                raw = raw[:5800000]
                assert raw[:4] == b"GRIB" and len(raw) == 5800000
                out.write_bytes(raw)
                print(m, len(raw), time.time() - t, flush=True)
                return
        except Exception as e:
            print(m, "retry", str(e)[:120], flush=True)


def manifest():
    (d / "manifest.json").write_text(
        json.dumps(
            {
                p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                for p in sorted(d.glob("20*.grb"))
            },
            indent=1,
        )
    )


if __name__ == "__main__":
    with concurrent.futures.ThreadPoolExecutor(5) as pool:
        list(pool.map(dl, [100 * y + m for y in years for m in [5, 6, 7]]))
    manifest()
