"""Perform the full three-bit search and persist the reduced sets for check.py."""

from pathlib import Path
import csv

from certify import enumerate_all


def main():
    rows = []
    for radius, limit in [(96, 43000), (90, 31000), (93, 30100)]:
        survivors, _ = enumerate_all(radius, limit)
        print(f"X={radius/100}: {len(survivors)} survivors")
        rows.extend((radius, limit, s) for s in survivors)
    with Path(__file__).with_name("survivors.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("X_percent", "field_threshold_ppm", "weights"))
        writer.writerows(rows)


if __name__ == "__main__":
    main()
