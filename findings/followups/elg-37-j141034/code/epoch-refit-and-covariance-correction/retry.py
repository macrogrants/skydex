import requests, concurrent.futures as cf
from pathlib import Path


def download(band):
    u = (
        "https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?POS=CIRCLE+212.641616+39.936885+0.00055&BAD_CATFLAGS_MASK=32768&BANDNAME="
        + band
        + "&FORMAT=CSV"
    )
    r = requests.get(u, timeout=170)
    print(r.status_code, len(r.content), r.text[:90], flush=True)
    if r.ok and "filtercode" in r.text[:500]:
        Path("zt" + band + ".csv").write_bytes(r.content)


with cf.ThreadPoolExecutor(3) as pool:
    list(pool.map(download, "gi"))
