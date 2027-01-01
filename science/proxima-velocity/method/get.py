import requests, concurrent.futures, pathlib

urls = [
    "https://"
    + s
    + "/viz-bin/asu-tsv?-source=J%2FA%2BA%2F700%2FA11&-out.max=5000&-out.all"
    for s in ("vizier.china-vo.org", "vizier.cds.unistra.fr", "vizier.cfa.harvard.edu")
]
urls += [
    "https://cdsarc.cds.unistra.fr/ftp/J/A+A/700/A11/ReadMe",
    "https://cdsarc.cds.unistra.fr/ftp/J/A+A/700/A11/",
]


def get(x):
    i, u = x
    try:
        r = requests.get(u, timeout=28)
        print(i, r.status_code, len(r.content), r.text[:65])
        if r.ok:
            pathlib.Path("src%d" % i).write_bytes(r.content)
    except Exception as e:
        print(str(e)[:90])


if __name__ == "__main__":
    with concurrent.futures.ThreadPoolExecutor(5) as pool:
        list(pool.map(get, enumerate(urls)))
