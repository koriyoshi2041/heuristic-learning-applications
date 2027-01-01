from pathlib import Path
import sys, json, hashlib, subprocess, concurrent.futures, io
import numpy as np, pandas as pd

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parent))
from study import split, cols

prev = {x[:10] for x in split("Training")[:22] + split("Testing") + split("Extra")}
sel = {}
for n in split("Training"):
    if n[:10] not in prev:
        sel.setdefault(n[:10], n)
fresh = list(sel.values())
assert len(fresh) == 37
ids = split("AllCSV")


def get(n):
    expected, fid = ids[n]
    target = root / "new" / (n + ".npz")
    if target.exists():
        return
    for url in [
        f"https://drive.usercontent.google.com/download?id={fid}&export=download&authuser=0&confirm=t",
        f"https://drive.google.com/uc?export=download&id={fid}",
    ]:
        r = subprocess.run(
            ["curl", "--retry", "2", "-fsSL", "--max-time", "50", url],
            capture_output=True,
        )
        if len(r.stdout) == expected:
            break
    else:
        print("Error", n, r.stderr[:100], len(r.stdout), flush=True)
        return
    df = pd.read_csv(
        io.BytesIO(r.stdout),
        usecols=cols + ["x", "y", "z", "aftershocksyn"],
        float_precision="round_trip",
    )
    np.savez_compressed(target, **{k: df[k].to_numpy() for k in df})
    text = f"{n},{expected},{hashlib.sha256(r.stdout).hexdigest()},{hashlib.sha256(target.read_bytes()).hexdigest()}"
    print(text, flush=True)
    with (root / "sources.csv").open("a") as fp:
        fp.write(text + "\n")


if __name__ == "__main__":
    (root / "fresh.json").write_text(json.dumps(fresh, indent=2))
    (root / "new").mkdir(exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(4) as p:
        list(p.map(get, fresh))
