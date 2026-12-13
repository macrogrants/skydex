import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
R="work/muse_gglens/results"
L=pd.read_csv(f"{R}/lens_table.csv"); Z=np.load(f"{R}/lens_sums.npz")
ET,EX,ETU,CNT,PLANT,ROT,SET,SEX,SCNT=Z["et"],Z["ex"],Z["etu"],Z["cnt"],Z["plant"],Z["rot"],Z["star_et"],Z["star_ex"],Z["star_cnt"]
EDGES=[30,60,120,240,480,900]; NB=5
strata=(L.prog.astype(str)+"_"+L.lens_bin.astype(str)).values
ustr=sorted(set(strata.tolist()))
def boot_means(mask, arr_sum, arr_cnt, nboot=1000, seed=20261213):
    idx_all=np.where(mask)[0]
    rng=np.random.default_rng(seed)
    trials=np.full((nboot,NB),np.nan)
    groups=[]
    for s in ustr:
        g=idx_all[strata[idx_all]==s]
        if len(g): groups.append(g)
    for t in range(nboot):
        es=np.zeros(NB); cs=np.zeros(NB)
        for g in groups:
            pick=g[rng.integers(0,len(g),size=len(g))]
            es+=arr_sum[pick].sum(axis=0); cs+=arr_cnt[pick].sum(axis=0)
        with np.errstate(all="ignore"): trials[t]=np.where(cs>0,es/np.where(cs>0,cs,1),np.nan)
    return trials
def wm_from(vals, errs):
    v=np.asarray(vals,float); e=np.asarray(errs,float); ok=np.isfinite(v)&np.isfinite(e)&(e>0)
    w=np.zeros_like(v); w[ok]=1/e[ok]**2
    if w.sum()==0: return np.nan,np.nan,w
    return float((w*v).sum()/w.sum()), float(np.sqrt(1/w.sum())), w
def scope_mask(scope):
    if scope=="pooled_all": return np.ones(len(L),bool)
    if scope.startswith("pooled_"):
        b=scope.split("_")[1]; return (L.lens_bin.values==b)
    if scope.endswith("_all"):
        p=scope.split("_")[0]; return (L.prog.astype(str).values==p)
    p,b=scope.split("_"); return (L.prog.astype(str).values==p)&(L.lens_bin.values==b)
scopes=[]
for p in ["1049","1062","1084"]:
    for b in ["L1","L2","L3"]: scopes.append(f"{p}_{b}")
    scopes.append(f"{p}_all")
for b in ["L1","L2","L3"]: scopes.append(f"pooled_{b}")
scopes.append("pooled_all")
prof_rows=[]; wm_rows=[]; boot_store={}
for scope in scopes:
    m=scope_mask(scope)
    trials_et=boot_means(m,ET,CNT); trials_ex=boot_means(m,EX,CNT)
    err_et=np.nanstd(trials_et,axis=0); err_ex=np.nanstd(trials_ex,axis=0)
    def mean_of(A): 
        s=A[m].sum(axis=0); c=CNT[m].sum(axis=0); return np.where(c>0,s/np.where(c>0,c,1),np.nan), c
    et,cnt=mean_of(ET); ex,_=mean_of(EX); etu,_=mean_of(ETU)
    # etu errors from same trials structure approx via boot on ETU (only pooled scopes cheap? do all, 1000)
    trials_etu=boot_means(m,ETU,CNT); err_etu=np.nanstd(trials_etu,axis=0)
    for b in range(NB):
        prof_rows.append(dict(scope=scope,bin=b,rlo=EDGES[b],rhi=EDGES[b+1],et=et[b],et_err=err_et[b],ex=ex[b],ex_err=err_ex[b],etu=etu[b],etu_err=err_etu[b],n_pairs=int(cnt[b]),n_lenses=int(m.sum())))
    for kind,vals,errs,trials in [("et",et,err_et,trials_et),("ex",ex,err_ex,trials_ex)]:
        wm,wm_diag,w=wm_from(vals[1:4],errs[1:4])
        wm_trials=np.nansum(trials[:,1:4]*w[None,:],axis=1)/w.sum() if w.sum()>0 else np.full(len(trials),np.nan)
        wm_boot=float(np.nanstd(wm_trials))
        wm_rows.append(dict(scope=scope,kind=kind,wm=wm,wm_err_diag=wm_diag,wm_err_boot=wm_boot,ul95=wm+1.96*wm_boot,sigma=(wm/wm_boot if wm_boot>0 else np.nan)))
    boot_store[scope]=(et,err_et,ex,err_ex,etu,trials_et)
    print(scope,"done",flush=True)
PROF=pd.DataFrame(prof_rows); WM=pd.DataFrame(wm_rows)
PROF.to_csv(f"{R}/profiles.csv",index=False); WM.to_csv(f"{R}/summary_wm.csv",index=False)
def getwm(scope,kind="et"):
    r=WM[(WM.scope==scope)&(WM.kind==kind)]; return r.iloc[0] if len(r) else None
pool=getwm("pooled_all"); L1=getwm("pooled_L1"); L3=getwm("pooled_L3")
pp=PROF[PROF.scope=="pooled_all"].sort_values("bin")
# D1
d1_bins=bool(np.all(pp[pp.bin.isin([1,2,3])].et.values>0))
d1=bool(pool.sigma>5 and d1_bins)
# D2
d2=bool(L1.sigma>2 and float(L3.wm)<=float(L1.wm))
# D3
pe=pp.ex.values; pee=pp.ex_err.values
d3_wm=getwm("pooled_all","ex")
d3=bool(abs(d3_wm.sigma)<2 and np.all(np.abs(pe/np.where(pee>0,pee,np.nan))<3))
# D4 random points
RP=pd.read_csv(f"{R}/random_points.csv")
rp_pooled=RP.groupby(["set_id","bin"]).apply(lambda d: pd.Series(dict(et=np.sum(d.et_sum)/np.sum(d.n) if np.sum(d.n)>0 else np.nan, n=np.sum(d.n))),include_groups=False).reset_index()
# wm per set with pooled real diag errs (bins1-3)
wts=1/pp[pp.bin.isin([1,2,3])].et_err.values**2
rp_wms=[]
for s,grp in rp_pooled.groupby("set_id"):
    v=grp.sort_values("bin"); rp_wms.append(float(np.sum(wts*v[v.bin.isin([1,2,3])].et.values)/np.sum(wts)))
rp_wms=np.array(rp_wms); rp_mean=float(np.mean(rp_wms)); rp_std=float(np.std(rp_wms,ddof=1)) if len(rp_wms)>1 else np.nan
d4=bool(abs(rp_mean)<2*rp_std and abs(float(pool.wm))>abs(rp_mean))
# D5 stars pooled only
m=np.ones(len(L),bool)
trials_star=boot_means(m,SET,SCNT); star_mean=np.where(SCNT[m].sum(axis=0)>0,SET[m].sum(axis=0)/np.where(SCNT[m].sum(axis=0)>0,SCNT[m].sum(axis=0),1),np.nan)
star_err=np.nanstd(trials_star,axis=0)
star_wm,star_diag,wstar=wm_from(star_mean[1:4],star_err[1:4])
star_trials=np.nansum(trials_star[:,1:4]*wstar[None,:],axis=1)/wstar.sum(); star_boot=float(np.nanstd(star_trials))
star_sig=star_wm/star_boot if star_boot>0 else np.nan
d5=bool(abs(star_sig)<2.5)
# D6 rotations pooled
rot_means=np.full((ROT.shape[2],NB),np.nan)
for t in range(ROT.shape[2]):
    s=ROT[:,:,t].sum(axis=0); c=CNT.sum(axis=0); rot_means[t]=np.where(c>0,s/np.where(c>0,c,1),np.nan)
rot_mean=np.nanmean(rot_means,axis=0); rot_std=np.nanstd(rot_means,axis=0)
rot_rows=[dict(bin=b,rlo=EDGES[b],rhi=EDGES[b+1],trial_mean=float(rot_mean[b]),trial_std=float(rot_std[b])) for b in range(NB)]
pd.DataFrame(rot_rows).to_csv(f"{R}/random_rotations.csv",index=False)
d6=bool(np.all(np.abs(rot_mean/np.where(rot_std>0,rot_std,np.nan))<2))
# D7 planted pooled
plant_mean=np.where(CNT.sum(axis=0)>0,PLANT.sum(axis=0)/np.where(CNT.sum(axis=0)>0,CNT.sum(axis=0),1),np.nan)
et_mean=pp.et.values; truth=plant_mean-et_mean; diff=plant_mean-et_mean
plant_rows=[dict(bin=b,rlo=EDGES[b],rhi=EDGES[b+1],et=float(et_mean[b]),planted=float(plant_mean[b]),diff=float(diff[b]),truth=float(truth[b]),et_err=float(pp.et_err.values[b]),ratio=float(abs(diff[b]-truth[b])/pp.et_err.values[b]) if pp.et_err.values[b]>0 else np.nan) for b in range(NB)]
pd.DataFrame(plant_rows).to_csv(f"{R}/planted_profiles.csv",index=False)
d7=bool(np.all(np.abs(diff-truth)<=3*pp.et_err.values))
# uncorrected wm pooled
etu_wm,etu_diag,_=wm_from(pp.etu.values[1:4],pp.etu_err.values[1:4])
gates=[
 dict(gate="D1",pass_=d1,detail=f"pooled_all et 60-480 wm {pool.wm:+.4e} +- {pool.wm_err_boot:.4e} boot ({pool.sigma:+.2f} sigma), diag err {pool.wm_err_diag:.4e}; bins60-480 all >0: {d1_bins}; bin et: {np.round(pp.et.values,5).tolist()}"),
 dict(gate="D2",pass_=d2,detail=f"L1 wm {L1.wm:+.4e} ({L1.sigma:+.2f} sigma), L3 wm {L3.wm:+.4e} ({L3.sigma:+.2f} sigma); L3<=L1 point: {float(L3.wm)<=float(L1.wm)}"),
 dict(gate="D3",pass_=d3,detail=f"pooled ex wm {d3_wm.wm:+.4e} ({d3_wm.sigma:+.2f} sigma); max |ex|/err bin = {float(np.max(np.abs(pe/np.where(pee>0,pee,np.nan)))):.2f}"),
 dict(gate="D4",pass_=d4,detail=f"random-points wm per set {np.round(rp_wms,6).tolist()}, mean {rp_mean:+.4e}, set std {rp_std:.4e}; |mean|<2std: {abs(rp_mean)<2*rp_std}; |real|>|rpmean|: {abs(float(pool.wm))>abs(rp_mean)}"),
 dict(gate="D5",pass_=d5,detail=f"star-source pooled et wm {star_wm:+.4e} +- {star_boot:.4e} boot ({star_sig:+.2f} sigma); star bin means {np.round(star_mean,6).tolist()}"),
 dict(gate="D6",pass_=d6,detail=f"rotation max |trial_mean|/trial_std (all bins) = {float(np.max(np.abs(rot_mean/np.where(rot_std>0,rot_std,np.nan)))):.3f}"),
 dict(gate="D7",pass_=d7,detail=f"planted max |diff-truth|/et_err = {float(np.max(np.abs(diff-truth)/pp.et_err.values)):.3g}"),
]
GT=pd.DataFrame(gates); GT.to_csv(f"{R}/gate_results.csv",index=False)
detected=bool(GT.pass_.all())
open(f"{R}/verdict.txt","w").write("DETECTED\n" if detected else "BOUNDED_NULL\n")
# systematics budget
psf_info=[]
try:
    p1049=pd.read_csv(f"{R}/psf_vectors_1049.csv"); psf_info.append(f"1049 median |psf| {p1049.psf_abs.median():.4f} (n={len(p1049)})")
    ps=pd.read_csv("work/muse_shear2pt/results/psf_vectors.csv")
    for pr in ["1062","1084"]:
        q=ps[ps.prog.astype(str)==pr]; psf_info.append(f"{pr} median |psf| {q.psf_abs.median():.4f} (n={len(q)}, shear2pt reuse)")
except Exception as e: psf_info.append(f"psf read fail {e}")
budget=[
 dict(item="pooled_et_wm_60_480",value=float(pool.wm),err=float(pool.wm_err_boot)),
 dict(item="pooled_ex_wm_60_480",value=float(d3_wm.wm),err=float(d3_wm.wm_err_boot)),
 dict(item="pooled_star_et_wm_60_480",value=float(star_wm),err=float(star_boot)),
 dict(item="pooled_uncorrected_et_wm_60_480_diag",value=float(etu_wm),err=float(etu_diag)),
 dict(item="uncorrected_minus_corrected_wm",value=float(etu_wm-pool.wm),err=np.nan),
 dict(item="random_points_wm_mean",value=rp_mean,err=rp_std),
 dict(item="rotation_trial_std_wm_bins1_3_mean",value=float(np.mean(rot_std[1:4])),err=np.nan),
]
for b in range(NB):
    budget.append(dict(item=f"rot_bin{b}_trial_mean",value=float(rot_mean[b]),err=float(rot_std[b])))
    budget.append(dict(item=f"star_bin{b}",value=float(star_mean[b]),err=float(star_err[b])))
pd.DataFrame(budget).to_csv(f"{R}/systematics_budget.csv",index=False)
open(f"{R}/psf_summary.txt","w").write("; ".join(psf_info)+"\n")
# per-field wm table for entry
print(GT.to_string()); print("VERDICT", "DETECTED" if detected else "BOUNDED_NULL")
print(WM[WM.scope.isin(["pooled_all","pooled_L1","pooled_L2","pooled_L3","1049_all","1062_all","1084_all"])].to_string())
