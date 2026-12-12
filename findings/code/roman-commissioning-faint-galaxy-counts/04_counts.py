import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings, json; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
TH=json.load(open("work/muse_faintcounts/thresholds.json"))
R50_MIN=TH["r50_min"]; FWHM_MIN=TH["fwhm_min"]; KP_MIN=TH["kp_min"]
AREAS={}
for p in ["1049","1062","1084"]:
    # prefer our recomputed area, else highz area table f158 row
    try:
        a=pd.read_csv(f"work/muse_faintcounts/results/area_{p}.csv"); AREAS[p]=float(a.area_deg2.iloc[0]); src="08_area"
    except Exception:
        a=pd.read_csv(f"work/highz/sel/area_{p}.csv"); r=a[a.item.str.lower()=="f158"]; AREAS[p]=float(r.area_deg2.iloc[0]); src="highz14"
    print(p,"area",AREAS[p],src,flush=True)
edges=np.arange(20.0,27.01,0.5); centres=(edges[:-1]+edges[1:])/2
rows=[]; diag=[]
for prog in ["1049","1062","1084"]:
    d=pd.read_parquet(f"work/muse_faintcounts/cat/sources_dedup_{prog}.parquet")
    q=d[np.isfinite(d.m158)&np.isfinite(d.sn158)&(d.sn158>=5)&(d.m158>=17)&(d.m158<=27.5)&(d.pf158==0)].copy()
    q["galcut"]=(q.r50158>=R50_MIN)&(q.fwhm158>=FWHM_MIN)&(q.kron_psf_ratio>=KP_MIN)
    inj=pd.read_csv(f"work/muse_faintcounts/results/inject_{prog}.csv")
    gmap={round(float(r.mag_true),2):float(r.frac) for r in inj[inj.kind=="gal"].itertuples()}
    smap={round(float(r.mag_true),2):float(r.frac) for r in inj[inj.kind=="star"].itertuples()}
    gemap={round(float(r.mag_true),2):float(r.frac_err) for r in inj[inj.kind=="gal"].itertuples()}
    A=AREAS[prog]
    for lo,hi,c in zip(edges[:-1],edges[1:],centres):
        b=q[(q.m158>=lo)&(q.m158<hi)]
        ngal=int(b.galcut.sum()); nstarlike=int((b.ext158<0.5).sum()); nall=len(b)
        C=gmap.get(round(float(c),2),np.nan); S=smap.get(round(float(c),2),np.nan); Ce=gemap.get(round(float(c),2),np.nan)
        # contamination estimate (RULES): stars observed as ext<0.5 scaled by star pass rate
        nstar_est=float(nstarlike*S/(1-S)) if np.isfinite(S) and S<0.9 else np.nan
        ncorr_raw=ngal-nstar_est
        dens_raw=ngal/A/0.5 if A else np.nan
        if np.isfinite(C) and C>0:
            dens_corr=ncorr_raw/(C*A*0.5); dens_nosub=ngal/(C*A*0.5)
            err_pois=np.sqrt(max(ngal,1))/(C*A*0.5)
            err_comp=abs(dens_corr)*(Ce/C) if C else np.nan
            err_tot=float(np.hypot(err_pois,err_comp)); err_contam=float(abs(dens_corr-dens_nosub))
        else:
            dens_corr=dens_nosub=err_tot=err_contam=np.nan; err_pois=np.nan
        reliable=bool(np.isfinite(C) and C>=0.30 and np.isfinite(S) and np.isfinite(gmap.get(round(float(c),2),np.nan)) and (S<=0.20 or not (S>0)) and ngal>=20 and np.isfinite(S) and S<=0.20)
        # frozen rule (ii): star pass rate <=0.20 (absolute) — applied as written in RULES A1
        reliable=bool(np.isfinite(C) and C>=0.30 and np.isfinite(S) and S<=0.20 and ngal>=20)
        rows.append(dict(prog=prog,mag_lo=lo,mag_hi=hi,mag_c=c,area_deg2=A,n_quality=nall,n_gal_raw=ngal,
            n_ext_lt05=nstarlike,frac_gal_extge05=float(b[b.galcut].ext158.ge(0.5).mean()) if ngal else np.nan,
            C_gal=C,C_err=Ce,S_star=S,n_star_est=nstar_est,
            dens_raw_perdeg2_permag=dens_raw,dens_corr_perdeg2_permag=dens_corr,
            dens_corr_nosub=dens_nosub,err_tot=err_tot,err_pois=err_pois,err_contam_sys=err_contam,reliable=reliable))
        print(prog,c,ngal,"C",C,"S",S,"rel",reliable,flush=True)
    # diagnostics: ext fraction among galcut by bin already; kp/r50 medians
out=pd.DataFrame(rows); out.to_csv("work/muse_faintcounts/results/counts.csv",index=False)
print(out.to_string(index=False),flush=True)
# field comparison at overlapping reliable bins: ratios vs 1062
piv=out[out.reliable].pivot_table(index="mag_c",columns="prog",values="dens_corr_perdeg2_permag")
print("PIVOT reliable corrected densities"); print(piv.to_string(),flush=True)
piv.to_csv("work/muse_faintcounts/results/counts_pivot_reliable.csv")
