import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# muse_lmcceph frozen CMD instability-strip census. Rules frozen in work RULES.md BEFORE this ran.
# Catalogue-level only. No periods used in selection. No individual Cepheid claimed.
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_lmcceph")
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
def unit(ra,dec):
    ra=np.radians(np.asarray(ra,float)); dec=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
# FROZEN strip box (must match RULES.md; filled before counting)
C106_LO=-0.45; C106_HI=0.10; C129_LO=-0.28; C129_HI=0.06
p(f"FROZEN strip box: F106-F158 {C106_LO}..{C106_HI} AND F129-F158 {C129_LO}..{C129_HI}")
df=pd.read_parquet(os.path.join(ROOT,"work/muse_lmcrgb/matched_all.parquet"))
p("matched_all (read-only lmcrgb) rows %d"%len(df))
common=df["common"].values.astype(bool)
valid=common&(df.n1.values>=150)&(df.n2.values>=450)
finite=np.isfinite(df.m_f106.values)&np.isfinite(df.m_f129.values)&np.isfinite(df.m_f158.values)
sn10=(df.sn_f106.values>=10)&(df.sn_f129.values>=10)&(df.sn_f158.values>=10)
sharpok=(df.sharp.values>=0.35)&(df.sharp.values<=1.10)
parentS=valid&finite&sn10&sharpok
satok=(df.sat1.values<=0.2)&(df.sat2.values<=0.2)
parentP=parentS&satok&(df.m_f158.values>=18.0)&(df.m_f158.values<=23.0)
def strip(c106,c129,shift=0.0):
    return (c106>=C106_LO+shift)&(c106<=C106_HI+shift)&(c129>=C129_LO)&(c129<=C129_HI)
def rgbbox(c106,c129):
    return (c106>=0.15)&(c106<=0.70)&(c129>=0.08)&(c129<=0.45)
def bluebox(c106,c129):
    return (c106>=-C106_HI)&(c106<=-C106_LO)&(c129>=-C129_HI)&(c129<=-C129_LO)
c106=df.c106_158.values; c129=df.c129_158.values
df["parentS"]=parentS; df["parentP"]=parentP; df["inStrip"]=strip(c106,c129); df["inRGB"]=rgbbox(c106,c129)
p("cutflow matched=%d common=%d valid=%d +finite&sn10=%d parentS=%d parentP=%d"%(len(df),int(common.sum()),int(valid.sum()),int((valid&finite&sn10).sum()),int(parentS.sum()),int(parentP.sum())))
p("parentS inStrip=%d parentP inStrip=%d parentP inRGB=%d"%(int((parentS&df.inStrip.values).sum()),int((parentP&df.inStrip.values).sum()),int((parentP&df.inRGB.values).sum())))
magbins=np.arange(13.0,24.01,0.5)
colbins=[-np.inf,-0.6,-0.45,-0.2,0.0,0.10,0.15,0.70,1.0,np.inf]
collabels=["c106_lt-0.6","c106_-0.6_-0.45","c106_-0.45_-0.2","c106_-0.2_0","c106_0_0.10","c106_0.10_0.15","c106_0.15_0.70","c106_0.70_1.0","c106_gt1.0"]
rows=[]
for tier,mask in [("P",parentP),("S",parentS)]:
    sub=df[mask]; p("tier %s n=%d inStrip=%d"%(tier,len(sub),int(sub.inStrip.sum())))
    for lo,hi in zip(magbins[:-1],magbins[1:]):
        m=(sub.m_f158.values>=lo)&(sub.m_f158.values<hi); n=int(m.sum()); g=sub[m]
        r=dict(tier=tier,mag_lo=float(lo),mag_hi=float(hi),n_parent=n,n_strip=int(g.inStrip.sum()) if n else 0,
          frac_strip=float(g.inStrip.mean()) if n else np.nan,
          frac_sat_either_gt02=float(np.mean((g.sat1.values>0.2)|(g.sat2.values>0.2))) if n else np.nan,
          frac_bothsat_le02=float(np.mean((g.sat1.values<=0.2)&(g.sat2.values<=0.2))) if n else np.nan,
          med_c062=float(np.nanmedian(g.c062_158.values)) if n else np.nan,
          med_c129=float(np.nanmedian(g.c129_158.values)) if n else np.nan,
          med_nn=float(np.nanmedian(g.nn.values)) if n else np.nan,
          frac_ext=float(np.mean(g.ext.values.astype(float))) if n else np.nan,
          n_rgbbox=int(g.inRGB.sum()) if n else 0)
        for lab,a,b in zip(collabels,colbins[:-1],colbins[1:]):
            r[lab]=int(np.sum((g.c106_158.values>=a)&(g.c106_158.values<b))) if n else 0
        rows.append(r); p(" tier%s m158 %.1f-%.1f n=%d strip=%d frac=%.3f satEither=%.3f rgb=%d"%(tier,lo,hi,n,r["n_strip"],r["frac_strip"],r["frac_sat_either_gt02"],r["n_rgbbox"]))
pd.DataFrame(rows).to_csv(os.path.join(W,"cmd_counts_by_mag.csv"),index=False)
rows=[]
for tier,mask in [("P",parentP),("S",parentS)]:
    sub=df[mask]; cc=sub.c106_158.values; c9=sub.c129_158.values
    ctr=dict(tier=tier,n_parent=len(sub),n_strip=int(strip(cc,c9).sum()),n_shift_p030=int(strip(cc,c9,0.30).sum()),n_shift_m030=int(strip(cc,c9,-0.30).sum()),n_rgbbox=int(rgbbox(cc,c9).sum()),n_blue_mirror=int(bluebox(cc,c9).sum()),mag_lo=np.nan,mag_hi=np.nan)
    rows.append(ctr); p("control tier %s %s"%(tier,ctr))
    for lo in range(13,24):
        m=(sub.m_f158.values>=lo)&(sub.m_f158.values<lo+1); g=sub[m]
        if len(g)==0: continue
        rows.append(dict(tier=tier,mag_lo=lo,mag_hi=lo+1,n_parent=len(g),n_strip=int(strip(g.c106_158.values,g.c129_158.values).sum()),n_shift_p030=int(strip(g.c106_158.values,g.c129_158.values,0.30).sum()),n_shift_m030=int(strip(g.c106_158.values,g.c129_158.values,-0.30).sum()),n_rgbbox=int(rgbbox(g.c106_158.values,g.c129_158.values).sum()),n_blue_mirror=int(bluebox(g.c106_158.values,g.c129_158.values).sum())))
pd.DataFrame(rows).to_csv(os.path.join(W,"control_counts.csv"),index=False)
ra0,dec0=80.3472,-69.5552; cosd=np.cos(np.radians(dec0))
rad=np.hypot((df.ra.values-ra0)*cosd,df.dec.values-dec0); df["radius_deg"]=rad
sub=df[parentP].copy(); p("TierP radius quantiles %s"%str(np.quantile(sub.radius_deg.values,[0,.25,.5,.75,.95,1])))
rows=[]
for lab,a,b in [("r_lt0.4",0,0.4),("r_0.4_0.8",0.4,0.8),("r_0.8_1.2",0.8,1.2),("r_gt1.2",1.2,10.0)]:
    g=sub[(sub.radius_deg.values>=a)&(sub.radius_deg.values<b)]
    rows.append(dict(annulus=lab,r_lo=a,r_hi=b,n_parentP=len(g),n_strip=int(g.inStrip.sum()),frac_strip=float(g.inStrip.mean()) if len(g) else np.nan))
ann=pd.DataFrame(rows)
try:
    from scipy.spatial import ConvexHull
    from matplotlib.path import Path
    samp=sub.iloc[::20]; P=np.c_[samp.ra.values,samp.dec.values]; hull=P[ConvexHull(P).vertices]
    gx,gy=np.meshgrid(np.arange(78.0,82.51,0.01),np.arange(-71.6,-67.4,0.01)); pts=np.c_[gx.ravel(),gy.ravel()]
    inside=Path(hull).contains_points(pts); gr=np.hypot((pts[:,0]-ra0)*cosd,pts[:,1]-dec0)
    areas={}
    for lab,a,b in [("r_lt0.4",0,0.4),("r_0.4_0.8",0.4,0.8),("r_0.8_1.2",0.8,1.2),("r_gt1.2",1.2,10.0)]:
        areas[lab]=float(np.sum(inside&(gr>=a)&(gr<b))*0.01*0.01)
    ann["area_deg2_grid_hullapprox"]=ann.annulus.map(areas)
    ann["surfden_strip_per_deg2"]=ann.n_strip/ann.area_deg2_grid_hullapprox
    ann["surfden_parentP_per_deg2"]=ann.n_parentP/ann.area_deg2_grid_hullapprox
    p("grid hull areas %s"%str(areas))
except Exception as ex: p("annulus area failed %r"%(ex,))
ann.to_csv(os.path.join(W,"annulus_counts.csv"),index=False); p(ann.to_string())
rows=[]
for lab,a,b in [("r_lt0.15",0,0.15),("r_0.15_0.25",0.15,0.25),("r_0.25_0.35",0.25,0.35),("r_gt0.35",0.35,10.0)]:
    g=sub[(sub.radius_deg.values>=a)&(sub.radius_deg.values<b)]
    rows.append(dict(annulus_desc=lab,r_lo=a,r_hi=b,n_parentP=len(g),n_strip=int(g.inStrip.sum()),frac_strip=float(g.inStrip.mean()) if len(g) else np.nan,med_m158=float(np.nanmedian(g.m_f158)) if len(g) else np.nan))
pd.DataFrame(rows).to_csv(os.path.join(W,"annulus_descriptive.csv"),index=False)
rows=[]
for det,g in sub.groupby("det"):
    rows.append(dict(det=det,n_parentP=len(g),n_strip=int(g.inStrip.sum()),frac_strip=float(g.inStrip.mean())))
pd.DataFrame(rows).to_csv(os.path.join(W,"per_detector_counts.csv"),index=False)
# OGLE Cepheid groups (positions+periods read-only; periods NOT used in selection above)
def sex2dec_hms(hms,dms):
    h,m,s=[float(x) for x in hms.split(":")]; ra=15*(h+m/60+s/3600)
    sign=-1 if dms.strip().startswith("-") else 1
    d,mm,ss=[float(x) for x in dms.replace("-","+").split(":")]; dec=sign*(d+mm/60+ss/3600)
    return ra,dec
def load_ogle(pat_files,ident_path):
    ident={}
    for line in open(ident_path):
        t=line.split()
        if len(t)>=5 and ":" in t[2] and ":" in t[3]:
            try: ident[t[0]]=(t[1],)+sex2dec_hms(t[2],t[3])
            except Exception: pass
    rows=[]
    for fp,mode in pat_files:
        for line in open(fp):
            t=line.split()
            if len(t)<5 or t[0] not in ident: continue
            try: P=float(t[3]); Imag=float(t[1])
            except Exception: continue
            md,ra,dec=ident[t[0]]; rows.append(dict(name=t[0],mode_file=mode,ra=ra,dec=dec,Imag=Imag,P=P))
    return pd.DataFrame(rows)
EXT=os.path.join(ROOT,"work/lmcvar/ext/ogle4")
cepF=load_ogle([(f"{EXT}/cep_cepF.dat","F")],f"{EXT}/cep_ident.dat")
cep1O=load_ogle([(f"{EXT}/cep_cep1O.dat","1O")],f"{EXT}/cep_ident.dat")
t2=load_ogle([(f"{EXT}/t2cep_t2cep.dat","T2")],f"{EXT}/t2cep_ident.dat")
acF=load_ogle([(f"{EXT}/acep_acepF.dat","AF")],f"{EXT}/acep_ident.dat")
ac1O=load_ogle([(f"{EXT}/acep_acep1O.dat","A1O")],f"{EXT}/acep_ident.dat")
ext=pd.read_parquet(os.path.join(ROOT,"work/lmcvar/ext/ext_all.parquet"))
groups={
 "OGLE_CEP_F":cepF,"OGLE_CEP_1O":cep1O,
 "OGLE_CEP_allclass":pd.concat([cepF,cep1O],ignore_index=True),
 "OGLE_T2CEP":t2,"OGLE_ACEP_F":acF,"OGLE_ACEP_1O":ac1O,
 "OGLE_ACEP_all":pd.concat([acF,ac1O],ignore_index=True),
 "OGLE4_RRLYR_neg":ext[(ext.cat=="OGLE4")&ext.vtype.str.contains("rrlyr",na=False)][["ra","dec"]].assign(P=ext[(ext.cat=="OGLE4")&ext.vtype.str.contains("rrlyr",na=False)].period.values),
 "OGLE3_OSARG_RGB_neg":ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("OSARG RGB",na=False)][["ra","dec"]],
 "OGLE3_OSARG_AGB_neg":ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("OSARG AGB",na=False)][["ra","dec"]],
}
subC=df[common].reset_index(drop=True)
subS=df[parentS].reset_index(drop=True)
for tag,base in [("common",subC),("parentS",subS)]:
    tree=cKDTree(unit(base.ra.values,base.dec.values)); rad1=2*np.sin(np.radians(1.0/3600)/2)
    rows=[]; prow=[]
    for lab,g0 in groups.items():
        g=g0
        d,j=tree.query(unit(g.ra.values,g.dec.values),distance_upper_bound=rad1); ok=np.isfinite(d)
        dra=dde=0.0
        if ok.sum()>10:
            mm=base.m_f158.values[j[ok]]<19
            if mm.sum()>=10:
                jj=j[ok][mm]; dra=float(np.median((g.ra.values[ok][mm]-base.ra.values[jj])*cosd)); dde=float(np.median(g.dec.values[ok][mm]-base.dec.values[jj]))
        d2,j2=tree.query(unit(g.ra.values-dra/cosd,g.dec.values-dde),distance_upper_bound=rad1); ok2=np.isfinite(d2)
        m=base.iloc[j2[ok2]]; gg=g.iloc[np.where(ok2)[0]]
        fin=np.isfinite(m.c106_158.values)&np.isfinite(m.c129_158.values)
        r=dict(group=lab,ext_n=len(g),matched_1as=int(ok2.sum()),offset_dra_as=dra*3600,offset_ddec_as=dde*3600,
          n_colour_finite=int(fin.sum()),n_in_strip=int(m.inStrip.values[fin].sum()) if fin.any() else 0,
          frac_strip_of_colourfinite=float(m.inStrip.values[fin].mean()) if fin.any() else np.nan,
          n_in_tierP=int(m.parentP.values.sum()) if "parentP" in m else int(((m.sat1.values<=0.2)&(m.sat2.values<=0.2)&(m.m_f158.values>=18)&(m.m_f158.values<=23)).sum()),
          n_in_strip_tierP=int((m.parentP.values&m.inStrip.values).sum()) if "parentP" in m else 0,
          n_in_tierS=int(m.parentS.values.sum()) if "parentS" in m else len(m),
          n_in_strip_tierS=int((m.parentS.values&m.inStrip.values).sum()) if "parentS" in m else int(m.inStrip.sum()),
          med_m158=float(np.nanmedian(m.m_f158)) if len(m) else np.nan,med_c106=float(np.nanmedian(m.c106_158)) if len(m) else np.nan,
          frac_bothsat_le02=float(np.mean((m.sat1.values<=0.2)&(m.sat2.values<=0.2))) if len(m) else np.nan)
        rows.append(r); p("OGLE[%s] %s ext=%d matched=%d colourfin=%d instrip=%d frac=%.3f tierPstrip=%d medm158=%.2f satbothle=%.3f"%(tag,lab,len(g),r["matched_1as"],r["n_colour_finite"],r["n_in_strip"],r["frac_strip_of_colourfinite"],r["n_in_strip_tierP"],r["med_m158"],r["frac_bothsat_le02"]))
        if "P" in gg.columns and tag=="common":
            Pv=gg.P.values; ins=m.inStrip.values; fin2=fin.values if hasattr(fin,"values") else np.asarray(fin)
            inP=((m.parentP.values)&m.inStrip.values) if "parentP" in m else np.zeros(len(m),bool)
            for blo,bhi,blab in [(0,1,"P<1"),(1,3,"1-3"),(3,10,"3-10"),(10,100,"10+"),(0,1000,"all")]:
                sel=(Pv>=blo)&(Pv<bhi)
                prow.append(dict(group=lab,pbin=blab,n_matched=int(sel.sum()),n_colourfinite=int((sel&fin2).sum()),n_in_strip=int((sel&fin2&ins).sum()),frac_strip=float(np.mean(ins[sel&fin2])) if (sel&fin2).sum() else np.nan,n_in_strip_tierP=int((sel&inP).sum())))
    pd.DataFrame(rows).to_csv(os.path.join(W,f"ogle_recovery_{tag}.csv"),index=False)
    if tag=="common" and prow: pd.DataFrame(prow).to_csv(os.path.join(W,"ogle_recovery_by_period.csv"),index=False)
# Field strip decomposition: TierP/S strip sources matched (raw 1as, offsets per group from common match) to known groups
def decompose(mask,tierlab):
    sub2=df[mask&df.inStrip.values].reset_index(drop=True)
    tree=cKDTree(unit(sub2.ra.values,sub2.dec.values)); rad1=2*np.sin(np.radians(1.0/3600)/2)
    out=dict(tier=tierlab,n_strip=len(sub2))
    hit=np.zeros(len(sub2),bool)
    for lab,g in groups.items():
        d,j=tree.query(unit(g.ra.values,g.dec.values),distance_upper_bound=rad1); ok=np.isfinite(d)
        out["n_match_"+lab]=int(ok.sum()); hit[j[ok]]=True
    out["n_match_any_group"]=int(hit.sum()); out["n_unmatched"]=int((~hit).sum())
    p("decompose %s %s"%(tierlab,out)); return out
rows=[decompose(parentP,"P"),decompose(parentS,"S")]
pd.DataFrame(rows).to_csv(os.path.join(W,"strip_decomposition.csv"),index=False)
cols=["det","sid","ra","dec","radius_deg","m_f158","m_f106","m_f129","m_f062","m_f184","c106_158","c129_158","c062_158","sat1","sat2","nn","sharp","inStrip","inRGB"]
df[parentP][cols].to_parquet(os.path.join(W,"tierP_box.parquet"))
df[parentS][cols].to_parquet(os.path.join(W,"tierS_box.parquet"))
open(os.path.join(W,"01_census.log.txt"),"w").write(chr(10).join(L)+chr(10))
print("DONE01 census")
