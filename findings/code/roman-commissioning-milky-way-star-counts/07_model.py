import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
# Descriptive per-field slopes + field ratios vs 1062 (RULES v1 decision:
# no joint halo density-law fit; ill-posed across bands/latitudes/pooling).
try:
    from astropy.coordinates import SkyCoord
    import astropy.units as u
    def galb(ra,dec):
        c=SkyCoord(ra*u.deg,dec*u.deg,frame="icrs"); return float(c.galactic.b.deg),float(c.galactic.l.deg)
except Exception as e:
    print("astropy galb failed",e); galb=lambda r,d:(np.nan,np.nan)
f158=pd.read_csv("work/muse_starcounts/results/counts_f158.csv",dtype={"prog":str})
try: c1087=pd.read_csv("work/muse_starcounts/results/counts_1087.csv",dtype={"prog":str})
except Exception: c1087=pd.DataFrame()
C=pd.concat([f158,c1087],ignore_index=True) if len(c1087) else f158.copy()
C.to_csv("work/muse_starcounts/results/counts_all.csv",index=False)
rows=[]
for prog,g in C.groupby("prog"):
    r=g[g.reliable&(g.dens_corr_perdeg2_permag>0)]
    ra=float(g.med_ra.iloc[0]); dec=float(g.med_dec.iloc[0]); b,l=galb(ra,dec)
    if len(r)>=2:
        x=r.mag_c.values; y=np.log10(r.dens_corr_perdeg2_permag.values)
        sig=(r.err_tot.values/r.dens_corr_perdeg2_permag.values)/np.log(10); sig=np.where(np.isfinite(sig)&(sig>0),sig,np.nanmedian(sig[np.isfinite(sig)]) if np.isfinite(sig).any() else 1.0)
        W=np.diag(1/sig**2); X=np.c_[x,np.ones_like(x)]
        cov=np.linalg.inv(X.T@W@X); beta=cov@(X.T@W@y)
        resid=y-X@beta; chi2=float(np.sum((resid/sig)**2)); dof=max(len(x)-2,0)
        slope,interr=float(beta[0]),float(np.sqrt(cov[0,0])); inter=float(beta[1]); inter_e=float(np.sqrt(cov[1,1]))
    else:
        slope=interr=inter=inter_e=chi2=np.nan; dof=0
    rows.append(dict(prog=prog,band=str(g.band.iloc[0]),med_ra=ra,med_dec=dec,gal_l_deg=l,gal_b_deg=b,
        n_reliable=len(r),mag_lo_reliable=float(r.mag_lo.min()) if len(r) else np.nan,mag_hi_reliable=float(r.mag_hi.max()) if len(r) else np.nan,
        slope_log10dens_per_mag=slope,slope_err=interr,intercept=inter,intercept_err=inter_e,chi2=chi2,dof=dof,
        dens_at_21_25=np.nan,dens_at_23_25=np.nan,dens_at_24_25=np.nan))
    for lab,mc in [("dens_at_21_25",21.25),("dens_at_23_25",23.25),("dens_at_24_25",24.25)]:
        rr=g[np.isclose(g.mag_c,mc)]
        if len(rr): rows[-1][lab]=float(rr.dens_corr_perdeg2_permag.iloc[0]) if rr.reliable.iloc[0] else np.nan
    print(rows[-1],flush=True)
S=pd.DataFrame(rows); S.to_csv("work/muse_starcounts/results/model_slopes.csv",index=False)
# ratios vs 1062 at common reliable bins
ref="1062"; rrows=[]
refg=C[(C.prog==ref)&C.reliable]
for prog,g in C.groupby("prog"):
    if prog==ref: continue
    gg=g[g.reliable]
    m=pd.merge(refg,gg,on="mag_c",suffixes=("_ref","_fld"))
    for r in m.itertuples():
        ratio=float(r.dens_corr_perdeg2_permag_fld/r.dens_corr_perdeg2_permag_ref)
        er=np.sqrt((r.err_tot_fld/r.dens_corr_perdeg2_permag_fld)**2+(r.err_tot_ref/r.dens_corr_perdeg2_permag_ref)**2) if r.dens_corr_perdeg2_permag_fld>0 else np.nan
        rrows.append(dict(prog=prog,band_fld=str(r.band_fld) if hasattr(r,"band_fld") else "",mag_c=float(r.mag_c),ref_prog=ref,
            dens_ref=float(r.dens_corr_perdeg2_permag_ref),dens_fld=float(r.dens_corr_perdeg2_permag_fld),ratio=ratio,ratio_err_frac=float(er) if np.isfinite(er) else np.nan,
            n_common=len(m)))
R=pd.DataFrame(rrows); R.to_csv("work/muse_starcounts/results/ratios_vs1062.csv",index=False)
if len(R):
    print(R.groupby("prog").ratio.agg(["count","median","min","max"]).to_string(),flush=True)
    print(R.to_string(index=False),flush=True)
