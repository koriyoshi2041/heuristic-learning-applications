"""Retain only download order and song indices. Source details in 实验记录.md."""

import concurrent.futures, csv, hashlib, io, time, urllib.request
from pathlib import Path

BASE = "https://raw.githubusercontent.com/UM-CSS/CSSLabs-Experiments/86dd11432be87f0674da169571d372d19814da32/external/CM/musiclab_data/"
ROOT = Path(__file__).resolve().parent


def read(pair):
    v, w = pair
    stem = f"dynamics_downloads_download_w{w}_v{v}.txt"
    for attempt in range(4):
        try:
            with urllib.request.urlopen(BASE + stem, timeout=25) as f:
                data = f.read()
            break
        except OSError:
            if attempt == 3:
                raise
            time.sleep(1 + attempt)
    events, people = [], {}
    for row in csv.reader(io.StringIO(data.decode("ascii")), skipinitialspace=True):
        if not row or row[0].startswith("%"):
            continue
        assert len(row) == 51 and int(row[1]) == w
        mask = list(map(int, row[2:50]))
        if not any(mask):
            continue  # seven empty rows across the two experiments
        assert sum(mask) == 1 and set(mask) == {0, 1}
        if w == 9:
            people.setdefault(row[0], []).append(mask.index(1) + 1)
        events.append((row[50].strip(), mask.index(1) + 1))
    events.sort(key=lambda event: event[0])  # stable for simultaneous events
    if w == 9:
        # Discard participant identifiers and time, keep ordered multisets for split-half resampling.
        with (ROOT / f"blinds_{v}.txt").open("w") as out:
            for ids in sorted(sorted(p) for p in people.values()):
                print(*ids, file=out)
    return (v, w, stem, hashlib.sha256(data).hexdigest(), [s for t, s in events])


if __name__ == "__main__":
    with concurrent.futures.ThreadPoolExecutor(6) as ex:
        tables = list(ex.map(read, [(v, w) for v in (1, 2) for w in range(1, 10)]))
    for v, influence, control in ((1, 6625, 1578), (2, 8106, 2192)):
        assert sum(len(t[-1]) for t in tables if t[0] == v and t[1] < 9) == influence
        assert len(next(t[-1] for t in tables if t[:2] == (v, 9))) == control
    with (
        (ROOT / "sources.csv").open("w") as out,
        (ROOT / "orders.csv").open("w") as seq,
    ):
        a, b = csv.writer(out), csv.writer(seq)
        a.writerow(["experiment", "world", "file", "sha256", "n"])
        b.writerow(["experiment", "world", "song_indices_in_order"])
        for v, w, src, h, events in tables:
            a.writerow([v, w, src, h, len(events)])
            b.writerow([v, w, " ".join(map(str, events))])
            print(v, w, len(events))
