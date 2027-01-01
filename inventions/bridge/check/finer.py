"""Threefold and fourfold mesh refinement of the exact binary geometry."""

from check import OUT, diagnose, flexibility, continuous, moving, overview, save, np, os, argparse


def replay(names, factors, merge):
    summaries = []
    positions = []
    diagnostics = []
    for name in names:
        src = np.loadtxt(OUT.parent / "layouts" / (name + ".csv"), delimiter=",")
        assert src.shape == (24, 144) and np.isin(src, (0, 1)).all()
        a = src[::-1].astype(bool)
        d, contacts, _ = diagnose(a)
        assert d["supports_present"] and not d["missing_top_edges"]
        assert d["edge_components"] == 1 and d["rigid_modes_shared"] == 0
        for f in factors:
            key = dict(layout=name, refine=f)
            mirror = bool(np.array_equal(a, a[:, ::-1]))
            print(name, f, "mirror", mirror, flush=True)
            G, stats = flexibility(a, f, split=True, mirror=mirror)
            diagnostics.append(dict(**key, split_contacts=len(contacts), mirror=mirror, **stats))
            for kind in ["point", "pad", "axles"]:
                exact = continuous(G, f, kind)
                x, y = moving(G, f, kind)
                assert exact["continuous_peak"] >= y.max() - 1e-8
                summaries.append(dict(**key, load=kind, **overview(x, y), **exact))
                print(
                    " ",
                    kind,
                    "%.6f at %.5f, mean %.6f"
                    % (
                        exact["continuous_peak"],
                        exact["continuous_x_peak"],
                        exact["continuous_mean"],
                    ),
                    flush=True,
                )
                for loc, value in zip(x, y):
                    positions.append(dict(**key, load=kind, x=loc, compliance=value))
        del G
        update = [name] if merge or name != names[0] else ()
        save("fine_summary.csv", summaries, update)
        save("fine_positions.csv", positions, update)
        save("fine_checks.csv", diagnostics, update)
        summaries = []
        positions = []
        diagnostics = []


if __name__ == "__main__":
    if hasattr(os, "nice"):
        os.nice(10)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--merge", action="store_true")
    parser.add_argument(
        "names", nargs="*", default=["guarded", "firm", "repair", "balanced", "mean"]
    )
    args = parser.parse_args()
    replay(args.names, [3, 4], args.merge)
