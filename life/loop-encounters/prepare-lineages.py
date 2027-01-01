from pathlib import Path
import runpy, json, numpy as np
root=Path(__file__).resolve().parent
defs=runpy.run_path(root/'verify-inheritance.py')
with (root/'lineages.in').open('wb') as out:
    out.write(defs['lut'].tobytes())
    for m in range(1,9):out.write(defs['variant'](m).tobytes())
