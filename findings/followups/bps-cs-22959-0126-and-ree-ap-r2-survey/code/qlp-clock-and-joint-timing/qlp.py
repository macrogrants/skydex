import requests, concurrent.futures as cf
from pathlib import Path


def get(s):
    tic = f"{464490800:016d}"
    url = (
        f"https://archive.stsci.edu/hlsps/qlp/s{s:04d}/"
        + "/".join(tic[i : i + 4] for i in range(0, 16, 4))
        + f"/hlsp_qlp_tess_ffi_s{s:04d}-{tic}_tess_v01_llc.fits"
    )
    r = requests.get(url, timeout=90)
    r.raise_for_status()
    print(s, r.status_code, len(r.content), r.content[:20])
    if r.content.startswith(b"SIMPLE"):
        Path(f"q{s}.fits").write_bytes(r.content)


with cf.ThreadPoolExecutor(4) as e:
    list(e.map(get, [66, 67, 93, 94, 101, 103, 104]))
