import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[v]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from astropy.time import Time
root="."; W=f"{root}/work/muse_eclipticpm"
REFYR=float(Time(61341.64,format="mjd").decimalyear)
g=pd.read_csv(f"{root}/work/muse_gaiadr4ecliptic/gaia/dr4_s1020_p04.csv")
dt=REFYR-g.ref_epoch.fillna(2017.5).values
g["pra"]=g.ra.values+np.where(np.isfinite(g.pmra.values),g.pmra.values,0)*dt/3.6e6/np.cos(np.deg2rad(g.dec.values))
g["pdec"]=g.dec.values+np.where(np.isfinite(g.pmdec.values),g.pmdec.values,0)*dt/3.6e6
g["pm_tot"]=np.hypot(g.pmra,g.pmdec)
sig=np.sqrt((g.pmra.values*g.pmra_error.values)**2+(g.pmdec.values*g.pmdec_error.values)**2)/np.maximum(g.pm_tot.values,1e-9)
g["pm_snr"]=g.pm_tot.values/np.where(sig>0,sig,np.nan); g["pm_sig"]=sig
hi=g[(g.pm_tot>=300)&(g.pm_snr>=5)]
print("hiPM DR4 source(s):\n",hi.to_string(),flush=True)
pm=pd.read_parquet(f"{W}/pm_p04.parquet")
xy=np.c_[(g.pra.values*np.cos(np.deg2rad(g.pdec.values)))*3600,g.pdec.values*3600]
tree=cKDTree(xy)
q=np.c_[(pm.ra.values*np.cos(np.deg2rad(pm.dec.values)))*3600,pm.dec.values*3600]
dist,idx=tree.query(q,k=1)
pm["g_sep"]=dist; pm["g_id"]=g.source_id.values[idx]; pm["g_pmE"]=g.pmra.values[idx]; pm["g_pmN"]=g.pmdec.values[idx]
pm["g_snr"]=g.pm_snr.values[idx]; pm["g_tot"]=g.pm_tot.values[idx]
m=pm[(pm.g_sep<1.0)&(pm.g_snr>=5)].copy()
print(f"eligible matched Gaia SNR>=5 <1arcsec: {len(m)}/{len(pm)}",flush=True)
for ax,rc,gc,sc in (("E","pmE","g_pmE","sE"),("N","pmN","g_pmN","sN")):
    diff=m[rc]-m[gc]; z=diff/m[sc]
    mad=1.4826*np.median(np.abs(diff-np.median(diff)))
    print(f" axis{ax}: median diff {np.median(diff):.1f} MADsig diff {mad:.1f} mas/yr; median formal {np.median(m[sc]):.1f}; MAD z {1.4826*np.median(np.abs(z-np.median(z))):.2f}; frac |z|>3 {(np.abs(z)>3).mean():.3f} |z|>5 {(np.abs(z)>5).mean():.3f}",flush=True)
m["dmu"]=np.hypot(m.pmE-m.g_pmE,m.pmN-m.g_pmN)
print("Roman-Gaia PM diff percentiles 50/90/99:",np.percentile(m.dmu,[50,90,99]).round(1),flush=True)
# hiPM source nearest cluster
if len(hi):
    r=hi.iloc[0]
    xy2=np.c_[(pm.ra.values*np.cos(np.deg2rad(pm.dec.values)))*3600,pm.dec.values*3600]
    dd,j=cKDTree(xy2).query([(r.pra*np.cos(np.deg2rad(r.pdec)))*3600,r.pdec*3600],k=3)
    print("nearest clusters to hiPM Gaia src (arcsec, ids):",dd[0],pm.id.values[j],flush=True)
    print(pm.iloc[j][["id","ra","dec","pmE","pmN","mu","S","ab_use","gate"]].to_string(),flush=True)
    print("gaia hiPM pm:",r.pmra,r.pmdec,"G",r.phot_g_mean_mag,flush=True)
# spatial: passers vs eligible density by quadrant
pas=pm[pm.gate]
print("passers ra/dec range:",pas.ra.min(),pas.ra.max(),pas.dec.min(),pas.dec.max(),flush=True)
print("median pm of gated:",np.median(pas.pmE),np.median(pas.pmN),flush=True)
# ABSENT passers nearest Gaia sep
V=pd.read_csv(f"{W}/gaia_verdicts.csv")
print(V[(V.gate)&(V.verdict=="ABSENT")][["id","dr4_sep1","dr3_sep1","dr4_G"]].to_string(),flush=True)
m.to_csv(f"{W}/gaia_matched_all.csv",index=False)
print("DONE diag")
