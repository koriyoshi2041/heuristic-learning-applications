from pathlib import Path
import json, re, numpy as np, collections, hashlib

DIR = Path("../CORE-lamp")


def rows(s):
    words = ["left", "middle", "right"]
    pos = words.index
    record = []
    games = s.split("A new round starts. You have ")[1:]
    assert len(games) == 400
    for idx, g in enumerate(games):
        n = [0] * 3
        tot = [0] * 3
        last = [0] * 3
        mx = [0] * 3
        nf = [0] * 3
        prev = -1
        pr = 0
        step = 0
        draws = 6 if g.startswith("SIX") else 1
        for a in g.splitlines()[1:]:
            if not a.strip():
                continue
            if "initial sample" in a:
                assert step == 0
                r, name = re.search(
                    "apple of size ([0-9.]+) is hanging on the (\\w+) tree", a
                ).groups()
                sel = pos(name)
            else:
                name, r = re.search(
                    "pick the (\\w+) tree and get an apple of size ([0-9.]+)\\.", a
                ).groups()
                sel = pos(name)
                record.append(
                    [
                        idx + 1,
                        draws - step,
                        step,
                        prev,
                        pr,
                        *n,
                        *tot,
                        *last,
                        *mx,
                        *nf,
                        sel,
                    ]
                )
                prev = sel
                pr = int(float(r))
                step += 1
                nf[sel] += 1
            reward = int(float(r))
            n[sel] += 1
            tot[sel] += reward
            last[sel] = reward
            mx[sel] = max(mx[sel], reward)
        assert step == draws
    assert len(record) == 1400
    return np.array(record, dtype="i2")


def collect(path):
    data = []
    ids = []
    for row in open(path):
        line = json.loads(row)
        data.append(rows(line["text"]))
        ids.append(line["participant"])
    return np.stack(data), ids


if __name__ == "__main__":
    a, ids = collect(DIR / "dubois_2022_valuefree.jsonl")
    b = np.load("../full.npy")
    print(a.shape, ids[:4])
    print(a[0, :2])
    lut = collections.defaultdict(list)
    for i, rec in enumerate(b):
        lut[rec.tobytes()].append(i)
    h = [lut[rec.tobytes()] for rec in a]
    print("full matched", sum(map(bool, h)), h[:20])
    print(
        "horizon matches",
        sum(any(np.array_equal(s[:, 1], r[:, 1]) for r in b) for s in a),
    )
    np.save("probe.npy", a)
