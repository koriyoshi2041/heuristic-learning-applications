from prepare import *
from urllib.parse import urlencode
import subprocess, time

pairs = pd.read_csv(S / "rhymes.tsv", sep="\t")
pairs = pairs[(pairs.lemma != pairs.irregular) & (pairs.lemma != pairs.regular)]


def fetch():
    for region in ["US", "GB"]:
        for i in range(0, len(pairs), 4):
            p = pairs.iloc[i : i + 4]
            terms = [
                a + "_VERB" for a in p[["regular", "irregular"]].to_numpy().ravel()
            ]
            url = "https://books.google.com/ngrams/json?" + urlencode(
                dict(
                    content=",".join(terms),
                    year_start=1830,
                    year_end=2019,
                    corpus=f"en-{region}-2019",
                    smoothing=0,
                )
            )
            path = S / "books" / f"{region}{i}.json"
            if not path.exists():
                subprocess.run(
                    ["curl", "--max-time", "30", "-fsSL", url, "-o", str(path)],
                    check=True,
                )
                time.sleep(1.2)
            rows = json.loads(path.read_text())
            assert all(len(row["timeseries"]) == 190 for row in rows)
            print(
                region,
                i,
                len(terms),
                len(rows),
                "missing",
                set(terms) - {row["ngram"] for row in rows},
                flush=True,
            )
            path.with_suffix(".url").write_text(url + "\n")


if __name__ == "__main__":
    fetch()
