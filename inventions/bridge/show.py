"""Full mesh, full void, nodal horizontal and vertical displacements."""

from design import *
from exchange import evaluate
import json


def data():
    b = Beam(W, H)
    charts = {}
    tag = ["center", "mean", "power", "guarded", "repair", "balanced", "firm"]
    with open("responses.csv", "w") as f:
        w = csv.writer(f)
        w.writerow("name cells components checkerboards C_max C_middle x_left C_mean".split())
        for nm in tag + ["center_post", "mean_post", "power_post"]:
            m = read(nm)
            b.factor(m.astype(float))
            x = np.arange(W + 1)
            u = b.load(x)
            c = b.c(x, u)
            disp = u[::4].reshape(-1, W + 1, H + 1, 2).transpose(0, 2, 1, 3)[:, ::4, ::4]
            print(nm, max(c), c[L], c[: L + 1].argmax())
            assert np.allclose(c, c[::-1], rtol=2e-8)
            assert np.allclose(c[: L + 1], evaluate(m[:, :L]), rtol=5e-8)
            assert np.allclose(np.diag(disp[:, 0, :, 1]), c[::4])
            w.writerow([nm, m.sum(), *metrics(m), max(c), c[L], c[: L + 1].argmax(), c.mean()])
            if nm in tag:
                # Unused void DOFs are zero in the solve. Extrapolate displacements
                # across holes for the coarse visual grid only.
                from scipy.ndimage import distance_transform_edt

                mask = np.pad(m, ((0, 1), (0, 1)))
                nodes = (
                    mask
                    | np.roll(mask, 1, 0)
                    | np.roll(mask, 1, 1)
                    | np.roll(np.roll(mask, 1, 0), 1, 1)
                )
                ids = distance_transform_edt(~nodes, return_distances=False, return_indices=True)
                yy, xx = ids[:, ::4, ::4]
                disp = u[::4].reshape(-1, W + 1, H + 1, 2)[:, xx, yy, :]
                charts[nm] = dict(
                    mask=m.astype(int).tolist(), c=c.round(8).tolist(), u=disp.round(5).tolist()
                )
    if __import__("pathlib").Path("check/positions.csv").exists():
        names = {nm: {} for nm in charts}
        with open("check/positions.csv") as tab:
            for r in csv.DictReader(tab):
                if (
                    r["contact"] == "shared"
                    and r["refine"] == "2"
                    and r["load"] == "point"
                    and r["layout"] in charts
                ):
                    names[r["layout"]][round(2 * float(r["x"]))] = round(float(r["compliance"]), 8)
        for nm in names:
            if len(names[nm]) == 289:
                charts[nm]["c2"] = [names[nm][i] for i in range(289)]
    with open("show.json", "w") as out:
        json.dump(charts, out, separators=(",", ":"))


if __name__ == "__main__":
    data()
