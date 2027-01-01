"""Verify the archived files and replay one or more local experimental checks."""
from __future__ import annotations

import argparse
import hashlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys
import os

ROOT = Path(__file__).resolve().parent
QUICK = [
    "inventions/writer", "science/wind-cycles", "life/lenia-serial",
    "engineering/flood-storage", "worlds/titan", "learning/stop-supervision",
]


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_manifest():
    manifest = {}
    for line in (ROOT / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        value, path = line.split("  ", 1)
        if path in manifest or ROOT not in (ROOT / path).resolve().parents:
            raise ValueError(f"Invalid manifest entry {path}")
        manifest[path] = value
    return manifest


def replay(name):
    env = {k: v for k, v in os.environ.items()
           if k not in {"PYTHONPATH", "PYTHONHOME", "PYTHONOPTIMIZE"}}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    try:
        run = subprocess.run(
            [sys.executable, "-E", "-B", "-S", "check.py"],
            cwd=ROOT / name, env=env, timeout=300,
            text=True, capture_output=True, errors="replace",
        )
    except subprocess.TimeoutExpired:
        return name, "Exceeded five minutes"
    return name, (run.stdout + run.stderr)[-3000:] or "Nonzero exit" if run.returncode else ""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--quick", action="store_true", help="Run one check in each area")
    group.add_argument("--list", action="store_true", help="List the case paths")
    parser.add_argument("cases", nargs="*", help="Paths such as inventions/moon")
    parser.add_argument("--jobs", type=int, default=4, help="Maximum concurrent checks")
    args = parser.parse_args()
    if sys.version_info < (3, 10):
        parser.error("Use Python 3.10 or later")
    if args.jobs < 1 or args.jobs > 32:
        parser.error("--jobs must be between 1 and 32")
    files = load_manifest()
    cases = sorted(str(Path(k).parent) for k in files
                   if k.endswith("/USAGE.md") and k.count("/") == 2)
    if args.list:
        print("\n".join(cases))
        return 0
    if args.cases and args.quick:
        parser.error("Use case paths or --quick")
    chosen = list(dict.fromkeys(args.cases)) if args.cases else QUICK if args.quick else cases
    for case in chosen:
        if case not in cases:
            parser.error(f"Unknown case {case}. Run --list for available paths.")
    figures = set()
    for case in cases:
        for required in ("figure.png", "USAGE.md", "check.py"):
            if f"{case}/{required}" not in files:
                raise ValueError(f"Missing {required} for {case}")
        figures.add(files[case + "/figure.png"])
    if len(figures) != len(cases):
        raise ValueError("Two experiments share the same figure")
    errors = []
    for path, value in files.items():
        p = ROOT / path
        if not p.is_file() or p.is_symlink() or digest(p) != value:
            errors.append(path)
    if errors:
        print("Files requiring attention", *errors, sep="\n", file=sys.stderr)
        return 1
    print(f"Verified {len(files)} files and {len(figures)} distinct case figures.", flush=True)
    failed = 0
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for name, message in pool.map(replay, chosen):
            print("FAIL" if message else "PASS", name, flush=True)
            if message:
                failed += 1
                print(message, file=sys.stderr)
    print(f"Passed {len(chosen)-failed} of {len(chosen)} checks.")
    return int(bool(failed))


if __name__ == "__main__":
    raise SystemExit(main())
