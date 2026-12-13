import os, sys, time
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
sys.path.insert(0,"code/muse_miradeep")
import numpy as np, pandas as pd
from miralib import load, red_flags, evaluate, wild_cells, DV, OUT
os.makedirs(OUT,exist_ok=True)
lc=load()
samp=pd.read_csv(f"{DV}/sample.csv"); samp=red_flags(samp)
cov=pd.read_csv(f"{DV}/lc_coverage.csv")
searchable=set(cov.loc[cov.searchable==True,"rid"].astype(int))
samp["searchable"]=samp.rid.isin(searchable)
samp.to_csv(f"{OUT}/sample_red.csv",index=False)
print(f"frozen={len(samp)} searchable={int(samp.searchable.sum())} red_primary_all={int(samp.red_primary.sum())} red_primary_searchable={int((samp.red_primary&samp.searchable).sum())} red_very_searchable={int((samp.red_very&samp.searchable).sum())} red_broad_searchable={int((samp.red_broad&samp.searchable).sum())}",flush=True)
T=float(lc.mjd.max()-lc.mjd.min()); dfreq=1.0/(20*T); freq=np.arange(1/150.0,1/30.0+1e-12,dfreq)
print(f"T={T:.3f} df={dfreq:.6f} nfreq={len(freq)} Pgrid=[{1/freq.max():.1f},{1/freq.min():.1f}]",flush=True)
np.save(f"{OUT}/freq_grid.npy",freq)
sidx=samp.set_index("rid")
groups=dict(tuple(lc.groupby("rid",observed=True)))
rids=sorted(searchable)
# optional test
if len(sys.argv)>1 and sys.argv[1]=="test": rids=rids[:20]
rows=[]; t0=time.time()
for i,rid in enumerate(rids):
    g=groups[rid]; t,y,dy=g.mjd.values,g.y.values,g.dyt.values
    out,ls,tr=evaluate(t,y,dy,freq)
    wc=wild_cells(g)
    rows.append(dict(rid=int(rid),ra=float(sidx.loc[rid,"ra"]),dec=float(sidx.loc[rid,"dec"]),
        c87158=float(sidx.loc[rid,"c87158"]),c129158=float(sidx.loc[rid,"c129158"]),
        red_primary=bool(sidx.loc[rid,"red_primary"]),red_very=bool(sidx.loc[rid,"red_very"]),red_broad=bool(sidx.loc[rid,"red_broad"]),
        n=len(g),ndate=int(g.date.nunique()),wild_cells=wc,n_wild=len(wc.split(";")) if wc else 0,
        ncycles=T/out["P_best"],**out))
    if (i+1)%200==0: print(f"{i+1}/{len(rids)} elapsed={time.time()-t0:.0f}s pass={sum(r['screen_pass'] for r in rows)} redpass={sum(r['screen_pass'] and r['red_primary'] for r in rows)}",flush=True)
res=pd.DataFrame(rows)
fn=f"{OUT}/ls_test.csv" if (len(sys.argv)>1 and sys.argv[1]=="test") else f"{OUT}/search_all.csv"
res.to_csv(fn,index=False)
print(f"DONE n={len(res)} passes={int(res.screen_pass.sum())} ls={int(res.ls_pass.sum())} lin={int(res.lin_pass.sum())} quad={int(res.quad_pass.sum())}",flush=True)
print(f"red_primary n={int(res.red_primary.sum())} passes={int(res.loc[res.red_primary,'screen_pass'].sum())}",flush=True)
print(res.sort_values("screen_pass",ascending=False).head(20).to_string(index=False),flush=True)
print("TOP power red:"); print(res[res.red_primary].sort_values("power",ascending=False).head(10)[["rid","P_best","power","amp","fap_baluev","dchi2_lin","slope_span","screen_pass"]].to_string(index=False),flush=True)
print("TOP dchi2lin red:"); print(res[res.red_primary].sort_values("dchi2_lin",ascending=False).head(10)[["rid","P_best","power","amp","dchi2_lin","slope_span","slope_snr","screen_pass"]].to_string(index=False),flush=True)
