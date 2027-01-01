from scoring import read, score, follow
import random, csv, re
from collections import Counter


def table(name):
    with open(name, encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


graphs = read("graphs.json")
assert len(graphs) == 224
assert Counter(g["set"] for g in graphs) == {"long": 96, "uniform8": 64, "fresh": 64}
uniform = [g for g in graphs if g["set"] == "uniform8"]
assert len(set(g["graph"] for g in uniform)) == 32
assert all(len(follow(g, p)) == 9 for g in uniform for p, _ in g["bids"])

orig = read("accepted.json")
train = read("zero-train.json")
names = read("name_map.json")
assert len(train) == len(orig) == 221
correct = wrong = 0
for z, o in zip(train, orig):
    assert (
        z["p"] == o["p"]
        and len(z["seq"]) == len(o["seq"])
        and z["seq"][-2] != o["seq"][-2]
    )
    edges = dict(re.findall(r"(\w+) -> (\w+)", z["p"]))
    path = [names[str(i)] for i in z["seq"][:-1]]
    assert all(a in edges and edges[a] != b for a, b in zip(path, path[1:]))
    assert path[-1] not in edges and path[-1] in edges.values()
    wrong += len(path) - 1
    correct += sum(
        edges.get(names.get(str(a), "?")) == names.get(str(b), "!")
        for a, b in zip(o["seq"], o["seq"][1:-1])
    )
assert (correct, wrong) == (448, 584)

pred = read("answers.json")
raw = table("questions.csv")
summary = table("scores.csv")
assert len(raw) == len(pred) * 224 and len(summary) == len(pred) * 3
results = {}
for tag, outputs in pred.items():
    sub = [r for r in raw if r["model"] == tag]
    assert len(outputs) == len(sub) == 224
    for g, out, r in zip(graphs, outputs, sub):
        assert (g["set"], g["graph"], g["variant"]) == (
            r["set"],
            int(r["graph"]),
            int(r["variant"]),
        )
        assert r["text"] == out["text"]
        assert all(int(r[k]) == v for k, v in score(g, out).items())
    for row in summary:
        if row["model"] != tag:
            continue
        z = [r for r in sub if r["set"] == row["set"]]
        assert len(z) == int(row["questions"])
        for k in score(graphs[0], outputs[0]):
            assert int(row[k]) == sum(int(r[k]) for r in z)
        if row["set"] == "uniform8":
            results[tag] = tuple(
                int(row[k]) for k in ["walk", "full", "strict_walk", "strict_full"]
            )
for item in table("intervals.csv"):
    if item["set"] != "uniform8":
        continue
    paired = Counter()
    for r in raw:
        if r["set"] == item["set"] and r["model"] in [item["A"], item["B"]]:
            paired[r["graph"]] += int(r[item["measure"]]) * (
                1 if r["model"] == item["A"] else -1
            )
    assert len(paired) == 32 and sum(paired.values()) / 64 == float(item["gain"])
    rng = random.Random(4629)
    v = list(paired.values())
    dist = sorted(sum(rng.choices(v, k=32)) / 64 for _ in range(10000))
    assert (dist[249], dist[9749]) == (float(item["lo"]), float(item["hi"]))
print("Eight-hop questions, walk, full, strict walk, strict full:", results)

labels = read("labels.json")
rng = random.Random(913)
ids = []
while len(ids) < 512:
    ids += rng.sample(range(len(train)), len(train))
for step in range(9):
    active = [j for j, k in enumerate(ids[:512]) if step < len(train[k]["seq"])]
    count = sum(step + 1 == len(train[ids[j]]["seq"]) for j in active)
    assert sum(labels["shuffled"][j][step] for j in active) == count
    assert all(
        abs(labels["hazard"][j][step] - count / len(active)) < 1e-6 for j in active
    )
assert results["zero"] == (19, 9, 2, 1)
assert all(results[tag] == (0, 0, 0, 0) for tag in ["shuffled", "hazard"])
print("PASS: 584/584 transitions wrong, depth-matched labels verified")
