from pathlib import Path
import re, subprocess, numpy as np, pandas as pd

root = Path(__file__).resolve().parent
work = root / "work" / "mesh"
src = root / "source"
out = root / "data"


def compile_versions():
    work.mkdir(parents=True, exist_ok=True)
    original = (src / "montero/BwS.hpp").read_bytes()
    key = b"#define mesh 0.0001"
    assert original.count(key) == 1
    for name, h in [
        ("default", original),
        ("coarse", original.replace(key, b"#define mesh 0.001")),
    ]:
        (work / "BwS.hpp").write_bytes(h)
        for tool in ["bws", "recalc"]:
            source = (
                (root / f"{tool}.cpp")
                .read_text()
                .replace("source/montero/BwS.hpp", "BwS.hpp")
            )
            path = work / f"{tool}.cpp"
            path.write_text(source)
            subprocess.run(
                [
                    "c++",
                    "-std=gnu++17",
                    "-O2",
                    str(path),
                    "-o",
                    str(work / f"{tool}-{name}"),
                ],
                check=True,
            )


def tables():
    txt = subprocess.check_output(
        ["pdftotext", "-layout", str(src / "montero-article.pdf"), "-"]
    ).decode()
    sections = re.split(r"(?m)^(?:5|10|20|40)-year bins\s*$", txt)
    assert len(sections) == 8
    gbkeys = "bend bet bite blend build fit glide knit light pat plead quit slide speed spit thrust tread wed wet awake blow burn catch cleave creep dive dream dwell freeze grow hang heave hew kneel lean leap learn shake shear shine slay slink smell sneak spell spill spoil strew string strive swell wake weave".split()
    answers = "bent bet bit blent built fit glid knit lit pat pled quit slid sped spat thrust trod wed wet awoke blew burnt caught clove crept dove dreamt dwelt froze grew hung hove hewn knelt leant leapt learnt shook shorn shone slain slunk smelt snuck spelt spilt spoilt strewn strung strove swollen woke wove".split()
    assert len(gbkeys) == len(answers) == 53
    mapping = dict(zip(gbkeys, answers))
    mapping["wet"] = "wet"
    for code, idx in [("COHA40", 3), ("DATAGB40", 7)]:
        sub = (
            sections[idx]
            .translate({0xF130 + i: str(i) for i in range(10)})
            .replace("−", "-")
            .replace(",", "")
        )
        r = {}
        for z in sub.splitlines():
            v = z.split()
            if len(v) != 5 or not v[0].isalpha() or not v[1][0].isdigit():
                continue
            w = v[0].lower()
            if w == "sit" and code == "DATAGB40":
                print(
                    "Sit printed with parameters, absent from author DATAGB40y.txt",
                    flush=True,
                )
                continue
            word = w if code.startswith("COHA") else mapping[w] + "_VERB"
            r[word] = tuple(map(float, v[1:4]))
        lines = (src / f"montero/{code}y.txt").read_text().splitlines()
        keys = set(t.split()[0] for t in lines if t.strip())
        print(code, len(r), len(keys), set(r) - keys, keys - set(r), flush=True)
        assert set(r) == keys
        for word, (nd, ns, s) in r.items():
            chunk = (
                "\n".join(
                    " ".join(z.split()[1:])
                    for z in lines
                    if z.split() and z.split()[0] == word
                )
                + "\n"
            )
            yield code, word, nd, ns, s, chunk


def main():
    compile_versions()
    rows = []
    for code, word, nd, ns, s, chunk in tables():
        for name in ["default", "coarse"]:
            result = subprocess.run(
                [str(work / f"recalc-{name}")],
                input=chunk,
                capture_output=True,
                text=True,
                check=True,
                timeout=30,
            )
            t, lr, nd0, ns0, s0 = map(float, result.stdout.split())
            oriented = -s0 if code.startswith("COHA") else s0
            rows.append(
                [
                    code,
                    word,
                    name,
                    nd,
                    ns,
                    s,
                    nd0,
                    ns0,
                    s0,
                    oriented,
                    abs(nd0 / nd - 1),
                    abs(ns0 / ns - 1),
                    abs(oriented - s),
                ]
            )
    p = pd.DataFrame(
        rows,
        columns="source word mesh reference_nd reference_ns reference_s nd ns s aligned_s nd_error ns_error s_error".split(),
    )
    p["both_n_1pct"] = (p.nd_error < 0.01) & (p.ns_error < 0.01)
    p["s_within_0005"] = p.s_error <= 0.0005
    p["s_sign"] = np.sign(p.aligned_s) == np.sign(p.reference_s)
    p.to_csv(out / "mesh40-full.csv", index=False)
    r = p.groupby(["source", "mesh"]).agg(
        total=("word", "size"),
        paired_N=("both_n_1pct", "sum"),
        selection=("s_within_0005", "sum"),
        sign=("s_sign", "sum"),
        mean_abs_s=("s_error", "mean"),
    )
    print(r)
    r.to_csv(out / "mesh40-summary.csv")


if __name__ == "__main__":
    main()
