import os, sys, time
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
sys.path.insert(0,"code/muse_miradeep")
import numpy as np, pandas as pd
from miralib import load, evaluate, trend_stats, DV, OUT
lc=load(); freq=np.load(f"{OUT}/freq_grid.npy")
samp=pd.read_csv(f"{OUT}/sample_red.csv")
search=pd.read_csv(f"{OUT}/search_all.csv") if os.path.exists(f"{OUT}/search_all.csv") else None
groups=dict(tuple(lc.groupby("rid",observed=True)))
rng=np.random.default_rng(20261213)
def scramble_once(g):
    y=g.y.values.copy(); idx=np.arange(len(y))
    # within-filter permutation preserving filter assignment of times
    for f in np.unique(g.filt.values):
        m=g.filt.values==f; y[m]=rng.permutation(y[m])
    return y

rows=[]; t0=time.time()
red_rids=sorted(samp.loc[samp.red_primary&samp.searchable,"rid"].astype(int))
other_rids=sorted(set(search.rid.astype(int))-{int(x) for x in red_rids}) if search is not None else []
print(f"red={len(red_rids)} other={len(other_rids)}",flush=True)
for rid in red_rids:
    g=groups[rid]
    for s in range(20):
        out,ls,tr=evaluate(g.mjd.values,scramble_once(g),g.dyt.values,freq)
        rows.append(dict(kind="scramble_red",rid=int(rid),trial=s,P_best=out["P_best"],power=out["power"],amp=out["amp"],fap=out["fap_baluev"],dchi2_lin=out["dchi2_lin"],dchi2_quad=out["dchi2_quad"],slope_span=out["slope_span"],ls_pass=out["ls_pass"],lin_pass=out["lin_pass"],quad_pass=out["quad_pass"],screen_pass=out["screen_pass"]))
for rid in other_rids:
    g=groups[rid]
    for s in range(3):
        out,ls,tr=evaluate(g.mjd.values,scramble_once(g),g.dyt.values,freq)
        rows.append(dict(kind="scramble_other",rid=int(rid),trial=s,P_best=out["P_best"],power=out["power"],amp=out["amp"],fap=out["fap_baluev"],dchi2_lin=out["dchi2_lin"],dchi2_quad=out["dchi2_quad"],slope_span=out["slope_span"],ls_pass=out["ls_pass"],lin_pass=out["lin_pass"],quad_pass=out["quad_pass"],screen_pass=out["screen_pass"]))
    if rid%500==0: print(f"other scrambles rid={rid} elapsed={time.time()-t0:.0f}s rows={len(rows)} passes={sum(r['screen_pass'] for r in rows)}",flush=True)
scr=pd.DataFrame(rows); scr.to_csv(f"{OUT}/scrambles.csv",index=False)
print(f"SCRAMBLES done n={len(scr)} passes={int(scr.screen_pass.sum())} redpasses={int(scr[scr.kind=='scramble_red'].screen_pass.sum())} elapsed={time.time()-t0:.0f}s",flush=True)

# Injections into constant subset: chi2_const/dof using dy_tot <2 on real curves
const=[]
for rid in sorted(search.rid.astype(int)):
    g=groups[rid]; tr=trend_stats(g.mjd.values,g.y.values,g.dyt.values)
    if tr["chi_const"]/max(len(g)-1,1)<2.0: const.append(int(rid))
print(f"constant subset (dy_tot chi2/dof<2) n={len(const)}",flush=True)
rng2=np.random.default_rng(20261213)
# choose 150 seeded from const (stable order)
const_sorted=np.array(sorted(const)); rng2.shuffle(const_sorted); chosen=const_sorted[:150]
np.save(f"{OUT}/injection_rids.npy",chosen)
T=float(lc.mjd.max()-lc.mjd.min()); tmin=float(lc.mjd.min())
inj=[]
def run_inj(rid,kind,P,A,phase,yinj):
    g=groups[rid]; out,ls,tr=evaluate(g.mjd.values,yinj,g.dyt.values,freq)
    precise=int(abs(out["P_best"]-P)/P<=0.20) if P else np.nan
    inj.append(dict(rid=int(rid),kind=kind,P_inj=P,A_inj=A,phase=phase,P_best=out["P_best"],power=out["power"],amp=out["amp"],dchi2_lin=out["dchi2_lin"],slope_span=out["slope_span"],quad_range=out["quad_range"],ls_pass=out["ls_pass"],lin_pass=out["lin_pass"],quad_pass=out["quad_pass"],screen_pass=out["screen_pass"],period_precise20=precise))
for rid in chosen:
    g=groups[rid]; t=g.mjd.values; y0=g.y.values
    for P in [35.,50.,80.,120.]:
        for A in [0.10,0.20,0.40]:
            ph=rng2.uniform(0,2*np.pi); yinj=y0+A*np.sin(2*np.pi*(t-tmin)/P+ph); run_inj(int(rid),"sine",P,A,ph,yinj)
    for D in [0.2,0.4,0.8]:
        sgn=1 if rng2.uniform()<0.5 else -1; yinj=y0+sgn*D*((t-tmin)/T-0.5); run_inj(int(rid),"linear",np.nan,sgn*D,np.nan,yinj)
    # quadratic arc: range 0.4, peak mid
    x=(t-tmin)/T; yinj=y0+0.4*(1-(2*x-1)**2)-0.4/3; run_inj(int(rid),"quad_arc",np.nan,0.4,np.nan,yinj)
    if len(inj)%500==0: print(f"inj {len(inj)} elapsed={time.time()-t0:.0f}s",flush=True)
injdf=pd.DataFrame(inj); injdf.to_csv(f"{OUT}/injections.csv",index=False)
print(injdf.groupby(["kind","P_inj","A_inj"]).screen_pass.agg(["mean","count"]).to_string(),flush=True)
print(f"DONE02 elapsed={time.time()-t0:.0f}s scrambles={len(scr)} ({int(scr.screen_pass.sum())} pass) injections={len(injdf)}",flush=True)
