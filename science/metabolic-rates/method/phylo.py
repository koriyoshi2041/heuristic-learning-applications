from input import *
import json, subprocess, time
from io import StringIO

OUT = ROOT / "challenge/ott"


def query(endpoint, payload, name):
    path = OUT / name
    if not path.exists():
        resp = subprocess.run(
            [
                "curl",
                "-fsSL",
                "--max-time",
                "45",
                "https://api.opentreeoflife.org/v3/" + endpoint,
                "-H",
                "Content-Type: application/json",
                "--data-binary",
                "@-",
            ],
            input=json.dumps(payload).encode(),
            stdout=subprocess.PIPE,
            check=True,
        )
        obj = json.loads(resp.stdout)
        path.write_text(json.dumps(obj))
        time.sleep(0.6)
    return json.loads(path.read_text())


def namesearch():
    d = pd.read_csv(ROOT / "source/2024.csv", encoding="latin1")
    data = []
    for k in range(0, len(d), 250):
        batch = d.iloc[k : k + 250].Species.str.replace("_", " ").tolist()
        r = query(
            "tnrs/match_names",
            dict(names=batch, context_name="Mammals", do_approximate_matching=True),
            f"names-{k}.json",
        )
        for record in r["results"]:
            key = record["name"]
            m = record["matches"]
            if not m:
                data.append([key, None, None, None, 0, 0])
                continue
            first = m[0]
            tax = first["taxon"]
            data.append(
                [
                    key,
                    tax["ott_id"],
                    tax.get("name"),
                    tax.get("rank"),
                    first["score"],
                    len(m),
                ]
            )
    tab = pd.DataFrame(data, columns="name ott match rank score count".split())
    tab["Species"] = tab.name.str.replace(" ", "_")
    tab = d[["Species", "Species.Nexus", "Order"]].merge(
        tab, how="left", on="Species", validate="1:1"
    )
    assert len(tab) == len(d)
    tab.to_csv(OUT / "lookup.csv", index=False)
    print(
        "uncertain",
        tab[
            (tab.score != 1)
            | (tab.ott.duplicated(keep=False))
            | (tab["rank"] != "species")
        ].to_string(index=False, max_rows=18),
        flush=True,
    )
    return tab


def tree(tab):
    ids = (
        tab.loc[(tab.score == 1) & (tab["rank"] == "species"), "ott"]
        .dropna()
        .astype(int)
        .unique()
        .tolist()
    )
    r = query(
        "tree_of_life/induced_subtree",
        dict(ott_ids=ids, label_format="id", ignore_unknown_ids=True),
        "phylo.json",
    )
    (OUT / "tips.nwk").write_text(r["newick"])
    print(len(ids), r["newick"][:90], r.get("unknown_ids", [])[:5], flush=True)


if __name__ == "__main__":
    tree(namesearch())
