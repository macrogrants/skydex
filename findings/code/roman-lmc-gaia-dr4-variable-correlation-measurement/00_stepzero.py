import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Step-zero aggregates ONLY (no DR4 data touched): Roman 1018/1006 footprint from lmcrgb matched_all (read-only),
# DR3 on-disk gaia_vari astrometry audit vs Roman (radius justification), OGLE/VMC ext_all summary.
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4varlmc"); L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
def unit(ra,dec):
    ra=np.radians(np.asarray(ra,float)); dec=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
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
    p("%s ra q[0,.001,.01,.5,.99,.999,1]=%s dec q=%s"%(lab,np.round(np.quantile(g.ra.values,[0,.001,.01,.5,.99,.999,1]),4),np.round(np.quantile(g.dec.values,[0,.001,.01,.5,.99,.999,1]),4)))
    p("%s median(ra,dec)=(%.4f,%.4f) dets=%s"%(lab,float(g.ra.median()),float(g.dec.median()),sorted(g.det.unique().tolist())))
# projected hull of valid (decimated) in tangent plane about median centre
ra0=float(df[valid].ra.median()); dec0=float(df[valid].dec.median()); cosd=np.cos(np.radians(dec0))
sub=df[valid].iloc[::10]
P=np.c_[(sub.ra.values-ra0)*cosd, sub.dec.values-dec0]
from scipy.spatial import ConvexHull
hull=ConvexHull(P); verts=P[hull.vertices]
p("valid hull (decim10) centre=(%.4f,%.4f) area_deg2=%.3f nverts=%d"%(ra0,dec0,hull.volume, len(verts)))
p("hull verts projected deg: minx=%.3f maxx=%.3f miny=%.3f maxy=%.3f"%(verts[:,0].min(),verts[:,0].max(),verts[:,1].min(),verts[:,1].max()))
np.save(os.path.join(W,"results","footprint_hull_proj.npy"), verts)
open(os.path.join(W,"results","footprint_centre.txt"),"w").write("%f %f\n"%(ra0,dec0))
# radius from centre covering valid hull
rad=np.hypot((df[valid].ra.values-ra0)*cosd, df[valid].dec.values-dec0)
p("valid radius_deg quantiles 50/90/99/100 = %s"%np.round(np.quantile(rad,[.5,.9,.99,1.0]),4))
# saturation tiers by m158 (re-tabulate aggregate)
for lo in range(13,24):
    m=valid&(df.m_f158.values>=lo)&(df.m_f158.values<lo+1)
    if m.sum()==0: continue
    p("valid m158 %d-%d n=%d bothsat<=0.2 frac=%.3f"%(lo,lo+1,int(m.sum()),float(np.mean(satok[m]))))
# HB box (lmcrrlyr frozen) and Cepheid strip box (lmcceph frozen) counts on parentS/P - aggregates only, no DR4
hb=(df.mean1018.values>=19.0)&(df.mean1018.values<=20.6)&(df.c062_158.values>=-0.90)&(df.c062_158.values<=0.30)
strip=(df.c106_158.values>=-0.45)&(df.c106_158.values<=0.10)&(df.c129_158.values>=-0.28)&(df.c129_158.values<=0.06)
p("HBbox(lmcrrlyr: mean1018 19-20.6, c062 -0.9..0.3) in valid=%d parentS=%d parentP=%d"%(int((valid&hb).sum()),int((parentS&hb).sum()),int((parentP&hb).sum())))
p("CEPstrip(lmcceph) in parentS=%d parentP=%d"%(int((parentS&strip).sum()),int((parentP&strip).sum())))
# Astrometry audit: on-disk DR3 gaia_vari (epoch 2016.0) vs Roman common rows, raw vs PM-propagated to 2026.91
g=pd.read_csv(os.path.join(ROOT,"work/lmcvar/ext/gaia_vari.csv"))
p("DR3 gaia_vari on-disk rows=%d pm finite=%d"%(len(g),int((np.isfinite(g.pmra)&np.isfinite(g.pmdec)).sum())))
base=df[common].reset_index(drop=True)
tree=cKDTree(unit(base.ra.values,base.dec.values))
def medsep(ra,dec,lab):
    d,j=tree.query(unit(ra,dec),distance_upper_bound=2*np.sin(np.radians(1.0/3600)/2))
    ok=np.isfinite(d); sep=d[ok]*206265.0
    p("%s within1as=%d median_as=%.4f p90=%.4f frac<=0.3as=%.3f meddra_as=%.4f medddec_as=%.4f"%(lab,int(ok.sum()),float(np.median(sep)) if len(sep) else np.nan,float(np.quantile(sep,.9)) if len(sep) else np.nan,float(np.mean(sep<=0.3)) if len(sep) else np.nan,
      float(np.median((ra[ok]-base.ra.values[j[ok]])*cosd*3600)) if ok.sum() else np.nan, float(np.median((dec[ok]-base.dec.values[j[ok]])*3600)) if ok.sum() else np.nan))
    return ok
gg=g[np.isfinite(g.pmra)&np.isfinite(g.pmdec)].copy()
medsep(gg.ra.values,gg.dec.values,"DR3 raw (no PM prop)")
dt=2026.91-2016.0
ra_p=gg.ra.values+(gg.pmra.values*dt/3600000.0)/np.cos(np.radians(gg.dec.values))
dec_p=gg.dec.values+gg.pmdec.values*dt/3600000.0
medsep(ra_p,dec_p,"DR3 PM-propagated to 2026.91")
# OGLE/VMC ext_all summary
ext=pd.read_parquet(os.path.join(ROOT,"work/lmcvar/ext/ext_all.parquet"))
p("ext_all rows=%d"%len(ext))
vc=ext.groupby(["cat","vtype"]).size().reset_index(name="n").sort_values("n",ascending=False)
vc.to_csv(os.path.join(W,"results","extall_by_cat_vtype.csv"),index=False)
p(vc.head(40).to_string())
open(os.path.join(W,"00_stepzero.log.txt"),"w").write(chr(10).join(L)+chr(10))
print("DONE00 stepzero")
