import numpy as np, pyarrow.parquet as pq, re
from collections import Counter, defaultdict


def parse(t):
    keys = tuple(re.findall(r"with ([ABCD])", t[:375]))
    blocks = re.split(r"Episode \d+ starts", t)[1:]
    assert len(keys) == 4 and len(blocks) == 10
    episodes = []
    for b in blocks:
        rows = []
        for l in b.splitlines():
            if "HUMAN_RESPONSE" not in l:
                continue
            s, a = re.search(
                r"You are in room (\d+). You press \[HUMAN_RESPONSE\](.)\[/HUMAN_RESPONSE\]",
                l,
            ).groups()
            to = re.search(r"You move to room (\d+)", l)
            assert to or "reach the goal" in l
            rows.append((int(s), keys.index(a), int(to[1]) if to else -1))
        assert rows[-1][-1] == -1 and all(a[-1] == b[0] for a, b in zip(rows, rows[1:]))
        episodes.append(rows)
    return episodes


def readmaze(test=False):
    path = "../CORE-lamp/test.parquet" if test else "train-00002-of-00003.parquet"
    df = pq.read_table(path, filters=[("study", "=", "xu_2021_novelty")]).to_pandas()
    data = [parse(t) for t in df.text]
    assert sum(len(b) for row in data for b in row) == (253 if test else 2794)
    return data


if __name__ == "__main__":
    data = readmaze()
    print([list(map(len, a)) for a in data])
    for k in (0, 5):
        d = defaultdict(Counter)
        for t in data:
            for s, a, j in t[k]:
                d[s, a][j] += 1
        print([[d[s, a].most_common(2) for a in range(4)] for s in range(11)])
