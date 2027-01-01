from get import *
import urllib.parse

urls = [
    "https://" + s + "/viz-bin/asu-tsv?-source=37000011&-out.max=5000&-out.all"
    for s in (
        "vizier.china-vo.org",
        "vizier.cds.unistra.fr",
        "vizier.cfa.harvard.edu",
        "vizier.u-strasbg.fr",
        "cdsarc.cds.unistra.fr",
        "vizier.iucaa.in",
        "vizier.nao.ac.jp",
    )
]
urls += [
    "https://" + s + "/ftp/J/A+A/700/A11/ReadMe"
    for s in (
        "cdsarc.u-strasbg.fr",
        "cdsarc.cds.unistra.fr",
        "vizier.cds.unistra.fr",
        "vizier.u-strasbg.fr",
    )
]
urls += [
    "https://cdsarc.cds.unistra.fr/viz-bin/w/VizieR?-source=37000011",
    "https://cdsarc.cds.unistra.fr/viz-bin/ReadMe/J/A+A/700/A11?format=html&tex=true",
    "https://cdsarc.cds.unistra.fr/ftp/cats/J/A+A/700/A11/ReadMe",
    "https://cdsarc.cds.unistra.fr/ftp/J/A%2bA/700/A11/ReadMe",
    "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync?"
    + urllib.parse.urlencode(
        {
            "request": "doQuery",
            "lang": "adql",
            "format": "tsv",
            "query": "SELECT * FROM TAP_SCHEMA.tables WHERE table_name LIKE '%700/A11/%'",
        }
    ),
]
if __name__ == "__main__":
    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        list(pool.map(get, enumerate(urls, 10)))
