"""Reconstruct the slopes, rounding limits, and free filter response from the counts."""

import csv
from pathlib import Path
from math import isclose, cos, exp, sqrt, pi
from statistics import mean, median


def read(file):
    with Path(__file__).with_name(file).open() as stream:
        return list(csv.DictReader(stream))


def slope(samples, forces):
    """Return the fitted slope and the maximum increase from rounding."""
    indices = list(samples)
    center = mean(indices)
    dx = [0.46 * (i - center) for i in indices]
    norm = sum(q * q for q in dx)
    return (
        sum(q * forces[i] for q, i in zip(dx, indices)) / norm,
        1.027 * sum(abs(q) for q in dx) / norm,
    )


def scan(ids, forces, table=None):
    last_rise = last_bound = 0
    for width in range(2, len(ids) + 1):
        slopes = []
        for k in range(len(ids) - width + 1):
            value, error = slope(ids[k : k + width], forces)
            slopes.append(value)
        best = max(slopes)
        if best >= 0:
            last_rise = width
        if best + error >= 0:
            last_bound = width
        if table is None:
            continue
        row = table[width - 2]
        i, j = int(row["peak_start_id"]), int(row["peak_end_id"])
        assert width == int(row["samples"]) == j - i + 1
        assert abs(slopes[i - ids[0]] - best) < 1e-9
        expected = [
            (width - 1) * 0.46,
            (i - 47) * 0.46,
            (j - 47) * 0.46,
            min(slopes),
            best,
            best + error,
        ]
        for key, y in zip(
            [
                "span_mm",
                "from_mm",
                "to_mm",
                "min_N_per_mm",
                "max_N_per_mm",
                "worst_rounding_max",
            ],
            expected,
        ):
            assert isclose(float(row[key]), y, rel_tol=1e-7, abs_tol=1e-9)
    # At width + 1 the span in mm is width * 0.46.
    return round(last_rise * 0.46, 2), round(last_bound * 0.46, 2)


def main():
    forces = {}
    for r in read("profile.csv"):
        i = int(r["sample"])
        forces[i] = int(r["counts"]) * 2.054
        assert isclose(forces[i], float(r["force_N"]))
        assert isclose(0.46 * (i - 47), float(r["depth_mm"]))
    assert list(forces) == list(range(69, 160))
    ids = list(range(71, 158))
    table = read("windows.csv")
    assert len(table) == 86
    assert scan(ids, forces, table) == (17.48, 22.54)
    for radius in (1, 2):
        filtered = {
            i: median(forces[j] for j in range(i - radius, i + radius + 1)) for i in ids
        }
        assert scan(ids, filtered)[0] == 17.48
    assert scan(ids[10:-10], forces)[0] == 17.48
    print(
        "All slopes negative from 17.48 mm, or 22.54 mm allowing half-count rounding."
    )
    local = list(range(119, 139))
    assert int(table[18]["peak_start_id"]) == local[0]
    assert max(local, key=forces.get) == 128
    slopes = [
        slope(group, forces)[0]
        for group in [
            ids,
            local,
            [i for i in local if i != 128],
            [i for i in local if i not in range(128, 132)],
        ]
    ]
    assert [round(value, 4) for value in slopes] == [-0.5588, 1.4000, 1.4237, 1.5032]
    print(
        "Overall, local, minus peak, minus four samples (N/mm)",
        *[round(s, 4) for s in slopes],
    )
    upper = max(
        sum(slope(ids[:k] + ids[k + length :], forces))
        for length in range(23)
        for k in range(len(ids) - length + 1)
    )
    assert round(upper, 6) == -0.228911
    print(
        "Upper slope after omitting up to 22 consecutive samples and allowing rounding",
        upper,
    )
    background = mean(forces[i] for i in range(120, 128))
    observed = mean(forces[i] for i in range(132, 139))
    fc, a, b = 4733.4, 1.3332, 1.4622
    decay = pi * fc * a / b
    rho = exp(-decay / 10000)
    angle = sqrt((2 * pi * fc) ** 2 / b - decay**2) / 10000
    ringing = [forces[i] - background for i in (128, 129)]
    for _ in range(9):
        ringing.append(2 * rho * cos(angle) * ringing[-1] - rho * rho * ringing[-2])
    predicted = background + mean(ringing[4:])
    assert round(predicted, 2) == 45.96 and round(observed, 2) == 55.16
    print(
        f"Mean from 0.4 to 1.0 ms, filter model {predicted:.2f} N, observed {observed:.2f} N"
    )
    print("OK")


if __name__ == "__main__":
    main()
