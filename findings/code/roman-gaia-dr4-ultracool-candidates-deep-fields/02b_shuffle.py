import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, json
from scipy.spatial import cKDTree
rng=np.random.default_rng(20261213)
def mjd_to_yr(m): return 2000.0+(m-51544.0)/365.25
def roman_red(df,prog):
    if prog=="1049": ok=(df.sn_f062>=5)&(df.sn_f158>=10)&np.isfinite(df.mag_f062)&((df.mag_f062-df.mag_f158)>=3.00)
    elif prog=="1062": ok=(df.sn_f062>=5)&(df.sn_f087>=5)&(df.sn_f158>=10)&np.isfinite(df.mag_f062)&np.isfinite(df.mag_f087)&((df.mag_f062-df.mag_f158)>=3.00)&((df.mag_f087-df.mag_f158)>=0.90)
    else: ok=(df.sn_f106>=5)&(df.sn_f129>=5)&(df.sn_f158>=10)&np.isfinite(df.mag_f106)&np.isfinite(df.mag_f129)&((df.mag_f106-df.mag_f158)>=0.90)&((df.mag_f129-df.mag_f158)>=0.60)
    return ok.fillna(False).values
out=[]
for prog in ["1049","1062","1084"]:
    g=pd.read_csv(f"work/muse_gaia4pm/gaia/gaia4_{prog}.csv")
    g=g[np.isfinite(g.phot_bp_mean_mag)&np.isfinite(g.phot_rp_mean_mag)&(g.phot_g_mean_mag<=21.5)&np.isfinite(g.pmra)&np.isfinite(g.pmdec)&np.isfinite(g.parallax)].copy()
    g["bp_rp"]=g.phot_bp_mean_mag-g.phot_rp_mean_mag
    with np.errstate(divide="ignore",invalid="ignore"):
        g["pm_snr"]=np.sqrt((g.pmra/g.pmra_error)**2+(g.pmdec/g.pmdec_error)**2); g["plx_snr"]=g.parallax/g.parallax_error
    r=pd.read_parquet(f"work/muse_gaiadr4ucool/parent/roman_{prog}.parquet")
    if prog=="1084":
        e=pd.read_csv("data/index/exposures_1084.csv"); col=[c for c in e.columns if "mjd" in c.lower()][0]; yr=mjd_to_yr(np.median(e[col].values))
    else: yr=mjd_to_yr(np.median(r.mjd.values))
    dt=yr-np.where(np.isfinite(g.ref_epoch.values),g.ref_epoch.values,2017.5)
    ga=g.ra.values+g.pmra.values*dt/(3.6e6*np.cos(np.radians(g.dec.values))); gd=g.dec.values+g.pmdec.values*dt/3.6e6
    dec0=np.radians(np.median(r.dec.values))
    treeR=cKDTree(np.column_stack([r.ra.values*np.cos(dec0),r.dec.values])); d_i,idx_i=treeR.query(np.column_stack([ga*np.cos(dec0),gd]))
    treeG=cKDTree(np.column_stack([ga*np.cos(dec0),gd])); d_j,idx_j=treeG.query(np.column_stack([r.ra.values*np.cos(dec0),r.dec.values]))
    m=(d_i*3600<=1.0)&(idx_j[idx_i]==np.arange(len(g)))
    gg=g.iloc[np.where(m)[0]].copy(); sub=r.iloc[idx_i[m]].copy()
    red=roman_red(sub,prog); finite=sub.mag_f158.notna().values
    # colour-finite for red determination: prog-specific finite mags already encoded; shuffled pool = all broad matches, permute red bool among sub where colour calculable
    if prog in ("1049","1062"): calc=np.isfinite(sub.mag_f062.values)&np.isfinite(sub.mag_f158.values)
    else: calc=np.isfinite(sub.mag_f106.values)&np.isfinite(sub.mag_f129.values)&np.isfinite(sub.mag_f158.values)
    if prog=="1062": calc=calc&np.isfinite(sub.mag_f087.values)
    gaia_ok=((gg.bp_rp.values>=2.50)&(gg.pm_snr.values>=5)&(gg.parallax.values>0)&(gg.plx_snr.values>=3))
    real=int((gaia_ok&red).sum())
    idx=np.where(calc)[0]; cnts_r=[]; cnts_g=[]
    for it in range(200):
        perm=rng.permutation(idx); red_sh=np.zeros(len(gg),dtype=bool); red_sh[idx]=red[perm]
        cnts_r.append(int((gaia_ok&red_sh).sum()))
        bp_sh=gg.bp_rp.values.copy(); bp_sh[idx]=gg.bp_rp.values[perm]
        cnts_g.append(int(((bp_sh>=2.50)&(gg.pm_snr.values>=5)&(gg.parallax.values>0)&(gg.plx_snr.values>=3)&red).sum()))
    rec={"prog":prog,"broad_matched":int(len(gg)),"colour_calc":int(calc.sum()),"real_full":real,
         "shuffle_romanred_median":float(np.median(cnts_r)),"p95":float(np.percentile(cnts_r,95)),"max":int(max(cnts_r)),
         "shuffle_bprp_median":float(np.median(cnts_g)),"p95_g":float(np.percentile(cnts_g,95)),"max_g":int(max(cnts_g))}
    out.append(rec); print(rec,flush=True)
with open("work/muse_gaiadr4ucool/results/shuffle_broad.json","w") as f: json.dump(out,f,indent=1)
