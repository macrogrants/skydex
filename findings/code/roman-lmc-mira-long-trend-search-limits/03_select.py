import os
os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1"); os.environ.setdefault("MKL_NUM_THREADS","1"); os.environ.setdefault("NUMEXPR_NUM_THREADS","1")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..")); OUT=os.path.join(ROOT,"work/muse_lmcmira"); PART=os.path.join(OUT,"epochs_parts")
def unit(ra,dec):
    ra=np.radians(np.asarray(ra,float)); dec=np.radians(np.asarray(dec,float)); return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
def mad_sig(x):
    x=np.asarray(x,float); x=x[np.isfinite(x)]
    if len(x)<5: return np.nan,np.nan
    med=np.median(x); return med,1.4826*np.median(np.abs(x-med))
parts=[pd.read_parquet(os.path.join(PART,"wfi%02d.parquet"%i)) for i in range(1,19)]
df=pd.concat(parts,ignore_index=True); print("epochs rows",len(df),flush=True)
col=pd.read_parquet(os.path.join(ROOT,"work/lmcvar/colors.parquet"),columns=["det","sid","m_f062","m_f087","m_f106","m_f129","m_f146","m_f158","m_f184","m_f213","n_f146","sn_f146","sn_f158"])
df=df.merge(col,on=["det","sid"],how="left")
df["magE0"]=df.m_f146; df["mean1018"]=(df.magE1+df.magE2)/2
df["D21"]=df.magE2-df.magE1; df["D10"]=df.magE1-df.magE0; df["D20"]=df.magE2-df.magE0; df["D21ap"]=df.magE2ap-df.magE1ap
df["c106_158"]=df.m_f106-df.m_f158; df["c129_158"]=df.m_f129-df.m_f158; df["c062_158"]=df.m_f062-df.m_f158; df["c087_158"]=df.m_f087-df.m_f158
# parent components for cutflow
P1=df.common.values
P2=(df.n1.values>=150)&(df.n2.values>=450)&(df.sat1.values<=0.20)&(df.sat2.values<=0.20)
P3=np.isfinite(df.mean1018.values)&(df.mean1018.values<=18.5)&(df.mean1018.values>=13.5)&(df.magE1.values<=19.5)&(df.magE2.values<=19.5)
RED=np.isfinite(df.c106_158.values)&(df.c106_158.values>=0.30)&np.isfinite(df.c129_158.values)&(df.c129_158.values>=0.12)
BLUE=np.isfinite(df.c106_158.values)&(df.c106_158.values<0.10)
parent=P1&P2&P3&RED; blue=P1&P2&P3&BLUE
print("cutflow P1 %d P1P2 %d +P3 %d +RED(parent) %d ; bluectrl %d" % (P1.sum(),(P1&P2).sum(),(P1&P2&P3).sum(),parent.sum(),blue.sum()),flush=True)
bins=np.array([13.5,16.0,17.0,18.0,18.5,1e9])
df["magbin"]=np.clip(np.digitize(df.mean1018.values,bins)-1,0,len(bins)-2)
# ensemble stats from parent, fallback det-wide
stats={}; detstats={}
for det,gidx in df[parent].groupby("det").groups.items():
    idx=np.array(list(gidx)); detstats[det]=(mad_sig(df.D21.values[idx]),mad_sig(df.D20.values[idx]),mad_sig(df.D21ap.values[idx]))
for (det,bn),gidx in df[parent].groupby(["det","magbin"]).groups.items():
    idx=np.array(list(gidx))
    if len(idx)<30:
        stats[(det,int(bn))]=detstats[det]; src="detwide(n=%d)"%len(idx)
    else:
        stats[(det,int(bn))]=(mad_sig(df.D21.values[idx]),mad_sig(df.D20.values[idx]),mad_sig(df.D21ap.values[idx])); src="cell"
gp_all=df[parent]; GSTATS=(mad_sig(gp_all.D21.values),mad_sig(gp_all.D20.values),mad_sig(gp_all.D21ap.values))
def _fill(v):
    return GSTATS if any(np.isnan(x[0]) for x in v) else v
stats={k:_fill(v) for k,v in stats.items()}; detstats={k:_fill(v) for k,v in detstats.items()}
print("global parent stats for fallback:",GSTATS,flush=True)
rows=[]
for (det,bn),v in sorted(stats.items()):
    (m21,s21),(m20,s20),(ma,sa)=v; rows.append(dict(det=det,magbin=int(bn),n=int(((df.det==det)&(df.magbin==bn)&parent).sum()),med21=m21,sig21=s21,med20=m20,sig20=s20,med21ap=ma,sig21ap=sa))
st=pd.DataFrame(rows); st.to_csv(os.path.join(OUT,"ensemble_stats.csv"),index=False); print(st.to_string(),flush=True)
# apply corrected deltas to ALL rows (for OGLE recovery denominators)
med21=np.full(len(df),np.nan); sig21=np.full(len(df),np.nan); med20=np.full(len(df),np.nan); sig20=np.full(len(df),np.nan); medap=np.full(len(df),np.nan)
detarr=df.det.values; binarr=df.magbin.values
for (det,bn),v in stats.items():
    m=(detarr==det)&(binarr==bn); (a,sa),(b,sb),(c,sc)=v; med21[m]=a; sig21[m]=sa; med20[m]=b; sig20[m]=sb; medap[m]=c
# rows whose det/bin not in parent stats (no parent in cell): use detwide
missing=~np.isfinite(med21)
for det,v in detstats.items():
    m=missing&(detarr==det); (a,sa),(b,sb),(c,sc)=v; med21[m]=a; sig21[m]=sa; med20[m]=b; sig20[m]=sb; medap[m]=c
if np.isnan(med21).any():
    gp=df[parent]; g=(mad_sig(gp.D21.values),mad_sig(gp.D20.values),mad_sig(gp.D21ap.values)); mm=np.isnan(med21); med21[mm]=g[0][0]; sig21[mm]=g[0][1]; med20[mm]=g[1][0]; sig20[mm]=g[1][1]; medap[mm]=g[2][0]; print("global fallback applied to %d rows %s"%(int(mm.sum()),g),flush=True)
df["d21"]=df.D21-med21; df["d20"]=df.D20-med20; df["d21ap"]=df.D21ap-medap
df["S21"]=np.abs(df.d21)/sig21
df["V1"]=(np.abs(df.d21.values)>=0.25)&(df.S21.values>=6)&np.isfinite(df.d21ap.values)&(np.sign(df.d21ap.values)==np.sign(df.d21.values))&(np.abs(df.d21ap.values)>=0.5*np.abs(df.d21.values))
df["V2"]=np.isfinite(df.magE0.values)&(np.sign(df.d20.values)==np.sign(df.d21.values))&(np.abs(df.d20.values)>=0.20)
df["parent"]=parent; df["bluectrl"]=blue
iso=df.nn.values>=0.8
# vectorised tier pre-pixel
tierarr=np.full(len(df),"none",dtype=object)
tierarr[df.V1.values]="C_V1only"
tierarr[df.V1.values&df.V2.values]="B_V1V2_blendsuspect"
tierarr[df.V1.values&df.V2.values&iso]="Apre_V1V2_isolated"
df["tier_prepix"]=tierarr
print("parent V1 %d V1V2 %d blue V1 %d blue V1V2 %d" % ((parent&df.V1.values).sum(),(parent&df.V1.values&df.V2.values).sum(),(blue&df.V1.values).sum(),(blue&df.V1.values&df.V2.values).sum()),flush=True)
print("all V1 by tierpre",pd.Series(tierarr[df.V1.values]).value_counts().to_dict(),flush=True)
slim=["det","sid","ra","dec","x","y","nn","sharp","ext","magE0","magE1","magE2","magE1ap","magE2ap","n1","n2","sat1","sat2","madf1","madf2","mean1018","m_f062","m_f087","m_f106","m_f129","m_f158","m_f184","m_f213","n_f146","c062_158","c087_158","c106_158","c129_158","D21","D20","D10","d21","d20","d21ap","S21","V1","V2","parent","bluectrl","tier_prepix"]
df[slim].to_parquet(os.path.join(OUT,"epochs_all.parquet"))
par=df[parent].copy(); par.to_parquet(os.path.join(OUT,"parent.parquet"))
pas=df[df.V1.values&parent].copy(); pas=pas.sort_values("S21",ascending=False); pas.to_csv(os.path.join(OUT,"passers_prepix.csv"),index=False)
print("passers_prepix(parent V1) %d" % len(pas),flush=True)
# saturation aggregate by mag (control, reported)
for lo,hi in [(13,15),(15,16),(16,17),(17,18),(18,19),(19,21)]:
    m=(df.mean1018.values>=lo)&(df.mean1018.values<hi)
    if m.sum(): print("satagg mean1018 %.0f-%.0f n=%d sat2>0.2 frac=%.3f medsat2=%.3f medsig21cell_example" % (lo,hi,m.sum(),float(np.mean(df.sat2.values[m]>0.2)),float(np.nanmedian(df.sat2.values[m]))),flush=True)
# C1 permutations on parent
rng=np.random.default_rng(20261212); idx=np.where(parent)[0]
E=np.c_[df.magE0.values[idx],df.magE1.values[idx],df.magE2.values[idx]]; AP=np.c_[df.magE1ap.values[idx],df.magE2ap.values[idx]]
# sig/med arrays for parent rows recompute from df columns
m21=med21[idx]; s21=sig21[idx]; m20=med20[idx]; ma=medap[idx]
cnts=[]; cnts2=[]
fin=np.isfinite(E).all(axis=1)
for it in range(200):
    Ep=np.empty_like(E)
    for j in range(3): pass
    perm=np.array([rng.permutation(3) for _ in range(len(idx))]) if False else np.argsort(rng.random((len(idx),3)),axis=1)
    Ep=np.take_along_axis(E,perm,axis=1)
    apperm=np.tile(np.array([0,1]),(len(idx),1)); flip=rng.random(len(idx))<0.5; apperm[flip]=[1,0]
    APp=np.take_along_axis(AP,apperm,axis=1)
    d21p=(Ep[:,2]-Ep[:,1])-m21; d20p=(Ep[:,2]-Ep[:,0])-m20; dap=(APp[:,1]-APp[:,0])-ma
    v1=(np.abs(d21p)>=0.25)&(np.abs(d21p)/s21>=6)&np.isfinite(dap)&(np.sign(dap)==np.sign(d21p))&(np.abs(dap)>=0.5*np.abs(d21p))&fin
    v2=np.isfinite(Ep[:,0])&(np.sign(d20p)==np.sign(d21p))&(np.abs(d20p)>=0.20)
    cnts.append(int(v1.sum())); cnts2.append(int((v1&v2).sum()))
print("C1 perm V1 median=%s max=%s q95=%s ; V1V2 median=%s max=%s" % (float(np.median(cnts)),max(cnts),float(np.quantile(cnts,.95)),float(np.median(cnts2)),max(cnts2)),flush=True)
# C2 displaced pairing within det/magbin parent, roll 1000
d21d=np.full(len(idx),np.nan); dapd=np.full(len(idx),np.nan)
pdf=df.iloc[idx]
for (det,bn),g in pdf.groupby(["det","magbin"]):
    pos=np.where((pdf.det.values==det)&(pdf.magbin.values==bn))[0]
    if len(pos)<10: continue
    roll=np.roll(pos,-min(1000,len(pos)//3))
    d21d[pos]=pdf.magE2.values[roll]-pdf.magE1.values[pos]-m21[pos]
    dapd[pos]=pdf.magE2ap.values[roll]-pdf.magE1ap.values[pos]-ma[pos]
v1d=(np.abs(d21d)>=0.25)&(np.abs(d21d)/s21>=6)&np.isfinite(dapd)&(np.sign(dapd)==np.sign(d21d))&(np.abs(dapd)>=0.5*np.abs(d21d))
print("C2 displaced V1 count=%d of %d" % (int(np.nansum(v1d)),len(idx)),flush=True)
np.savez(os.path.join(OUT,"controls_C1C2.npz"),perm_V1=np.array(cnts),perm_V1V2=np.array(cnts2),displaced_V1=int(np.nansum(v1d)))
# C4 OGLE recovery
ext=pd.read_parquet(os.path.join(ROOT,"work/lmcvar/ext/ext_all.parquet"))
tree=cKDTree(unit(df.ra.values,df.dec.values)); rad=2*np.sin(np.radians(1.0/3600)/2); rad05=2*np.sin(np.radians(0.5/3600)/2)
cosd=np.cos(np.radians(-69.5))
groups={
 "OGLE3_Mira": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("Mira",na=False)],
 "EROS2_Mira": ext[(ext.cat=="EROS2")&ext.vtype.str.contains("Mira",na=False)],
 "OGLE3_SRV": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("SRV",na=False)],
 "OGLE3_OSARG_AGB": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("OSARG AGB",na=False)],
 "OGLE3_OSARG_RGB": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("OSARG RGB",na=False)],
 "Gaia_LPV": ext[(ext.cat=="GaiaDR3var")&(ext.vtype=="LPV")],
 "OGLE3_LPVall": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("lpv",na=False)],
 "OGLE4_RRLYR_neg": ext[(ext.cat=="OGLE4")&ext.vtype.str.contains("rrlyr",na=False)],
 "VSX_M_SR": ext[(ext.cat=="VSX")&ext.vtype.isin(["M","SR","SR:","SRA","SRC","SR|M"])],
}
rec=[]
for lab,gdf in groups.items():
    d,j=tree.query(unit(gdf.ra.values,gdf.dec.values),distance_upper_bound=rad)
    ok=np.isfinite(d)
    # offset from bright matches (<19 magE2) within 1as raw
    dra=dde=0.0
    if ok.sum()>10:
        mm=df.magE2.values[j[ok]]<19
        if mm.sum()>=10:
            jj=j[ok][mm]; dra=float(np.median((gdf.ra.values[ok][mm]-df.ra.values[jj])*cosd)); dde=float(np.median(gdf.dec.values[ok][mm]-df.dec.values[jj]))
    d2,j2=tree.query(unit(gdf.ra.values-dra/cosd,gdf.dec.values-dde),distance_upper_bound=rad)
    ok2=np.isfinite(d2); rows=df.iloc[j2[ok2]]
    rec.append(dict(group=lab,ext_n=len(gdf),match1as_raw=int(ok.sum()),offset_dra_arcsec=dra*3600,offset_ddec_arcsec=dde*3600,match1as_corr=int(ok2.sum()),in_parent=int(rows.parent.sum()),V1=int(rows.V1.sum()),V1V2=int((rows.V1&rows.V2).sum()),parent_frac=float(rows.parent.mean()) if len(rows) else np.nan,V1_frac_of_matched=float(rows.V1.mean()) if len(rows) else np.nan,V1V2_frac_of_matched=float((rows.V1&rows.V2).mean()) if len(rows) else np.nan))
    mrep=rows.copy(); mrep["ext_name"]=gdf.name.values[ok2]; mrep["ext_vtype"]=gdf.vtype.values[ok2]; mrep["ext_cat"]=gdf.cat.values[ok2]; mrep["ext_period"]=gdf.period.values[ok2]; mrep["group"]=lab
    mrep[["det","sid","ra","dec","ext_name","ext_vtype","ext_cat","ext_period","group","magE0","magE1","magE2","mean1018","c106_158","c129_158","c062_158","d21","d20","S21","V1","V2","parent"]].to_csv(os.path.join(OUT,"ogle_match_%s.csv"%lab),index=False)
rec=pd.DataFrame(rec); rec.to_csv(os.path.join(OUT,"ogle_recovery.csv"),index=False); print(rec.to_string(),flush=True)
print("DONE03")
