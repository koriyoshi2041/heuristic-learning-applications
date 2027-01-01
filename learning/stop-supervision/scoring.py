from pathlib import Path
import collections, csv, json, random, re

root = Path(__file__).resolve().parent


def read(name):
    return json.loads((root / name).read_text())


def follow(g, person):
    path = [person]
    edges = dict(g["edges"])
    while path[-1] in edges:
        path.append(edges[path[-1]])
        assert len(path) <= len(edges) + 1
    return path


def score(g, y):
    assert len(y["seq"]) <= 32
    assert bool(y["stop"]) == (y["seq"][-1] in [151643, 151645])
    low, high = sorted(g["bids"], key=lambda x: x[1])
    answer = follow(g, [low, high][g["rule"]][0])
    seq = y["text"].split()
    norm = [w for w in seq if w != "->"]
    first = norm[0] if norm else ""
    legit = first in dict(g["bids"])
    expected = follow(g, first)
    stop = y["stop"]
    return dict(
        strict_full=int(stop and seq == answer),
        strict_walk=int(stop and legit and seq == expected),
        full=int(stop and norm == answer),
        walk=int(stop and legit and norm == expected),
        first=int(first == answer[0]),
        two_edges=int(legit and norm[1:3] == expected[1:3]),
        want_eight=int(len(answer) == 9),
        full_eight=int(stop and norm == answer and len(answer) == 9),
        arrows=int("->" in seq),
        capped=int(not stop),
    )
