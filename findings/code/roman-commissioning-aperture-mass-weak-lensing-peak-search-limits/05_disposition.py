import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
pk=pd.read_csv("work/muse_weakpeak/results/peaks_ge4.csv") if os.path.exists("work/muse_weakpeak/results/peaks_ge4.csv") else pd.DataFrame()
ct=pd.read_csv("work/muse_weakpeak/results/peak_counts.csv")
pl=pd.read_csv("work/muse_weakpeak/results/planted.csv")
kc=pd.read_csv("work/muse_weakpeak/results/known_clusters.csv")
def plant_pass(prog):
    r=pl[pl.prog.astype(str)==prog]
    if not len(r): return False
    r=r.iloc[0]
    return bool((r.frac_err<=0.20) and (r.snr_increase>=3.0))
rows=[]
for _,p in pk.iterrows():
    prog=str(int(p.prog)); sigma=float(p.sigma); Rap=2*sigma
    # known cluster match within 2 sigma (disposition only)
    sub=kc[kc.prog.astype(str)==prog]
    best_name=""; best_sep=np.inf
    if len(sub):
        dra=(sub.ra_used.values-p.ra_deg)*np.cos(np.radians(p.dec_deg))*3600.0
        ddec=(sub.dec_used.values-p.dec_deg)*3600.0
        sep=np.hypot(dra,ddec); j=int(np.argmin(sep)); best_sep=float(sep[j]); best_name=str(sub.name.values[j])
    match=best_sep<=2*sigma
    # catalogue overdensity from sample2 (all sources)
    S=pd.read_parquet(f"work/muse_clusters/cat/sample2_{prog}.parquet",columns=["ra","dec","m158"])
    dx=(S.ra.values-p.ra_deg)*np.cos(np.radians(p.dec_deg))*3600.0; dy=(S.dec.values-p.dec_deg)*3600.0
    r=np.hypot(dx,dy)
    nin=int((r<=Rap).sum()); nann=int(((r>Rap)&(r<=2*Rap)).sum())
    dens_in=nin/(np.pi*Rap**2); dens_ann=nann/(np.pi*(4*Rap**2-Rap**2)) if nann else np.nan
    odens=dens_in/dens_ann if dens_ann and np.isfinite(dens_ann) else np.nan
    bright=int(((r<=60.0)&(S.m158.values<17.0)).sum())
    crow=ct[(ct.prog.astype(str)==prog)&(ct.sigma==sigma)]
    rot5p95=float(crow.rot_ge5_p95.iloc[0]) if len(crow) else np.nan
    n5=int(crow.n_peaks_ge5.iloc[0]) if len(crow) else 0
    C1=bool(p.SNR_E>=5.0); C2=bool(abs(p.SNR_B)<3.0) if np.isfinite(p.SNR_B) else False
    C3=bool(abs(p.SNR_star)<3.0) if np.isfinite(p.SNR_star) else False
    C4=bool(n5>rot5p95); C5=plant_pass(prog); C6=bool((odens>1.0) and (bright==0))
    C7=False  # pixel disposition not performed for any peak in this run (frozen rule: unfalsified = FAIL)
    rows.append(dict(prog=prog,sigma=sigma,R_ap=Rap,ra_deg=p.ra_deg,dec_deg=p.dec_deg,SNR_E=p.SNR_E,SNR_B=p.SNR_B,SNR_star=p.SNR_star,
        nearest_cluster=best_name if match else "",cluster_sep_arcsec=best_sep if np.isfinite(best_sep) else np.nan,cluster_match_within_2sigma=bool(match),
        n_in_Rap=nin,n_annulus=nann,overdensity_ratio=float(odens) if np.isfinite(odens) else np.nan,n_bright_mlt17_60arcsec=bright,
        C1=str(C1),C2=str(C2),C3=str(C3),C4=str(C4),C5_planted_field=str(C5),C6=str(C6),C7_pixel=str(C7),
        claim_ready=str(bool(C1 and C2 and C3 and C4 and C5 and C6 and C7))))
D=pd.DataFrame(rows)
D.to_csv("work/muse_weakpeak/results/disposition.csv",index=False)
nclaim=int((D.claim_ready=="True").sum()) if len(D) else 0
open("work/muse_weakpeak/results/verdict.txt","w").write(("CLAIM_READY "+str(nclaim) if nclaim>0 else "LIMITS no claim-ready peak")+"\n")
open("work/muse_weakpeak/results/n_claim_ready.txt","w").write(str(nclaim)+"\n")
print("peaks disposition",len(D),"claim_ready",nclaim)
if len(D): print(D.head(30).to_string())
