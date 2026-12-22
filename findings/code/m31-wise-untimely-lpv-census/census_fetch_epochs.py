"""Fetch extra epochs for all 1,994 census candidates (final or not). Resumable.
usage: census_fetch_epochs.py neowise|ps1
neowise: IRSA TAP upload, neowiser_p1bs_psd within 2.5", batches of 20 -> cache/epochs/neowise_NNN.csv.gz
ps1:     MAST PS1 DR2 detection table within 1.5", one star at a time    -> cache/epochs/ps1_NNN.csv.gz (batches of 20)"""
import sys, io, time, requests, pandas as pd
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from astropy.table import Table
ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT / "cache" / "epochs"; OUT.mkdir(parents=True, exist_ok=True)
C = pd.read_csv(ROOT / "results" / "census_xmatch.csv"); C = C[["cid", "ra", "dec"]]; assert C.cid.is_unique
N = 20; parts = [C.iloc[i:i + N] for i in range(0, len(C), N)]; mode = sys.argv[1]
def neowise(p):
    b = io.BytesIO(); Table({"cid": p.cid.values.astype("int32"), "ra0": p.ra.values, "dec0": p.dec.values}).write(b, format="votable")
    q = ("SELECT u.cid, n.ra, n.dec, n.mjd, n.w1flux, n.w1sigflux, n.w2flux, n.w2sigflux, n.w1mpro, n.w1sigmpro, n.w2mpro, n.w2sigmpro, n.nb, n.w1rchi2, n.qual_frame, n.scan_id "
         "FROM neowiser_p1bs_psd AS n, TAP_UPLOAD.c AS u WHERE CONTAINS(POINT('ICRS',n.ra,n.dec),CIRCLE('ICRS',u.ra0,u.dec0,0.000694444))=1")
    r = requests.post("https://irsa.ipac.caltech.edu/TAP/sync", data=dict(QUERY=q, FORMAT="csv", UPLOAD="c,param:tab"), files={"tab": b.getvalue()}, timeout=600)
    r.raise_for_status(); assert r.text.startswith("cid"), r.text[:200]; return pd.read_csv(io.StringIO(r.text))
def ps1(p):
    o = []
    for s in p.itertuples():
        r = requests.get("https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detection.csv", params=dict(ra=s.ra, dec=s.dec, radius=1.5 / 3600, pagesize=5000), timeout=90); r.raise_for_status()
        if len(r.text) > 50: o.append(pd.read_csv(io.StringIO(r.text))[["objID", "filterID", "obsTime", "ra", "dec", "psfFlux", "psfFluxErr", "psfQfPerfect", "infoFlag", "distance"]].assign(cid=s.cid))
    return pd.concat(o) if o else pd.DataFrame(columns=["cid"])
def work(i):
    fn = OUT / f"{mode}_{i:03d}.csv.gz"
    if fn.exists(): return
    for a in range(4):
        try: d = dict(neowise=neowise, ps1=ps1)[mode](parts[i]); d.to_csv(fn, index=False); print(i, len(d), d.cid.nunique(), flush=True); return
        except Exception as e: print("retry", i, a, repr(e)[:120], flush=True); time.sleep(20)
    print("FAILED", i, flush=True)
with ThreadPoolExecutor(3) as ex: list(ex.map(work, range(len(parts))))
print("complete:", len(list(OUT.glob(f"{mode}_*"))), "of", len(parts))
