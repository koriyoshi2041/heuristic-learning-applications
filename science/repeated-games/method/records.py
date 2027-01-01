from pathlib import Path
import pickletools, zipfile, json, re
import numpy as np

ROOT = Path(__file__).parent.resolve()
SRC = ROOT / "src" / "generalization"


def refs(which="additional", model="70B-adapter"):
    path = next(
        (SRC / "results").glob(
            ("additional_" if which == "additional" else "")
            + "generalization*"
            + model
            + ".pth"
        )
    )
    with zipfile.ZipFile(path) as z:
        d = {}
        for op, v, pos in pickletools.genops(z.read(z.namelist()[0])):
            if op.name == "BINUNICODE":
                if v.startswith("additional_experiments/") or v in (
                    "feher2020humans",
                    "dubois2022value",
                    "jansen2021logic",
                ):
                    key = v.split("/")[-1].split(".")[0]
                elif len(v) > 1024:
                    d[key] = np.frombuffer(v.encode("latin-1"), dtype="<f4").astype(
                        float
                    )
    return d


def records(task):
    path = next((SRC / "additional_experiments").glob(task + "*.jsonl"))
    return [json.loads(line)["text"] for line in path.read_text().splitlines()]


if __name__ == "__main__":
    for group in ["additional", "main"]:
        for k, v in refs(group).items():
            print(k, len(v), np.mean(v))
    for key in [
        "akata",
        "xu",
        "demircan2024evaluatingreward",
        "demircan2024evaluatingcategory",
        "singh",
    ]:
        try:
            rows = records(key)
        except StopIteration:
            continue
        print(key, len(rows), sum(x.count("<<") for x in rows))
    print(records("akata")[0])
    print(records("xu")[0][-1000:])
    print([s for s in records("xu")[0].splitlines() if "goal" in s])
