import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
try:
    from astropy.cosmology import FlatLambdaCDM
    cosmo=FlatLambdaCDM(H0=70,Om0=0.3)
    have_cosmo=True
except Exception as e:
    print("astropy cosmology unavailable",e,flush=True); have_cosmo=False
jel=pd.read_csv("work/muse_jellyfish/results/clusters_frozen.csv")
sb=pd.read_csv("work/muse_clusterLF/results/simbad_byname.csv")
sbm={r.cluster_id:r for _,r in sb.iterrows()}
rows=[]
for _,r in jel.iterrows():
    cid=str(r.cluster_id); prog=str(r.prog)
    parent_ra=float(r.ra); parent_dec=float(r.dec)
    if cid=="Abell3128":
        cra,cdec=52.46083,-52.58000
        z=0.060141; zsrc="task brief z=0.060141; SIMBAD resolver ACO 3128 z=0.0594+-0.0050 2022A&A...658A..59X"
        name="Abell 3128 = ACO 3128"
    else:
        cra,cdec=parent_ra,parent_dec
        s=sbm.get(cid)
        z=float(s.rvz) if s is not None and pd.notna(s.rvz) else np.nan
        zsrc="SIMBAD TAP by-name rvz_redshift" if pd.notna(z) else "SIMBAD row exists, rvz_redshift NaN"
        name=str(r["name"])
    cand=pd.read_csv("work/muse_clusters/results/candidates3_"+prog+".csv")
    cand=cand[cand["mode"]=="real"].copy()
    sep=np.hypot((cand.ra.values-cra)*np.cos(np.radians(cdec)),cand.dec.values-cdec)*3600
    if cid=="Abell3128":
        j=int(np.argmin(sep)); c1c=float(cand.cen.values[j]); csep=float(sep[j]); crow=cand.iloc[j]
        note="nearest real v3 candidate to ACO centre" if csep<=300 else "fallback distance>300arcsec recorded"
        if csep>300: c1c=1.50
    else:
        j=int(np.argmin(sep)); c1c=float(cand.cen.values[j]); csep=float(sep[j]); crow=cand.iloc[j]
        note="exact parent peak match" if csep<1.0 else "nearest real v3 candidate, sep recorded"
    dm=np.nan; dl=np.nan
    if have_cosmo and pd.notna(z):
        dm=float(cosmo.distmod(z).value); dl=float(cosmo.luminosity_distance(z).to("Mpc").value)
    rows.append(dict(cluster_id=cid,prog=prog,name=name,ra_used=cra,dec_used=cdec,parent_ra=parent_ra,parent_dec=parent_dec,z=z,z_src=zsrc,DM=dm,DL_Mpc=dl,C1c=c1c,C1c_sep_arcsec=csep,C1c_S=float(crow.S),C1c_note=note,short_filt=("f106" if prog=="1084" else "f062")))
    print(cid,"z",z,"C1c",c1c,"sep",round(csep,2),"DM",dm,flush=True)
out=pd.DataFrame(rows)
out.to_csv("work/muse_clusterLF/results/clusters_final.csv",index=False)
print(out.to_string(),flush=True)
