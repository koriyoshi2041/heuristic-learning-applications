from momentum import *
from books_fetch import pairs


def bookdata(country):
    raw = {}
    for path in (S / "books").glob(country + "*.json"):
        rows = json.loads(path.read_text())
        for row in rows:
            assert len(row["timeseries"]) == 190
            raw[row["ngram"].split("_")[0]] = (
                np.array(row["timeseries"]).reshape(19, 10).sum(1)
            )
    score = []
    freq = []
    idx = []
    for a in pairs.itertuples():
        if a.regular not in raw or a.irregular not in raw:
            print("missing", country, a.lemma)
            continue
        mass = raw[a.regular] + raw[a.irregular]
        assert np.min(mass) > 0
        score.append(raw[a.irregular] / mass)
        freq.append(mass / 10)
        idx.append(a.lemma)
    assert len(idx) > 0
    return np.array(score), np.array(freq), idx


def build(v, f, end, h):
    s, x = zip(*(form(row, fr.mean(), h) for row, fr in zip(v[:, :end], f[:, :end])))
    y = v[:, end : end + h].mean(axis=1)
    return pd.DataFrame(s), pd.DataFrame(x), y


def roll(v, f, names):
    s, x, y = build(v, f, 10, 6)
    pred = {}
    choices = (
        pd.read_csv(O / "forecast-dev.csv")
        .drop_duplicates("family")
        .set_index("family")
        .model.to_dict()
    )
    pred = {k: s[a].to_numpy() for k, a in choices.items()}
    train = []
    loss = []
    for end in range(4, 9):
        a, b, c = build(v, f, end, 10 - end)
        train.append(b)
        loss.append(c - a["last"])
    X = pd.concat(train)
    Y = pd.concat(loss)
    fs = {
        f"ridge{a}": make_pipeline(StandardScaler(), Ridge(alpha=a))
        for a in [1, 10, 100, 1000]
    }
    fs.update(
        RF=RandomForestRegressor(
            n_estimators=300, min_samples_leaf=4, random_state=792, n_jobs=1
        ),
        Extra=ExtraTreesRegressor(
            n_estimators=300, min_samples_leaf=4, random_state=792, n_jobs=1
        ),
        GB=GradientBoostingRegressor(
            n_estimators=60, max_depth=2, min_samples_leaf=4, random_state=792
        ),
    )
    pred.update(
        {k: np.clip(x["last"] + m.fit(X, Y).predict(x), 0, 1) for k, m in fs.items()}
    )
    p = pd.DataFrame([propose(t, 6) for t in v[:, :10]])
    for k, a in {
        "agreement": "raw/8/0/agree/1",
        "long": "raw/8/0/all/1",
        "short": "raw/8/1/all/1",
        "half": "raw/8/0/all/0.5",
        "halfGate": "raw/8/0/agree/0.5",
    }.items():
        pred[k] = p[a]
    return pd.DataFrame(dict(word=names, target=y, **pred))


def reused():
    orig = pd.read_csv(O / "S3-future.csv").query("observed>=4").reset_index(drop=True)
    v = orig[[str(t) for t in range(1830, 1930, 10)]].to_numpy()
    p = pd.DataFrame([propose(t, 6) for t in v])
    orig = orig[
        [
            "Root",
            "target",
            "last",
            "two",
            "damp",
            "block",
            "ridge1000",
            "ridge100",
            "GB",
            "RF",
            "Extra",
        ]
    ].rename(columns={"Root": "word"})
    for k, a in {
        "agreement": "raw/8/0/agree/1",
        "long": "raw/8/0/all/1",
        "short": "raw/8/1/all/1",
        "half": "raw/8/0/all/0.5",
        "halfGate": "raw/8/0/agree/0.5",
    }.items():
        orig[k] = p[a]
    return orig


def evaluate():
    records = []

    def display(t, corpus, start):
        t.to_csv(O / f"{corpus}-{start}.csv", index=False)
        e = t.iloc[:, 2:].subtract(t.target, axis=0)
        r = np.random.default_rng(606).integers(0, len(e), (10000, len(e)))

        def boot(k):
            return np.sqrt(np.mean(e[k].to_numpy()[r] ** 2, axis=1))

        b = boot("agreement")
        for col in e:
            records.append(
                [
                    corpus,
                    start,
                    len(e),
                    col,
                    np.sqrt(np.mean(e[col] ** 2)),
                    e[col].abs().mean(),
                    *np.quantile(boot(col) - b, [0.025, 0.975]),
                    (e.agreement.abs() < e[col].abs()).sum(),
                ]
            )

    display(reused(), "COHA", 1930)
    for tag in ["US", "GB"]:
        I, F, names = bookdata(tag)
        pd.DataFrame(I, index=names, columns=range(1830, 2020, 10)).to_csv(
            O / f"{tag}-shares.csv"
        )
        for st in [0, 3]:
            display(roll(I[:, st:], F[:, st:], names), tag, 1930 + st * 10)
    scores = pd.DataFrame(
        records, columns="corpus start n model rmse mae low high wins".split()
    )
    scores.to_csv(O / "book-scores.csv", index=False)
    print(
        scores.pivot(index="model", columns=["corpus", "start"], values="rmse")
        .round(4)
        .to_string()
    )


if __name__ == "__main__":
    evaluate()
