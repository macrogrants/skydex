import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Step-zero aggregates ONLY (no DR4 cone counts, no Roman-DR4 matching):
# Roman matched_all footprint/tiers/colour locus by mag bin, hull, ext_all summary.
import numpy as np, pandas as pd
from scipy.spatial import ConvexHull
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4nsslmc"); RES=os.path.join(W,"results"); os.makedirs(RES,exist_ok=True)
L=[]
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
p("common=%d valid=%d parentS=%d parentP=%d"%(int(common.sum()),int(valid.sum()),int(parentS.sum()),int(parentP.sum())))
ra0=float(df[valid].ra.median()); dec0=float(df[valid].dec.median()); cosd=float(np.cos(np.radians(dec0)))
for lab,m in [("common",common),("valid",valid),("parentS",parentS),("parentP",parentP)]:
    g=df[m]
    p("%s ra q=%s dec q=%s"%(lab,np.round(np.quantile(g.ra.values,[0,.001,.5,.999,1]),4),np.round(np.quantile(g.dec.values,[0,.001,.5,.999,1]),4)))
sub=df[valid].iloc[::10]
P=np.c_[(sub.ra.values-ra0)*cosd, sub.dec.values-dec0]
hull=ConvexHull(P); verts=P[hull.vertices]
p("hull centre=(%.6f,%.6f) area_deg2=%.4f nverts=%d"%(ra0,dec0,hull.volume,len(verts)))
np.save(os.path.join(RES,"footprint_hull_proj.npy"),verts)
open(os.path.join(RES,"footprint_centre.txt"),"w").write("%f %f\n"%(ra0,dec0))
rad=np.hypot((df[valid].ra.values-ra0)*cosd, df[valid].dec.values-dec0)
p("valid radius_deg q50/90/99/100=%s"%np.round(np.quantile(rad,[.5,.9,.99,1.0]),4))
# colour locus + epoch offset by F158 bin, parentP (unsaturated) and parentS
rows=[]
for tier_name,tier in [("P",parentP),("S",parentS)]:
    for lo in np.arange(13.0,24.0,1.0):
        m=tier&(df.m_f158.values>=lo)&(df.m_f158.values<lo+1)
        n=int(m.sum())
        if n<20: continue
        def q(col):
            x=df[col].values[m]; x=x[np.isfinite(x)]
            return (float(np.median(x)),float(np.quantile(x,0.05)),float(np.quantile(x,0.95))) if len(x) else (np.nan,np.nan,np.nan)
        c062=q("c062_158"); c106=q("c106_158"); c129=q("c129_158")
        off=df.mean1018.values[m]-df.m_f158.values[m]; off=off[np.isfinite(off)]
        r=dict(tier=tier_name,lo=lo,hi=lo+1,n=n,
          c062_med=c062[0],c062_q05=c062[1],c062_q95=c062[2],
          c106_med=c106[0],c106_q05=c106[1],c106_q95=c106[2],
          c129_med=c129[0],c129_q05=c129[1],c129_q95=c129[2],
          epoch_off_med=float(np.median(off)) if len(off) else np.nan,
          epoch_off_q05=float(np.quantile(off,0.05)) if len(off) else np.nan,
          epoch_off_q95=float(np.quantile(off,0.95)) if len(off) else np.nan,
          sharp_med=float(np.nanmedian(df.sharp.values[m])))
        rows.append(r)
        p("tier%s F158 %.0f-%.0f n=%d c062med=%.3f c106med=%.3f c129med=%.3f epochOffMed=%.3f sharpMed=%.3f"%(tier_name,lo,lo+1,n,c062[0],c106[0],c129[0],r["epoch_off_med"],r["sharp_med"]))
pd.DataFrame(rows).to_csv(os.path.join(RES,"colour_locus_by_magbin.csv"),index=False)
# saturation by F158 (valid)
for lo in range(13,24):
    m=valid&(df.m_f158.values>=lo)&(df.m_f158.values<lo+1)
    if m.sum(): p("valid F158 %d-%d n=%d bothsat<=0.2 frac=%.3f"%(lo,lo+1,int(m.sum()),float(np.mean(satok[m]))))
ext=pd.read_parquet(os.path.join(ROOT,"work/lmcvar/ext/ext_all.parquet"))
p("ext_all rows=%d cols=%s"%(len(ext),",".join(ext.columns)))
vc=ext.groupby(["cat","vtype"]).size().reset_index(name="n").sort_values("n",ascending=False)
vc.to_csv(os.path.join(RES,"extall_by_cat_vtype.csv"),index=False)
p(vc.head(30).to_string())
open(os.path.join(W,"00_stepzero.log.txt"),"w").write(chr(10).join(L)+chr(10))
print("DONE00")
