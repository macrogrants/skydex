import os
for k in ["OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"]: os.environ[k]="1"
import numpy as np, pandas as pd
ROOT="."; OUT=ROOT+"/work/muse_m13wd/results"
st=pd.read_parquet(ROOT+"/work/m13/results/startable.parquet")
print("STARTABLE rows",len(st),"cols",list(st.columns))
print("by date/qual",st.groupby(["date","qual"]).size().to_dict())
print("mag range date1 qual",np.nanpercentile(st[(st.date==1)&st.qual].mag,[0,1,50,99,100]))
# colour columns present
cc=[c for c in st.columns if c.startswith("m_")]
print("colour mag cols",cc)
for c in cc:
 s=st[(st.date==1)&st.qual]; print(c,"finite",int(np.isfinite(s[c]).sum()),"median",float(np.nanmedian(s[c])) if np.isfinite(s[c]).sum() else None)
# locus aggregates date1 qual, requiring finite e<0.15 for 062,158,213,106
d1=st[(st.date==1)&st.qual].copy()
req=["m_f062","m_f158","m_f213","m_f106"]
for c in req: print("req finite+err<0.15",c,int((np.isfinite(d1[c])&(d1["e_"+c[2:]]<0.15)).sum()) if "e_"+c[2:] in d1 else "noerrcol")
clean=d1[np.isfinite(d1.m_f062)&np.isfinite(d1.m_f158)&np.isfinite(d1.m_f213)]
if "e_f062" in d1: clean=clean[(clean.e_f062<0.15)&(clean.e_f158<0.15)&(clean.e_f213<0.15)]
print("CLEAN_STARTABLE date1 qual finite 062/158/213 err<0.15",len(clean))
pairs=[("m_f062","m_f158"),("m_f062","m_f213"),("m_f106","m_f213"),("m_f087","m_f213"),("m_f129","m_f213"),("m_f184","m_f213"),("m_f146","m_f213")]
bins=[(16,18),(18,20),(20,21),(21,22),(22,23),(23,24),(24,25),(25,26),(26,28)]
for lo,hi in bins:
 s=clean[(clean.mag>=lo)&(clean.mag<hi)]
 if len(s)<20: print(f"bin {lo}-{hi} n={len(s)}"); continue
 out=[]
 for a,b in pairs:
  if a in s and b in s:
   col=(s[a]-s[b]).dropna(); out.append(f"{a[2:]}-{b[2:]}:{col.median():+.2f}[{col.quantile(.05):+.2f},{col.quantile(.95):+.2f}]")
 print(f"bin {lo}-{hi} n={len(s)} "+" ".join(out))
print("RADIAL zones locus m146 bins, colours 062-158 / 062-213 / 106-213")
for zlo,zhi in [(0,2),(2,5),(5,8),(8,15),(15,45)]:
 s0=clean[(clean.r_arcmin>=zlo)&(clean.r_arcmin<zhi)]; print(f"zone r{zlo}-{zhi} nclean={len(s0)}")
 for lo,hi in [(18,21),(21,23),(23,25),(25,27)]:
  s=s0[(s0.mag>=lo)&(s0.mag<hi)]
  if len(s)<20: print(f"  {lo}-{hi} n={len(s)}"); continue
  def q(a,b):
   c=(s[a]-s[b]).dropna(); return f"med{c.median():+.2f} q05{c.quantile(.05):+.2f} q95{c.quantile(.95):+.2f} n{len(c)}"
  print(f"  {lo}-{hi} n={len(s)} 062-158 {q(chr(109)+chr(95)+chr(102)+chr(48)+chr(54)+chr(50),chr(109)+chr(95)+chr(102)+chr(49)+chr(53)+chr(56))} | 062-213 {q(chr(109)+chr(95)+chr(102)+chr(48)+chr(54)+chr(50),chr(109)+chr(95)+chr(102)+chr(50)+chr(49)+chr(51))} | 106-213 {q(chr(109)+chr(95)+chr(102)+chr(49)+chr(48)+chr(54),chr(109)+chr(95)+chr(102)+chr(50)+chr(49)+chr(51))}")
print("pm_member counts clean",clean.pm_member.value_counts().to_dict() if "pm_member" in clean else None)
# SIMBAD WD matched to startable date1 stars
simb=pd.read_csv(ROOT+"/work/m13/ext/simbad_field_0p75deg.csv"); wd=simb[simb.otype.isin(["WD*","WD?"])].copy()
from scipy.spatial import cKDTree
RA0,DEC0=250.4218,36.4599; cosd=np.cos(np.radians(DEC0))
def tp(ra,dec): return np.c_[(ra-RA0)*cosd*3600,(dec-DEC0)*3600]
tree=cKDTree(tp(d1.ra.values,d1.dec.values)); dd,idx=tree.query(tp(wd.ra.values,wd.dec.values),k=1)
wd["sep_startable"]=dd; wd["r_arcmin"]=np.hypot((wd.ra.values-RA0)*cosd,(wd.dec.values-DEC0))*60
m=d1.iloc[idx].copy(); m["simbad_name"]=wd.main_id.values; m["otype"]=wd.otype.values; m["sp"]=wd.sp_type.values; m["simbad_r"]=wd.r_arcmin.values; m["simbad_sep"]=dd
mm=m[m.simbad_sep<0.5]
print(f"SIMBAD WD matched startable date1 <0.5as {len(mm)}/{len(wd)} ; <0.12as {int((mm.simbad_sep<0.12).sum())}")
cols=["simbad_name","otype","sp","simbad_r","simbad_sep","mag","m_f062","m_f158","m_f213","m_f106","pm_member","gaia_phot_g_mean_mag","gaia_bp_rp","gaia_parallax"]
cols=[c for c in cols if c in mm]
print(mm[cols].to_string(index=False))
mm.to_csv(OUT+"/audit2_simbad_wd.csv",index=False)
print("AUDIT2_DONE")
