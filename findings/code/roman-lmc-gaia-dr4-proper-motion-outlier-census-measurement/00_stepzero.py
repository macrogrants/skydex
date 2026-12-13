import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Step-zero aggregates ONLY (no Gaia PM touched): Roman 1018/1006 footprint from lmcrgb matched_all (read-only).
import numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4lmcpm"); L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
df=pd.read_parquet(os.path.join(ROOT,"work/muse_lmcrgb/matched_all.parquet"))
p("matched_all rows=%d cols=%s"%(len(df),",".join(df.columns)))
common=df["common"].values.astype(bool)
valid=common&(df.n1.values>=150)&(df.n2.values>=450)
finite=np.isfinite(df.m_f106.values)&np.isfinite(df.m_f129.values)&np.isfinite(df.m_f158.values)
sn10=(df.sn_f106.values>=10)&(df.sn_f129.values>=10)&(df.sn_f158.values>=10)
sharpok=(df.sharp.values>=0.35)&(df.sharp.values<=1.10)
parentS=valid&finite&sn10&sharpok
satok=(df.sat1.values<=0.2)&(df.sat2.values<=0.2)
parentP=parentS&satok&(df.m_f158.values>=18.0)&(df.m_f158.values<=23.0)
p("common=%d valid=%d parentS=%d parentP=%d"%(common.sum(),valid.sum(),parentS.sum(),parentP.sum()))
for lab,m in [("common",common),("valid",valid),("parentS",parentS),("parentP",parentP)]:
    g=df[m]
    p("%s ra q=%s dec q=%s"%(lab,np.round(np.quantile(g.ra.values,[0,.001,.01,.5,.99,.999,1]),4),np.round(np.quantile(g.dec.values,[0,.001,.01,.5,.99,.999,1]),4)))
    p("%s median=(%.4f,%.4f) dets=%s"%(lab,float(g.ra.median()),float(g.dec.median()),sorted(g.det.unique().tolist())))
ra0=float(df[valid].ra.median()); dec0=float(df[valid].dec.median()); cosd=np.cos(np.radians(dec0))
sub=df[valid].iloc[::10]
P=np.c_[(sub.ra.values-ra0)*cosd, sub.dec.values-dec0]
from scipy.spatial import ConvexHull
hull=ConvexHull(P); verts=P[hull.vertices]
p("valid hull decim10 centre=(%.4f,%.4f) area_deg2=%.3f nverts=%d"%(ra0,dec0,hull.volume,len(verts)))
os.makedirs(os.path.join(W,"results"),exist_ok=True)
np.save(os.path.join(W,"results","footprint_hull_proj.npy"),verts)
open(os.path.join(W,"results","footprint_centre.txt"),"w").write("%f %f\n"%(ra0,dec0))
rad=np.hypot((df[valid].ra.values-ra0)*cosd, df[valid].dec.values-dec0)
p("valid radius_deg q50/90/99/100=%s"%np.round(np.quantile(rad,[.5,.9,.99,1.0]),4))
for lo in range(13,24):
    m=valid&(df.m_f158.values>=lo)&(df.m_f158.values<lo+1)
    if m.sum()==0: continue
    p("valid m158 %d-%d n=%d bothsat<=0.2 frac=%.3f"%(lo,lo+1,int(m.sum()),float(np.mean(satok[m]))))
# per-detector parentP counts (frozen split denominator, aggregate only)
for det,g in df[parentP].groupby("det"):
    p("parentP det=%s n=%d"%(det,len(g)))
ext=pd.read_parquet(os.path.join(ROOT,"work/lmcvar/ext/ext_all.parquet"))
p("ext_all rows=%d cols=%s cats=%s"%(len(ext),",".join(map(str,ext.columns)),sorted(ext.cat.unique().tolist()) if "cat" in ext else "?"))
vc=ext.groupby(["cat","vtype"]).size().reset_index(name="n").sort_values("n",ascending=False)
vc.to_csv(os.path.join(W,"results","extall_by_cat_vtype.csv"),index=False)
p(vc.head(25).to_string())
open(os.path.join(W,"00_stepzero.log.txt"),"w").write(chr(10).join(L)+chr(10))
print("DONE00")
