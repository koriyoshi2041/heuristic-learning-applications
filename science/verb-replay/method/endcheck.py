from meshcheck import *


def run():
    location = work / "ending"
    location.mkdir(parents=True, exist_ok=True)
    script = (src / "montero/BwSVerbAnalysis.cpp").read_text()
    # Keep the author's parsing, time treatment and parameter fitting untouched.
    # Monte Carlo p-values occur after the reported parameters and are unused.
    assert script.count("p=pValue(") == 2
    script = re.sub(r"p=pValue\([^;]+;", r"p=-1;", script)
    header = (
        (src / "montero/BwS.hpp")
        .read_bytes()
        .replace(b"#define mesh 0.0001", b"#define mesh 0.001")
    )
    (location / "BwS.hpp").write_bytes(header)
    variants = {
        "author": script,
        "guarded": script.replace("while(!Data.eof())", "while(Data >> tag)").replace(
            "Data >> tag;", ""
        ),
    }
    complete = pd.concat(
        [pd.read_csv(out / "mesh-full.csv"), pd.read_csv(out / "mesh40-full.csv")]
    )
    rows = []
    for version, code in variants.items():
        (location / "loader.cpp").write_text(code)
        subprocess.run(
            ["c++", "-std=gnu++17", "-O2", "loader.cpp", "-o", "loader"],
            cwd=location,
            check=True,
        )
        for path in sorted((src / "montero").glob("*.txt")):
            raw = path.read_bytes()
            last = raw.splitlines()[-1].split()[0]
            source = path.name.split("y.")[0]
            r = complete[
                (complete.source == source)
                & (complete.word == last.decode())
                & (complete.mesh == "coarse")
            ].iloc[0]
            lines = [z for z in raw.splitlines() if z.split()[0] == last]
            for flag in [False, True]:
                (location / "sample.txt").write_bytes(
                    b"\r\n".join(lines) + (b"\r\n" if flag else b"")
                )
                proc = subprocess.run(
                    ["./loader", "sample.txt"],
                    cwd=location,
                    check=True,
                    capture_output=True,
                    text=True,
                    timeout=25,
                )
                v = (location / "Resultssample.txt").read_text().strip().split()
                nd, ns, s = map(float, v[3:6])
                s *= -1 if source.startswith("COHA") else 1
                fits = (
                    abs(nd / r.reference_nd - 1) < 0.01
                    and abs(ns / r.reference_ns - 1) < 0.01
                    and abs(s - r.reference_s) <= 0.0005
                )
                rows.append(
                    [
                        source,
                        version,
                        last.decode(),
                        raw.endswith(b"\n"),
                        flag,
                        len(lines),
                        len(proc.stdout.strip().splitlines()) - 1,
                        nd,
                        ns,
                        s,
                        r.reference_nd,
                        r.reference_ns,
                        r.reference_s,
                        fits,
                    ]
                )
    d = pd.DataFrame(
        rows,
        columns="data reader word downloaded_newline added_newline raw_count read_count nd ns s paper_nd paper_ns paper_s match".split(),
    )
    d.to_csv(out / "endcheck.csv", index=False)
    print(d[d.data.str.endswith("40")].to_string(index=False))
    assert (
        d.read_count - d.raw_count
        == ((d.reader == "author") & d.added_newline).astype(int)
    ).all()
    assert (
        d[d.reader == "guarded"]
        .groupby("data")[["nd", "ns", "s"]]
        .nunique()
        .eq(1)
        .all()
        .all()
    )


if __name__ == "__main__":
    run()
