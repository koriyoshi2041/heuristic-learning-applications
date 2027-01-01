import numpy as np, json, re
from pathlib import Path


def parse(row):
    lines = row["text"].splitlines()
    kind = int("magic carpets" in lines[0])
    trials = []
    for line in lines[1:]:
        if line.startswith("You fail to respond"):
            trials.append([-1] * 6)
            continue
        l = int(re.search("left one has symbol (.)", line)[1] == "B")
        key = re.search(r"\[HUMAN_RESPONSE\](.)\[", line)
        a = int(key[1] == "B") if key else -1
        if line.startswith("Two "):
            assert a != -1
            trials.append([l, a, -1, -1, -1, -1])
        else:
            state = int(re.search(r"You land on (?:state|mountain) (\d+)", line)[1]) - 1
            trials[-1][2:] = [
                state,
                l,
                a,
                int("receive a gold coin" in line) if a != -1 else -1,
            ]
    t = np.array(trials)
    assert len(t) == 150 and (t[:, [1, 4]] >= 0).sum() == row["n_choices"]
    return int(row["participant"]), kind, t


def load(test=False):
    p = "feherdasilva_2023_rethinking" + ("" if test else "_train") + ".jsonl"
    rows = [parse(json.loads(s)) for s in Path(p).read_text().splitlines()]
    assert len(rows) == (9 if test else 85)
    return rows


if __name__ == "__main__":
    d = load()
    for kind in [0, 1]:
        ts = np.stack([t for i, k, t in d if k == kind])
        for x, y in [(1, 2), (1, 0), (4, 3), (4, 1)]:
            eq = (ts[:, :, x] == ts[:, :, y]) & (ts[:, :, x] >= 0) & (ts[:, :, y] >= 0)
            print(kind, x, y, np.quantile(eq.sum(1) / 150, [0, 0.25, 0.5, 0.75, 1]))
    print("first", d[0][2][:8])
