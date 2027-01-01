"""Independent enumeration of integer branch durations for instance 78.
Does not use the outer MaxSAT model, the center relaxation or the ETH score.
The exact face continuity SAT test and inner MaxSAT objective are reused.
"""

import sys, json, csv
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent))
from program import Family


def candidates(D, ceiling):
    k = len(D)

    def walk(z, v):
        i = len(z)
        if i == k:
            if v == 0:
                yield z
            return
        a = max([0] + [abs(D[j][i] - m) for j, m in enumerate(z)])
        b = min([v] + [D[j][i] + m for j, m in enumerate(z)])
        for n in range(a, b + 1):
            if (
                sum(
                    max([0] + [abs(D[j][h] - m) for j, m in enumerate(z + [n])])
                    for h in range(i + 1, k)
                )
                <= v - n
            ):
                yield from walk(z + [n], v - n)

    for v in range(ceiling + 1):
        yield from walk([], v)


def check():
    item = next(
        o
        for o in json.loads((here.parent / "show.json").read_text())
        if o["instance_uid"] == "random_instance_78_40_10"
    )
    m = Family(item)
    D = [[0] * 10 for _ in range(10)]
    for i in range(10):
        for j in range(i):
            D[i][j] = D[j][i] = m.pair(i, j)[0]
    with (here / "pairs.csv").open("w") as f:
        csv.writer(f).writerows(D)
    valid = []
    steps = 0
    with (here / "schedule.csv").open("w") as f:
        w = csv.writer(f)
        w.writerow([f"r{i + 1}" for i in range(10)] + ["sum", "status", "minimum_flips"])
        for z in candidates(D, sum(map(len, item["paths"]))):
            steps += 1
            status = m.solve(list(range(10)), z, tight=True)
            value = ""
            if status:
                value = m.log[-1]["found"]
                valid.append([value, z])
            w.writerow(z + [sum(z), m.log[-1]["status"], value])
    expected = json.load(open(here / "78_40_10.json"))[0]["allocations"]
    assert sorted(valid) == sorted(expected)
    print(steps, "integer candidates", len(valid), "feasible", sorted(valid))


if __name__ == "__main__":
    check()
