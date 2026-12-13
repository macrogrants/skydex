import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
SEED=20261212; rng=np.random.default_rng(SEED)
BINS=[(30,60),(60,120),(120,240),(240,480),(480,900)]
CL=pd.read_csv("work/muse_clusterLF/results/clusters_final.csv",dtype={"prog":str})
CL["cid"]=CL.cluster_id.astype(str)
def load_sources(prog):
    return pd.read_parquet(f"work/muse_clustershear/results/sources_{prog}.parquet")
def eligible(S,c1c,point=False,ndet_min=1):
    m=(S.m158.values>=20.0)&(S.m158.values<=24.0)&np.isfinite(S.C1.values)&(np.abs(S.C1.values-c1c)>0.45)&(S.n_det.values>=ndet_min)&(S.eabs_c.values<0.9)
    if point:
        m&=S.frac_ext.values<0.5
    else:
        m&=(S.frac_ext.values>=0.5)&(S.semi_med.values>=0.20)&(S.nn_med.values>=1.0)
    return S[m].copy().reset_index(drop=True)
def et_ex(S,ra0,dec0,e1col="e1c",e2col="e2c"):
    dx=(S.ra.values-ra0)*np.cos(np.deg2rad(dec0))*3600.0; dy=(S.dec.values-dec0)*3600.0
    r=np.hypot(dx,dy); phi=np.arctan2(dy,dx)
    e=S[e1col].values+1j*S[e2col].values
    rot=e*np.exp(-2j*phi)
    return r,-rot.real.copy(),-rot.imag.copy()
def profile(r,et,ex,label,extra=None):
    rows=[]
    for lo,hi in BINS:
        m=(r>=lo)&(r<hi); n=int(m.sum())
        if n==0:
            rows.append(dict(label=label,rlo=lo,rhi=hi,n=0,et=np.nan,et_boot=np.nan,et_an=np.nan,ex=np.nan,ex_boot=np.nan))
            continue
        v=et[m]; w=ex[m]
        idx=rng.integers(0,n,size=(1000,n))
        bt=v[idx].mean(axis=1); bx=w[idx].mean(axis=1)
        rows.append(dict(label=label,rlo=lo,rhi=hi,n=n,et=float(v.mean()),et_boot=float(bt.std()),et_an=float(v.std(ddof=1)/np.sqrt(n)) if n>1 else np.nan,
                         ex=float(w.mean()),ex_boot=float(bx.std())))
    return rows
all_src={}; per_rows=[]; pooled_rows=[]; diag_rows=[]; rand_rows=[]; plant_rows=[]; summ_rows=[]
for prog in ["1049","1061","1062","1084"]:
    S=load_sources(prog); all_src[prog]=S
    g=CL[CL.prog.astype(str)==prog]
    # pooled nearest-cluster assignment within prog
    pool_list=[]
    for _,c in g.iterrows():
        E=eligible(S,float(c.C1c))
        r,et,ex=et_ex(E,float(c.ra_used),float(c.dec_used))
        # also record distance to this centre for nearest assignment
        E2=E.copy(); E2["r_c"]=r; E2["et_c"]=et; E2["ex_c"]=ex; E2["cid"]=c.cid; E2["C1c"]=float(c.C1c)
        pool_list.append(E2)
        prow=profile(r,et,ex,f"{prog}:{c.cid}")
        for x in prow: x.update(dict(prog=prog,cid=c.cid,kind="per_cluster")); per_rows.append(x)
        # combined 60-480
        m=(r>=60)&(r<480)
        summ_rows.append(dict(prog=prog,cid=c.cid,kind="per_cluster",n_60_480=int(m.sum()),
            et_60_480=float(et[m].mean()) if m.sum() else np.nan,
            et_err=float(et[m].std(ddof=1)/np.sqrt(m.sum())) if m.sum()>1 else np.nan,
            ex_60_480=float(ex[m].mean()) if m.sum() else np.nan,
            n_total=len(E)))
        # diagnostics: point sources + uncorrected
        P=eligible(S,float(c.C1c),point=True)
        rp,etp,exp_=et_ex(P,float(c.ra_used),float(c.dec_used))
        for x in profile(rp,etp,exp_,f"{prog}:{c.cid}:point"): x.update(dict(prog=prog,cid=c.cid,kind="point_diag")); diag_rows.append(x)
        ru,etu,exu=et_ex(E,float(c.ra_used),float(c.dec_used),"e1u","e2u")
        for x in profile(ru,etu,exu,f"{prog}:{c.cid}:uncorr"): x.update(dict(prog=prog,cid=c.cid,kind="uncorr_diag")); diag_rows.append(x)
        # azimuth-scramble control (Amendment A1): frozen >1200arcsec random centres are
        # infeasible because slim shapes exist only within 1100arcsec of real centres
        # (verified: 0 eligible 1062 sources beyond 1200arcsec). Keep r and e, randomise phi.
        base=eligible(S,float(c.C1c))
        if len(base)>=100:
            rb,etb,exb=et_ex(base,float(c.ra_used),float(c.dec_used))
            eb=base.e1c.values+1j*base.e2c.values
            for k in range(20):
                phir=rng.uniform(0,2*np.pi,size=len(base))
                rot=eb*np.exp(-2j*phir)
                for x in profile(rb,-rot.real.copy(),-rot.imag.copy(),f"{prog}:{c.cid}:azscr{k}"): x.update(dict(prog=prog,cid=c.cid,kind="random",rid=k)); rand_rows.append(x)
    # pooled: nearest centre by geometry first, then that centre colour cut (RULES)
    if pool_list:
        PALL=pd.concat(pool_list,ignore_index=True)
        # recompute nearest centre geometrically for every pooled-eligible row union
        Sfull=all_src[prog]
        # distance matrix to centres in prog
        d2=np.full((len(Sfull),len(g)),np.inf)
        for j,(_,c) in enumerate(g.iterrows()):
            d2[:,j]=np.hypot((Sfull.ra.values-float(c.ra_used))*np.cos(np.deg2rad(float(c.dec_used))),Sfull.dec.values-float(c.dec_used))*3600
        near_idx=np.argmin(d2,axis=1); Sfull=Sfull.copy(); Sfull["near_j"]=near_idx
        rows=[]
        for j,(_,c) in enumerate(g.iterrows()):
            sub=Sfull[Sfull.near_j==j]
            E=eligible(sub,float(c.C1c))
            if len(E)==0: continue
            r,et,ex=et_ex(E,float(c.ra_used),float(c.dec_used))
            E2=E.copy(); E2["r_c"]=r; E2["et_c"]=et; E2["ex_c"]=ex; E2["cid"]=c.cid; E2["C1c"]=float(c.C1c); E2["prog"]=str(prog); rows.append(E2)
        PALL=pd.concat(rows,ignore_index=True) if rows else PALL.iloc[0:0]
        # recompute against assigned centre exactly (r_c already that centre)
        pooled_rows.append(PALL)
        m60=(PALL.r_c.values>=60)&(PALL.r_c.values<480)
        summ_rows.append(dict(prog=prog,cid="POOLED_"+prog,kind="pooled",n_60_480=int(m60.sum()),
            et_60_480=float(PALL.et_c.values[m60].mean()) if m60.sum() else np.nan,
            et_err=float(PALL.et_c.values[m60].std(ddof=1)/np.sqrt(m60.sum())) if m60.sum()>1 else np.nan,
            ex_60_480=float(PALL.ex_c.values[m60].mean()) if m60.sum() else np.nan,n_total=len(PALL)))
# pooled profiles (all progs combined) from pooled_rows
POOL=pd.concat(pooled_rows,ignore_index=True) if pooled_rows else pd.DataFrame()
POOL.to_parquet("work/muse_clustershear/results/pooled_sources.parquet",index=False)
prow=[]
for x in profile(POOL.r_c.values,POOL.et_c.values,POOL.ex_c.values,"POOLED_ALL"): x.update(dict(kind="pooled_all")); prow.append(x)
for prog in ["1049","1061","1062","1084"]:
    sub=POOL[POOL.prog.astype(str)==prog] if len(POOL) else POOL
    if len(sub):
        for x in profile(sub.r_c.values,sub.et_c.values,sub.ex_c.values,f"POOLED_{prog}"): x.update(dict(kind="pooled_prog",prog=prog)); prow.append(x)
# planted recovery on pooled set: delta_e = g(r)*(-exp(-2i phi)); in et terms planted et = g(r)
# recompute phi for assigned centre per row
def planted_et(P):
    et=np.zeros(len(P))
    return et
# plant at e level: need phi per row from its centre
dx=np.zeros(len(POOL)); dy=np.zeros(len(POOL))
cmap={c.cid:(float(c.ra_used),float(c.dec_used)) for _,c in CL.iterrows()}
for i,row in enumerate(POOL.itertuples()):
    ra0,dec0=cmap[row.cid]; dx[i]=(row.ra-ra0)*np.cos(np.deg2rad(dec0))*3600; dy[i]=(row.dec-dec0)*3600
phi=np.arctan2(dy,dx); rr=np.hypot(dx,dy)
gplant=np.clip(0.03*(100.0/np.maximum(rr,1.0)),None,0.10)
e=POOL.e1c.values+1j*POOL.e2c.values
e_plant=e+gplant*(-np.exp(2j*phi))
rot=e_plant*np.exp(-2j*phi); et_plant=-rot.real; ex_plant=-rot.imag
for x in profile(rr,et_plant,ex_plant,"PLANTED"): x.update(dict(kind="planted")); plant_rows.append(x)
for x in profile(rr,gplant,np.zeros_like(gplant),"PLANTED_TRUTH"): x.update(dict(kind="planted_truth")); plant_rows.append(x)
pd.DataFrame(per_rows).to_csv("work/muse_clustershear/results/per_cluster_profiles.csv",index=False)
pd.DataFrame(prow).to_csv("work/muse_clustershear/results/pooled_profiles.csv",index=False)
pd.DataFrame(diag_rows).to_csv("work/muse_clustershear/results/diagnostics_profiles.csv",index=False)
pd.DataFrame(rand_rows).to_csv("work/muse_clustershear/results/random_profiles.csv",index=False)
pd.DataFrame(plant_rows).to_csv("work/muse_clustershear/results/planted_profiles.csv",index=False)
pd.DataFrame(summ_rows).to_csv("work/muse_clustershear/results/cluster_summary.csv",index=False)
# random pooled summary: mean over centres per prog-cluster-bin
R=pd.DataFrame(rand_rows)
if len(R):
    Rg=R.groupby(["prog","cid","rlo","rhi"]).agg(ncent=("label","nunique"),et_mean=("et","mean"),et_std=("et","std"),ex_mean=("ex","mean")).reset_index()
    Rg.to_csv("work/muse_clustershear/results/random_summary.csv",index=False)
# sensitivity ndets in pooled
sens=[]
for nd in [1,2,3]:
    m=POOL.n_det.values>=nd
    mm=m&(POOL.r_c.values>=60)&(POOL.r_c.values<480)
    sens.append(dict(ndet_min=nd,n=int(m.sum()),n_60_480=int(mm.sum()),et_60_480=float(POOL.et_c.values[mm].mean()) if mm.sum()>1 else np.nan,
        et_err=float(POOL.et_c.values[mm].std(ddof=1)/np.sqrt(mm.sum())) if mm.sum()>1 else np.nan))
pd.DataFrame(sens).to_csv("work/muse_clustershear/results/ndet_sensitivity.csv",index=False)
# Abell secondary (parent centre) profile
S1061=all_src.get("1061")
if S1061 is not None and len(S1061):
    E=eligible(S1061,1.5)
    r,et,ex=et_ex(E,52.7347,-52.472)
    rows=profile(r,et,ex,"Abell3128_PARENTSEC")
    pd.DataFrame(rows).to_csv("work/muse_clustershear/results/abell_parent_secondary.csv",index=False)
# amplitude fit pooled_all: et = A*(r/100)^-1 weighted by bin errors (bins with n>0)
PP=pd.DataFrame(prow); PP=PP[(PP.kind=="pooled_all")&(PP.n>0)]
rmid=np.sqrt(PP.rlo.values*PP.rhi.values); model=1.0/(rmid/100.0); w=1.0/PP.et_boot.values**2
A=float(np.sum(w*model*PP.et.values)/np.sum(w*model*model)); Aerr=float(1/np.sqrt(np.sum(w*model*model)))
# combined 60-480 pooled significance
m=(POOL.r_c.values>=60)&(POOL.r_c.values<480)
comb=dict(A=A,A_err=Aerr,A95_upper=float(A+1.645*Aerr),et_60_480=float(POOL.et_c.values[m].mean()),et_60_480_err_an=float(POOL.et_c.values[m].std(ddof=1)/np.sqrt(m.sum())),
          ex_60_480=float(POOL.ex_c.values[m].mean()),n_pooled=len(POOL),n_60_480=int(m.sum()))
# bootstrap combined
idx=rng.integers(0,int(m.sum()),size=(1000,int(m.sum()))); v=POOL.et_c.values[m]
comb["et_60_480_boot"]=float(v[idx].mean(axis=1).std())
pd.DataFrame([comb]).to_csv("work/muse_clustershear/results/pooled_summary.csv",index=False)
print(comb)
print(pd.DataFrame(prow).to_string())
