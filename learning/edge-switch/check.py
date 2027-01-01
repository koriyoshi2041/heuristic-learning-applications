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

vocab = read("probe-vocab.json")
probes = read("probe.json")
raw = table("probe-results.csv")
summary = table("probe-total.csv")
assert len(raw) == 3 * 224
for model, records in probes.items():
    z = [r for r in raw if r["model"] == model]
    assert len(records) == len(z) == 224
    for g, r, row in zip(graphs, records, z):
        start = sorted(g["bids"], key=lambda pair: pair[1])[g["rule"]][0]
        assert (g["set"], g["graph"], g["variant"]) == (
            row["set"],
            int(row["graph"]),
            int(row["variant"]),
        )
        assert start == row["start"] and r["path"] == follow(g, start)
        for src, dest in [("restricted", "name"), ("non_eos", "nonEOS")]:
            bits = [t == vocab[name] for t, name in zip(r[src], r["path"][1:])]
            assert len(bits) == len(r["path"]) - 1
            assert bits == r["names" if src == "restricted" else "correct"]
            assert all(bits) == int(row["all_" + dest]) and bits[1] == int(
                row["second_" + dest]
            )
    for row in summary:
        if row["model"] == model:
            s = [r for r in z if r["set"] == row["set"]]
            assert int(row["questions"]) == len(s)
            for k in [
                "all_nonEOS",
                "all_name",
                "second_nonEOS",
                "second_name",
                "eight_nonEOS",
                "eight_total",
            ]:
                assert int(row[k]) == sum(int(r[k]) for r in s)

data = table("switch.csv")
assert len(data) == 144
for model, expected in [
    ("atomic-given", (16, 11)),
    ("halt-given", (47, 46)),
    ("zero-given", (38, 30)),
]:
    z = [r for r in data if r["model"] == model]
    assert len(z) == 48 and len({r["graph"] for r in z}) == 24
    for row in z:
        pair = [
            (g, r)
            for g, r in zip(graphs, probes[model])
            if g["set"] == "long"
            and g["graph"] == int(row["graph"])
            and g["rule"] == int(row["rule"])
        ]
        (g, p), (h, q) = pair
        assert g["bids"] == h["bids"]
        assert p["path"][:2] == q["path"][:2] == [row["start"], row["via"]]
        assert p["path"][2] == row["old"] != row["new"] == q["path"][2]
        assert sorted(g["edges"]) != sorted(h["edges"])
        for key, col in [("restricted", "name"), ("non_eos", "vocab")]:
            assert int(row[col]) == (
                p[key][1] == vocab[row["old"]] and q[key][1] == vocab[row["new"]]
            )
    measured = tuple(sum(int(r[k]) for r in z) for k in ["name", "vocab"])
    assert measured == expected
    print(model, "correct paired lookups out of 48", measured)
print("PASS: bid and prefix preserved in all pairs")
