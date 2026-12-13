import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Frozen census (RULES.md 2026-12-13): extreme box X TierP/TierS, shifted
# boxes, blue mirror, shuffle x20, locus fraction, model pass fractions,
# SIMBAD/ext recovery and contaminant pass rates. No pixel step here.
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT="the project root"; W=f"{ROOT}/work/muse_lmc213excess"
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
def unit(ra,dec):
    ra=np.radians(np.asarray(ra,float)); dec=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
TH213=0.60; TH184=0.30
def boxX(d,shift=0.0,c213=None,c184=None):
    c213v=d.c158_213.values if c213 is None else c213
    c184v=d.c158_184.values if c184 is None else c184
    sig=(c213v-(TH213+shift))/d.ec158_213.values>=3
    sig=sig&((c184v-(TH184+shift))/d.ec158_184.values>=3)
    return (c213v>=TH213+shift)&(c184v>=TH184+shift)&sig&(d.nn.values>=1.2)
df=pd.read_parquet(f"{W}/parentS.parquet")
p(f"parentS rows={len(df)} parentP={int(df.in_parentP.sum())} det sample={sorted(df.det.astype(str).unique())[:5]}")
Pmask=df.in_parentP.values.astype(bool); Smask=df.in_parentS.values.astype(bool)
dP=df[Pmask]; dS=df[Smask]
XP=boxX(dP); XS=boxX(dS)
p(f"TierP n={len(dP)} X={int(XP.sum())}")
p(f"TierS n={len(dS)} X={int(XS.sum())} X_TierSonly={int(XS.sum()-XP.sum())}")
locP=int(((dP.c158_213.values>=TH213)&(dP.c158_184.values>=TH184)).sum())
locS=int(((dS.c158_213.values>=TH213)&(dS.c158_184.values>=TH184)).sum())
p(f"locus no sig/nn: TierP={locP} ({locP/max(len(dP),1):.6f}) TierS={locS}")
rows=[]
for lo in range(13,24):
    m=(dS.m_f158.values>=lo)&(dS.m_f158.values<lo+1); gg=dS[m]; cc=boxX(gg)
    if len(gg)==0: continue
    rows.append(dict(mag_lo=lo,mag_hi=lo+1,n_tierS=len(gg),n_X=int(cc.sum()),frac_bothunsat=float(np.mean((gg.sat1.values<=0.2)&(gg.sat2.values<=0.2))),frac_X_bothunsat=float(np.mean((gg.sat1.values[cc]<=0.2)&(gg.sat2.values[cc]<=0.2))) if cc.sum() else np.nan))
    p(f"satbin m158 {lo}-{lo+1} nS={len(gg)} X={int(cc.sum())} bothunsat={rows[-1][chr(102)+chr(114)+chr(97)+chr(99)+chr(95)+chr(98)+chr(111)+chr(116)+chr(104)+chr(117)+chr(110)+chr(115)+chr(97)+chr(116)]:.3f}")
pd.DataFrame(rows).to_csv(f"{W}/saturation_audit_X_by_mag.csv",index=False)
ctrl=[]
def addctrl(name,n,npar,sd=None):
    r=dict(control=name,n=float(n),n_parent=int(npar))
    if sd is not None: r["n_sd"]=float(sd)
    ctrl.append(r)
addctrl("real_X_TierP",int(XP.sum()),len(dP)); addctrl("real_X_TierS",int(XS.sum()),len(dS))
addctrl("locus_nosig_TierP",locP,len(dP)); addctrl("locus_nosig_TierS",locS,len(dS))
for sh in (-0.30,-0.15,0.15,0.30):
    addctrl(f"shift_{sh:+.2f}_TierP",int(boxX(dP,shift=sh).sum()),len(dP))
mir=(dP.c158_213.values<=-0.90)&(dP.c158_184.values<=-0.50)&(((-0.90)-dP.c158_213.values)/dP.ec158_213.values>=3)&(((-0.50)-dP.c158_184.values)/dP.ec158_184.values>=3)
addctrl("blue_mirror_TierP",int(mir.sum()),len(dP))
rng=np.random.default_rng(20261213)
idxP=np.where(Pmask)[0]; m184=df.m_f184.values[idxP]; m213=df.m_f213.values[idxP]; m158v=df.m_f158.values[idxP]
detarr=df.det.values
keys={}
for i,ix in enumerate(idxP): keys.setdefault((detarr[ix],int(np.floor(m158v[i]))),[]).append(i)
sh=[]
for it in range(20):
    pm184=m184.copy(); pm213=m213.copy()
    for kk,ii in keys.items():
        ii=np.array(ii); perm=rng.permutation(ii); pm184[ii]=m184[perm]; pm213[ii]=m213[perm]
    cs=boxX(dP,c213=m158v-pm213,c184=m158v-pm184); sh.append(int(cs.sum()))
addctrl("shuffle_X_mean",float(np.mean(sh)),len(dP),float(np.std(sh,ddof=1)))
p(f"shuffle X mean={np.mean(sh):.1f} sd={np.std(sh,ddof=1):.1f} vals={sh}")
M=pd.read_csv(f"{W}/model_colours_extreme.csv")
def colouronly(mdf): return (mdf.c158_213.values>=TH213)&(mdf.c158_184.values>=TH184)
ph=M[M.kind=="photosphere"]; dk=M[M.kind=="dusty"]
p(f"model photospheres passX colouronly {int(colouronly(ph).sum())}/{len(ph)}; dusty {int(colouronly(dk).sum())}/{len(dk)} by dust213: "+" ".join(f"d{a:g}={int(colouronly(dk[dk.dust213==a]).sum())}/{int((dk.dust213==a).sum())}" for a in sorted(dk.dust213.unique())))
pd.DataFrame(ctrl).to_csv(f"{W}/control_counts.csv",index=False)
keep=["det","sid","ra","dec","x","y","nn","sharp","ext","mean1018","magE1","magE2","n1","n2","sat1","sat2"]+[f"m_{f}" for f in ["f062","f087","f106","f129","f158","f184","f213"]]+[f"sn_{f}" for f in ["f062","f087","f106","f129","f158","f184","f213"]]+["c062_158","c087_158","c106_158","c129_158","c158_184","c158_213","c106_213","c129_213","ec158_213","ec158_184"]
pp=dP[XP].copy(); pp["sig213"]=(pp.c158_213.values-TH213)/pp.ec158_213.values; pp["sig184"]=(pp.c158_184.values-TH184)/pp.ec158_184.values; pp["sigmin_ir"]=np.minimum(pp.sig213.values,pp.sig184.values)
pp=pp.sort_values("sigmin_ir",ascending=False)
pp[keep+["sig213","sig184","sigmin_ir"]].to_csv(f"{W}/passers_P.csv",index=False)
ps=dS[XS].copy(); ps["in_parentP"]=Pmask[XS]
ps[keep+["in_parentP"]].to_csv(f"{W}/passers_S.csv",index=False)
p(f"wrote passers_P={len(pp)} passers_S={len(ps)}")
rad1=2*np.sin(np.radians(1.0/3600)/2)
treeS=cKDTree(unit(dS.ra.values,dS.dec.values))
allrows=[]
def recovery_sim(conefile,label,otypes):
    sim=pd.read_csv(f"{W}/{conefile}"); p(f"{label} cone rows={len(sim)}")
    for ot in otypes:
        g=sim[sim.otype==ot]
        if len(g)==0:
            allrows.append(dict(source=label,otype=ot,n_cone=0,n_matched_parentS=0,n_matched_parentP=0,n_passX_TierP=0,n_passX_TierS=0)); continue
        d,j=treeS.query(unit(g.ra.values,g.dec.values),distance_upper_bound=rad1); ok=np.isfinite(d)
        m=dS.iloc[j[ok]].copy(); isP=m.in_parentP.values.astype(bool); inX=boxX(m) if len(m) else np.array([],bool)
        allrows.append(dict(source=label,otype=ot,n_cone=int(len(g)),n_matched_parentS=int(ok.sum()),n_matched_parentP=int(isP.sum()),n_passX_TierP=int((inX&isP).sum()) if len(m) else 0,n_passX_TierS=int(inX.sum()) if len(m) else 0))
        p(f"rec {label} {ot}: cone={len(g)} matchedS={int(ok.sum())} matchedP={int(isP.sum())} passXP={allrows[-1][chr(110)+chr(95)+chr(112)+chr(97)+chr(115)+chr(115)+chr(88)+chr(95)+chr(84)+chr(105)+chr(101)+chr(114)+chr(80)]} passXS={allrows[-1][chr(110)+chr(95)+chr(112)+chr(97)+chr(115)+chr(115)+chr(88)+chr(95)+chr(84)+chr(105)+chr(101)+chr(114)+chr(83)]}")
recovery_sim("simbad_cone060_all.csv","cone060all",["C*","cC*","Mi*","LP*","Y*O","Y*?","PN","Em*","Be*","HII"])
recovery_sim("simbad_cone2deg_red.csv","cone2degred",["C*","Mi*","Y*O","Y*?"])
ext=pd.read_parquet(f"{ROOT}/work/lmcvar/ext/ext_all.parquet")
groups={
 "OGLE3_OSARG_RGB": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("OSARG RGB",na=False)],
 "OGLE3_OSARG_AGB": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("OSARG AGB",na=False)],
 "OGLE3_Mira": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("Mira",na=False)],
 "OGLE3_SRV": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("SRV",na=False)],
 "Gaia_LPV": ext[(ext.cat=="GaiaDR3var")&(ext.vtype=="LPV")],
 "VMC_all": ext[ext.cat=="VMC"],
 "VSX_all": ext[ext.cat=="VSX"],
 "OGLE4_RRLYR_neg": ext[(ext.cat=="OGLE4")&ext.vtype.str.contains("rrlyr",na=False)],
}
for lab,g in groups.items():
    if len(g)==0: continue
    d,j=treeS.query(unit(g.ra.values,g.dec.values),distance_upper_bound=rad1); ok=np.isfinite(d); m=dS.iloc[j[ok]].copy(); isP=m.in_parentP.values.astype(bool); inX=boxX(m) if len(m) else np.array([],bool)
    allrows.append(dict(source="ext",otype=lab,n_cone=int(len(g)),n_matched_parentS=int(ok.sum()),n_matched_parentP=int(isP.sum()),n_passX_TierP=int((inX&isP).sum()) if len(m) else 0,n_passX_TierS=int(inX.sum()) if len(m) else 0))
    p(f"rec ext {lab}: ext={len(g)} matchedS={int(ok.sum())} P={int(isP.sum())} passXP={allrows[-1][chr(110)+chr(95)+chr(112)+chr(97)+chr(115)+chr(115)+chr(88)+chr(95)+chr(84)+chr(105)+chr(101)+chr(114)+chr(80)]} passXS={allrows[-1][chr(110)+chr(95)+chr(112)+chr(97)+chr(115)+chr(115)+chr(88)+chr(95)+chr(84)+chr(105)+chr(101)+chr(114)+chr(83)]}")
pd.DataFrame(allrows).to_csv(f"{W}/recovery_counts.csv",index=False)
open(f"{W}/03_census.log.txt","w").write("\n".join(L)+"\n")
print("DONE03 census")
