import os, sys, time
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
sys.path.insert(0,"code/muse_ceph")
import numpy as np, pandas as pd
from cephlib import load, tier_flags, evaluate, wild_cells, DV, OUT
os.makedirs(OUT,exist_ok=True)
lc=load()
samp=pd.read_csv(f"{DV}/sample.csv"); samp=tier_flags(samp)
cov=pd.read_csv(f"{DV}/lc_coverage.csv")
searchable=set(cov.loc[cov.searchable==True,"rid"].astype(int))
samp["searchable"]=samp.rid.isin(searchable)
samp.to_csv(f"{OUT}/sample_tiers.csv",index=False)
def cnt(m): return int((m&samp.searchable).sum())
print(f"frozen={len(samp)} searchable={int(samp.searchable.sum())} tier1={cnt(samp.tier1_primary)} tier2only={cnt(samp.tier2_broad&~samp.tier1_primary)} outside={cnt(~samp.tier2_broad)}",flush=True)
for lo,hi,nm in [(17,19,"bright17-19"),(19,20.5,"mid19-20.5"),(20.5,22.01,"faint20.5-22")]:
    m=(samp.mag_f158>=lo)&(samp.mag_f158<hi)
    print(f"mag {nm}: all={cnt(m)} tier1={cnt(m&samp.tier1_primary)}",flush=True)
T=float(lc.mjd.max()-lc.mjd.min()); dfreq=1.0/(10*T); freq=np.arange(0.02,1.0+1e-12,dfreq)
print(f"T={T:.3f} df={dfreq:.6f} nfreq={len(freq)} Pgrid=[{1/freq.max():.2f},{1/freq.min():.2f}]",flush=True)
np.save(f"{OUT}/freq_grid.npy",freq)
# deepvar sine best per rid (diagnostic implied dchi2 computed after search from power*chi_const)
dv=pd.read_csv(f"{DV}/ls_all.csv").set_index("rid")
sidx=samp.set_index("rid")
groups=dict(tuple(lc.groupby("rid",observed=True)))
rids=sorted(searchable)
if len(sys.argv)>1 and sys.argv[1]=="test": rids=rids[:20]
rows=[]; t0=time.time()
for i,rid in enumerate(rids):
    g=groups[rid]; t,y,dy=g.mjd.values,g.y.values,g.dyt.values
    o=evaluate(t,y,dy,freq,t0=float(t.min()))
    wc=wild_cells(g)
    dvp=float(dv.loc[rid,"power"]) if rid in dv.index else np.nan
    rows.append(dict(rid=int(rid),ra=float(sidx.loc[rid,"ra"]),dec=float(sidx.loc[rid,"dec"]),
        c87158=float(sidx.loc[rid,"c87158"]),c129158=float(sidx.loc[rid,"c129158"]),mag_f158=float(sidx.loc[rid,"mag_f158"]),
        tier1=bool(sidx.loc[rid,"tier1_primary"]),tier2=bool(sidx.loc[rid,"tier2_broad"]),
        n=len(g),ndate=int(g.date.nunique()),wild_cells=wc,n_wild=len(wc.split(";")) if wc else 0,
        deepvar_sine_power=dvp,deepvar_sine_dchi2=float(dvp*o["chi_const"]) if np.isfinite(dvp) else np.nan,**o))
    if (i+1)%200==0: print(f"{i+1}/{len(rids)} elapsed={time.time()-t0:.0f}s pass={sum(r['screen_pass'] for r in rows)} tier1pass={sum(r['screen_pass'] and r['tier1'] for r in rows)}",flush=True)
res=pd.DataFrame(rows)
fn=f"{OUT}/search_test.csv" if (len(sys.argv)>1 and sys.argv[1]=="test") else f"{OUT}/search_all.csv"
res.to_csv(fn,index=False)
print(f"DONE n={len(res)} passes={int(res.screen_pass.sum())} tier1passes={int(res.loc[res.tier1,'screen_pass'].sum())} tier1n={int(res.tier1.sum())}",flush=True)
print("TOP dchi2 tier1:"); print(res[res.tier1].sort_values("dchi2_tmpl",ascending=False).head(12)[["rid","P_best","r_best","A_ptp","template_snr","template_power","dchi2_tmpl","dchi2_sine_sameP","sine_ratio","phase_cov","screen_pass"]].to_string(index=False),flush=True)
print("TOP A_ptp tier1 (A>=0.2):"); print(res[res.tier1&(res.A_ptp>=0.2)].sort_values("A_ptp",ascending=False).head(12)[["rid","P_best","r_best","A_ptp","template_snr","template_power","dchi2_tmpl","sine_ratio","phase_cov","screen_pass"]].to_string(index=False),flush=True)
