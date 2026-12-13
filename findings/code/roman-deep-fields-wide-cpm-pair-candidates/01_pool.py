import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROMAN_EPOCH=2026.75; REF=2017.5; DT=ROMAN_EPOCH-REF
def unit(ra,dec):
    r=np.deg2rad(ra); d=np.deg2rad(dec)
    return np.column_stack([np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)])
stats=[]
for prog in (1049,1062,1084):
    g=pd.read_csv(f"work/muse_gaia4new/gaia/gaia4_{prog}.csv")
    n0=len(g); g=g.drop_duplicates("source_id"); ndup=n0-len(g)
    ok=np.isfinite(g.ra)&np.isfinite(g.dec)&np.isfinite(g.pmra)&np.isfinite(g.pmdec)&np.isfinite(g.pmra_error)&np.isfinite(g.pmdec_error)&np.isfinite(g.parallax_error)&(g.pmra_error>0)&(g.pmdec_error>0)&(g.parallax_error>0)&np.isfinite(g.phot_g_mean_mag)&(g.phot_g_mean_mag<=21.5)
    g=g[ok].copy()
    pm_tot=np.hypot(g.pmra,g.pmdec)
    sig_along=np.sqrt((g.pmra*g.pmra_error)**2+(g.pmdec*g.pmdec_error)**2)/np.maximum(pm_tot,1e-9)
    pm_snr=pm_tot/sig_along
    g["pm_tot"]=pm_tot; g["pm_snr"]=pm_snr
    g=g[(pm_tot>=5)&(pm_snr>=5)].copy()
    g=g[~np.isfinite(g.ruwe)|(g.ruwe<1.4)].copy()
    n_pm=len(g)
    # propagate to Roman epoch
    ra_p=g.ra.values+(g.pmra.values/np.cos(np.deg2rad(g.dec.values)))*DT/3.6e6
    dec_p=g.dec.values+g.pmdec.values*DT/3.6e6
    rom=pd.read_parquet(f"work/muse_clusters/cat/merged_{prog}.parquet",columns=["ra","dec","m158","C1","C2","sn158","n158"])
    rom=rom[np.isfinite(rom.ra)&np.isfinite(rom.dec)&np.isfinite(rom.sn158)&(rom.sn158>=10)].reset_index(drop=True)
    tree=cKDTree(unit(rom.ra.values,rom.dec.values))
    dist,idx=tree.query(unit(ra_p,dec_p),k=1)
    sep_arcsec=np.rad2deg(2*np.arcsin(np.clip(dist/2,-1,1)))*3600
    m=sep_arcsec<=1.5
    g=g[m].copy(); rom_idx=idx[m]; sep_arcsec=sep_arcsec[m]
    # one-to-one greedy by ascending distance
    order=np.argsort(sep_arcsec); used=set(); keep=[]
    rom_idx_arr=np.asarray(rom_idx)
    for ii in order:
        r=int(rom_idx_arr[ii])
        if r in used: continue
        used.add(r); keep.append(ii)
    keep=np.sort(np.array(keep))
    g=g.iloc[keep].reset_index(drop=True); rom_idx=rom_idx_arr[keep]; sep_arcsec=sep_arcsec[keep]
    rsub=rom.iloc[rom_idx].reset_index(drop=True)
    out=pd.DataFrame({
      "prog":prog,"source_id":g.source_id.values.astype("int64"),
      "ra":g.ra.values,"dec":g.dec.values,"ra_roman":rsub.ra.values,"dec_roman":rsub.dec.values,
      "pmra":g.pmra.values,"pmdec":g.pmdec.values,"pmra_err":g.pmra_error.values,"pmdec_err":g.pmdec_error.values,
      "pm_tot":g.pm_tot.values,"pm_snr":g.pm_snr.values,
      "plx":g.parallax.values,"plx_err":g.parallax_error.values,
      "gmag":g.phot_g_mean_mag.values,"bp_rp":(g.phot_bp_mean_mag-g.phot_rp_mean_mag).values,
      "ruwe":g.ruwe.values,"match_sep":sep_arcsec,
      "m158":rsub.m158.values,"C1":rsub.C1.values,"C2":rsub.C2.values,"sn158":rsub.sn158.values,"n158":rsub.n158.values})
    out["plx_snr"]=out.plx/out.plx_err
    out.to_parquet(f"work/muse_deepwidebin/pool_{prog}.parquet",index=False)
    stats.append(dict(prog=prog,cache_rows=n0,dup_source_id=ndup,after_basic=len(g[g.pm_tot>=0]) if False else 0,pool=len(out),
      plx_snr3=int((out.plx_snr>=3).sum()), pm_tot_med=float(out.pm_tot.median()), gmag_max=float(out.gmag.max())))
    print(prog,"cache",n0,"dup",ndup,"pm_prefilter_kept_then_matched_pool",len(out),"plxSNR>=3",int((out.plx_snr>=3).sum()),flush=True)
pd.DataFrame(stats).to_csv("work/muse_deepwidebin/pool_stats.csv",index=False)
print("DONE01")
