import loader as check, subprocess, tempfile, os
from pathlib import Path

base = Path(__file__).resolve().parent


def seed(k):
    rows = check.seeds()[:10]
    path = (
        [(8, x) for x in range(8, 1, -1)]
        + [(y, 1) for y in range(8, 1, -1)]
        + [(1, x) for x in range(1, 8)]
        + [(y, 8) for y in range(1, 8)]
    )
    code = (
        "".join(
            ("701" if i < 6 else "401") + ("1" if i == k - 1 else "") for i in range(8)
        )
        + "111"
    )
    for (y, x), v in zip(path, code):
        rows[y][x] = int(v)
    return rows


if __name__ == "__main__":
    assert seed(8) + seed(6) == check.seeds()
    data = "\n".join(
        " ".join(map(str, r))
        for r in check.rules() + sum([seed(k) for k in [8, 1, 2, 4, 6]], [])
    )
    with tempfile.TemporaryDirectory() as tmp:
        out = str(Path(tmp) / "micro")
        subprocess.run(
            [
                os.environ.get("CXX", "c++"),
                "-O3",
                "-std=c++17",
                str(base / "special.cpp"),
                "-o",
                out,
            ],
            check=True,
        )
        subprocess.run([out], input=data, text=True, check=True)
