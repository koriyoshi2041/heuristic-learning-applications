"""Cross-check saved position sweeps. Run after check.py and finer.py."""

from pathlib import Path
import csv
import math

base = Path(__file__).resolve().parent


def read(filename):
    with (base / filename).open() as src:
        return list(csv.DictReader(src))


def key(row):
    return row["layout"], int(row["refine"]), row["load"]


def validate():
    sweeps = {}
    for row in read("positions.csv") + read("fine_positions.csv"):
        if row.get("contact", "shared") != "shared":
            continue
        grid = sweeps.setdefault(key(row), {})
        x = float(row["x"])
        assert x not in grid
        grid[x] = float(row["compliance"])
    checked = set()
    for row in read("summary.csv") + read("fine_summary.csv"):
        if (
            row.get("sampling", "half_step") != "half_step"
            or row.get("contact", "shared") != "shared"
        ):
            continue
        case = key(row)
        assert case not in checked
        checked.add(case)
        name, f, typ = case
        grid = sweeps[case]
        edge = {"point": 0, "pad": 1, "axles": 7}[typ]
        assert set(grid) == {i / 2 for i in range(2 * edge, 289 - 2 * edge)}
        assert math.isclose(max(grid.values()), float(row["peak"]), rel_tol=1e-11)
        assert math.isclose(sum(grid.values()) / len(grid), float(row["mean"]), rel_tol=1e-11)
        assert float(row["continuous_peak"]) >= max(grid.values()) - 1e-8
        for x, v in grid.items():
            assert math.isfinite(v) and v > 0 and math.isclose(grid[144 - x], v, rel_tol=1e-7)
            if f > 1:
                coarse = sweeps[name, 2 if f == 4 else 1, typ]
                assert v >= coarse[x] - 1e-7
    assert checked == set(sweeps)
    print("Coverage, reflection, peak, mean and nested-grid compliance checks passed.")


if __name__ == "__main__":
    validate()
