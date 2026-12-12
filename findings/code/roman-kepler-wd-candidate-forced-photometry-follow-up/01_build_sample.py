"""Frozen sample build (RULES sec.1) BEFORE any L2 read. Read-only wdvar inputs."""
import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import numpy as np, pandas as pd
ROOT="."; OUT="work/muse_wdforced/results"; os.makedirs(OUT,exist_ok=True)
UNRES=["kep_Roman J192059.92+511523.9","kep_Roman J192245.93+504553.4","kep_Roman J193346.32+411037.1"]
NEG=["kep_Roman J185701.25+455614.0","kep_Roman J185834.14+460552.2","kep_Roman J192540.53+415105.1","kep_Roman J192734.48+411755.2"]
tg=pd.read_csv("work/muse_wdvar/results/targets.csv").set_index("target_id")
lc=pd.read_parquet("work/muse_wdvar/results/lightcurves_corr.parquet")
med7={t: float(lc[lc.target_id==t].flux.median()) for t in UNRES+NEG}
lo,hi=min(med7.values())/2.5, max(med7.values())*2.5
ctl=lc[lc.tier=="CTL_KEP"].copy()
cnt=ctl.groupby(["target_id","visit"]).size().reset_index(name="n")
testable=set(cnt[cnt.n>=2].target_id)
medc=ctl.groupby("target_id").flux.median()
pool=sorted(t for t in testable if lo<=medc[t]<=hi)
print(f"7 passer median fluxes min={min(med7.values()):.0f} max={max(med7.values()):.0f} factor2.5 range [{lo:.0f},{hi:.0f}]")
print(f"disc pool (testable + flux range) = {len(pool)}")
rng=np.random.default_rng(20261212)
g=cnt.pivot(index="target_id",columns="visit",values="n").reindex(columns=[0,1]).fillna(0)
poolA=sorted(t for t in pool if g.loc[t].get(0,0)>=2)
poolB=sorted(t for t in pool if g.loc[t].get(0,0)<2 and g.loc[t].get(1,0)>=2)
print(f"stratum A (visit0>=2) pool={len(poolA)}; stratum B (visit0<2,visit1>=2) pool={len(poolB)}")
drawn=[str(x) for x in rng.choice(np.array(poolA), size=12, replace=False)]+[str(x) for x in rng.choice(np.array(poolB), size=12, replace=False)]
rows=[]
for i,tid in enumerate(drawn):
    rows.append(dict(draw_index=i,target_id=tid,ra=float(tg.loc[tid,"ra"]),dec=float(tg.loc[tid,"dec"]),
                     name=str(tg.loc[tid,"name"]),median_cat_flux=float(medc[tid])))
disc=pd.DataFrame(rows); disc.to_csv(f"{OUT}/disc_controls_frozen.csv",index=False)
print(disc.to_string())
def role(tid):
    return "unresolved" if tid in UNRES else "negctl" if tid in NEG else "disc"
sample_ids=UNRES+NEG+drawn
srows=[]
for tid in sample_ids:
    g=lc[lc.target_id==tid].sort_values("mjd")
    for _,r in g.iterrows():
        srows.append(dict(target_id=tid,role=role(tid),name=str(tg.loc[tid,"name"]),
                          ra=float(tg.loc[tid,"ra"]),dec=float(tg.loc[tid,"dec"]),
                          visit=int(r.visit),exp=str(r.exp),det_cat=int(r.det),filt=str(r.filt),
                          mjd=float(r.mjd),cat_flux=float(r.flux_c),cat_err=float(r.err_c)))
samp=pd.DataFrame(srows); samp.to_csv(f"{OUT}/sample_exposures.csv",index=False)
print(samp.groupby(["role","target_id","visit"]).size().to_string())
print(f"sample rows={len(samp)} unique exp-det={samp.groupby([chr(101)+chr(120)+chr(112),chr(100)+chr(101)+chr(116)+chr(95)+chr(99)+chr(97)+chr(116)]).ngroups}")
with open(f"{OUT}/build_log.txt","w") as f:
    f.write(f"pool={len(pool)} range=[{lo:.0f},{hi:.0f}]\n"); f.write(disc.to_string()+"\n"); f.write(samp.groupby(["role","visit"]).size().to_string()+"\n")
print("DONE01")
