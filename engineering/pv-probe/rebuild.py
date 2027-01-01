"""Recreate the reported tables in this working copy using the shared EPRI archive."""

from pathlib import Path
import sys, os, subprocess, shutil

root = Path(__file__).resolve().parent
shared = root.parent / "pv-temperature" / "pv"
local = root / "pv"
os.environ.update(
    OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1"
)


def run(folder, script):
    subprocess.run([sys.executable, "-B", script], cwd=folder, check=True)


def main():
    archive = shared / "panels.npz"
    if not archive.is_file():
        run(shared, "fetch.py")
        run(shared, "prep.py")
    dest = local / "panels.npz"
    if not dest.exists():
        try:
            os.link(archive, dest)
        except OSError:
            shutil.copyfile(archive, dest)
    for name in ("SAT_params.json", "SAT_rule.json"):
        if not (local / name).exists():
            shutil.copyfile(shared / name, local / name)
    for program in (
        "day_to_night.py",
        "diagnose.py",
        "distinguish.py",
        "transition.py",
    ):
        run(local, program)
    run(root, "check.py")


if __name__ == "__main__":
    main()
