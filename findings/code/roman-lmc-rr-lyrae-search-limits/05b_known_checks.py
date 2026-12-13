import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_k]="1"
import sys, numpy as np, pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import rrlib as R
from scipy.spatial import cKDTree
ROOT=R.ROOT; OUT=os.path.join(R.WORK,"results")
cand=pd.read_csv(os.path.join(OUT,"catalogue_passers.csv")) if os.path.exists(os.path.join(OUT,"catalogue_passers.csv")) else pd.DataFrame()
log=[]
def unit(ra,dec):
    ra=np.radians(ra); dec=np.radians(dec); return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
def chord(a): return 2*np.sin(np.radians(a/3600)/2)
def cone(df):
    if len(cand)==0 or df is None or len(df)==0: return np.full(len(cand),-1),np.full(len(cand),np.nan)
    t=cKDTree(unit(df["ra"].values,df["dec"].values))
    d,j=t.query(unit(cand.ra.values,cand.dec.values),distance_upper_bound=chord(1.0))
    ok=np.isfinite(d); return np.where(ok,j,-1),np.where(ok,np.degrees(2*np.arcsin(np.clip(d,0,2)/2))*3600,np.nan)
res=cand.copy() if len(cand) else pd.DataFrame(columns=["det","sid","ra","dec"])
def addcheck(name,df,label):
    global res
    if df is None:
        log.append(dict(check=name,status="not_checked",reason=label)); return
    j,sep=cone(df); res[name+"_sep"]=sep
    key="name" if "name" in df else None
    res[name+"_id"]=[str(df[key].values[k]) if (k>=0 and key) else "" for k in j]
    res[name+"_match"]=(j>=0)
    log.append(dict(check=name,status="done",reason=label,n_match=int((j>=0).sum())))
for nm,path in [("OGLE4_RRL","xm_OGLE4.parquet"),("VMC","xm_VMC.parquet"),("VSX","xm_VSX.parquet"),("GaiaDR3var","xm_GaiaDR3var.parquet")]:
    try:
        d=pd.read_parquet(os.path.join(ROOT,"work/lmcvar/sel",path),columns=["name","ra","dec"])
        if nm=="OGLE4_RRL": d=d[d["name"].str.contains("RRLYR",na=False)]
        addcheck(nm,d,"work/lmcvar/sel/"+path+" 1arcsec cone 2026-12-12")
    except Exception as e: addcheck(nm,None,repr(e))
try:
    c=pd.read_parquet(os.path.join(ROOT,"work/lmcvar/sel/catalogue_periodic.parquet"),columns=["det","sid","cls","ra","dec"])
    cc=c[["ra","dec"]].copy(); cc["name"]=c.cls.values
    addcheck("lmcvar_catalogue_bypos",cc,"1arcsec")
    res["lmcvar_det_sid"]=[len(c[(c.det==d)&(c.sid==s)])>0 for d,s in zip(res.det.values,res.sid.values)] if len(res) else []
    log.append(dict(check="lmcvar_det_sid",status="done",reason="exact det/sid",n_match=int(res["lmcvar_det_sid"].sum()) if len(res) else 0))
except Exception as e: log.append(dict(check="lmcvar_catalogue",status="not_checked",reason=repr(e)))
res.to_csv(os.path.join(OUT,"known_checks.csv"),index=False)
pd.DataFrame(log).to_csv(os.path.join(OUT,"known_checks_log.csv"),index=False)
print(pd.DataFrame(log).to_string(index=False)); print("rows",len(res))
