import os, sys, time
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
sys.path.insert(0,"code/muse_ceph")
import numpy as np, pandas as pd
from cephlib import load, evaluate, tmpl_s, OUT
lc=load(); freq=np.load(f"{OUT}/freq_grid.npy")
res=pd.read_csv(f"{OUT}/search_all.csv")
groups=dict(tuple(lc.groupby("rid",observed=True)))
rng=np.random.default_rng(20261213)
def scramble_once(g):
    y=g.y.values.copy()
    for f in np.unique(g.filt.values):
        m=g.filt.values==f; y[m]=rng.permutation(y[m])
    return y
rows=[]; t0=time.time()
tier1=sorted(res.loc[res.tier1,"rid"].astype(int)); other=sorted(set(res.rid.astype(int))-{int(x) for x in tier1})
print(f"tier1={len(tier1)} other={len(other)}",flush=True)
for rid in tier1:
    g=groups[rid]
    for s in range(3):
        o=evaluate(g.mjd.values,scramble_once(g),g.dyt.values,freq,t0=float(g.mjd.min()))
        rows.append(dict(kind="scramble_tier1",rid=int(rid),trial=s,**o))
    if len(rows)%300==0: print(f"tier1 scrambles rows={len(rows)} elapsed={time.time()-t0:.0f}s passes={sum(r['screen_pass'] for r in rows)}",flush=True)
for rid in other:
    g=groups[rid]
    o=evaluate(g.mjd.values,scramble_once(g),g.dyt.values,freq,t0=float(g.mjd.min()))
    rows.append(dict(kind="scramble_other",rid=int(rid),trial=0,**o))
scr=pd.DataFrame(rows); scr.to_csv(f"{OUT}/scrambles.csv",index=False)
print(f"SCRAMBLES done n={len(scr)} passes={int(scr.screen_pass.sum())} tier1passes={int(scr.loc[scr.kind=='scramble_tier1','screen_pass'].sum())} elapsed={time.time()-t0:.0f}s",flush=True)

# Injections: constant subset chi_const/dof<2 (dy_tot), seeded 100
const=res.loc[res.chi_const/(res.n-1)<2.0,"rid"].astype(int).values
print(f"constant subset n={len(const)}",flush=True)
const_sorted=np.array(sorted(const)); rng2=np.random.default_rng(20261213); rng2.shuffle(const_sorted); chosen=const_sorted[:100]
np.save(f"{OUT}/injection_rids.npy",chosen)
inj=[]
def run_inj(rid,r_true,P,A,phi,yinj,t0):
    g=groups[rid]; o=evaluate(g.mjd.values,yinj,g.dyt.values,freq,t0=t0)
    precise=int(abs(o["P_best"]-P)/P<=0.03); rmatch=int(abs(o["r_best"]-r_true)<1e-9)
    inj.append(dict(rid=int(rid),r_true=r_true,P_inj=P,A_inj=A,phi_true=phi,period_precise3=precise,r_match=rmatch,tier1=bool(res.loc[res.rid==rid,"tier1"].iloc[0]),**o))
for rid in chosen:
    g=groups[rid]; t=g.mjd.values; y0=g.y.values; t0=float(t.min())
    for r_true in (0.15,0.30):
        for P in (1.7,3.5,9.0,25.0,45.0):
            for A in (0.20,0.30,0.50):
                phi=float(rng2.uniform(0,1)); yinj=y0+A*tmpl_s((t-t0)/P+phi,r_true)
                run_inj(int(rid),r_true,P,A,phi,yinj,t0)
    for P in (1.7,3.5,9.0,25.0,45.0):
        for A in (0.20,0.30,0.50):
            phi=float(rng2.uniform(0,1)); yinj=y0+A*tmpl_s((t-t0)/P+phi,0.22)
            run_inj(int(rid),0.22,P,A,phi,yinj,t0)
    if len(inj)%450==0: print(f"inj rows={len(inj)} elapsed={time.time()-t0:.0f}s",flush=True)
injdf=pd.DataFrame(inj); injdf.to_csv(f"{OUT}/injections.csv",index=False)
print(injdf.groupby(["r_true","P_inj","A_inj"]).agg(pass_rate=("screen_pass","mean"),precise=("period_precise3","mean"),rmatch=("r_match","mean"),n=("screen_pass","size")).round(3).to_string(),flush=True)
print(f"DONE02 elapsed={time.time()-t0:.0f}s scrambles={len(scr)} injections={len(injdf)}",flush=True)
