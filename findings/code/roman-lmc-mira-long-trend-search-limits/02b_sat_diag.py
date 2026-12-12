import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1"); os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..")); OUT=os.path.join(ROOT,"work/muse_lmcmira")
def unit(ra,dec):
    ra=np.radians(np.asarray(ra,float)); dec=np.radians(np.asarray(dec,float)); return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
parts=[pd.read_parquet(os.path.join(OUT,"epochs_parts","wfi%02d.parquet"%i)) for i in range(1,19)]
df=pd.concat(parts,ignore_index=True)
col=pd.read_parquet(os.path.join(ROOT,"work/lmcvar/colors.parquet"),columns=["det","sid","m_f106","m_f129","m_f158"])
df=df.merge(col,on=["det","sid"],how="left"); df["c106_158"]=df.m_f106-df.m_f158; df["c129_158"]=df.m_f129-df.m_f158
df["D21"]=df.magE2-df.magE1; df["D21ap"]=df.magE2ap-df.magE1ap; df["mean1018"]=(df.magE1+df.magE2)/2
def q(x):
    x=np.asarray(x,float); x=x[np.isfinite(x)]
    return "n=%d med=%.3f q25=%.3f q75=%.3f frac|D|>=0.25:%.3f frac>=0.5:%.3f" % (len(x),np.median(x),np.quantile(x,.25),np.quantile(x,.75),float(np.mean(np.abs(x)>=0.25)),float(np.mean(np.abs(x)>=0.5))) if len(x) else "n=0"
print("== saturation vs mag (all common stars)")
for lo,hi in [(13,15),(15,16),(16,17),(17,18),(18,18.5),(18.5,19),(19,20)]:
    m=(df.mean1018>=lo)&(df.mean1018<hi)
    print("mag %.1f-%.1f n=%d sat1>0.2 %.3f sat2>0.2 %.3f satboth<=0.2 %.3f D21: %s D21ap: %s" % (lo,hi,m.sum(),float(np.mean(df.sat1[m]>0.2)),float(np.mean(df.sat2[m]>0.2)),float(np.mean((df.sat1[m]<=0.2)&(df.sat2[m]<=0.2))),q(df.D21[m]),q(df.D21ap[m])),flush=True)
print("== red bright unsaturated pools")
red=np.isfinite(df.c106_158)&(df.c106_158>=0.30)&np.isfinite(df.c129_158)&(df.c129_158>=0.12)
for lab,m in [("red mean<=18.5",red&(df.mean1018<=18.5)),("red mean<=18.5 satboth<=0.2",red&(df.mean1018<=18.5)&(df.sat1<=0.2)&(df.sat2<=0.2)),("red 18.5-20 satboth<=0.2",red&(df.mean1018>18.5)&(df.mean1018<=20)&(df.sat1<=0.2)&(df.sat2<=0.2)),("red any mag satboth<=0.2",red&(df.sat1<=0.2)&(df.sat2<=0.2))]:
    print(lab,"n=%d D21 %s"%(int(m.sum()),q(df.D21[m])),flush=True)
# OGLE controls matched 1as raw (aggregate only)
tree=cKDTree(unit(df.ra.values,df.dec.values)); rad=2*np.sin(np.radians(1/3600)/2)
ext=pd.read_parquet(os.path.join(ROOT,"work/lmcvar/ext/ext_all.parquet"))
groups={"OGLE3_Mira":ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("Mira",na=False)],"EROS2_Mira":ext[(ext.cat=="EROS2")&ext.vtype.str.contains("Mira",na=False)],"OGLE3_SRV":ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("SRV",na=False)],"OGLE3_OSARG_AGB":ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("OSARG AGB",na=False)],"OGLE3_LPVall":ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("lpv",na=False)],"Gaia_LPV":ext[(ext.cat=="GaiaDR3var")&(ext.vtype=="LPV")]}
for lab,g in groups.items():
    d,j=tree.query(unit(g.ra.values,g.dec.values),distance_upper_bound=rad); ok=np.isfinite(d); m=df.iloc[j[ok]]
    satok=(m.sat1<=0.2)&(m.sat2<=0.2)
    print("== %s matched=%d satboth<=0.2: %d (%.2f) meanmag med=%.2f"%(lab,len(m),int(satok.sum()),float(satok.mean()),float(np.nanmedian(m.mean1018))),flush=True)
    print("  allmatched D21 %s | D21ap %s"%(q(m.D21),q(m.D21ap)),flush=True)
    print("  saturated D21 %s | D21ap %s"%(q(m.D21[~satok]),q(m.D21ap[~satok])),flush=True)
    print("  unsaturated D21 %s | D21ap %s"%(q(m.D21[satok]),q(m.D21ap[satok])),flush=True)
    print("  psf-ap D21 sign agree frac (finite): %.3f  med|D21-D21ap|=%.3f"%(float(np.mean(np.sign(m.D21[np.isfinite(m.D21)&np.isfinite(m.D21ap)])==np.sign(m.D21ap[np.isfinite(m.D21)&np.isfinite(m.D21ap)]))),float(np.nanmedian(np.abs(m.D21-m.D21ap)))),flush=True)
