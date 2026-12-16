import requests, concurrent.futures as cf
from pathlib import Path


def get(s):
    u = "https://mast.stsci.edu/tesscut/api/v0.1/astrocut"
    r = requests.get(
        u,
        params=dict(ra=284.705745, dec=-64.762096, x=7, y=7, units="px", sector=s),
        timeout=300,
    )
    r.raise_for_status()
    print(s, r.status_code, len(r.content), r.content[:90], flush=True)
    if r.content.startswith(b"PK"):
        Path(f"{s}.zip").write_bytes(r.content)


with cf.ThreadPoolExecutor(4) as e:
    list(e.map(get, [66, 67, 93, 94, 101, 103, 104]))
