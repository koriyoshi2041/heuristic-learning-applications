from analyze import *


def run():
    x = np.load("test.npy")
    keys = ["main1", "main2", "count1"]
    param = pd.read_csv("dev-2.csv").sort_values("loss").iloc[0]

    def calibrated(p, x):
        return adapt(p, x, prep(x), float(param.lr), float(param.temp))

    def forecasts(x):
        ret = infer(keys, x)
        ret["avg"] = (ret["main1"] + ret["main2"]) / 2
        ret["calibrated"] = calibrated(ret["avg"], x)
        return ret

    ret = forecasts(x)
    r = []
    for name, p in ret.items():
        z = p.astype("d")
        loss = -np.log(
            np.take_along_axis(z, x[:, :, -1, None], axis=-1)[:, :, 0].clip(1e-12)
        )
        print(name, *scores(z, x), loss.sum(), flush=True)
        r.append(
            [
                name,
                *scores(z, x),
                loss.sum(),
                np.exp(scores(z, x)[0] - 32754.7455 / 91000),
            ]
        )
        np.save("pred_" + name + ".npy", p)
    pd.DataFrame(
        r, columns=["model", "nll", "first", "later", "acc", "total", "break_even_mass"]
    ).to_csv("apples.csv", index=False)
    loss = pd.DataFrame(
        {
            name: -np.log(
                np.take_along_axis(p.astype("d"), x[:, :, -1, None], axis=-1)[
                    :, :, 0
                ].clip(1e-12)
            ).mean(1)
            for name, p in ret.items()
        }
    )
    loss.to_csv("apple_per_person.csv", index=False)
    for nm in ["main1", "calibrated"]:
        d = (loss[nm] - loss["count1"]).to_numpy()
        print(
            nm,
            "vs count",
            sum(d < 0),
            d.mean(),
            np.quantile(
                np.random.default_rng(123).choice(d, size=(25000, len(d))).mean(1),
                [0.025, 0.975],
            ),
        )
    xp = x[:3].copy()
    xp[:, 344:, -1] = (xp[:, 344:, -1] + 1) % 3
    xp[:, 345:, :] = x[3:6, 345:, :]
    verify = forecasts(xp)
    for name, z in verify.items():
        err = np.abs(z[:, :345] - ret[name][:3, :345]).max()
        print(name, "prefix", err)
        assert err < 1e-6


if __name__ == "__main__":
    run()
