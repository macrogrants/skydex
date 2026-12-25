"""Download the needed public CASU catalogues (4 at a time), restartable."""
import pandas as pd, requests, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
d = pd.read_csv("cache/jhk/cat_links.csv"); d = d[d.needed]; D = Path("cache/jhk/cats")
def go(a):
    p = D / f"{a.mfid}.fits"
    if p.exists() and p.stat().st_size > 1e5: return 0
    for k in range(4):
        try:
            r = requests.get(a.url, timeout=60)
            if r.content[:6] == b"SIMPLE": t = p.with_suffix(".part"); t.write_bytes(r.content); t.replace(p); return len(r.content)
        except Exception: pass
        time.sleep(3 * (k + 1))
    print("FAILED", a.mfid, flush=True); return -1
with ThreadPoolExecutor(4) as ex:
    n = 0
    for i, s in enumerate(ex.map(go, d.itertuples())):
        n += max(s, 0)
        if i % 50 == 49: print(i + 1, "of", len(d), round(n/1e6), "MB", flush=True)
print("done", len(list(D.glob("*.fits"))), "of", len(d))
