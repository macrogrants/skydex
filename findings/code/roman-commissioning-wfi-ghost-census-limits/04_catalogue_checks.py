import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
"""SIMBAD (Harvard, then Strasbourg) + Skydex checks for ghost candidates. Positive control first (M31 cone).
Failures recorded as NOT CHECKED with reason/date. Usage: 04_catalogue_checks.py [candidates_csv]"""
import io, sys, subprocess, time
import numpy as np, pandas as pd, requests
OUT="work/muse_ghostcensus"; UA={"User-Agent":"python-requests"}
URLS=["https://simbad.harvard.edu/simbad/sim-tap/sync","https://simbad.cds.unistra.fr/simbad/sim-tap/sync"]
def tap(url,q):
    try:
        r=requests.post(url,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q),headers=UA,timeout=120)
        if r.status_code!=200 or r.text.lstrip().startswith("<"): return None, r.status_code
        return pd.read_csv(io.StringIO(r.text)), 200
    except Exception as e: return None, type(e).__name__
def cone(url,ra,dec,rad):
    q="SELECT main_id, ra, dec, otype FROM basic WHERE CONTAINS(POINT(%s, ra, dec), CIRCLE(%s, %.6f, %.6f, %.6f)) = 1" % ("'ICRS'","'ICRS'",ra,dec,rad/3600)
    return tap(url,q)
log=[]; url_ok=None
for u in URLS:
    df,st=cone(u,10.6847,41.2692,600)
    if df is not None and len(df)>0:
        url_ok=u; log.append(f"SIMBAD CONTROL OK via {u}: M31 cone 600arcsec returned {len(df)} rows first={df.main_id.iloc[0]} otype={df.otype.iloc[0]} (2026-12-12)"); break
if url_ok is None: log.append("SIMBAD CONTROL FAILED: NOT CHECKED (2026-12-12)")
print("\n".join(log),flush=True)
rows=[]
cand_path=sys.argv[1] if len(sys.argv)>1 else OUT+"/candidates_raw.csv"
try: cand=pd.read_csv(cand_path)
except Exception as e: cand=pd.DataFrame(); log.append(f"candidates file unreadable: {e}")
if len(cand)==0:
    log.append("No raw bump candidates: catalogue checks at candidate loci NOT APPLICABLE (no candidates to check); positive control above only.")
else:
    uniq=cand.drop_duplicates(subset=["cell_id","idx"])
    for r in uniq.itertuples():
        if not (np.isfinite(r.ra) and np.isfinite(r.dec)):
            rows.append(dict(cell_id=r.cell_id,idx=r.idx,ra=r.ra,dec=r.dec,n_obj=-1,galaxy_like="NOT CHECKED (no ra/dec)",names="")); log.append(f"{r.cell_id} star{r.idx} NOT CHECKED no ra/dec"); continue
        if url_ok is None:
            rows.append(dict(cell_id=r.cell_id,idx=r.idx,ra=r.ra,dec=r.dec,n_obj=-1,galaxy_like="NOT CHECKED (SIMBAD control failed)",names="")); continue
        d,st=cone(url_ok,float(r.ra),float(r.dec),70); time.sleep(0.3)
        if d is None:
            rows.append(dict(cell_id=r.cell_id,idx=r.idx,ra=r.ra,dec=r.dec,n_obj=-1,galaxy_like=f"NOT CHECKED status={st}",names="")); log.append(f"{r.ra},{r.dec} NOT CHECKED {st}"); continue
        gal=d[d.otype.astype(str).str.match(r"G($|[^a-z])",case=False,na=False)]
        rows.append(dict(cell_id=r.cell_id,idx=r.idx,ra=r.ra,dec=r.dec,n_obj=len(d),galaxy_like=len(gal),names=" | ".join(f"{a}({b})" for a,b in zip(gal.main_id,gal.otype))[:400]))
        print(r.cell_id,r.idx,"n",len(d),"gal",len(gal),flush=True)
    # Skydex
    inp=OUT+"/skydex_input.csv"; uniq[["ra","dec"]].dropna().to_csv(inp,index=False)
    cp=subprocess.run([".venv/bin/python","code/skydex/match.py","--csv",inp,"--ra-col","ra","--dec-col","dec","--radius","70","--out",OUT+"/skydex_matches.csv"],capture_output=True,text=True)
    log.append("SKYDEX match.py stdout head: "+"\n".join(cp.stdout.splitlines()[:15]))
    if cp.returncode!=0: log.append(f"SKYDEX FAILED rc={cp.returncode} stderr={cp.stderr[:300]} NOT CHECKED")
pd.DataFrame(rows).to_csv(OUT+"/catalogue_matches.csv",index=False)
log.append("NED: not checked (no NED TAP path attempted in this script; recorded NOT CHECKED 2026-12-12)")
open(OUT+"/catalogue_checks_log.txt","w").write("\n".join(log)+"\n")
print("\n".join(log))
