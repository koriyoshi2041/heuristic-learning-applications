from input import *
import re, xlrd

OUT = ROOT / "challenge"
paths = OUT / "ott"


def cov(labels):
    order = {"ott" + str(int(k)): i for i, k in enumerate(labels)}
    assert len(order) == len(labels)
    n = len(labels)
    tree = (paths / "tips.nwk").read_text()
    tokens = re.findall(r"[^\s,();]+|[()]", tree)
    stack = [[]]
    closing = False
    nodes = []
    for t in tokens:
        if t == "(":
            stack.append([])
            closing = False
        elif t == ")":
            tips = stack.pop()
            assert tips
            if len(tips) > 1:
                nodes.append(tips)
            stack[-1].extend(tips)
            closing = True
        elif closing:
            closing = False
        else:
            stack[-1].append(order[t])
    assert len(stack) == 1 and sorted(stack[0]) == list(range(n))
    A = np.eye(n)
    for tips in reversed(nodes):
        A[np.ix_(tips, tips)] = 1 - (len(tips) - 1) / (n - 1)
    np.fill_diagonal(A, 1.0)
    return A


def genkeys():
    sh = xlrd.open_workbook(ROOT / "source/90_ESM.xls").sheets()[0]
    old = {
        str(sh.cell_value(i, k)).strip().split()[0].lower()
        for i in range(7, sh.nrows)
        for k in (4, 5, 19)
        if str(sh.cell_value(i, k)).strip()
    }
    for path in [
        OUT / "capellini-screen.csv",
        OUT / "animaltraits-screen.csv",
        ROOT / "data/external0.csv",
    ]:
        for value in pd.read_csv(path).name:
            for tok in value.split("("):
                if tok.strip():
                    old.add(tok.strip().split()[0].lower())
    old.update(
        "callospermophilus ictidomys poliocitellus urocitellus xerospermophilus".split()
    )
    return old


def read():
    d = pd.read_csv(ROOT / "source/2024.csv", encoding="latin1")
    tab = pd.read_csv(paths / "lookup.csv")
    assert (d.Species == tab.Species).all()
    old = genkeys()
    d["genus"] = d.Species.str.split("_").str[0]
    cols = [
        "Species",
        "Species.original..name.used.in.study.",
        "Species.Nexus",
        "Alternative.species.name",
    ]

    def getgs(row):
        return {
            re.split(r"[ _]+", str(v).strip())[0].lower() for v in row if not pd.isna(v)
        }

    d["candidate"] = [not bool(getgs(row) & old) for row in d[cols].to_numpy()]
    d["novel"] = d.groupby("genus").candidate.transform("min").astype(bool)
    t = cov(tab.ott)
    assert np.allclose(d.wLogBMR, np.log10(d.wBMR), atol=1e-5) and np.allclose(
        d.wLogBody_mass, np.log10(d.wBody_mass), atol=1e-5
    )
    return d, t


if __name__ == "__main__":
    d, t = read()
    out = d.loc[
        d.novel,
        [
            "Species",
            "Species.Nexus",
            "Species.original..name.used.in.study.",
            "Order",
            "Authors",
        ],
    ]
    print(
        d.novel.sum(),
        out.Species.str.split("_").str[0].nunique(),
        t.shape,
        np.min(t),
        np.max(t),
    )
    print(out.Species.str.split("_").str[0].unique()[:75])
    out.to_csv(OUT / "new-names.csv", index=False)
