import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1"); os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..")); OUT=os.path.join(ROOT,"work/muse_lmcmira"); od=os.path.join(OUT,"epochs_parts"); os.makedirs(od,exist_ok=True)
def unit(ra,dec):
    ra=np.radians(np.asarray(ra,float)); dec=np.radians(np.asarray(dec,float)); return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
for i in range(1,19):
    det="wfi%02d"%i
    d1=pd.read_parquet(os.path.join(OUT,"epochs_d1",det+".parquet")); d0=pd.read_parquet(os.path.join(OUT,"epochs_d0",det+".parquet"))
    t0=cKDTree(unit(d0.ra.values,d0.dec.values)); dist,j=t0.query(unit(d1.ra.values,d1.dec.values))
    sep=np.degrees(dist)*3600
    t1=cKDTree(unit(d1.ra.values,d1.dec.values)); dist01,j01=t1.query(unit(d0.ra.values,d0.dec.values))
    mutual=np.zeros(len(d1),bool); ok=np.where(sep<=0.5)[0]; mutual[ok]=(j01[j[ok]]==ok)
    m1=np.full(len(d1),np.nan); m1ap=np.full(len(d1),np.nan); n1=np.zeros(len(d1),np.int32); s1=np.full(len(d1),np.nan); sid0=np.full(len(d1),-1,np.int64)
    m1[mutual]=d0.mag.values[j[mutual]]; m1ap[mutual]=d0.magap.values[j[mutual]]; n1[mutual]=d0.nval.values[j[mutual]]; s1[mutual]=d0.sat.values[j[mutual]]; sid0[mutual]=d0.sid.values[j[mutual]]
    df=pd.DataFrame(dict(det=det,sid=d1.sid.values,sid0=sid0,ra=d1.ra.values,dec=d1.dec.values,x=d1.x.values,y=d1.y.values,nn=d1.nn.values,sharp=d1.sharp.values,ext=d1.ext.values,magE1=m1.astype("f4"),magE2=d1.mag.values,magE1ap=m1ap.astype("f4"),magE2ap=d1.magap.values,n1=n1,n2=d1.nval.values,sat1=s1.astype("f4"),sat2=d1.sat.values,madf1=np.full(len(d1),np.nan,np.float32),madf2=np.full(len(d1),np.nan,np.float32),common=mutual))
    df.to_parquet(os.path.join(od,det+".parquet"))
    print(det,"common mutual<=0.5as %d/%d sepmed_matched %.3f"%(int(mutual.sum()),len(d1),float(np.median(sep[mutual])) if mutual.any() else np.nan),flush=True)
print("DONE02d")
