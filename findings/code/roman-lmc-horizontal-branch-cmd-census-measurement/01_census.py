import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# muse_lmchb frozen HB census. Rules frozen 2026-12-12 in work/muse_lmchb/RULES.md
# BEFORE this ran. Catalogue-level only, no individual claims, no RR periods.
# Matched flow READ-ONLY from muse_lmcrgb matched_all.parquet (provenance in RULES).
import numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_lmchb"); WR=os.path.join(ROOT,"work/muse_lmcrgb")
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
df=pd.read_parquet(os.path.join(WR,"matched_all.parquet"))
p("matched_all(lmcrgb,read-only) rows %d"%len(df))
common=df["common"].values.astype(bool)
valid=common&(df.n1.values>=150)&(df.n2.values>=450)
finite=np.isfinite(df.m_f106.values)&np.isfinite(df.m_f129.values)&np.isfinite(df.m_f158.values)
sn10=(df.sn_f106.values>=10)&(df.sn_f129.values>=10)&(df.sn_f158.values>=10)
sharpok=(df.sharp.values>=0.35)&(df.sharp.values<=1.10)
satok=(df.sat1.values<=0.2)&(df.sat2.values<=0.2)
parentS=valid&finite&sn10&sharpok
parentP=parentS&satok&(df.m_f158.values>=18.0)&(df.m_f158.values<=23.0)
c106=df.c106_158.values; c129=df.c129_158.values; c062=df.c062_158.values; mag=df.m_f158.values
def inH(c106v,c129v,magv,shift=0.0,maglo=18.5,maghi=20.5):
    return (c106v>=-0.65+shift)&(c106v<=0.15+shift)&(c129v>=-0.38)&(c129v<=0.10)&(magv>=maglo)&(magv<=maghi)
inHv=inH(c106,c129,mag)
inCore=(mag>=19.0)&(mag<=20.2)&(c106>=-0.55)&(c106<=0.08)&(c129>=-0.28)&(c129<=0.07)&np.isfinite(c062)&(c062>=-0.80)&(c062<=0.50)
df["parentP"]=parentP; df["parentS"]=parentS; df["inH"]=inHv; df["inCore"]=inCore
p("cutflow matched=%d common=%d common_valid=%d parentS=%d parentP=%d"%(len(df),int(common.sum()),int(valid.sum()),int(parentS.sum()),int(parentP.sum())))
p("TierP inH=%d inCore=%d  TierS inH(colours+mag, no sat cut)=%d"%(int((parentP&inHv).sum()),int((parentP&inCore).sum()),int((parentS&inHv).sum())))
blue_part=parentP&inHv&(c106<-0.35); red_part=parentP&inHv&(c106>=0.0)
p("H blue part(c106<-0.35)=%d red-edge(c106>=0)=%d middle=%d"%(int(blue_part.sum()),int(red_part.sum()),int((parentP&inHv).sum()-blue_part.sum()-red_part.sum())))
# per-mag / per-colour histogram tables
magbins=np.arange(17.5,23.01,0.5)
c106bins=[-np.inf,-0.65,-0.35,-0.15,0.0,0.15,0.70,np.inf]
c106labs=["c106_lt-0.65","c106_-0.65_-0.35","c106_-0.35_-0.15","c106_-0.15_0","c106_0_0.15","c106_0.15_0.70","c106_gt0.70"]
c129bins=[-np.inf,-0.38,-0.28,-0.15,0.0,0.10,np.inf]
c129labs=["c129_lt-0.38","c129_-0.38_-0.28","c129_-0.28_-0.15","c129_-0.15_0","c129_0_0.10","c129_gt0.10"]
c062bins=[-np.inf,-0.80,-0.35,0.0,0.50,np.inf]
c062labs=["c062_lt-0.80","c062_-0.80_-0.35","c062_-0.35_0","c062_0_0.50","c062_gt0.50"]
rows=[]
for tier,mask in [("P",parentP),("S",parentS)]:
    sub=df[mask]
    for lo,hi in zip(magbins[:-1],magbins[1:]):
        m=(sub.m_f158.values>=lo)&(sub.m_f158.values<hi); g=sub[m]; n=len(g)
        r=dict(tier=tier,mag_lo=float(lo),mag_hi=float(hi),n_parent=n,
          n_H=int(g.inH.sum()) if n else 0, frac_H=float(g.inH.mean()) if n else np.nan,
          n_Hcore=int(g.inCore.sum()) if n else 0,
          n_H_blue=int(((g.c106_158.values<-0.35)&g.inH.values).sum()) if n else 0,
          n_H_rededge=int(((g.c106_158.values>=0.0)&g.inH.values).sum()) if n else 0,
          frac_sat_either_gt02=float(np.mean((g.sat1.values>0.2)|(g.sat2.values>0.2))) if n else np.nan,
          frac_bothsat_le02=float(np.mean((g.sat1.values<=0.2)&(g.sat2.values<=0.2))) if n else np.nan,
          med_c062=float(np.nanmedian(g.c062_158.values)) if n else np.nan,
          med_c106=float(np.nanmedian(g.c106_158.values)) if n else np.nan,
          med_c129=float(np.nanmedian(g.c129_158.values)) if n else np.nan,
          med_nn=float(np.nanmedian(g.nn.values)) if n else np.nan,
          frac_ext=float(np.mean(g.ext.values.astype(float))) if n else np.nan)
        for lab,a,b in zip(c106labs,c106bins[:-1],c106bins[1:]): r[lab]=int(np.sum((g.c106_158.values>=a)&(g.c106_158.values<b))) if n else 0
        for lab,a,b in zip(c129labs,c129bins[:-1],c129bins[1:]): r[lab]=int(np.sum((g.c129_158.values>=a)&(g.c129_158.values<b))) if n else 0
        for lab,a,b in zip(c062labs,c062bins[:-1],c062bins[1:]): r[lab]=int(np.sum((g.c062_158.values>=a)&(g.c062_158.values<b))) if n else 0
        rows.append(r)
        p(" tier%s m158 %.1f-%.1f n=%d H=%d fracH=%.3f Core=%d satEither=%.3f medc106=%.3f medc129=%.3f medc062=%.3f"%(tier,lo,hi,n,r["n_H"],r["frac_H"],r["n_Hcore"],r["frac_sat_either_gt02"],r["med_c106"],r["med_c129"],r["med_c062"]))
pd.DataFrame(rows).to_csv(os.path.join(W,"cmd_counts_by_mag.csv"),index=False)
# controls: colour shifts, mag shift, red mirror, TierS
def redmirror(c106v,c129v,magv):
    return (c106v>=0.15)&(c106v<=0.95)&(c129v>=0.10)&(c129v<=0.50)&(magv>=18.5)&(magv<=20.5)
rows=[]
for tier,mask in [("P",parentP),("S",parentS)]:
    sub=df[mask]; cc=sub.c106_158.values; c9=sub.c129_158.values; mm=sub.m_f158.values
    ctr=dict(tier=tier,n_parent_tier=len(sub),
      n_H=int(inH(cc,c9,mm).sum()), n_Hcore=int(sub.inCore.sum()),
      n_shift_p030=int(inH(cc,c9,mm,shift=0.30).sum()), n_shift_m030=int(inH(cc,c9,mm,shift=-0.30).sum()),
      n_magshift_p20=int(inH(cc,c9,mm,maglo=20.5,maghi=22.5).sum()),
      n_redmirror=int(redmirror(cc,c9,mm).sum()),
      frac_sat_either_inH=float(np.mean((sub.sat1.values[inH(cc,c9,mm)]>0.2)|(sub.sat2.values[inH(cc,c9,mm)]>0.2))) if inH(cc,c9,mm).any() else np.nan)
    # restrict totals to HB mag window for parent denominator clarity
    mw=(mm>=18.5)&(mm<=20.5)
    ctr["n_parent_Hmagwindow"]=int(mw.sum()); ctr["frac_H_of_Hmagwindow"]=float(ctr["n_H"]/mw.sum()) if mw.sum() else np.nan
    rows.append(ctr); p("control tier %s %s"%(tier,ctr))
    for lo in np.arange(17.5,23.0,0.5):
        hi=lo+0.5; m=(mm>=lo)&(mm<hi); g=sub[m]
        if len(g)==0: continue
        rows.append(dict(tier=tier,mag_lo=float(lo),mag_hi=float(hi),n_parent_tier=len(g),
          n_H=int(inH(g.c106_158.values,g.c129_158.values,g.m_f158.values).sum()), n_Hcore=int(g.inCore.sum()),
          n_shift_p030=int(inH(g.c106_158.values,g.c129_158.values,g.m_f158.values,shift=0.30).sum()),
          n_shift_m030=int(inH(g.c106_158.values,g.c129_158.values,g.m_f158.values,shift=-0.30).sum()),
          n_magshift_p20=np.nan, n_redmirror=int(redmirror(g.c106_158.values,g.c129_158.values,g.m_f158.values).sum()),
          frac_sat_either_inH=np.nan, n_parent_Hmagwindow=np.nan, frac_H_of_Hmagwindow=np.nan))
pd.DataFrame(rows).to_csv(os.path.join(W,"control_counts.csv"),index=False)
# radial
ra0,dec0=80.3472,-69.5552; cosd=np.cos(np.radians(dec0))
rad=np.hypot((df.ra.values-ra0)*cosd,df.dec.values-dec0); df["radius_deg"]=rad
sub=df[parentP].copy()
p("TierP radius quantiles %s"%str(np.quantile(sub.radius_deg.values,[0,.25,.5,.75,.95,1])))
from scipy.stats import chi2 as chi2dist
def annulus_table(binspec,label):
    rows=[]; ftot=float(sub.inH.mean())
    # field-wide H fraction defined within HB mag window parent for fairness
    mw=(sub.m_f158.values>=18.5)&(sub.m_f158.values<=20.5)
    ftot_w=float(sub.inH.values[mw].mean()) if mw.sum() else np.nan
    chi=0.0; used=[]
    for lab,a,b in binspec:
        g=sub[(sub.radius_deg.values>=a)&(sub.radius_deg.values<b)]
        gw=g[(g.m_f158.values>=18.5)&(g.m_f158.values<=20.5)]
        nH=int(g.inH.sum()); nHw=int(gw.inH.sum())
        exp=ftot_w*len(gw) if len(gw) else np.nan
        chi_i=float((nHw-exp)**2/exp) if exp and exp>0 else np.nan
        if np.isfinite(chi_i): chi+=chi_i; used.append(lab)
        rows.append(dict(annulus=lab,r_lo=a,r_hi=b,n_parentP=len(g),n_H=nH,frac_H=float(g.inH.mean()) if len(g) else np.nan,
          n_parentP_Hmagwindow=len(gw),n_H_inwindow=nHw,frac_H_inwindow=float(gw.inH.mean()) if len(gw) else np.nan,
          frac_H_inwindow_err_poisson=float(np.sqrt(nHw)/len(gw)) if len(gw) else np.nan,
          expected_H_inwindow_constfrac=exp, chi2_i=chi_i,
          n_Hcore=int(g.inCore.sum()), frac_Hcore=float(g.inCore.mean()) if len(g) else np.nan))
        p("annulus[%s] %s nP=%d H=%d frac=%.4f | window n=%d Hw=%d fracw=%.4f exp=%.1f chi2i=%.2f"%(label,lab,len(g),nH,float(g.inH.mean()) if len(g) else np.nan,len(gw),nHw,float(gw.inH.mean()) if len(gw) else np.nan,exp if np.isfinite(exp) else np.nan,chi_i if np.isfinite(chi_i) else np.nan))
    dof=max(len(used)-1,0)
    pval=float(chi2dist.sf(chi,dof)) if dof>0 else np.nan
    p("annulus[%s] chi2 vs constant H fraction (in-window): chi2=%.2f dof=%d p=%.3g bins_used=%s"%(label,chi,dof,pval,used))
    r=pd.DataFrame(rows); r["chi2_total"]=chi; r["chi2_dof"]=dof; r["chi2_p"]=pval; r["label"]=label
    return r
ann=annulus_table([("r_lt0.4",0,0.4),("r_0.4_0.8",0.4,0.8),("r_0.8_1.2",0.8,1.2),("r_gt1.2",1.2,10.0)],"frozen")
annd=annulus_table([("r_lt0.15",0,0.15),("r_0.15_0.25",0.15,0.25),("r_0.25_0.35",0.25,0.35),("r_gt0.35",0.35,10.0)],"descriptive_finer")
ann.to_csv(os.path.join(W,"annulus_counts.csv"),index=False); annd.to_csv(os.path.join(W,"annulus_descriptive.csv"),index=False)
# approximate grid hull areas for finer bins (as lmcrgb)
try:
    from scipy.spatial import ConvexHull
    from matplotlib.path import Path
    samp=sub.iloc[::20]; P=np.c_[samp.ra.values,samp.dec.values]; hull=P[ConvexHull(P).vertices]
    gx,gy=np.meshgrid(np.arange(78.0,82.51,0.01),np.arange(-71.6,-67.4,0.01)); pts=np.c_[gx.ravel(),gy.ravel()]
    inside=Path(hull).contains_points(pts); gr=np.hypot((pts[:,0]-ra0)*cosd,pts[:,1]-dec0)
    for tab,binspec,col in [(annd,[("r_lt0.15",0,0.15),("r_0.15_0.25",0.15,0.25),("r_0.25_0.35",0.25,0.35),("r_gt0.35",0.35,10.0)],"annulus")]:
        areas={}
        for lab,a,b in binspec: areas[lab]=float(np.sum(inside&(gr>=a)&(gr<b))*0.0001)
        tab=tab.copy(); tab["area_deg2_grid_hullapprox"]=tab.annulus.map(areas)
        tab["surfden_H_per_deg2"]=tab.n_H/tab.area_deg2_grid_hullapprox
        tab["surfden_parentP_per_deg2"]=tab.n_parentP/tab.area_deg2_grid_hullapprox
        tab.to_csv(os.path.join(W,"annulus_descriptive.csv"),index=False)
        p("grid hull areas finer %s"%str(areas))
except Exception as ex: p("annulus area failed %r"%(ex,))
rows=[]
for det,g in sub.groupby("det"):
    mw=(g.m_f158.values>=18.5)&(g.m_f158.values<=20.5)
    rows.append(dict(det=det,n_parentP=len(g),n_H=int(g.inH.sum()),frac_H=float(g.inH.mean()),n_parentP_Hmagwindow=int(mw.sum()),frac_H_inwindow=float(g.inH.values[mw].mean()) if mw.sum() else np.nan,n_Hcore=int(g.inCore.sum())))
pd.DataFrame(rows).to_csv(os.path.join(W,"per_detector_counts.csv"),index=False)
# slim TierP sample for figures
cols=["det","sid","ra","dec","radius_deg","m_f158","m_f106","m_f129","m_f062","m_f184","c106_158","c129_158","c062_158","sat1","sat2","nn","sharp","inH","inCore"]
df[parentP][cols].to_parquet(os.path.join(W,"tierP_box.parquet"))
df[parentS][cols].to_parquet(os.path.join(W,"tierS_box.parquet"))
open(os.path.join(W,"01_census.log.txt"),"w").write(chr(10).join(L)+chr(10))
print("DONE01 census")
