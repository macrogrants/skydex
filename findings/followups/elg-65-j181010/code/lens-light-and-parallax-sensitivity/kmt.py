import requests, concurrent.futures as cf
from pathlib import Path


def kmt(f):
    u = (
        "https://kmtnet.kasi.re.kr/~ulens/event/2017/data/KB171224/"
        + f.split(".")[-1]
        + "/"
        + f
    )
    r = requests.get(u, timeout=45)
    r.raise_for_status()
    Path(f).write_bytes(r.content)


with cf.ThreadPoolExecutor(4) as p:
    list(
        p.map(
            kmt,
            ["KMT" + k + "31_I." + j for j in ["pysis", "diapl"] for k in "CSA"],
        )
    )
