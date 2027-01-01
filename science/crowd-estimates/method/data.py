from pathlib import Path
import urllib.request, io, zipfile, hashlib, concurrent.futures
import pandas as pd

root = Path(__file__).resolve().parent
repo = "https://raw.githubusercontent.com/stanford-policylab/wisdom-of-crowds/7493738b56016d302d332efa672c6f5a0ccd0cef/data/original/"


def read(key):
    f = root / (key + ".csv.zip")
    if not f.exists():
        f.write_bytes(urllib.request.urlopen(repo + f.name, timeout=40).read())
    data = f.read_bytes()
    print(key, hashlib.sha256(data).hexdigest(), flush=True)
    z = zipfile.ZipFile(io.BytesIO(data))
    return pd.read_csv(
        z.open(
            next(p for p in z.namelist() if p.endswith(key + ".csv") and "/" not in p)
        ),
        low_memory=False,
    )


if __name__ == "__main__":
    with concurrent.futures.ThreadPoolExecutor(3) as p:
        for d in p.map(read, ["domains", "tasks", "answers"]):
            print(d.shape, d.columns.tolist(), flush=True)
