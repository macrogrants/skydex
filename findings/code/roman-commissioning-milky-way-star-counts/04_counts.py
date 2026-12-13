import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings, json; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
# Star counts (RULES v1+A1): F158 fields from dedup catalogues.
# Two-class linear solve per bin; errors Poisson (through inverse) +
# completeness (numeric derivatives wrt Css/Cgg) in quadrature.
TH=json.load(open("work/muse_starcounts/thresholds.json"))
AREAS={"1049":0.7938,"1062":0.7301,"1084":2.0688}
AREA_SRC={"1049":"faintcounts 08_area recomputed","1062":"highz area table","1084":"highz area table"}
def solve_counts(Ns,Ng,Css,Lgs,Lsg,Cgg):
    M=np.array([[Css,Lgs],[Lsg,Cgg]],float); det=np.linalg.det(M)
    if not np.isfinite(det) or det==0: return np.nan,np.nan,det,None
    inv=np.linalg.inv(M); t=inv@np.array([Ns,Ng],float); return float(t[0]),float(t[1]),float(det),inv
rows=[]
edges=np.arange(17.5,27.01,0.5); centres=(edges[:-1]+edges[1:])/2
for prog in ["1049","1062","1084"]:
    cols=["m158","sn158","pf158","r50158","fwhm158","kron_psf_ratio","ext158","ra","dec"]
    d=pd.read_parquet(f"work/muse_faintcounts/cat/sources_dedup_{prog}.parquet",columns=cols)
    q=d[np.isfinite(d.m158)&np.isfinite(d.sn158)&(d.sn158>=5)&(d.m158>=17)&(d.m158<=27.5)&(d.pf158==0)].copy()
    q["star"]=(q.r50158<TH["r50_max"])&(q.fwhm158<TH["fwhm_max"])
    q["gal"]=(q.r50158>=TH["gal_r50_min"])&(q.fwhm158>=TH["gal_fwhm_min"])&(q.kron_psf_ratio>=TH["gal_kp_min"])
    inj=pd.read_csv(f"work/muse_starcounts/results/inject_{prog}.csv")
    def fr(kind,cut,c):
        r=inj[(inj.kind==kind)&(inj.cut==cut)&(np.isclose(inj.mag_true,c))]
        return (float(r.frac.iloc[0]),float(r.frac_err.iloc[0])) if len(r) else (np.nan,np.nan)
    medra=float(np.nanmedian(q.ra)); meddec=float(np.nanmedian(q.dec))
    A=AREAS[prog]
    for lo,hi,c in zip(edges[:-1],edges[1:],centres):
        b=q[(q.m158>=lo)&(q.m158<hi)]; Ns=int(b.star.sum()); Ng=int(b.gal.sum()); Nq=len(b)
        Css,eCss=fr("star","star",c); Lsg,eLsg=fr("star","gal",c); Lgs,eLgs=fr("gal","star",c); Cgg,eCgg=fr("gal","gal",c)
        Ts,Tg,det,inv=solve_counts(Ns,Ng,Css,Lgs,Lsg,Cgg)
        dens_corr=Ts/(A*0.5) if np.isfinite(Ts) else np.nan
        dens_raw=Ns/(A*0.5); dens_nosub=Ns/(Css*A*0.5) if Css and np.isfinite(Css) and Css>0 else np.nan
        # errors
        if inv is not None and np.isfinite(det):
            var_pois=(inv[0,0]**2)*max(Ns,1)+(inv[0,1]**2)*max(Ng,1)
            def Ts_of(css,cgg):
                t,_,_,_=solve_counts(Ns,Ng,css,Lgs,Lsg,cgg); return t
            dCss=(Ts_of(Css+eCss,Cgg)-Ts_of(max(Css-eCss,1e-6),Cgg))/2 if np.isfinite(eCss) else 0.0
            dCgg=(Ts_of(Css,Cgg+eCgg)-Ts_of(Css,max(Cgg-eCgg,1e-6)))/2 if np.isfinite(eCgg) else 0.0
            var_comp=(dCss*(eCss if np.isfinite(eCss) else 0))**2+(dCgg*(eCgg if np.isfinite(eCgg) else 0))**2
            err_tot=float(np.sqrt(max(var_pois,0)+max(var_comp,0))/(A*0.5))
            err_pois=float(np.sqrt(max(var_pois,0))/(A*0.5))
        else:
            err_tot=err_pois=np.nan
        reliable=bool(np.isfinite(Css) and Css>=0.30 and np.isfinite(Lgs) and Lgs<=0.20 and Ns>=20 and np.isfinite(det) and det>0.05 and np.isfinite(Ts) and Ts>0)
        rows.append(dict(prog=prog,band="F158",mag_lo=float(lo),mag_hi=float(hi),mag_c=float(c),area_deg2=A,area_src=AREA_SRC[prog],
            med_ra=medra,med_dec=meddec,n_quality=Nq,n_star_raw=Ns,n_gal_raw=Ng,n_neither=Nq-Ns-Ng,
            frac_extlt05_in_star=float(b[b.star].ext158.lt(0.5).mean()) if Ns else np.nan,
            Css=Css,Css_err=eCss,Lgs=Lgs,Lgs_err=eLgs,Lsg=Lsg,Lsg_err=eLsg,Cgg=Cgg,Cgg_err=eCgg,det=det,
            N_star_true=Ts,N_gal_true=Tg,dens_raw_perdeg2_permag=dens_raw,dens_corr_perdeg2_permag=dens_corr,
            dens_corr_nosub=dens_nosub,err_tot=err_tot,err_pois=err_pois,err_contam_sys=float(abs(dens_corr-dens_nosub)) if np.isfinite(dens_corr) and np.isfinite(dens_nosub) else np.nan,
            reliable=reliable))
        print(prog,c,Ns,Ng,"Css",round(Css,3) if np.isfinite(Css) else Css,"Lgs",round(Lgs,4) if np.isfinite(Lgs) else Lgs,"rel",reliable,flush=True)
    del d,q
out=pd.DataFrame(rows); out.to_csv("work/muse_starcounts/results/counts_f158.csv",index=False)
print(out[out.reliable].groupby("prog").agg(nrel=("mag_c","size"),magmin=("mag_lo","min"),magmax=("mag_hi","max")).to_string(),flush=True)
