"""Read Golly's table AND decision tree, verify all neighborhoods, run two completions."""

import itertools, os, re, subprocess, tempfile
from pathlib import Path

base = Path(__file__).resolve().parent


def rules():
    rule = (base / "Langtons-Loops.rule").read_text()
    table = {}
    raw = re.findall(r"^\d{6}$", rule.split("@TREE")[0], flags=re.M)
    assert len(raw) == 219
    for line in raw:
        c, n, e, s, w, out = map(int, line)
        for _ in range(4):
            assert table.setdefault((c, n, e, s, w), out) == out
            n, e, s, w = e, s, w, n
    tree = [
        list(map(int, t.split()[1:]))
        for t in rule.split("num_nodes=222")[1].split("@COLORS")[0].strip().splitlines()
    ]
    assert len(tree) == 222
    rows = []
    for z in itertools.product(range(8), repeat=5):
        c, n, e, s, w = z
        res = 221
        for v in [s, e, w, n, c]:
            res = tree[res][v]
        assert res == table.get(z, c)
        rows.append((res, int(z in table)))
    return rows


def seeds():
    text = (
        (base / "Langtons-Loops.rle")
        .read_text()
        .split("rule = Langtons-Loops")[1]
        .replace("\n", "")
    )
    seed = [[0] * 15 for _ in range(10)]
    for y, row in enumerate(text.split("$")):
        x = 0
        for k, char in re.findall(r"(\d*)([A-G.])", row):
            n = int(k or 1)
            seed[y][x : x + n] = [0 if char == "." else ord(char) - 64] * n
            x += n
    ring = (
        [(8, x) for x in range(8, 1, -1)]
        + [(y, 1) for y in range(8, 1, -1)]
        + [(1, x) for x in range(1, 8)]
        + [(y, 8) for y in range(1, 8)]
    )
    assert "".join(str(seed[y][x]) for y, x in ring) == "7017017017017017014014011111"
    comb = [r.copy() for r in seed]
    for (y, x), v in zip(ring, "7017017017017017011401401111"):
        comb[y][x] = int(v)
    return seed + comb


if __name__ == "__main__":
    data = "\n".join(" ".join(map(str, r)) for r in rules() + seeds())
    with tempfile.TemporaryDirectory() as tmp:
        out = str(Path(tmp) / "check")
        subprocess.run(
            [
                os.environ.get("CXX", "c++"),
                "-O3",
                "-std=c++17",
                str(base / "check.cpp"),
                "-o",
                out,
            ],
            check=True,
        )
        subprocess.run([out], input=data, text=True, check=True)
