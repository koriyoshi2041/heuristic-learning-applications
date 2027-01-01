import numpy as np
import sys, json, subprocess
from pathlib import Path
from itertools import product

raw = json.load(open("seed.json"))
M = np.array([[0, -1], [1, 0]])
R = np.array(
    [
        np.linalg.matrix_power(M, i) @ e
        for e in (np.eye(2, dtype=int), np.diag([1, -1]))
        for i in range(4)
    ]
)
D = 1636
v = R @ (np.array([918, 359]) / D)
z = np.rint(v * D).astype(int)


def encode(nodes, read, tail=1):
    def row(*a):
        return " ".join(map(str, a))

    lines = [
        row(len(nodes), len(read), max(t for t, y, x in read) + tail),
        row(*raw["k"]),
    ]
    for template in raw["seeds"]:
        lines.append(str(len(template)))
        for pt in template:
            lines.append(row(*pt))
    for n in nodes:
        lines.append(row(*n))
    for n in read:
        lines.append(row(*n))
    return "\n".join(lines) + "\n"


board = json.load(open("adder.json"))
D = 1636


def compile_inputs(cases):
    start = board[3]
    a = start[0]
    seed = (np.array(start[1]) + z[a]).tolist()

    def w(vals):
        return "".join("1" if i else "0" for i in vals)

    n = [(a, *seed, w((c for c, x, y, p in cases)))]
    reads = []
    r = len(cases[0][-1])
    for k in range(r):
        on = []
        for _, x, y, program in cases:
            A = (x >> k) & 1
            B = (y >> k) & 1
            # op C chains the carry, H sets it and L clears it.
            op = program[k]
            on.append((1, 1, op != "H", op != "L", A, 1 - B, 1 - A, B, 1 - A, B))
        for i, (d, pt, t, *_) in enumerate(board):
            n.append((d, *(np.array(pt) - k * z[d]), w([row[i] for row in on])))
        for j, t in [(-1, 555), (0, 850), (-1, 850), (1, 1270), (2, 1700), (3, 2080)]:
            d, pt, *_ = board[3 if j == -1 else j]
            pos = np.rint(np.array(pt) + v[d] * t + (z[a] if j == -1 else 0)).astype(
                int
            )
            reads.append((D * k + t, *pos))
    return n, reads


def batch(cases):
    n, g = compile_inputs(cases)
    r = subprocess.run(
        ["./batch"], input=encode(n, g), text=True, stdout=subprocess.PIPE, check=True
    )
    rows = [None] * len(g)
    touch = 0
    sizes = []
    for l in r.stdout.splitlines():
        k, *v = l.split()
        if k == "R":
            rows[int(v[0])] = list(map(float, v[2:]))
        if k == "J":
            touch += int(max(map(int, v[2:4])) >= len(n))
    assert len(rows[-1]) == len(cases)
    mat = np.array(rows).reshape(-1, 6, len(cases)).transpose(2, 0, 1).copy()
    bits = (mat > 42.704824790876586).astype(int)
    result = []
    incorrect = []
    for i, (c, x, y, program) in enumerate(cases):
        ci = c
        val = 0
        for t, op in enumerate(program):
            X = x >> t & 1
            Y = y >> t & 1
            P = X ^ Y
            k = (X + Y + c) >> 1
            m = int(op != "H" and not k)
            b = int(op != "L" and not m)
            exp = [c, int(P and not c), int(c and not P), k, m, b]
            if exp != bits[i, t, :].tolist():
                incorrect.append((i, t, bits[i, t, :].tolist(), exp))
            val |= (int(bits[i, t, 1]) | int(bits[i, t, 2])) << t
            c = b
        result.append([val, int(bits[i, -1, 5])])
    print(
        "inputs",
        len(cases),
        "wrong",
        len(incorrect),
        incorrect[:1],
        "secondary",
        touch,
        flush=True,
    )
    return result, mat, len(incorrect), bits


def audit(n=4):
    groups = []
    programs = ["".join(v) for v in product("CLH", repeat=n)]
    brief = []
    acc = []
    errors = 0
    low = 200
    high = 0
    zmax = 0
    data = {}
    for start in range(0, len(programs), 8):
        cases = list(product([0, 1], range(16), range(16), programs[start : start + 8]))
        ans, mass, bad, bits = batch(cases)
        errors += bad
        low = min(low, float(mass[mass > 42.7].min()))
        high = max(high, float(mass.max()))
        zmax = max(zmax, float(mass[mass <= 42.7].max()))
        for row, (ci, x, y, p) in enumerate(cases):
            # Encode all six physical ports at all four ticks
            data.setdefault(p, []).extend(
                sum(int(u) << j for j, u in enumerate(state)) for state in bits[row]
            )
    assert not errors
    summary = dict(
        cases=2 * 16 * 16 * len(programs),
        programs=len(programs),
        samples=6 * n * 2 * 16 * 16 * len(programs),
        errors=errors,
        threshold=42.704824790876586,
        low=low,
        high=high,
        zmax=zmax,
    )
    print(summary, flush=True)
    Path("serial-summary.json").write_text(json.dumps(summary, indent=2))
    Path("ports.json").write_text(
        json.dumps({k: bytes(v).hex() for k, v in data.items()})
    )


if __name__ == "__main__":
    if "--all" in sys.argv:
        audit()
    else:
        cases = [(0, 15, 1, k) for k in ("CCCC", "LCCC")]
        result, mass, bad, bits = batch(cases)
        assert not bad and [word + 16 * carry for word, carry in result] == [16, 14]
        print("Selected outputs:", result)
