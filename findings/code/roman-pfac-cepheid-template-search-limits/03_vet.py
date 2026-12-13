import os, sys, time
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
sys.path.insert(0,"code/muse_ceph")
import numpy as np, pandas as pd
from cephlib import load, evaluate, fit_fixed, tmpl_s, OUT
lc=load(); freq=np.load(f"{OUT}/freq_grid.npy"); res=pd.read_csv(f"{OUT}/search_all.csv")
groups=dict(tuple(lc.groupby("rid",observed=True)))
pool=res[(res.tier1)&(res.screen_pass==1)]
print(f"vet pool (tier1 screen passers) n={len(pool)}",flush=True)
if len(pool): print(pool[["rid","P_best","r_best","A_ptp","dchi2_tmpl","sine_ratio"]].to_string(index=False),flush=True)
# diagnostics: pool + top5 tier1 by dchi2_tmpl + top5 tier1 by A_ptp with dchi2>=30
diag=[]
for df in [pool, res[res.tier1].sort_values("dchi2_tmpl",ascending=False).head(5),
           res[res.tier1&(res.dchi2_tmpl>=30)].sort_values("A_ptp",ascending=False).head(5)]:
    for r in df.rid.astype(int):
        if r not in diag: diag.append(int(r))
# dedupe lists (deepvar 11 diagnostics, miradeep 8)
def ridset(p):
    try: return set(pd.read_csv(p).rid.astype(int))
    except Exception: return set()
dv_diag=ridset("work/muse_deepvar/results/vet_diagnostics.csv"); mira_diag=ridset("work/muse_miradeep/results/vet_passers.csv")
rng=np.random.default_rng(20261213); rows=[]
for rid in diag:
    g=groups[int(rid)]; t,y,dy=g.mjd.values,g.y.values,g.dyt.values; t0=float(t.min())
    f0=res[res.rid==rid].iloc[0]; P,r,phi=float(f0.P_best),float(f0.r_best),float(f0.phi_best)
    # per-filter fixed refits
    filt_ok=[]; filt_detail=[]
    for f in sorted(g.filt.unique()):
        m=g.filt.values==f
        if m.sum()>=12:
            ff=fit_fixed(t[m],y[m],dy[m],P,r,phi,t0); ok=int(ff["A"]>=0.15 and ff["A"]/max(ff["sigA"],1e-12)>=3)
            filt_detail.append(f"{f}:A={ff['A']:.3f},snr={ff['A']/ff['sigA']:.1f},n={int(m.sum())},ok={ok}")
            if ok: filt_ok.append(f)
    # odd/even dates
    dates=np.array(sorted(g.date.unique())); parity={d:i%2 for i,d in enumerate(dates)}
    split_ok=0; split_detail=[]
    for par in (0,1):
        m=np.array([parity[d]==par for d in g.date.values])
        ff=fit_fixed(t[m],y[m],dy[m],P,r,phi,t0); ok=int(ff["A"]>=0.15 and ff["A"]/max(ff["sigA"],1e-12)>=3)
        split_ok+=ok; split_detail.append(f"par{par}:A={ff['A']:.3f},snr={ff['A']/ff['sigA']:.1f},ok={ok}")
    # scramble 200 through full search
    cnt=0
    for s in range(200):
        ys=y.copy()
        for f in np.unique(g.filt.values):
            m=g.filt.values==f; ys[m]=rng.permutation(ys[m])
        o=evaluate(t,ys,dy,freq,t0=t0)
        if o["dchi2_tmpl"]>=float(f0.dchi2_tmpl): cnt+=1
    p_scr=(1+cnt)/201
    # flag sensitivity (fixed template)
    bits=g.image_flags.values.astype(np.int64); mf=~(((bits&(1<<30))!=0)|((bits&1)!=0))
    ff_flag=fit_fixed(t[mf],y[mf],dy[mf],P,r,phi,t0) if mf.sum()>=20 else dict(A=np.nan)
    # ensemble sensitivity (uncorrected, fixed)
    ff_unc=fit_fixed(t,g.yu.values,g.dyu.values,P,r,phi,t0)
    # wild-cell drop (fixed)
    cells=[]
    for (d,f),gg in g.groupby(["date","filt"]):
        if len(gg)>=3: cells.append((abs(float(np.median(gg.y.values))),d,f))
    cells.sort(reverse=True); drop_desc=""; A_drop=np.nan
    if cells:
        _,dd,ff_ =cells[0]; drop_desc=f"{dd}/{ff_}"; mw=~((g.date.values==dd)&(g.filt.values==ff_))
        A_drop=fit_fixed(t[mw],y[mw],dy[mw],P,r,phi,t0)["A"]
    # aperture bright/faint phase (template s at sampled times)
    s=tmpl_s((t-t0)/P+phi,r); ratio=g.aper02.values/np.where(np.abs(g.flux.values)>0,g.flux.values,np.nan)
    hi=s>0.66; lo=s<0.33
    ar_hi=float(np.nanmedian(ratio[hi])) if hi.sum()>=3 else np.nan; ar_lo=float(np.nanmedian(ratio[lo])) if lo.sum()>=3 else np.nan
    aper_diff=abs(ar_hi-ar_lo)/max(abs(ar_lo),1e-9) if np.isfinite(ar_hi) and np.isfinite(ar_lo) else np.nan
    rows.append(dict(rid=int(rid),tier1=bool(f0.tier1),screen_pass=int(f0.screen_pass),P_best=P,r_best=r,phi_best=phi,
        A_ptp=float(f0.A_ptp),dchi2_tmpl=float(f0.dchi2_tmpl),template_power=float(f0.template_power),sine_ratio=float(f0.sine_ratio),
        dchi2_sine_sameP=float(f0.dchi2_sine_sameP),deepvar_sine_dchi2=float(f0.deepvar_sine_dchi2),phase_cov=float(f0.phase_cov),
        n_filt_ok=len(filt_ok),filt_ok=";".join(filt_ok),filt_detail=" | ".join(filt_detail),
        n_split_ok=split_ok,split_detail=" | ".join(split_detail),p_scramble200=p_scr,
        flag_A=float(ff_flag["A"]),unc_A=float(ff_unc["A"]),dropcell=drop_desc,drop_A=float(A_drop),
        aper_hi=ar_hi,aper_lo=ar_lo,aper_ratio_diff=float(aper_diff),
        in_deepvar_diag=int(rid in dv_diag),in_miradeep_diag=int(rid in mira_diag)))
    print(f"vet rid={rid} P={P:.2f} A={f0.A_ptp:.3f} filt_ok={filt_ok} split={split_ok} pscr={p_scr:.3f} flagA={ff_flag['A']:.3f} uncA={ff_unc['A']:.3f} dropA={A_drop if np.isfinite(A_drop) else np.nan:.3f}",flush=True)
vet=pd.DataFrame(rows); vet.to_csv(f"{OUT}/vet_passers.csv",index=False)
print(vet.to_string(index=False) if len(vet) else "no diagnostics",flush=True)
print("DONE03",flush=True)
