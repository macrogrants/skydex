import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1"); os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..")); OUT=os.path.join(ROOT,"work/muse_lmcmira")
def unit(ra,dec):
    ra=np.radians(ra); dec=np.radians(dec); return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
# 1006 exact times from visit index (prog col)
v=pd.read_csv(os.path.join(ROOT,"work/transients/followup/CT1_third_roman_visits.csv"))
v6=v[(v.prog==1006)&(v.visit.astype(str).str.contains("01001001",na=False))]
lines=[]
def p(s): s=str(s); print(s,flush=True); lines.append(s)
p("1006 visit01001001 rows=%d cols filt counts=%s" % (len(v6), v6.filt.value_counts().to_dict() if len(v6) else {}))
if len(v6):
    for f,g in v6.groupby("filt"):
        p("1006 %s n=%d mjd %.4f..%.4f median %.4f starts %s..%s" % (f,len(g),g.mjd_mid.min(),g.mjd_mid.max(),g.mjd_mid.median(),g.start.min(),g.start.max()))
    f146=v6[v6.filt.astype(str).str.lower()=="f146"]
    if len(f146): p("1006 F146 allvisit median %.5f range %.5f..%.5f n=%d" % (f146.mjd_mid.median(),f146.mjd_mid.min(),f146.mjd_mid.max(),len(f146)))
# refs d1 all
refs=[]
for i in range(1,19):
    det="wfi%02d"%i
    r=pd.read_parquet(os.path.join(ROOT,"work/lmc/lc/%s_d1_ref.parquet"%det),columns=["sid","ra","dec","psf_flux","nn_distance","sharpness","is_extended"])
    r["det"]=det; refs.append(r)
ref=pd.concat(refs,ignore_index=True)
ref["m_ref"]=31.4-2.5*np.log10(np.maximum(ref.psf_flux.values,1e-9))
col=pd.read_parquet(os.path.join(ROOT,"work/lmcvar/colors.parquet"))
ref=ref.merge(col,on=["det","sid"],how="left")
p("ref merged %d colors finite f146 %d" % (len(ref),int(np.isfinite(ref.m_f146).sum())))
for nm,c in [("c062_158","m_f062"),("c087_158","m_f087"),("c106_158","m_f106"),("c129_158","m_f129"),("c146_158","m_f146")]:
    ref[nm]=ref[c]-ref.m_f158
def quant(df,label,cols):
    p("== %s n=%d" % (label,len(df)))
    for c in cols:
        x=df[c].values.astype(float); x=x[np.isfinite(x)]
        if len(x): p(" %s nfin=%d q05=%.3f q25=%.3f med=%.3f q75=%.3f q95=%.3f" % (c,len(x),*np.quantile(x,[.05,.25,.5,.75,.95])))
cols=["m_f146","m_ref","c062_158","c087_158","c106_158","c129_158","c146_158","m_f158"]
quant(ref,"ALL d1 ref",cols)
quant(ref[ref.m_f146<=19],"ALL colorsF146<=19",cols)
quant(ref[ref.m_f146<=18],"ALL colorsF146<=18",cols)
# OGLE controls matched 1 arcsec (unit chord)
tree=cKDTree(unit(ref.ra.values,ref.dec.values)); rad=2*np.sin(np.radians(1/3600)/2)
ext=pd.read_parquet(os.path.join(ROOT,"work/lmcvar/ext/ext_all.parquet"))
def match(df,label):
    d,j=tree.query(unit(df.ra.values,df.dec.values),distance_upper_bound=rad)
    ok=np.isfinite(d); m=ref.iloc[j[ok]].copy(); m["ext_name"]=df.name.values[ok]; m["vtype"]=df.vtype.values[ok]; m["period"]=df.period.values[ok]; m["cat"]=df.cat.values[ok]
    quant(m,label+" matched1as",cols)
    p(" %s period finite %d med %.1f" % (label,int(np.isfinite(m.period).sum()),np.nanmedian(m.period) if np.isfinite(m.period).any() else np.nan))
    return m
groups={
 "OGLE3 Mira": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("Mira",na=False)],
 "EROS2 Mira": ext[(ext.cat=="EROS2")&ext.vtype.str.contains("Mira",na=False)],
 "OGLE3 SRV": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("SRV",na=False)],
 "OGLE3 OSARG-AGB": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("OSARG AGB",na=False)],
 "OGLE3 OSARG-RGB": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("OSARG RGB",na=False)],
 "Gaia LPV": ext[(ext.cat=="GaiaDR3var")&(ext.vtype=="LPV")],
 "OGLE3 LPV all": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("lpv",na=False)],
 "RRlyr OGLE4 (neg ctrl colour)": ext[(ext.cat=="OGLE4")&ext.vtype.str.contains("rrlyr",na=False)],
}
for lab,df in groups.items():
    p("group %s extrows=%d" % (lab,len(df))); match(df,lab)
ref.to_parquet(os.path.join(OUT,"ref_colors_slim.parquet"))
open(os.path.join(OUT,"controls_agg.txt"),"w").write("\n".join(lines)+"\n")
