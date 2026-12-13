import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Frozen census (RULES.md 2026-12-13): colour box C, variability V21/V20,
# controls (shifts, mirror, shuffle, reddened field), recovery rates.
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT="the project root"; W=f"{ROOT}/work/muse_lmcyso"
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
def unit(ra,dec):
    ra=np.radians(np.asarray(ra,float)); dec=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
def mad_sig(x):
    x=np.asarray(x,float); x=x[np.isfinite(x)]
    if len(x)<5: return np.nan,np.nan
    med=np.median(x); return float(med),float(1.4826*np.median(np.abs(x-med)))
df=pd.read_parquet(f"{W}/parentS.parquet")
p(f"parentS rows={len(df)} parentU={int(df.in_parentU.sum())}")
U=df.in_parentU.values.astype(bool); S=df.in_parentS.values.astype(bool)
df["D21"]=df.magE2.values-df.magE1.values; df["D20"]=df.magE2.values-df.magE0.values; df["D21ap"]=df.magE2ap.values-df.magE1ap.values
bins=np.array([0,19,20,21,22,23,30.0]); df["magbin"]=np.clip(np.digitize(df.mean1018.values,bins)-1,0,len(bins)-2)
sub=df[U]
stats={}; detstats={}
for det,g in sub.groupby("det"):
    idx=g.index.values; detstats[det]=(mad_sig(df.D21.values[idx]),mad_sig(df.D20.values[idx]),mad_sig(df.D21ap.values[idx]))
for (det,bn),g in sub.groupby(["det","magbin"]):
    idx=g.index.values
    if len(idx)<30: stats[(det,int(bn))]=detstats[det]
    else: stats[(det,int(bn))]=(mad_sig(df.D21.values[idx]),mad_sig(df.D20.values[idx]),mad_sig(df.D21ap.values[idx]))
gall=(mad_sig(sub.D21.values),mad_sig(sub.D20.values),mad_sig(sub.D21ap.values))
def fillv(v): return gall if any(np.isnan(x[0]) or np.isnan(x[1]) for x in v) else v
stats={k:fillv(v) for k,v in stats.items()}; detstats={k:fillv(v) for k,v in detstats.items()}
rows=[]
for (det,bn),v in sorted(stats.items()):
    (m21,s21),(m20,s20),(ma,sa)=v; rows.append(dict(det=det,magbin=int(bn),n=int(((df.det.values==det)&(df.magbin.values==bn)&U).sum()),med21=m21,sig21=s21,med20=m20,sig20=s20,med21ap=ma,sig21ap=sa))
pd.DataFrame(rows).to_csv(f"{W}/ensemble_stats.csv",index=False)
med21=np.full(len(df),np.nan); sig21=np.full(len(df),np.nan); med20=np.full(len(df),np.nan); sig20=np.full(len(df),np.nan); medap=np.full(len(df),np.nan)
detarr=df.det.values; binarr=df.magbin.values
for (det,bn),v in stats.items():
    m=(detarr==det)&(binarr==bn); (a,sa),(b,sb),(c,sc)=v; med21[m]=a; sig21[m]=sa; med20[m]=b; sig20[m]=sb; medap[m]=c
missing=~np.isfinite(med21)
for det,v in detstats.items():
    m=missing&(detarr==det); (a,sa),(b,sb),(c,sc)=v; med21[m]=a; sig21[m]=sa; med20[m]=b; sig20[m]=sb; medap[m]=c
mm=~np.isfinite(med21)
if mm.any():
    (a,sa),(b,sb),(c,sc)=gall; med21[mm]=a; sig21[mm]=sa; med20[mm]=b; sig20[mm]=sb; medap[mm]=c; p(f"global fallback rows={int(mm.sum())}")
df["d21"]=df.D21.values-med21; df["d20"]=df.D20.values-med20; df["d21ap"]=df.D21ap.values-medap; df["S21"]=np.abs(df.d21.values)/sig21
df["V21"]=(np.abs(df.d21.values)>=0.25)&(df.S21.values>=6)&np.isfinite(df.d21ap.values)&(np.sign(df.d21ap.values)==np.sign(df.d21.values))&(np.abs(df.d21ap.values)>=0.5*np.abs(df.d21.values))
df["V20"]=np.isfinite(df.d20.values)&(np.sign(df.d20.values)==np.sign(df.d21.values))&(np.abs(df.d20.values)>=0.20)
def boxC(d,shift=0.0,c213=None,c184=None):
    c213v=d.c158_213.values if c213 is None else c213; c184v=d.c158_184.values if c184 is None else c184
    sigok=np.ones(len(d),bool) if c213 is not None else ((c213v-(0.10+shift))/d.ec158_213.values>=3)&((c184v-(0.05+shift))/d.ec158_184.values>=3)
    return (c213v>=0.10+shift)&(c184v>=0.05+shift)&(d.c129_158.values>=-0.25)&(d.c106_158.values>=-0.40)&sigok
def boxStrong(d): return (d.c158_213.values>=0.30)&(d.c158_184.values>=0.15)&(d.c129_158.values>=-0.25)&(d.c106_158.values>=-0.40)
dU=df[U]; dS=df[S]
C_U=boxC(dU); C_S=boxC(dS); ST_U=boxStrong(dU)
df["inC"]=False; df.loc[dU.index[C_U],"inC"]=True
CV_U=C_U&dU.V21.values; CV2_U=CV_U&dU.V20.values
p(f"TierU n={len(dU)} C={int(C_U.sum())} strong={int(ST_U.sum())} CV={int(CV_U.sum())} CV2={int(CV2_U.sum())} V21onlyU={int(dU.V21.sum())}")
p(f"TierS n={len(dS)} C={int(C_S.sum())} (TierS-only diagnostic, no V claim)")
p(f"TierU V21 rate all={float(dU.V21.mean()):.5f} inC={float(dU.V21.values[C_U].mean()) if C_U.sum() else np.nan:.5f}")
# saturation audit for TierS C by mag bin
rows=[]
for lo in range(13,24):
    m=(dS.m_f158.values>=lo)&(dS.m_f158.values<lo+1); gg=dS[m]; cc=boxC(gg)
    if len(gg)==0: continue
    rows.append(dict(mag_lo=lo,mag_hi=lo+1,n_tierS=len(gg),n_C=int(cc.sum()),frac_bothunsat=float(np.mean((gg.sat1.values<=0.2)&(gg.sat2.values<=0.2))),frac_C_bothunsat=float(np.mean((gg.sat1.values[cc]<=0.2)&(gg.sat2.values[cc]<=0.2))) if cc.sum() else np.nan))
    p(f"satbin m158 {lo}-{lo+1} nS={len(gg)} C={int(cc.sum())} bothunsat={rows[-1][chr(102)+chr(114)+chr(97)+chr(99)+chr(95)+chr(98)+chr(111)+chr(116)+chr(104)+chr(117)+chr(110)+chr(115)+chr(97)+chr(116)]:.3f}")
pd.DataFrame(rows).to_csv(f"{W}/saturation_audit_C_by_mag.csv",index=False)
# controls
ctrl=[]
def addctrl(name,n,m): ctrl.append(dict(control=name,n=float(n),n_parent=int(m.sum()) if hasattr(m,"sum") else int(m)))
addctrl("real_C_TierU",int(C_U.sum()),U); addctrl("real_strong_TierU",int(ST_U.sum()),U); addctrl("real_CV_TierU",int(CV_U.sum()),U); addctrl("real_CV2_TierU",int(CV2_U.sum()),U)
for sh in (-0.30,-0.15,0.15,0.30):
    cs=boxC(dU,shift=sh); addctrl(f"shift_{sh:+.2f}_C",int(cs.sum()),U); addctrl(f"shift_{sh:+.2f}_CV",int((cs&dU.V21.values).sum()),U)
mir=(dU.c158_213.values<=-0.10)&(dU.c158_184.values<=-0.05)&(dU.c129_158.values<=-0.25)&(dU.c106_158.values<=-0.40)
addctrl("blue_mirror_C",int(mir.sum()),U); addctrl("blue_mirror_CV",int((mir&dU.V21.values).sum()),U)
# shuffle x20 within det x 1mag m158 bins
rng=np.random.default_rng(20261213)
idxU=np.where(U)[0]; m184=df.m_f184.values[idxU]; m213=df.m_f213.values[idxU]; m158v=df.m_f158.values[idxU]
keys={}
for i,ix in enumerate(idxU): keys.setdefault((detarr[ix],int(np.floor(m158v[i]))),[]).append(i)
shC=[]; shCV=[]
for it in range(20):
    pm184=m184.copy(); pm213=m213.copy()
    for kk,ii in keys.items():
        ii=np.array(ii); perm=rng.permutation(ii); pm184[ii]=m184[perm]; pm213[ii]=m213[perm]
    c213s=m158v-pm213; c184s=m158v-pm184
    cs=(c213s>=0.10)&(c184s>=0.05)&(dU.c129_158.values>=-0.25)&(dU.c106_158.values>=-0.40)&((c213s-0.10)/dU.ec158_213.values>=3)&((c184s-0.05)/dU.ec158_184.values>=3)
    shC.append(int(cs.sum())); shCV.append(int((cs&dU.V21.values).sum()))
addctrl("shuffle_C_mean",float(np.mean(shC)),U); ctrl[-1]["n_sd"]=float(np.std(shC,ddof=1)); addctrl("shuffle_CV_mean",float(np.mean(shCV)),U); ctrl[-1]["n_sd"]=float(np.std(shCV,ddof=1))
p(f"shuffle C mean={np.mean(shC):.1f} sd={np.std(shC,ddof=1):.1f} CV mean={np.mean(shCV):.1f} sd={np.std(shCV,ddof=1):.1f}")
# reddened field control empirical
red=(dU.c106_158.values>=0.10)&(dU.c158_213.values<0.0)
addctrl("red_noexcess_n",int(red.sum()),U); 
p(f"red-no-excess control n={int(red.sum())} V21rate={float(dU.V21.values[red].mean()) if red.sum() else np.nan:.5f} vs C V21rate={float(dU.V21.values[C_U].mean()) if C_U.sum() else np.nan:.5f} vs TierU={float(dU.V21.mean()):.5f}")
# model pass fractions (colour cuts only, no sigma)
M=pd.read_csv(f"{W}/model_colours_yso.csv")
def colouronly(mdf): return (mdf.c158_213.values>=0.10)&(mdf.c158_184.values>=0.05)&(mdf.c129_158.values>=-0.25)&(mdf.c106_158.values>=-0.40)
ph=M[M.kind=="photosphere"]; dk=M[M.kind=="disk"]
p(f"model photospheres passC colouronly {int(colouronly(ph).sum())}/{len(ph)} by Av: "+" ".join(f"Av{a:g}={int(colouronly(ph[ph.Av==a]).sum())}/{int((ph.Av==a).sum())}" for a in sorted(ph.Av.unique())))
p(f"model disks passC colouronly {int(colouronly(dk).sum())}/{len(dk)} by dust213: "+" ".join(f"d{a:g}={int(colouronly(dk[dk.dust213==a]).sum())}/{int((dk.dust213==a).sum())}" for a in sorted(dk.dust213.unique())))
pd.DataFrame(ctrl).to_csv(f"{W}/control_counts.csv",index=False)
# save passers
keep=["det","sid","ra","dec","x","y","nn","sharp","ext","magE0","magE1","magE2","magE1ap","magE2ap","n1","n2","sat1","sat2","mean1018"]+[f"m_{f}" for f in ["f062","f087","f106","f129","f146","f158","f184","f213"]]+[f"sn_{f}" for f in ["f062","f087","f106","f129","f146","f158","f184","f213"]]+["c062_158","c087_158","c106_158","c129_158","c158_184","c158_213","c106_213","ec158_213","ec158_184","d21","d20","d21ap","S21","V21","V20"]
pu=dU[C_U].copy(); pu["sig213"]=(pu.c158_213.values-0.10)/pu.ec158_213.values; pu["sig184"]=(pu.c158_184.values-0.05)/pu.ec158_184.values; pu["sigmin_ir"]=np.minimum(pu.sig213.values,pu.sig184.values); pu["strong"]=boxStrong(pu)
pu[keep+["sig213","sig184","sigmin_ir","strong"]].to_csv(f"{W}/passers_U.csv",index=False)
ps=dS[C_S].copy(); ps["tierU"]=U[C_S]
ps[keep].to_csv(f"{W}/passers_S.csv",index=False)
p(f"wrote passers_U={len(pu)} passers_S={len(ps)}")
# recovery: SIMBAD cones matched to parentS/U sky positions
rad1=2*np.sin(np.radians(1.0/3600)/2)
treeS=cKDTree(unit(dS.ra.values,dS.dec.values))
def recovery(conefile,label,otypes):
    sim=pd.read_csv(f"{W}/{conefile}")
    rows=[]
    for ot in otypes:
        g=sim[sim.otype==ot]
        if len(g)==0:
            rows.append(dict(source=label,otype=ot,n_cone=0,n_matched_parentS=0,n_matched_parentU=0,n_passC=0,n_passCV=0,n_passCV2=0)); continue
        d,j=treeS.query(unit(g.ra.values,g.dec.values),distance_upper_bound=rad1); ok=np.isfinite(d)
        m=dS.iloc[j[ok]].copy()
        isU=m.in_parentU.values.astype(bool)
        inC=boxC(m) if len(m) else np.array([],bool)
        rows.append(dict(source=label,otype=ot,n_cone=len(g),n_matched_parentS=int(ok.sum()),n_matched_parentU=int(isU.sum()),n_with_colours=int(ok.sum()),n_in_parent=int(isU.sum()),n_passC=int(inC.sum()) if len(m) else 0,n_passC_TierU=int((inC&isU).sum()) if len(m) else 0,n_passCV=int((inC&isU&m.V21.values).sum()) if len(m) else 0,n_passCV2=int((inC&isU&m.V21.values&m.V20.values).sum()) if len(m) else 0))
        p(f"rec {label} {ot}: cone={len(g)} matchedS={int(ok.sum())} matchedU={int(isU.sum())} passC={rows[-1][chr(110)+chr(95)+chr(112)+chr(97)+chr(115)+chr(115)+chr(67)]} passCV={rows[-1][chr(110)+chr(95)+chr(112)+chr(97)+chr(115)+chr(115)+chr(67)+chr(86)]}")
    return rows
allrows=[]
allrows+=recovery("simbad_cone060.csv","cone060",["Y*O","Y*?","TT*","Or*","Be*","Em*","PN","HII","WR*","C*","Ab*"])
allrows+=recovery("simbad_yso_cone2deg.csv","yso2deg",["Y*O","Y*?","Or*"])
# ext groups matched to parentS
ext=pd.read_parquet(f"{ROOT}/work/lmcvar/ext/ext_all.parquet")
groups={
 "OGLE3_OSARG_RGB": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("OSARG RGB",na=False)],
 "OGLE3_OSARG_AGB": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("OSARG AGB",na=False)],
 "OGLE3_Mira": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("Mira",na=False)],
 "OGLE3_SRV": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("SRV",na=False)],
 "Gaia_LPV": ext[(ext.cat=="GaiaDR3var")&(ext.vtype=="LPV")],
 "OGLE4_RRLYR_neg": ext[(ext.cat=="OGLE4")&ext.vtype.str.contains("rrlyr",na=False)],
}
for lab,g in groups.items():
    if len(g)==0: continue
    d,j=treeS.query(unit(g.ra.values,g.dec.values),distance_upper_bound=rad1); ok=np.isfinite(d); m=dS.iloc[j[ok]].copy(); isU=m.in_parentU.values.astype(bool); inC=boxC(m) if len(m) else np.array([],bool)
    allrows.append(dict(source="ext",otype=lab,n_cone=len(g),n_matched_parentS=int(ok.sum()),n_matched_parentU=int(isU.sum()),n_with_colours=int(ok.sum()),n_in_parent=int(isU.sum()),n_passC=int(inC.sum()) if len(m) else 0,n_passC_TierU=int((inC&isU).sum()) if len(m) else 0,n_passCV=int((inC&isU&m.V21.values).sum()) if len(m) else 0,n_passCV2=int((inC&isU&m.V21.values&m.V20.values).sum()) if len(m) else 0))
    p(f"rec ext {lab}: ext={len(g)} matchedS={int(ok.sum())} U={int(isU.sum())} passC={allrows[-1][chr(110)+chr(95)+chr(112)+chr(97)+chr(115)+chr(115)+chr(67)]}")
pd.DataFrame(allrows).to_csv(f"{W}/recovery_counts.csv",index=False)
open(f"{W}/03_census.log.txt","w").write("\n".join(L)+"\n")
print("DONE03 census")
