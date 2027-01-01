from books_fetch import *


def forms():
    rows = []
    txt = subprocess.check_output(
        ["pdftotext", "-layout", str(S / "gray-s4"), "-"]
    ).decode()
    all_old = set(pd.read_csv(S / "rhymes.tsv", sep="\t").lemma)
    for line in txt.splitlines():
        z = line.split()
        if len(z) < 5 or not re.fullmatch("[0-9,]+", z[-1]):
            continue
        lemma, a, b = z[:3]
        if not (a.isalpha() and b.isalpha()) or lemma in all_old:
            continue
        rows.append((lemma, a, b))
    data = pd.DataFrame(rows, columns=["lemma", "regular", "irregular"])
    assert data.lemma.is_unique
    return data


def download():
    candidates = forms()
    candidates.to_csv(O / "outside-forms.csv", index=False)
    print(len(candidates), flush=True)
    for region in ["US", "GB"]:
        for i in range(0, len(candidates), 5):
            p = candidates.iloc[i : i + 5]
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
            path = S / "gray" / f"{region}{i}.json"
            if not path.exists():
                subprocess.run(
                    ["curl", "--max-time", "35", "-fsSL", url, "-o", str(path)],
                    check=True,
                )
                time.sleep(1.5)
            rows = json.loads(path.read_text())
            assert all(len(r["timeseries"]) == 190 for r in rows)
            print(
                region,
                i,
                len(terms),
                len(rows),
                "missing",
                set(terms) - {r["ngram"] for r in rows},
                flush=True,
            )
            path.with_suffix(".url").write_text(url + "\n")


if __name__ == "__main__":
    download()
