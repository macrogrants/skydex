import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# muse_lmcrgb frozen CMD census. Rules frozen 2026-12-12 in work RULES.md before this ran.
# Catalogue-level only. No individual objects are claimed.
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_lmcrgb")
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
def unit(ra,dec):
    ra=np.radians(np.asarray(ra,float)); dec=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
df=pd.read_parquet(os.path.join(W,"matched_all.parquet"))
p("matched_all rows %d"%len(df))
common=df["common"].values.astype(bool)
valid=common&(df.n1.values>=150)&(df.n2.values>=450)
finite=np.isfinite(df.m_f106.values)&np.isfinite(df.m_f129.values)&np.isfinite(df.m_f158.values)
sn10=(df.sn_f106.values>=10)&(df.sn_f129.values>=10)&(df.sn_f158.values>=10)
sharpok=(df.sharp.values>=0.35)&(df.sharp.values<=1.10)
parentS=valid&finite&sn10&sharpok
satok=(df.sat1.values<=0.2)&(df.sat2.values<=0.2)
parentP=parentS&satok&(df.m_f158.values>=18.0)&(df.m_f158.values<=23.0)
def boxG(c106,c129,shift=0.0):
    return (c106>=0.15+shift)&(c106<=0.70+shift)&(c129>=0.08)&(c129<=0.45)
def bluebox(c106,c129):
    return (c106>=-0.70)&(c106<=-0.15)&(c129>=-0.45)&(c129<=-0.08)
c106=df.c106_158.values; c129=df.c129_158.values
df["parentS"]=parentS; df["parentP"]=parentP
df["inG"]=boxG(c106,c129)
p("cutflow matched_all=%d common=%d common_valid=%d +finite&sn10=%d +sharp(parentS)=%d parentP(unsat,18-23)=%d"%(
 len(df),int(common.sum()),int(valid.sum()),int((valid&finite&sn10).sum()),int(parentS.sum()),int(parentP.sum())))
p("parentS inG=%d parentP inG=%d"%(int((parentS&df.inG.values).sum()),int((parentP&df.inG.values).sum())))
# CMD histogram tables per tier
magbins=np.arange(13.0,24.01,0.5)
colbins=[-np.inf,-0.3,0.0,0.15,0.70,1.0,np.inf]
collabels=["c106_lt-0.3","c106_-0.3_0","c106_0_0.15","c106_box_0.15_0.70","c106_0.70_1.0","c106_gt1.0"]
rows=[]
for tier,mask in [("P",parentP),("S",parentS)]:
    sub=df[mask]
    p("tier %s n=%d inG=%d"%(tier,len(sub),int(sub.inG.sum())))
    for lo,hi in zip(magbins[:-1],magbins[1:]):
        m=(sub.m_f158.values>=lo)&(sub.m_f158.values<hi); n=int(m.sum()); g=sub[m]
        r=dict(tier=tier,mag_lo=float(lo),mag_hi=float(hi),n_parent=n,n_boxG=int(g.inG.sum()) if n else 0,
          frac_boxG=float(g.inG.mean()) if n else np.nan,
          frac_sat_either_gt02=float(np.mean((g.sat1.values>0.2)|(g.sat2.values>0.2))) if n else np.nan,
          frac_bothsat_le02=float(np.mean((g.sat1.values<=0.2)&(g.sat2.values<=0.2))) if n else np.nan,
          med_c062=float(np.nanmedian(g.c062_158.values)) if n else np.nan,
          med_c129=float(np.nanmedian(g.c129_158.values)) if n else np.nan,
          med_nn=float(np.nanmedian(g.nn.values)) if n else np.nan,
          frac_ext=float(np.mean(g.ext.values.astype(float))) if n else np.nan)
        for lab,a,b in zip(collabels,colbins[:-1],colbins[1:]):
            r[lab]=int(np.sum((g.c106_158.values>=a)&(g.c106_158.values<b))) if n else 0
        rows.append(r)
        p(" tier%s m158 %.1f-%.1f n=%d boxG=%d frac=%.3f satEither=%.3f medc062=%.3f"%(tier,lo,hi,n,r["n_boxG"],r["frac_boxG"],r["frac_sat_either_gt02"],r["med_c062"]))
cmd=pd.DataFrame(rows); cmd.to_csv(os.path.join(W,"cmd_counts_by_mag.csv"),index=False)
# shifted and mirror controls per tier total and per mag bin (mag bins 1-mag wide for compactness)
rows=[]
for tier,mask in [("P",parentP),("S",parentS)]:
    sub=df[mask]; cc=sub.c106_158.values; c9=sub.c129_158.values
    ctr=dict(tier=tier,n_parent=len(sub),n_boxG=int(boxG(cc,c9).sum()),n_shift_p030=int(boxG(cc,c9,0.30).sum()),n_shift_m030=int(boxG(cc,c9,-0.30).sum()),n_blue_mirror=int(bluebox(cc,c9).sum()))
    rows.append(ctr); p("control tier %s %s"%(tier,ctr))
    for lo in range(13,24):
        m=(sub.m_f158.values>=lo)&(sub.m_f158.values<lo+1); g=sub[m]
        if len(g)==0: continue
        rows.append(dict(tier=tier,mag_lo=lo,mag_hi=lo+1,n_parent=len(g),n_boxG=int(boxG(g.c106_158.values,g.c129_158.values).sum()),n_shift_p030=int(boxG(g.c106_158.values,g.c129_158.values,0.30).sum()),n_shift_m030=int(boxG(g.c106_158.values,g.c129_158.values,-0.30).sum()),n_blue_mirror=int(bluebox(g.c106_158.values,g.c129_158.values).sum())))
pd.DataFrame(rows).to_csv(os.path.join(W,"control_counts.csv"),index=False)
# annuli and per-detector (Tier P)
ra0,dec0=80.3472,-69.5552
cosd=np.cos(np.radians(dec0))
rad=np.hypot((df.ra.values-ra0)*cosd,df.dec.values-dec0)
df["radius_deg"]=rad
sub=df[parentP].copy()
p("TierP radius quantiles %s"%str(np.quantile(sub.radius_deg.values,[0,.25,.5,.75,.95,1])))
rows=[]
for lab,a,b in [("r_lt0.4",0,0.4),("r_0.4_0.8",0.4,0.8),("r_0.8_1.2",0.8,1.2),("r_gt1.2",1.2,10.0)]:
    g=sub[(sub.radius_deg.values>=a)&(sub.radius_deg.values<b)]
    rows.append(dict(annulus=lab,r_lo=a,r_hi=b,n_parentP=len(g),n_boxG=int(g.inG.sum()),frac_boxG=float(g.inG.mean()) if len(g) else np.nan))
    p("annulus %s nP=%d boxG=%d frac=%.4f"%(lab,len(g),int(g.inG.sum()),float(g.inG.mean()) if len(g) else np.nan))
ann=pd.DataFrame(rows)
# approximate grid area inside convex hull of Tier P parent (subsampled hull vertices)
try:
    from scipy.spatial import ConvexHull
    from matplotlib.path import Path
    samp=sub.iloc[::20]
    P=np.c_[samp.ra.values,samp.dec.values]
    hull=P[ConvexHull(P).vertices]
    gx,gy=np.meshgrid(np.arange(78.0,82.51,0.01),np.arange(-71.6,-67.4,0.01))
    pts=np.c_[gx.ravel(),gy.ravel()]
    inside=Path(hull).contains_points(pts)
    gr=np.hypot((pts[:,0]-ra0)*cosd,pts[:,1]-dec0)
    areas={}
    for lab,a,b in [("r_lt0.4",0,0.4),("r_0.4_0.8",0.4,0.8),("r_0.8_1.2",0.8,1.2),("r_gt1.2",1.2,10.0)]:
        areas[lab]=float(np.sum(inside&(gr>=a)&(gr<b))*0.01*0.01)
    ann["area_deg2_grid_hullapprox"]=ann.annulus.map(areas)
    ann["surfden_boxG_per_deg2"]=ann.n_boxG/ann.area_deg2_grid_hullapprox
    ann["surfden_parentP_per_deg2"]=ann.n_parentP/ann.area_deg2_grid_hullapprox
    p("grid hull areas %s"%str(areas))
except Exception as ex:
    p("annulus area failed %r"%(ex,))
ann.to_csv(os.path.join(W,"annulus_counts.csv"),index=False); p(ann.to_string())
rows=[]
for det,g in sub.groupby("det"):
    rows.append(dict(det=det,n_parentP=len(g),n_boxG=int(g.inG.sum()),frac_boxG=float(g.inG.mean())))
pd.DataFrame(rows).to_csv(os.path.join(W,"per_detector_counts.csv"),index=False)
# OGLE controls matched to parentS sky positions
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
subS=df[parentS].reset_index(drop=True)
tree=cKDTree(unit(subS.ra.values,subS.dec.values)); rad1=2*np.sin(np.radians(1.0/3600)/2)
rows=[]
for lab,g0 in groups.items():
    g=g0
    d,j=tree.query(unit(g.ra.values,g.dec.values),distance_upper_bound=rad1); ok=np.isfinite(d)
    dra=dde=0.0
    if ok.sum()>10:
        mm=subS.m_f158.values[j[ok]]<19
        if mm.sum()>=10:
            jj=j[ok][mm]; dra=float(np.median((g.ra.values[ok][mm]-subS.ra.values[jj])*cosd)); dde=float(np.median(g.dec.values[ok][mm]-subS.dec.values[jj]))
    d2,j2=tree.query(unit(g.ra.values-dra/cosd,g.dec.values-dde),distance_upper_bound=rad1); ok2=np.isfinite(d2)
    m=subS.iloc[j2[ok2]]
    fin=np.isfinite(m.c106_158.values)&np.isfinite(m.c129_158.values)
    r=dict(group=lab,ext_n=len(g),matched_parentS_1as=int(ok2.sum()),offset_dra_as=dra*3600,offset_ddec_as=dde*3600,
      n_colour_finite=int(fin.sum()),n_in_boxG=int(m.inG.values[fin].sum()) if fin.any() else 0,
      frac_boxG_of_colourfinite=float(m.inG.values[fin].mean()) if fin.any() else np.nan,
      n_in_tierP=int(m.parentP.values.sum()),n_in_tierS=int(m.parentS.values.sum()),
      frac_tierP_of_matched=float(m.parentP.mean()) if len(m) else np.nan,
      med_m158=float(np.nanmedian(m.m_f158)) if len(m) else np.nan,
      med_c106=float(np.nanmedian(m.c106_158)) if len(m) else np.nan,
      frac_bothsat_le02=float(np.mean((m.sat1.values<=0.2)&(m.sat2.values<=0.2))) if len(m) else np.nan)
    rows.append(r); p("OGLE %s ext=%d matchedS=%d colourfin=%d inG=%d fracG=%.3f tierP=%d medm158=%.2f medc106=%.3f satbothle=%.3f"%(lab,len(g),r["matched_parentS_1as"],r["n_colour_finite"],r["n_in_boxG"],r["frac_boxG_of_colourfinite"],r["n_in_tierP"],r["med_m158"],r["med_c106"],r["frac_bothsat_le02"]))
pd.DataFrame(rows).to_csv(os.path.join(W,"ogle_recovery_census.csv"),index=False)
# save a slim TierP sample for figures (subsample deterministic) and box counts only
cols=["det","sid","ra","dec","radius_deg","m_f158","m_f106","m_f129","m_f062","m_f184","c106_158","c129_158","c062_158","sat1","sat2","nn","sharp","inG"]
df[parentP][cols].to_parquet(os.path.join(W,"tierP_box.parquet"))
df[parentS][cols].to_parquet(os.path.join(W,"tierS_box.parquet"))
open(os.path.join(W,"01_census.log.txt"),"w").write(chr(10).join(L)+chr(10))
print("DONE01 census")
