"""Recompute the main comparisons directly from predictions, using the Python standard library."""

from pathlib import Path
from statistics import mean
import os, csv, hashlib, math, sys
from collections import defaultdict

os.chdir(Path(__file__).resolve().parent)


def check(ok, what):
    if not ok:
        raise ValueError(what)


def close(what, v, goal, margin):
    check(abs(v - goal) <= margin, (what, v, goal))
    print("%-38s %.7g" % (what, v))


def read(filename):
    with open(filename + ".csv", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def nested(rows, levels, fun):
    if not levels:
        return mean(fun(x) for x in rows)
    bins = defaultdict(list)
    for x in rows:
        bins[x[levels[0]]].append(x)
    return mean(nested(y, levels[1:], fun) for y in bins.values())


def diff(x, k, obs="y"):
    return abs(float(x[k]) - float(x[obs]))


# The original freeze manifests predate the archival filenames.
locked = {
    "forecast.csv": "forecast_locked.csv",
    "parameters.csv": "parameters_locked.csv",
}
river = Path("river")
for manifest in ("freeze.txt", "transfer_freeze.txt"):
    for line in (river / manifest).read_text().splitlines()[1:]:
        expected, name = line.split()
        saved = river / locked.get(name, name)
        check(hashlib.sha256(saved.read_bytes()).hexdigest() == expected, str(saved))
v = read("river/validation")
by = defaultdict(list)
for r in v:
    by[int(r["run"])].append(r)
check(
    sorted(by) == list(range(8, 15)) and all(len(x) == 12 for x in by.values()),
    "flood count",
)


def mass(n, model):
    return sum(float(x[model]) * float(x["n"]) * 0.5 / 1000 for x in by[n])


for k, g in [("state", 18.16), ("R75", 51.03), ("nearest", 19.22), ("ridge", 30.34)]:
    close(
        "Flood kg MAE / " + k,
        mean(abs(mass(n, k) - mass(n, "y")) for n in by),
        g,
        0.006,
    )
for k, g in [("state", 35.90), ("ridge", 29.48)]:
    close("Flood flux MAE / " + k, mean(diff(x, k) for x in v), g, 0.006)
for k, g in [("y", 99.43), ("state", 85.04)]:
    close(
        "Long minus short kg / " + k,
        mean(mass(n, k) - mass(n - 1, k) for n in (9, 11, 13)),
        g,
        0.006,
    )
bed = read("river/bed_test")
for a, g in [(8, 9.54), (9, 17.07)]:
    close(
        "Bed drop mm / " + str(a),
        -mean(
            float(x["measured_dz_mm"])
            for x in bed
            if int(x["run"]) in [a, a + 2, a + 4]
        ),
        g,
        0.006,
    )
li = defaultdict(dict)
for x in read("river/li_test"):
    n = int(x["slot"])
    if n >= 12 and x["obs"] and x["case"] in ["2A", "3A", "3B", "4A", "5A", "1B"]:
        li[x["case"]][n] = x


def contrast(a, b, k):
    return 0.3 * sum(
        float(li[a][j][k]) - float(li[b][j][k]) for j in li[a].keys() & li[b].keys()
    )


close(
    "Transfer increment kg MAE",
    mean(
        abs(contrast(a, "1B", "obs") - contrast(a, "1B", "state"))
        for a in li
        if a != "1B"
    ),
    307.30,
    0.006,
)
for k, g in [("obs", 452.8), ("state", 313.8)]:
    close("Supply 3A minus 4A / " + k, contrast("3A", "4A", k), g, 0.06)
