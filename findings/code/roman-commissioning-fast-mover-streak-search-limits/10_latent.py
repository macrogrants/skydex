import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ.setdefault(k,"1")
import sys; sys.path.insert(0,"code")
import numpy as np, pandas as pd
from s3util import get
import pyarrow.parquet as pq
W="work/muse_streaks"
COLS=["x_psf","y_psf","psf_flux","det"]
def slim_det(prog,exp,filt,det):
    sf=(f"work/movers/cat/1020/{exp}_{str(filt).lower()}.parquet" if str(prog)=="1020" else f"{W}/cat{prog}_slim/{exp}_{str(filt).lower()}.parquet")
    if os.path.exists(sf):
        d=pd.read_parquet(sf,columns=COLS)
        return d[d["det"].values==det]
    # fetch single detector catalogue
    fl=str(filt).lower(); key=f"roman/public/{prog}/L4/{exp}_wfi{det:02d}_{fl}_cat.parquet"; dest=f"{W}/pixels/tmp/lat_{exp}_wfi{det:02d}_{fl}.parquet"
    os.makedirs(os.path.dirname(dest),exist_ok=True); get(key,dest)
    d=pq.read_table(dest,columns=COLS).to_pandas(); os.remove(dest); return d
R=pd.read_csv(f"{W}/pixel_results.csv") if os.path.exists(f"{W}/pixel_results.csv") else pd.DataFrame()
out=[]
for prog in ("1020","1084"):
    expfile=f"{W}/exposures_{prog}_all.csv" if prog=="1020" else f"{W}/exposures_1084_subset.csv"
    # full exposure list for predecessors
    full=pd.read_csv(f"data/index/exposures_{prog}.csv"); full=full[full["quality"]=="OK"].sort_values("mjd_mid").reset_index(drop=True)
    posmap={e:i for i,e in enumerate(full["exp"])}
    sel=R[R["prog"]==int(prog)] if len(R) and "prog" in R else pd.DataFrame()
    for _,r in sel.iterrows():
        exp=r["exp"]; det=int(r["det"]); x=float(r["x_psf"]); y=float(r["y_psf"]); i=posmap.get(exp,-1)
        hits=[]; checked=0; notes=[]
        for k in (i-1,i-2):
            if k<0: continue
            pe=full.loc[k,"exp"]; pf=full.loc[k,"filt"]
            try: d=slim_det(prog,pe,pf,det)
            except Exception as e: notes.append(f"pred {pe} unavailable: {e}"); continue
            checked+=1
            if len(d)==0: continue
            dd=np.hypot(d["x_psf"].values-x,d["y_psf"].values-y)
            pfv=d["psf_flux"].values.astype(float); mag=np.where(pfv>0,31.4-2.5*np.log10(np.where(pfv>0,pfv,np.nan)),np.nan)
            m=(dd<=2.0)&(mag<17)
            if m.any(): hits.append((pe,float(mag[m].min()),float(dd[m].min())))
        out.append(dict(prog=prog,exp=exp,det=det,idx=int(r["idx"]) if "idx" in r else np.nan,ra=r.get("ra"),dec=r.get("dec"),latent_checked=checked,latent_hits=len(hits),latent_detail=str(hits),notes=";".join(notes)))
O=pd.DataFrame(out); O.to_csv(f"{W}/latent_results.csv",index=False); print(O.to_string() if len(O) else "no latent rows")
