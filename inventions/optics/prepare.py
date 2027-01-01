"""Optional refresh of bundled refractive indices, using the 2017 SCHOTT catalog."""

import sys, csv
from urllib.request import urlopen

with open("glass.csv", "w", newline="") as output:
    out = csv.writer(output)
    out.writerow(["name", "nd", "Vd", "B1", "C1", "B2", "C2", "B3", "C3"])
    source = (
        open(sys.argv[1], "rb").read()
        if sys.argv[1:]
        else urlopen(
            "https://refractiveindex.info/download/data/2017/schott_2017-01-20b.agf", timeout=30
        ).read()
    )
    material = {}
    for line in source.decode("latin1").splitlines():
        v = line.split()
        if not v:
            continue
        if v[0] == "NM":
            good = v[2] == "2" and v[7] == "1"
            base = [v[1], v[4], v[5]]
        if v[0] == "CD" and good:
            out.writerow(base + v[1:7])
        if v[0] == "ED" and good:
            material[base[0]] = [v[1], v[3]]
        if v[0] == "OD" and good:
            material[base[0]].append(v[1])
    with open("material.csv", "w", newline="") as mat:
        w = csv.writer(mat)
        w.writerow(["name", "cte_ppm_K", "density_g_cm3", "cost_per_mass_vs_BK7"])
        for name, row in material.items():
            w.writerow([name, *row])
