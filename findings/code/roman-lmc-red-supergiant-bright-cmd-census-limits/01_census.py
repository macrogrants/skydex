import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# muse_lmcrsg frozen bright-red (RSG diagnostic) census. Rules frozen in work RULES.md
# (dated, after step-zero aggregates, before this script was run). Catalogue-level only.
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_lmcrsg")
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
def unit(ra,dec):
    ra=np.radians(np.asarray(ra,float)); dec=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
df=pd.read_parquet(os.path.join(ROOT,"work/muse_lmcrgb/matched_all.parquet"))
p("matched_all rows %d (read-only lmcrgb product)"%len(df))
common=df["common"].values.astype(bool)
validbase=common&(df.n1.values>=150)&(df.n2.values>=450)
finite=np.isfinite(df.m_f106.values)&np.isfinite(df.m_f129.values)&np.isfinite(df.m_f158.values)
sn10=(df.sn_f106.values>=10)&(df.sn_f129.values>=10)&(df.sn_f158.values>=10)
sharpok=(df.sharp.values>=0.35)&(df.sharp.values<=1.10)
# Frozen parents (RULES.md): bright saturated-inclusive diagnostic parent, no sat cut.
parentSbright=validbase&finite&sn10&sharpok&(df.m_f158.values>=12.0)&(df.m_f158.values<18.0)
satok=(df.sat1.values<=0.2)&(df.sat2.values<=0.2)
tierU=parentSbright&satok
# Faint magnitude-shift control parent (same, F158 18-23) - descriptive only
parentFaint=validbase&finite&sn10&sharpok&(df.m_f158.values>=18.0)&(df.m_f158.values<=23.0)
c106=df.c106_158.values; c129=df.c129_158.values; c062=df.c062_158.values
def boxR(a,b,l106=0.25,l129=0.15):
    return (a>=l106)&(b>=l129)
def boxG(a,b):
    return (a>=0.15)&(a<=0.70)&(b>=0.08)&(b<=0.45)
inR=boxR(c106,c129); inG=boxG(c106,c129)
inRcool=inR&np.isfinite(c062)&(c062>=1.0)
p("cutflow matched=%d common=%d common_valid=%d parentSbright=%d tierU(unsat tail)=%d parentFaint18-23=%d"%(
 len(df),int(common.sum()),int(validbase.sum()),int(parentSbright.sum()),int(tierU.sum()),int(parentFaint.sum())))
p("parentSbright inR=%d (of which tierU %d) inRcool=%d inG(lmcrgb ref)=%d"%(int((parentSbright&inR).sum()),int((tierU&inR).sum()),int((parentSbright&inRcool).sum()),int((parentSbright&inG).sum())))
p("parentFaint inR=%d inG=%d"%(int((parentFaint&inR).sum()),int((parentFaint&inG).sum())))
df["parentSbright"]=parentSbright; df["tierU"]=tierU; df["inR"]=inR; df["inG"]=inG; df["inRcool"]=inRcool
# per-mag bins 12-18 (0.5) plus 18.0-18.5 boundary reference bin
rows=[]
magbins=np.arange(12.0,18.51,0.5)
colbins=[-np.inf,0.0,0.15,0.25,0.5,0.7,1.0,np.inf]
collabels=["c106_lt0","c106_0_0.15","c106_0.15_0.25","c106_0.25_0.5","c106_0.5_0.7","c106_0.7_1.0","c106_gt1.0"]
for lo,hi in zip(magbins[:-1],magbins[1:]):
    m=parentSbright&(df.m_f158.values>=lo)&(df.m_f158.values<hi); g=df[m]
    mu=m&satok
    r=dict(mag_lo=float(lo),mag_hi=float(hi),n_parentSbright=int(m.sum()),n_tierU=int(mu.sum()),
      n_R_Sdiag=int((m&inR).sum()),n_R_U=int((mu&inR).sum()),n_Rcool_Sdiag=int((m&inRcool).sum()),
      n_Gref_Sdiag=int((m&inG).sum()),
      frac_R_Sdiag=float((m&inR).sum()/m.sum()) if m.sum() else np.nan,
      frac_bothsat_le02=float(np.mean(satok[m])) if m.sum() else np.nan,
      frac_sat_either_gt02=float(np.mean((df.sat1.values[m]>0.2)|(df.sat2.values[m]>0.2))) if m.sum() else np.nan,
      med_c106=float(np.nanmedian(g.c106_158)) if len(g) else np.nan,
      med_c129=float(np.nanmedian(g.c129_158)) if len(g) else np.nan,
      med_c062=float(np.nanmedian(g.c062_158)) if len(g) else np.nan,
      med_nn=float(np.nanmedian(g.nn)) if len(g) else np.nan)
    for lab,a,b in zip(collabels,colbins[:-1],colbins[1:]):
        r[lab]=int(np.sum((g.c106_158.values>=a)&(g.c106_158.values<b))) if len(g) else 0
    rows.append(r)
    p(" m158 %.1f-%.1f parentS=%d U=%d R=%d R_U=%d Rcool=%d Gref=%d fracR=%.3f bothsatle02=%.3f"%(lo,hi,r["n_parentSbright"],r["n_tierU"],r["n_R_Sdiag"],r["n_R_U"],r["n_Rcool_Sdiag"],r["n_Gref_Sdiag"],r["frac_R_Sdiag"],r["frac_both_le02"] if "frac_both_le02" in r else r["frac_bothsat_le02"]))
pd.DataFrame(rows).to_csv(os.path.join(W,"cmd_counts_by_mag.csv"),index=False)
# totals in bright sub-bands (descriptive sums of frozen bins, no new cuts)
rows=[]
for lab,a,b in [("12.0_15.0",12.0,15.0),("15.0_16.5",15.0,16.5),("16.5_17.5",16.5,17.5),("17.5_18.0",17.5,18.0),("12.0_18.0",12.0,18.0)]:
    m=parentSbright&(df.m_f158.values>=a)&(df.m_f158.values<b); mu=m&satok
    r=dict(band=lab,mag_lo=a,mag_hi=b,n_parentSbright=int(m.sum()),n_tierU=int(mu.sum()),
      n_R_Sdiag=int((m&inR).sum()),n_R_U=int((mu&inR).sum()),n_Rcool_Sdiag=int((m&inRcool).sum()),n_Gref_Sdiag=int((m&inG).sum()),
      frac_R_Sdiag=float((m&inR).mean()) if m.sum() else np.nan,
      frac_bothsat_le02=float(np.mean(satok[m])) if m.sum() else np.nan)
    rows.append(r); p("band %s %s"%(lab,r))
pd.DataFrame(rows).to_csv(os.path.join(W,"bright_band_totals.csv"),index=False)
# shifted / mirror controls per tier total and per 1-mag bin
def bluebox(a,b): return (a<=-0.25)&(b<=-0.15)
rows=[]
for tier,mask in [("Sdiag",parentSbright),("U",tierU),("Faint18_23_ref",parentFaint)]:
    cc=c106[mask]; c9=c129[mask]
    ctr=dict(tier=tier,n_parent=int(mask.sum()),n_R=int(boxR(cc,c9).sum()),
      n_shiftP030_c106=int(boxR(cc,c9,0.55,0.15).sum()),n_shiftM030_c106=int(boxR(cc,c9,-0.05,0.15).sum()),
      n_shiftP030_c129=int(boxR(cc,c9,0.25,0.45).sum()),n_shiftM030_c129=int(boxR(cc,c9,0.25,-0.15).sum()),
      n_blue_mirror=int(bluebox(cc,c9).sum()),n_Gref=int(boxG(cc,c9).sum()))
    rows.append(ctr); p("control %s %s"%(tier,ctr))
    if tier!="Faint18_23_ref":
        # 1-mag bins within tier range
        sub_lo,sub_hi=(12,18) if tier=="Sdiag" else (12,18)
        for lo in range(sub_lo,sub_hi):
            mm=mask&(df.m_f158.values>=lo)&(df.m_f158.values<lo+1); gg=df[mm]
            if len(gg)==0: continue
            rows.append(dict(tier=tier,mag_lo=lo,mag_hi=lo+1,n_parent=int(mm.sum()),n_R=int(boxR(gg.c106_158.values,gg.c129_158.values).sum()),
              n_shiftP030_c106=int(boxR(gg.c106_158.values,gg.c129_158.values,0.55,0.15).sum()),n_shiftM030_c106=int(boxR(gg.c106_158.values,gg.c129_158.values,-0.05,0.15).sum()),
              n_shiftP030_c129=int(boxR(gg.c106_158.values,gg.c129_158.values,0.25,0.45).sum()),n_shiftM030_c129=int(boxR(gg.c106_158.values,gg.c129_158.values,0.25,-0.15).sum()),
              n_blue_mirror=int(bluebox(gg.c106_158.values,gg.c129_158.values).sum()),n_Gref=int(boxG(gg.c106_158.values,gg.c129_158.values).sum())))
pd.DataFrame(rows).to_csv(os.path.join(W,"control_counts.csv"),index=False)
# per-detector and annuli (parentSbright)
ra0,dec0=80.3472,-69.5552; cosd=np.cos(np.radians(dec0))
rad=np.hypot((df.ra.values-ra0)*cosd,df.dec.values-dec0); df["radius_deg"]=rad
sub=df[parentSbright].copy()
p("parentSbright radius quantiles %s"%str(np.quantile(sub.radius_deg.values,[0,.25,.5,.75,.95,1])))
rows=[]
for det,g in sub.groupby("det"):
    rows.append(dict(det=det,n_parentSbright=len(g),n_R=int(g.inR.sum()),frac_R=float(g.inR.mean()),n_tierU=int(g.tierU.sum())))
pd.DataFrame(rows).to_csv(os.path.join(W,"per_detector_counts.csv"),index=False)
rows=[]
for lab,a,b in [("r_lt0.15",0,0.15),("r_0.15_0.25",0.15,0.25),("r_0.25_0.35",0.25,0.35),("r_gt0.35",0.35,10.0)]:
    g=sub[(sub.radius_deg.values>=a)&(sub.radius_deg.values<b)]
    rows.append(dict(annulus=lab,r_lo=a,r_hi=b,n_parentSbright=len(g),n_R=int(g.inR.sum()),frac_R=float(g.inR.mean()) if len(g) else np.nan,
      frac_bothsat_le02=float(np.mean((g.sat1.values<=0.2)&(g.sat2.values<=0.2))) if len(g) else np.nan))
    p("annulus %s n=%d R=%d fracR=%.4f"%(lab,len(g),int(g.inR.sum()),float(g.inR.mean()) if len(g) else np.nan))
pd.DataFrame(rows).to_csv(os.path.join(W,"annulus_counts.csv"),index=False)
# ext overlap disposition: matched to parentSbright (primary) and to common (denominator context)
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
 "SIMBAD_YSO_YstarO": ext[(ext.cat=="SIMBAD")&(ext.vtype=="Y*O")],
 "SIMBAD_YSO_YstarQ": ext[(ext.cat=="SIMBAD")&(ext.vtype=="Y*?")],
 "VSX_YSO": ext[(ext.cat=="VSX")&(ext.vtype=="YSO")],
 "SIMBAD_WR": ext[(ext.cat=="SIMBAD")&(ext.vtype=="WR*")],
 "SIMBAD_sgm_sgb": ext[(ext.cat=="SIMBAD")&ext.vtype.str.contains("s\\*r|s\\*b",na=False)],
}
def match_group(tree,base,g):
    dra=dde=0.0
    d,j=tree.query(unit(g.ra.values,g.dec.values),distance_upper_bound=2*np.sin(np.radians(1.0/3600)/2)); ok=np.isfinite(d)
    if ok.sum()>10:
        mm=base.m_f158.values[j[ok]]<19
        if mm.sum()>=10:
            jj=j[ok][mm]; dra=float(np.median((g.ra.values[ok][mm]-base.ra.values[jj])*cosd)); dde=float(np.median(g.dec.values[ok][mm]-base.dec.values[jj]))
    d2,j2=tree.query(unit(g.ra.values-dra/cosd,g.dec.values-dde),distance_upper_bound=2*np.sin(np.radians(1.0/3600)/2)); ok2=np.isfinite(d2)
    return base.iloc[j2[ok2]] if ok2.sum() else base.iloc[0:0],dra,dde,int(ok2.sum())
baseS=df[parentSbright].reset_index(drop=True)
treeS=cKDTree(unit(baseS.ra.values,baseS.dec.values))
baseC=df[common].reset_index(drop=True)
treeC=cKDTree(unit(baseC.ra.values,baseC.dec.values))
rows=[]
for lab,g0 in groups.items():
    mS,dra,dde,nS=match_group(treeS,baseS,g0)
    mC,_,_,nC=match_group(treeC,baseC,g0)
    fin=np.isfinite(mS.c106_158.values)&np.isfinite(mS.c129_158.values) if len(mS) else np.array([],bool)
    r=dict(group=lab,ext_n=len(g0),matched_parentSbright_1as=nS,matched_common_1as=nC,
      offset_dra_as=dra*3600,offset_ddec_as=dde*3600,
      n_colour_finite_S=int(fin.sum()) if len(mS) else 0,
      n_in_R_S=int(mS.inR.values[fin].sum()) if len(mS) and fin.any() else 0,
      frac_R_of_colourfinite_S=float(mS.inR.values[fin].mean()) if len(mS) and fin.any() else np.nan,
      n_in_Rcool_S=int(mS.inRcool.values[fin].sum()) if len(mS) and fin.any() else 0,
      n_in_tierU_S=int(mS.tierU.sum()) if len(mS) else 0,
      n_in_Gref_S=int(mS.inG.sum()) if len(mS) else 0,
      med_m158_S=float(np.nanmedian(mS.m_f158)) if len(mS) else np.nan,
      frac_bothsat_le02_S=float(np.mean((mS.sat1.values<=0.2)&(mS.sat2.values<=0.2))) if len(mS) else np.nan)
    rows.append(r)
    p("EXT %s ext=%d matchedS=%d matchedCommon=%d colourfinS=%d inR=%d fracR=%.3f inU=%d medm158=%.2f satbothle=%.3f"%(lab,len(g0),nS,nC,r["n_colour_finite_S"],r["n_in_R_S"],r["frac_R_of_colourfinite_S"],r["n_in_tierU_S"],r["med_m158_S"],r["frac_bothsat_le02_S"]))
pd.DataFrame(rows).to_csv(os.path.join(W,"ext_overlap_disposition.csv"),index=False)
# slim bright parent for figures
cols=["det","sid","ra","dec","radius_deg","m_f158","m_f106","m_f129","m_f062","m_f184","c106_158","c129_158","c062_158","sat1","sat2","nn","sharp","inR","inG","inRcool","tierU"]
df[parentSbright][cols].to_parquet(os.path.join(W,"bright_parent.parquet"))
open(os.path.join(W,"01_census.log.txt"),"w").write(chr(10).join(L)+chr(10))
print("DONE01 census")
