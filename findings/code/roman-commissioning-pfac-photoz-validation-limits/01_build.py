import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
os.makedirs("work/muse_photoz", exist_ok=True)
FILTS=["f087","f106","f129","f158","f184"]
cols=["ra","dec","cell","x","y"]+[f"{p}_{f}" for f in FILTS for p in ("f2","e2","ncov","snmax")]+["r50_f158","ext_f158","t0_f158","t1_f158","tc0_f158","tc1_f158"]
parts=[]
for i in range(4):
    d=pd.read_parquet(f"work/highz/master/1084_{i}.parquet", columns=cols)
    parts.append(d); print("part",i,len(d),flush=True)
M=pd.concat(parts,ignore_index=True); del parts
print("master total",len(M))
for f in FILTS:
    f2=M[f"f2_{f}"].to_numpy(float); e2=M[f"e2_{f}"].to_numpy(float)
    with np.errstate(divide="ignore",invalid="ignore"):
        M[f"sn_{f}"]=np.where(np.isfinite(f2)&np.isfinite(e2)&(e2>0), f2/e2, np.nan)
        M[f"m_{f}"]=31.4-2.5*np.log10(np.where(f2>0,f2,np.nan))
M["sid"]=np.arange(len(M))
cutflow=[("master",len(M))]
def keep(name,mask):
    global M
    n=int(mask.sum()); cutflow.append((name+"_kept",n)); cutflow.append((name+"_dropped",len(M)-n))
    M=M[mask].reset_index(drop=True); print(name,len(M),flush=True)
keep("c1_edge", np.isfinite(M.ra)&np.isfinite(M.dec)&(M.x>=100)&(M.x<4900)&(M.y>=100)&(M.y<4900))
keep("c2_mag_sn158", (M.m_f158>=17)&(M.m_f158<=24)&(M.sn_f158>=8))
sn5=np.column_stack([(M[f"sn_{f}"].to_numpy()>=5)&np.isfinite(M[f"sn_{f}"].to_numpy()) for f in FILTS])
M["nfilt_sn5"]=sn5.sum(axis=1)
keep("c3_ge4filt_sn5", M.nfilt_sn5>=4)
keep("c4_extended", M.ext_f158>=0.5)
# colours present where both filters SN>=5 and finite mag
def col(a,b):
    ok=(M[f"sn_{a}"]>=5)&(M[f"sn_{b}"]>=5)&np.isfinite(M[f"m_{a}"])&np.isfinite(M[f"m_{b}"])
    return np.where(ok, M[f"m_{a}"].to_numpy()-M[f"m_{b}"].to_numpy(), np.nan)
M["c087_106"]=col("f087","f106"); M["c106_129"]=col("f106","f129"); M["c129_158"]=col("f129","f158"); M["c158_184"]=col("f158","f184")
M["ncol"]=np.isfinite(M[["c087_106","c106_129","c129_158","c158_184"]].to_numpy()).sum(axis=1)
keep("c5_ncol_ge2", M.ncol>=2)
M["single_visit"]=(M.ncov_f158.fillna(0)<2)
pd.DataFrame(cutflow,columns=["stage","n"]).to_csv("work/muse_photoz/cutflow_sample.csv",index=False)
outcols=["sid","ra","dec","cell","x","y","nfilt_sn5","ncol","single_visit","ncov_f158","ext_f158","r50_f158","t0_f158","t1_f158"]+[f"m_{f}" for f in FILTS]+[f"sn_{f}" for f in FILTS]+["c087_106","c106_129","c129_158","c158_184"]
S=M[outcols].copy(); S.to_parquet("work/muse_photoz/sample.parquet",index=False)
print("sample",len(S)); print(S.ncol.value_counts().sort_index().to_dict()); print("single_visit",int(S.single_visit.sum()))
# ---- DESI validation ----
D=pd.read_csv("work/highz/spec/field_redshifts_desi.csv")
print("DESI rows",len(D), D.spectype.value_counts().to_dict())
steps=[("desi_all",len(D))]
d1=D[(D.zwarn==0)&(D.spectype=="GALAXY")&(D.z>0.05)&(D.z<0.5)&(D.deltachi2>100)].copy(); steps.append(("desi_wave1_cuts",len(d1)))
# match to MASTER (all rows, before sample cuts) using full M? M now sample-filtered; rematch to sample for V, and to master for attrition via sid? Use sample S positions (V defined as passing S anyway)
cd=np.cos(np.radians(73.0)); tree=cKDTree(np.c_[S.ra.values*cd,S.dec.values])
rows=[]
for r in d1.itertuples():
    dist,i=tree.query([r.mean_fiber_ra*cd,r.mean_fiber_dec])
    sep=dist*3600
    if sep<2.0:
        rows.append(dict(targetid=int(r.targetid),z_spec=r.z,zerr=r.zerr,deltachi2=r.deltachi2,sep_arcsec=sep,sid=int(S.sid.values[i])))
V=pd.DataFrame(rows); steps.append(("desi_matched_in_sample_2as",len(V)))
V=V.sort_values("targetid").reset_index(drop=True)
V["split_idx"]=np.arange(len(V)); V["split"]=np.where(V.split_idx%2==0,"train","test")
V=V.merge(S,on="sid",how="left")
V.to_csv("work/muse_photoz/validation.csv",index=False)
pd.DataFrame(steps,columns=["stage","n"]).to_csv("work/muse_photoz/cutflow_validation.csv",index=False)
print(V.split.value_counts().to_dict()); print(V[["z_spec","m_f158","ncol"]].describe().to_string())
print("DESI not in V:", len(d1)-len(V))
# saved excluded DESI list (wave1-cut failures) for report
ex=D[~D.targetid.isin(set(d1.targetid))]; ex.to_csv("work/muse_photoz/desi_excluded_by_wave1cuts.csv",index=False)
print("excluded_by_wave1cuts",len(ex), ex.spectype.value_counts().to_dict())
