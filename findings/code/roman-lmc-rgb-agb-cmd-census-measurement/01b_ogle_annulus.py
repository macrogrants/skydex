import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Amendment A1 descriptive supplement: OGLE colour capture on common-matched sample
# plus finer Tier P radius bins. No frozen box or tier changed.
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..")); W=os.path.join(ROOT,"work/muse_lmcrgb")
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
def unit(ra,dec):
    ra=np.radians(np.asarray(ra,float)); dec=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
df=pd.read_parquet(os.path.join(W,"matched_all.parquet"))
ra0,dec0=80.3472,-69.5552; cosd=np.cos(np.radians(dec0))
df["radius_deg"]=np.hypot((df.ra.values-ra0)*cosd,df.dec.values-dec0)
common=df[df["common"].values].reset_index(drop=True)
p("common rows %d"%len(common))
def boxG(c106,c129):
    return (c106>=0.15)&(c106<=0.70)&(c129>=0.08)&(c129<=0.45)
common["inG"]=boxG(common.c106_158.values,common.c129_158.values)
tierPmask=(common.n1.values>=150)&(common.n2.values>=450)&np.isfinite(common.m_f106.values)&np.isfinite(common.m_f129.values)&np.isfinite(common.m_f158.values)&(common.sn_f106.values>=10)&(common.sn_f129.values>=10)&(common.sn_f158.values>=10)&(common.sharp.values>=0.35)&(common.sharp.values<=1.10)&(common.sat1.values<=0.2)&(common.sat2.values<=0.2)&(common.m_f158.values>=18.0)&(common.m_f158.values<=23.0)
common["inTierP"]=tierPmask
ext=pd.read_parquet(os.path.join(ROOT,"work/lmcvar/ext/ext_all.parquet"))
groups={
 "OGLE3_OSARG_RGB": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("OSARG RGB",na=False)],
 "OGLE3_OSARG_AGB": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("OSARG AGB",na=False)],
 "EROS2_OSARG_RGB": ext[(ext.cat=="EROS2")&ext.vtype.str.contains("RGB",na=False)&ext.vtype.str.contains("OSARG",na=False)],
 "EROS2_OSARG_AGB": ext[(ext.cat=="EROS2")&ext.vtype.str.contains("AGB",na=False)&ext.vtype.str.contains("OSARG",na=False)],
 "OGLE3_Mira": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("Mira",na=False)],
 "OGLE3_SRV": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("SRV",na=False)],
 "Gaia_LPV": ext[(ext.cat=="GaiaDR3var")&(ext.vtype=="LPV")],
 "OGLE4_RRLYR_neg": ext[(ext.cat=="OGLE4")&ext.vtype.str.contains("rrlyr",na=False)],
}
tree=cKDTree(unit(common.ra.values,common.dec.values)); rad1=2*np.sin(np.radians(1.0/3600)/2)
rows=[]
for lab,g in groups.items():
    d,j=tree.query(unit(g.ra.values,g.dec.values),distance_upper_bound=rad1); ok=np.isfinite(d)
    dra=dde=0.0
    if ok.sum()>10:
        mm=common.m_f158.values[j[ok]]<19
        if mm.sum()>=10:
            jj=j[ok][mm]; dra=float(np.median((g.ra.values[ok][mm]-common.ra.values[jj])*cosd)); dde=float(np.median(g.dec.values[ok][mm]-common.dec.values[jj]))
    d2,j2=tree.query(unit(g.ra.values-dra/cosd,g.dec.values-dde),distance_upper_bound=rad1); ok2=np.isfinite(d2)
    m=common.iloc[j2[ok2]]
    fin=np.isfinite(m.c106_158.values)&np.isfinite(m.c129_158.values)
    r=dict(group=lab,ext_n=len(g),matched_common_1as=int(ok2.sum()),offset_dra_as=dra*3600,offset_ddec_as=dde*3600,n_bothcolours_finite=int(fin.sum()),n_in_boxG=int(m.inG.values[fin].sum()) if fin.any() else 0,frac_boxG_of_finite=float(m.inG.values[fin].mean()) if fin.any() else np.nan,n_in_tierP=int(m.inTierP.sum()),frac_tierP_of_matched=float(m.inTierP.mean()) if len(m) else np.nan,med_m158=float(np.nanmedian(m.m_f158)) if len(m) else np.nan,frac_bothsat_le02=float(np.mean((m.sat1.values<=0.2)&(m.sat2.values<=0.2))) if len(m) else np.nan)
    rows.append(r); p("OGLEcommon %s ext=%d matched=%d bothfin=%d inG=%d fracG=%.3f tierP=%d fracTP=%.3f medm158=%.2f satbothle=%.3f"%(lab,len(g),r["matched_common_1as"],r["n_bothcolours_finite"],r["n_in_boxG"],r["frac_boxG_of_finite"],r["n_in_tierP"],r["frac_tierP_of_matched"],r["med_m158"],r["frac_bothsat_le02"]))
pd.DataFrame(rows).to_csv(os.path.join(W,"ogle_recovery_common.csv"),index=False)
# descriptive finer annuli on Tier P
sub=df[tierPmask].copy() if False else None
# recompute TierP on full df for annuli (same flags)
valid=(df["common"].values)&(df.n1.values>=150)&(df.n2.values>=450)&np.isfinite(df.m_f106.values)&np.isfinite(df.m_f129.values)&np.isfinite(df.m_f158.values)&(df.sn_f106.values>=10)&(df.sn_f129.values>=10)&(df.sn_f158.values>=10)&(df.sharp.values>=0.35)&(df.sharp.values<=1.10)&(df.sat1.values<=0.2)&(df.sat2.values<=0.2)&(df.m_f158.values>=18.0)&(df.m_f158.values<=23.0)
sub=df[valid].copy(); sub["inG"]=boxG(sub.c106_158.values,sub.c129_158.values)
p("TierP rows %d inG %d maxradius %.3f"%(len(sub),int(sub.inG.sum()),float(sub.radius_deg.max())))
rows=[]
for lab,a,b in [("r_lt0.15",0,0.15),("r_0.15_0.25",0.15,0.25),("r_0.25_0.35",0.25,0.35),("r_gt0.35",0.35,10.0)]:
    g=sub[(sub.radius_deg.values>=a)&(sub.radius_deg.values<b)]
    rows.append(dict(annulus_desc=lab,r_lo=a,r_hi=b,n_parentP=len(g),n_boxG=int(g.inG.sum()),frac_boxG=float(g.inG.mean()) if len(g) else np.nan,med_m158=float(np.nanmedian(g.m_f158)) if len(g) else np.nan))
    p("desc annulus %s nP=%d boxG=%d frac=%.4f"%(lab,len(g),int(g.inG.sum()),rows[-1]["frac_boxG"]))
try:
    from scipy.spatial import ConvexHull
    from matplotlib.path import Path
    samp=sub.iloc[::20]; P=np.c_[samp.ra.values,samp.dec.values]; hull=P[ConvexHull(P).vertices]
    gx,gy=np.meshgrid(np.arange(78.0,82.51,0.01),np.arange(-71.6,-67.4,0.01)); pts=np.c_[gx.ravel(),gy.ravel()]
    inside=Path(hull).contains_points(pts); gr=np.hypot((pts[:,0]-ra0)*cosd,pts[:,1]-dec0)
    ann=pd.DataFrame(rows); areas={}
    for lab,a,b in [("r_lt0.15",0,0.15),("r_0.15_0.25",0.15,0.25),("r_0.25_0.35",0.25,0.35),("r_gt0.35",0.35,10.0)]:
        areas[lab]=float(np.sum(inside&(gr>=a)&(gr<b))*0.0001)
    ann["area_deg2_grid_hullapprox"]=ann.annulus_desc.map(areas); ann["surfden_boxG_per_deg2"]=ann.n_boxG/ann.area_deg2_grid_hullapprox; ann["surfden_parentP_per_deg2"]=ann.n_parentP/ann.area_deg2_grid_hullapprox
    p("desc areas %s"%str(areas)); rows=ann.to_dict("records")
except Exception as ex: p("desc area failed %r"%(ex,))
pd.DataFrame(rows).to_csv(os.path.join(W,"annulus_descriptive.csv"),index=False)
open(os.path.join(W,"01b.log.txt"),"w").write(chr(10).join(L)+chr(10))
print("DONE01b")
