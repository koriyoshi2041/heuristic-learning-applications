"""Replay the solver variants of this study into a clean, separate folder."""

from program import ROOT, solve, json
import sys, csv, os
from pathlib import Path


def method(tag):
    # Five retained first-stage runs used the numeric depth-vector solver.
    if tag in {"random_instance_%d_40_10" % i for i in [188, 837, 299, 93, 683]}:
        return "vectors"
    return "master"


def main():
    obj = json.loads((ROOT / "show.json").read_text())
    out = ROOT / "work" / "repeat"
    out.mkdir(exist_ok=True, parents=True)
    for t in obj:
        uid = t["instance_uid"]
        if sys.argv[1:] and uid not in sys.argv[1:]:
            continue
        src = out / (uid + ".json")
        data = dict(
            content_type="CGSHOP2026_Instance",
            **{k: t[k] for k in ["instance_uid", "points_x", "points_y", "triangulations"]},
        )
        src.write_text(json.dumps(data))
        path = ROOT / "solutions" / (uid + ".record.json")
        record = json.loads(path.read_text())
        import program

        program.ROOT = out
        (out / "solutions").mkdir(exist_ok=True)
        ans = solve(
            src, enum=method(uid) == "vectors", subset=record["calls"][-1].get("subset", False)
        )
        a = json.loads((out / "solutions" / path.name).read_text())
        t0, t1 = record["calls"][-1], a["calls"][-1]
        assert ans == sum(t0["rounds"])
        print(
            "same durations",
            t0["rounds"] == t1["rounds"],
            "same first and final",
            (t0["first"], t0["found"]) == (t1["first"], t1["found"]),
            flush=True,
        )


if __name__ == "__main__":
    main()
