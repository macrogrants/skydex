"""Per-visit forced group stats (RULES sec.3) + catalogue comparison."""
import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k]="1"
import numpy as np, pandas as pd
from scipy import stats
OUT="work/muse_wdforced/results"; JITTER=0.0344
m=pd.read_csv(f"{OUT}/forced_measurements.csv")
m=m[m.status=="ok"].copy()
m["dy_tot_r4"]=np.sqrt(m.err_r4**2+(JITTER*m.flux_r4)**2)
m["dy_tot_r2"]=np.sqrt(m.err_r2**2+(JITTER*m.flux_r2)**2)
m["dy_tot_r6"]=np.sqrt(m.err_r6**2+(JITTER*m.flux_r6)**2)
rows=[]
for (tid,visit),g in m.groupby(["target_id","visit"]):
    g=g.sort_values("mjd"); F=g.flux_r4.values; dy=g.dy_tot_r4.values
    role=str(g.role.iloc[0]); name=str(g["name"].iloc[0])
    n=len(g)
    if n>=2 and np.all(np.isfinite(F)) and np.all(dy>0):
        w=1/dy**2; wm=float(np.sum(w*F)/np.sum(w))
        chi2=float(np.sum(((F-wm)/dy)**2)); dof=n-1; p=float(stats.chi2.sf(chi2,dof))
        med=float(np.median(F)); fr=(F.max()-F.min())/(2*med) if med!=0 else np.nan
        maxdev=float(np.max(np.abs(F-wm)/dy))
        # time-ordered first-two pair
        pair_frac=(F[1]-F[0])/np.mean(F[:2]) if np.mean(F[:2])!=0 else np.nan
        pair_err=np.sqrt(dy[0]**2+dy[1]**2)/np.mean(F[:2]) if np.mean(F[:2])!=0 else np.nan
        # max-min pair
        imax,imin=int(np.argmax(F)),int(np.argmin(F))
        span_min=float((g.mjd.max()-g.mjd.min())*1440)
        fpass=bool(n>=2 and p<1e-5 and fr>=0.15 and maxdev>4)
        # diagnostic radii frac_range
        fr2=(g.flux_r2.max()-g.flux_r2.min())/(2*g.flux_r2.median()) if g.flux_r2.median()!=0 else np.nan
        fr6=(g.flux_r6.max()-g.flux_r6.min())/(2*g.flux_r6.median()) if g.flux_r6.median()!=0 else np.nan
        # centroid shift bright vs faint (arcsec, 0.11/px)
        cx=g.cent_x.values; cy=g.cent_y.values
        ox=(cx-g.x.values)*0.11; oy=(cy-g.y.values)*0.11; cshift=float(np.hypot(ox[imax]-ox[imin],oy[imax]-oy[imin])) if np.isfinite(cx[imax]) and np.isfinite(cx[imin]) else np.nan
        # catalogue same exposures
        C=g.cat_flux.values; cerr=g.cat_err.values
        cdytot=np.sqrt(cerr**2+(JITTER*C)**2)
        cfr=(C.max()-C.min())/(2*np.median(C)) if np.median(C)!=0 else np.nan
        cpair=(C[1]-C[0])/np.mean(C[:2]) if np.mean(C[:2])!=0 else np.nan
        # forced pair (max-min signed by time order of imax/imin) vs catalogue max-min
        fpair_mm=(F[imax]-F[imin])/F[imin] if F[imin]>0 else np.nan
        cpair_mm=(C[imax]-C[imin])/C[imin] if C[imin]>0 else np.nan
        rows.append(dict(target_id=tid,role=role,name=name,visit=int(visit),n=n,span_min=span_min,
            med_flux_r4=med,wmean_flux_r4=wm,chi2=chi2,dof=dof,p=p,frac_range=float(fr),maxdev_sigma=maxdev,
            forced_pass=fpass,pair_frac=pair_frac,pair_err=pair_err,pair_sigma=float(pair_frac/pair_err) if pair_err and np.isfinite(pair_err) else np.nan,
            frac_range_r2=float(fr2),frac_range_r6=float(fr6),cent_shift_arcsec=cshift,
            cat_frac_range=float(cfr),cat_pair_frac=float(cpair),
            forced_maxmin_frac=float(fpair_mm),cat_maxmin_frac_samepair=float(cpair_mm),
            ratio_forced_over_cat=float(fpair_mm/cpair_mm) if cpair_mm and np.isfinite(cpair_mm) and np.isfinite(fpair_mm) else np.nan,
            exps=";".join(g.exp.astype(str)),dets=";".join(g.det.astype(str)),
            fluxes_r4=";".join(f"{v:.0f}" for v in F),dy_r4=";".join(f"{v:.0f}" for v in dy),
            cat_fluxes=";".join(f"{v:.0f}" for v in C)))
    else:
        rows.append(dict(target_id=tid,role=role,name=name,visit=int(visit),n=n,forced_pass=False,
                         exps=";".join(g.exp.astype(str)),fluxes_r4=";".join(f"{v:.0f}" for v in g.flux_r4.values)))
out=pd.DataFrame(rows).sort_values(["role","target_id","visit"])
out.to_csv(f"{OUT}/forced_groups.csv",index=False)
print(out.to_string())
print("DONE03")
