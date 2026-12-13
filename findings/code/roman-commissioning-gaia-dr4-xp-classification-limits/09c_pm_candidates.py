import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd, pyarrow.parquet as pq, pathlib
from scipy.spatial import cKDTree
OUT=pathlib.Path("work/muse_gaia4xp")
def sph(ra,dec):
    r=np.radians(np.asarray(ra,float)); d=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)]
def getradec(df):
    for a,b in [("ra","dec"),("a_ra","a_dec"),("e_ra","e_dec"),("r_ra","r_dec")]:
        if a in df and b in df: return df[[a,b]].rename(columns={a:"ra",b:"dec"})
    return None
U=pd.read_parquet(OUT/"classified_unique_dedupe.parquet")
U=U.rename(columns={"overlap_pm":"overlap_pm_all_catalogue"})
U["overlap_pm_candidates"]=False
files={1049:["work/pm/cosmos/cand_top.csv","work/pm/cosmos/verify_default.parquet","work/pm/cosmos/wide_pairs.csv"],
       1062:["work/pm/edfs1062/candidates.csv","work/pm/edfs1062/band_candidates.csv","work/pm/edfs1062/nisp_candidates.csv","work/pm/edfs1062/final_for_known.csv","work/pm/edfs1062/cand_known.csv"]}
for prog,fl in files.items():
    sel=U.prog.astype(str)==str(prog); sub=U[sel]; hits=np.zeros(len(sub),bool)
    for f in fl:
        try: df=pq.read_table(f).to_pandas() if f.endswith(".parquet") else pd.read_csv(f,low_memory=False)
        except Exception as e: print(prog,f,"ERR",e); continue
        t=getradec(df)
        if t is None: print(prog,f,"no ra/dec cols",list(df.columns)[:12]); continue
        t=t.dropna(); tr=cKDTree(sph(t.ra.values,t.dec.values)); dist,_=tr.query(sph(sub.ra.values,sub.dec.values),k=1); sep=dist*206265
        print(prog,f,"rows",len(t),"overlap<2as",int((sep<2).sum()),flush=True); hits|=(sep<2)
    U.loc[sel,"overlap_pm_candidates"]=hits
others=[c for c in U.columns if c.startswith("overlap_") and c not in ("overlap_any_prior","overlap_pm_all_catalogue")]
U["overlap_any_prior"]=U[others].any(axis=1)
U.to_parquet(OUT/"classified_unique_dedupe.parquet",index=False); U.to_csv(OUT/"classified_unique_dedupe.csv",index=False)
cl=U[U.claimed_unusual]
print("claimed",len(cl),"overlap_any(not pm_all)",int(cl.overlap_any_prior.sum()),"nonoverlap",int((~cl.overlap_any_prior).sum()))
print(cl.groupby(["prog","xp_class"]).size().to_string())
print({c:int(cl[c].sum()) for c in others+["overlap_pm_all_catalogue","overlap_any_prior"]})
U[U.claimed_unusual&~U.overlap_any_prior].to_csv(OUT/"claimed_prededupe_pixelset.csv",index=False)
strong=U[U.hr_wd_candidate&(U.MG_plx>=10)&(U.gaia_bp_rp<=1.0)]
print("strong HR nonoverlap:",int((~strong.overlap_any_prior).sum()),"of",len(strong))
print("done")
