import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# muse_lmchb OGLE overlap supplement (frozen in RULES): RR Lyrae overlap with H/H_core,
# OSARG RGB/AGB negative controls. No periods used or claimed. Method as lmcrgb 01b.
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_lmchb"); WR=os.path.join(ROOT,"work/muse_lmcrgb")
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
def unit(ra,dec):
    ra=np.radians(np.asarray(ra,float)); dec=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
df=pd.read_parquet(os.path.join(WR,"matched_all.parquet"))
ra0,dec0=80.3472,-69.5552; cosd=np.cos(np.radians(dec0))
c106=df.c106_158.values; c129=df.c129_158.values; c062=df.c062_158.values; mag=df.m_f158.values
inH=(c106>=-0.65)&(c106<=0.15)&(c129>=-0.38)&(c129<=0.10)&(mag>=18.5)&(mag<=20.5)
inCore=(mag>=19.0)&(mag<=20.2)&(c106>=-0.55)&(c106<=0.08)&(c129>=-0.28)&(c129<=0.07)&np.isfinite(c062)&(c062>=-0.80)&(c062<=0.50)
common=df["common"].values.astype(bool)
valid=common&(df.n1.values>=150)&(df.n2.values>=450)
finite=np.isfinite(df.m_f106.values)&np.isfinite(df.m_f129.values)&np.isfinite(df.m_f158.values)
sn10=(df.sn_f106.values>=10)&(df.sn_f129.values>=10)&(df.sn_f158.values>=10)
sharpok=(df.sharp.values>=0.35)&(df.sharp.values<=1.10)
satok=(df.sat1.values<=0.2)&(df.sat2.values<=0.2)
tierPmask=valid&finite&sn10&sharpok&satok&(mag>=18.0)&(mag<=23.0)
df["inH"]=inH; df["inCore"]=inCore; df["inTierP"]=tierPmask
ext=pd.read_parquet(os.path.join(ROOT,"work/lmcvar/ext/ext_all.parquet"))
groups={
 "OGLE4_RRLYR": ext[(ext.cat=="OGLE4")&ext.vtype.str.contains("rrlyr",na=False)],
 "OGLE3_OSARG_RGB": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("OSARG RGB",na=False)],
 "OGLE3_OSARG_AGB": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("OSARG AGB",na=False)],
}
def run(sample,label):
    sub=sample.reset_index(drop=True)
    tree=cKDTree(unit(sub.ra.values,sub.dec.values)); rad1=2*np.sin(np.radians(1.0/3600)/2)
    rows=[]
    for lab,g in groups.items():
        d,j=tree.query(unit(g.ra.values,g.dec.values),distance_upper_bound=rad1); ok=np.isfinite(d)
        dra=dde=0.0
        if ok.sum()>10:
            mm=sub.m_f158.values[j[ok]]<19
            if mm.sum()>=10:
                jj=j[ok][mm]; dra=float(np.median((g.ra.values[ok][mm]-sub.ra.values[jj])*cosd)); dde=float(np.median(g.dec.values[ok][mm]-sub.dec.values[jj]))
        d2,j2=tree.query(unit(g.ra.values-dra/cosd,g.dec.values-dde),distance_upper_bound=rad1); ok2=np.isfinite(d2)
        m=sub.iloc[j2[ok2]]
        fin=np.isfinite(m.c106_158.values)&np.isfinite(m.c129_158.values)
        finc=fin&np.isfinite(m.c062_158.values)
        r=dict(sample=label,group=lab,ext_n=len(g),matched_1as=int(ok2.sum()),offset_dra_as=dra*3600,offset_ddec_as=dde*3600,
          n_bothcolours_finite=int(fin.sum()),n_c062_finite=int(finc.sum()),
          n_in_H=int(m.inH.values[fin].sum()) if fin.any() else 0,
          frac_H_of_finite=float(m.inH.values[fin].mean()) if fin.any() else np.nan,
          n_in_Hcore=int(m.inCore.values[finc].sum()) if finc.any() else 0,
          frac_Hcore_of_c062finite=float(m.inCore.values[finc].mean()) if finc.any() else np.nan,
          n_in_tierP=int(m.inTierP.sum()),frac_tierP=float(m.inTierP.mean()) if len(m) else np.nan,
          med_m158=float(np.nanmedian(m.m_f158)) if len(m) else np.nan,
          med_c106=float(np.nanmedian(m.c106_158)) if len(m) else np.nan,
          med_c129=float(np.nanmedian(m.c129_158)) if len(m) else np.nan,
          med_c062=float(np.nanmedian(m.c062_158)) if len(m) else np.nan,
          frac_bothsat_le02=float(np.mean((m.sat1.values<=0.2)&(m.sat2.values<=0.2))) if len(m) else np.nan)
        rows.append(r)
        p("%s %s ext=%d matched=%d bothfin=%d inH=%d fracH=%.3f inCore=%d fracCore=%.3f tierP=%d medm158=%.2f medc106=%.3f satbothle=%.3f"%(label,lab,len(g),r["matched_1as"],r["n_bothcolours_finite"],r["n_in_H"],r["frac_H_of_finite"],r["n_in_Hcore"],r["frac_Hcore_of_c062finite"],r["n_in_tierP"],r["med_m158"],r["med_c106"],r["frac_bothsat_le02"]))
    return rows
rows=[]
rows+=run(df[common],"common")
rows+=run(df[tierPmask],"tierPparent")
pd.DataFrame(rows).to_csv(os.path.join(W,"ogle_overlap.csv"),index=False)
open(os.path.join(W,"01b.log.txt"),"w").write(chr(10).join(L)+chr(10))
print("DONE01b")
