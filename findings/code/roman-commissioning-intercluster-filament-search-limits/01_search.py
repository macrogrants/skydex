import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd, json
from scipy.spatial import cKDTree
SEED=20261212
PAIRS=[
 dict(prog=1049,a="1049_[KLI2012]_1340",b="1049_[KLI2012]_9"),
 dict(prog=1049,a="1049_[KLI2012]_9",b="1049_HIROCS_J100103.2+024546"),
 dict(prog=1049,a="1049_[KLI2012]_935",b="1049_[KLI2012]_176"),
 dict(prog=1084,a="1084_[SPD2011]_11001",b="1084_NSC_J173609+723758"),
]
cent=pd.read_csv("work/muse_icl/results/cluster_final.csv",usecols=["prog","cid","ra","dec"])
cmap={(int(r.prog),r.cid):(float(r.ra),float(r.dec)) for r in cent.itertuples()}

def measure(P, keep, O, u, L, tree, masked):
    # P: Nx2 xy arcsec; keep: bool array (mask applied if masked else all-true handled outside)
    perp=np.array([-u[1],u[0]])
    rel=P-O
    s=rel@u + L/2.0
    t=rel@perp
    f=s/L
    idx=np.where(keep)[0]
    def cnt(f0,f1,t0,t1,maskkeep):
        m=maskkeep & (f>=f0)&(f<=f1)&(t>=t0)&(t<=t1)
        return int(m.sum())
    # coverage (uses full source tree, geometry only)
    def cov(f0,f1,t0,t1):
        xs=np.arange(f0*L, f1*L+1, 30.0); ts=np.arange(t0, t1+1, 30.0)
        if len(xs)==0 or len(ts)==0: return 0.0
        pts=[]
        for ss in xs:
            for tt in ts:
                pts.append(O+(ss-L/2.0)*u+tt*perp)
        pts=np.array(pts)
        d,_=tree.query(pts,k=1)
        return float((d<45).mean())
    covb=cov(0.30,0.70,-60,60); covp=cov(0.30,0.70,210,330); covm=cov(0.30,0.70,-330,-210)
    valid = covb>=0.75 and covp>=0.75 and covm>=0.75
    Nb=cnt(0.30,0.70,-60,60,keep); Np=cnt(0.30,0.70,210,330,keep); Nm=cnt(0.30,0.70,-330,-210,keep)
    if covb>0 and covp>0 and covm>0:
        Ns=Nb/covb; mu=0.5*(Np/covp+Nm/covm)
    else:
        Ns=float(Nb); mu=0.5*(Np+Nm)
    exc=Ns-mu; S=exc/np.sqrt(mu) if mu>0 else 0.0
    sig=np.sqrt(max(Ns,0)+mu/2.0)
    # halves
    halves=[]
    for (f0,f1) in [(0.30,0.50),(0.50,0.70)]:
        nb=cnt(f0,f1,-60,60,keep); np_=cnt(f0,f1,210,330,keep); nm=cnt(f0,f1,-330,-210,keep)
        halves.append(nb-0.5*(np_+nm))
    prof=[]
    edges=[0.30,0.38,0.46,0.54,0.62,0.70]
    for i in range(5):
        nb=cnt(edges[i],edges[i+1],-60,60,keep); np_=cnt(edges[i],edges[i+1],210,330,keep); nm=cnt(edges[i],edges[i+1],-330,-210,keep)
        prof.append((nb,0.5*(np_+nm)))
    return dict(Nb=Nb,Np=Np,Nm=Nm,Ns=Ns,mu=mu,excess=exc,S=S,sigma_excess=sig,covb=covb,covp=covp,covm=covm,valid=bool(valid),half1=halves[0],half2=halves[1],prof=prof)

real_rows=[]; ctrl_rows=[]; prof_rows=[]
rng_global=np.random.default_rng(SEED)
for pi,pair in enumerate(PAIRS):
    prog=pair["prog"]; raA,decA=cmap[(prog,pair["a"])]; raB,decB=cmap[(prog,pair["b"])]
    ramid=0.5*(raA+raB); decmid=0.5*(decA+decB); cosd=np.cos(np.radians(decmid))
    A=np.array([(raA-ramid)*cosd*3600,(decA-decmid)*3600]); B=np.array([(raB-ramid)*cosd*3600,(decB-decmid)*3600])
    L=float(np.hypot(*(B-A))); u=(B-A)/L; O=np.array([0.0,0.0])
    df=pd.read_parquet(f"work/muse_clusters/cat/sample2_{prog}.parquet",columns=["ra","dec","m158"])
    P=np.column_stack([(df.ra.values-ramid)*cosd*3600,(df.dec.values-decmid)*3600])
    tree=cKDTree(P)
    # bright halo mask
    bright=np.where(df.m158.values<17.5)[0]
    halo=np.zeros(len(P),dtype=bool)
    if len(bright):
        bt=cKDTree(P[bright])
        d,ii=bt.query(P,k=1)
        # distance to nearest bright distinct from itself: if source is bright, its own dist=0 at itself; query k=2 for bright sources handled approx: use d and bright-index identity
        bidx=ii
        own=np.zeros(len(P),dtype=bool); own[bright]=True
        # second nearest for bright sources
        if own.any():
            d2,_=bt.query(P[own],k=2); d[own]=d2[:,1]
        halo=d<20.0
    dA=np.hypot(P[:,0]-A[0],P[:,1]-A[1]); dB=np.hypot(P[:,0]-B[0],P[:,1]-B[1])
    keep_masked=(dA>180)&(dB>180)&(~halo)
    keep_all=np.ones(len(P),dtype=bool)
    print(f"pair {pi+1} {pair} sep={L:.1f} n={len(P)} masked_keep={keep_masked.sum()}",flush=True)
    r_mask=measure(P,keep_masked,O,u,L,tree,True)
    r_all=measure(P,keep_all,O,u,L,tree,False)
    # controls masked
    ctrls=[]
    base_ang=np.arctan2(u[1],u[0])
    for k,deg in enumerate(range(10,180,10)):
        ang=base_ang+np.radians(deg); uu=np.array([np.cos(ang),np.sin(ang)])
        m=measure(P,keep_masked,O,uu,L,tree,True); m.update(kind=f"rot{deg}"); ctrls.append(m)
    perp=np.array([-u[1],u[0]])
    for off in [-540,-360,360,540]:
        m=measure(P,keep_masked,O+off*perp,u,L,tree,True); m.update(kind=f"shift{off:+d}"); ctrls.append(m)
    valid_ct=[c for c in ctrls if c["valid"]]
    p_emp=(1+sum(1 for c in valid_ct if c["S"]>=r_mask["S"]))/(1+len(valid_ct)) if valid_ct else np.nan
    is_pass=bool(r_mask["valid"] and r_mask["S"]>=5 and r_mask["excess"]>=20 and p_emp<=0.05 and r_mask["half1"]>0 and r_mask["half2"]>0)
    pid=f"P{pi+1}_{prog}"
    real_rows.append(dict(pair_id=pid,prog=prog,a=pair["a"],b=pair["b"],sep=L,ra_mid=ramid,dec_mid=decmid,
        Nb=r_mask["Nb"],Np=r_mask["Np"],Nm=r_mask["Nm"],mu=r_mask["mu"],excess=r_mask["excess"],S=r_mask["S"],sigma_excess=r_mask["sigma_excess"],
        excess95=r_mask["excess"]+1.64*r_mask["sigma_excess"],covb=r_mask["covb"],covp=r_mask["covp"],covm=r_mask["covm"],valid=r_mask["valid"],
        half1=r_mask["half1"],half2=r_mask["half2"],Nb_unmasked=r_all["Nb"],mu_unmasked=r_all["mu"],excess_unmasked=r_all["excess"],S_unmasked=r_all["S"],
        nctrl_valid=len(valid_ct),p_emp=p_emp,ctrl_S_max=max([c["S"] for c in valid_ct],default=np.nan),ctrl_S_med=float(np.median([c["S"] for c in valid_ct])) if valid_ct else np.nan,PASS=is_pass))
    for c in ctrls:
        ctrl_rows.append(dict(pair_id=pid,prog=prog,kind=c["kind"],Nb=c["Nb"],mu=c["mu"],excess=c["excess"],S=c["S"],covb=c["covb"],valid=c["valid"]))
    for i,(nb,mu_) in enumerate(r_mask["prof"]):
        prof_rows.append(dict(pair_id=pid,prog=prog,bin=i,f0=[0.30,0.38,0.46,0.54,0.62][i],Nb=nb,mu_side=mu_,excess=nb-mu_))
    # also save arrays for injection step via npz in work (small per pair? P 658k x2 ok temp, delete after by script 02 reuse; instead recompute there)
    np.savez(f"work/muse_filaments/work_pair{pi+1}.npz",P=P,keep_masked=keep_masked,A=A,B=B,L=L,O=O)
    print(real_rows[-1],flush=True)

pd.DataFrame(real_rows).to_csv("work/muse_filaments/results/pairs_real.csv",index=False)
pd.DataFrame(ctrl_rows).to_csv("work/muse_filaments/results/pairs_controls.csv",index=False)
pd.DataFrame(prof_rows).to_csv("work/muse_filaments/results/pairs_profile.csv",index=False)
# pooled
rr=pd.DataFrame(real_rows); v=rr[rr.valid]
sumNb=v.Ns if "Ns" in v else None
tot_mu=float(v.mu.sum()); tot_exc=float(v.excess.sum()); tot_sig=float(np.sqrt(v.Nb.sum()+tot_mu/2))
area=float(sum(0.40*r.sep*120 for r in v.itertuples()))
summary=dict(n_pairs=len(rr),n_valid=int(v.valid.sum()),pooled_mu=tot_mu,pooled_excess=tot_exc,pooled_sigma=tot_sig,
 pooled_frac_excess=tot_exc/tot_mu if tot_mu else None,pooled_frac95=(tot_exc+1.64*tot_sig)/tot_mu if tot_mu else None,
 pooled_exc_density95=(tot_exc+1.64*tot_sig)/area if area else None,bridge_area_arcsec2=area,n_pass=int(rr.PASS.sum()))
json.dump(summary,open("work/muse_filaments/results/summary.json","w"),indent=1)
print(summary)
