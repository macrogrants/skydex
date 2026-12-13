import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd, pyarrow.parquet as pq, pathlib
from scipy.spatial import cKDTree
OUT=pathlib.Path("work/muse_gaia4xp")
def sph(ra,dec):
    r=np.radians(np.asarray(ra,float)); d=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)]
U=pd.read_parquet(OUT/"classified_unique_dedupe.parquet")
U["overlap_pm"]=False
for prog,path,cols in [(1049,"work/pm/cosmos/pm_all.parquet",("a_ra","a_dec")),(1062,"work/pm/edfs1062/pm_all.parquet",("e_ra","e_dec"))]:
    pm=pq.read_table(path).to_pandas()
    tab=pm[list(cols)].dropna(); print(prog,"pm rows",len(pm),"with pos",len(tab),cols)
    sel=U.prog.astype(str)==str(prog); sub=U[sel]
    tr=cKDTree(sph(tab[cols[0]].values,tab[cols[1]].values)); dist,_=tr.query(sph(sub.ra.values,sub.dec.values),k=1); sep=dist*206265
    U.loc[sel,"overlap_pm"]=(sep<2.0); print(prog,"overlap_pm<2as",int((sep<2).sum()))
# 1084: no pm_all found in work/pm for PFAC in this search (recorded)
others=[c for c in U.columns if c.startswith("overlap_") and c!="overlap_any_prior"]
U["overlap_any_prior"]=U[others].any(axis=1)
U.to_parquet(OUT/"classified_unique_dedupe.parquet",index=False); U.to_csv(OUT/"classified_unique_dedupe.csv",index=False)
cl=U[U.claimed_unusual]
print("claimed unusual",len(cl),"overlap_any_prior",int(cl.overlap_any_prior.sum()),"nonoverlap",int((~cl.overlap_any_prior).sum()))
print(cl.groupby(["prog","xp_class"]).size().to_string())
print("overlap breakdown claimed:",{c:int(cl[c].sum()) for c in others+["overlap_any_prior"]})
U[U.claimed_unusual&~U.overlap_any_prior].to_csv(OUT/"claimed_prededupe_pixelset.csv",index=False)
# strong HR WD-region diagnostic: MG>=10, bp<=1.0, P3
strong=U[U.hr_wd_candidate&(U.MG_plx>=10)&(U.gaia_bp_rp<=1.0)]
print("\nstrong HR MG>=10 bp<=1:",len(strong))
print(strong[["prog","ra","dec","gaia_phot_g_mean_mag","gaia_bp_rp","MG_plx","plxsn","xp_teff","xp_logg","xp_class","overlap_any_prior"]].to_string())
print("done")
