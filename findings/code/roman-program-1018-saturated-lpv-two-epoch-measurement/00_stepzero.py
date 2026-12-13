import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Step-zero audit for muse_lmcbrightvar. AGGREGATES ONLY, before RULES freeze:
# match counts, saturation/n tiers, catalogue period distributions, T0-free
# predicted scale s=|sin(pi*dt/P)| where period on disk, 1018 exposure times,
# FIELD-star D21 noise quantiles (unsaturated AND saturated field stars).
# NO observed matched-sample magE1/magE2/D21 value is printed or used here.
# Read-only inputs: muse_lmcmira epochs_all.parquet, ext_all.parquet (lmcvar),
# data/index/exposures_1018.csv. ext_all is never written.
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT="the project root"; W=f"{ROOT}/work/muse_lmcbrightvar"; os.makedirs(W,exist_ok=True)
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
def unit(ra,dec):
    ra=np.radians(np.asarray(ra,float)); dec=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
def q(x):
    x=np.asarray(x,float); x=x[np.isfinite(x)]
    if len(x)==0: return "n=0"
    qs=np.quantile(x,[0.05,0.5,0.95]); return f"n={len(x)} q05={qs[0]:.3f} med={qs[1]:.3f} q95={qs[2]:.3f} min={x.min():.3f} max={x.max():.3f}"

ext=pd.read_parquet(f"{ROOT}/work/lmcvar/ext/ext_all.parquet")
p(f"ext_all rows={len(ext)} cols={list(ext.columns)}")
p("cat counts: "+str(ext.cat.value_counts().to_dict()))
p("VSX vtype top: "+str(ext[ext.cat=='VSX'].vtype.value_counts().head(20).to_dict()))
p("EROS2 vtype top: "+str(ext[ext.cat=='EROS2'].vtype.value_counts().head(20).to_dict()))
p("OGLE3 lpv vtype top: "+str(ext[(ext.cat=='OGLE3')&ext.vtype.str.contains('lpv',na=False)].vtype.value_counts().to_dict()))

def grp(df):
    return df
groups={
 "OGLE3_Mira": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("Mira",na=False)],
 "OGLE3_SRV": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("SRV",na=False)],
 "OGLE3_OSARG_AGB": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("OSARG AGB",na=False)],
 "OGLE3_OSARG_RGB": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("OSARG RGB",na=False)],
 "EROS2_LPV": ext[(ext.cat=="EROS2")&ext.vtype.str.startswith("LPV")],
 "EROS2_Mira": ext[(ext.cat=="EROS2")&ext.vtype.str.contains("Mira",na=False)],
 "EROS2_SRV": ext[(ext.cat=="EROS2")&ext.vtype.str.contains("SRV",na=False)],
 "Gaia_LPV": ext[(ext.cat=="GaiaDR3var")&(ext.vtype=="LPV")],
 "VSX_M_SR": ext[(ext.cat=="VSX")&ext.vtype.str.startswith(("M","SR"))],
 "OGLE4_RRlyr": ext[(ext.cat=="OGLE4")&ext.vtype.str.contains("rrlyr",na=False)],
}
groups["OGLE3_LPVall"]=ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("lpv",na=False)]

e=pd.read_csv(f"{ROOT}/data/index/exposures_1018.csv")
p(f"1018 exposures rows={len(e)} cols={list(e.columns)}")
tA=e.loc[e.mjd_mid.values<61368,"mjd_mid"].values; tB=e.loc[e.mjd_mid.values>=61368,"mjd_mid"].values
TME_A=float(np.median(tA)); TME_B=float(np.median(tB)); DT=TME_B-TME_A
p(f"epoch A n={len(tA)} span {tA.min():.5f}-{tA.max():.5f} med {TME_A:.5f}; B n={len(tB)} span {tB.min():.5f}-{tB.max():.5f} med {TME_B:.5f}; dt={DT:.5f} d")

cols=["det","sid","ra","dec","magE1","magE2","magE1ap","magE2ap","n1","n2","sat1","sat2","mean1018"]
df=pd.read_parquet(f"{ROOT}/work/muse_lmcmira/epochs_all.parquet",columns=cols)
p(f"epochs_all rows={len(df)}")
common_valid=(df.n1.values>=150)&(df.n2.values>=450)
bothunsat=(df.sat1.values<=0.2)&(df.sat2.values<=0.2)
finite=np.isfinite(df.magE1.values)&np.isfinite(df.magE2.values)
p(f" common-valid={int(common_valid.sum())} both-unsat among={int((common_valid&bothunsat).sum())} sat-tier among={int((common_valid&~bothunsat).sum())}")
# FIELD noise (all rows, not matched-sample): unsat and sat tiers by mag bin
d21=df.magE2.values-df.magE1.values
for lab,tmask in [("FIELD both-unsat",bothunsat),("FIELD SAT(fail either)",~bothunsat)]:
    for lo,hi in [(12,14),(14,15),(15,16),(16,17),(17,18),(18,18.5),(18.5,20),(20,22),(22,24)]:
        m=common_valid&tmask&(df.mean1018.values>=lo)&(df.mean1018.values<hi)&np.isfinite(d21)
        if m.sum()>50:
            med=np.median(d21[m]); mad=np.median(np.abs(d21[m]-med))*1.4826
            p(f" {lab} common-valid mean1018 {lo}-{hi}: n={int(m.sum())} medD21={med:+.4f} MADsig={mad:.4f} q95|D21|={np.quantile(np.abs(d21[m]),0.95):.3f} frac|D21|>=0.25={np.mean(np.abs(d21[m])>=0.25):.4f} frac>=0.5={np.mean(np.abs(d21[m])>=0.5):.4f}")

tree=cKDTree(unit(df.ra.values,df.dec.values)); rad=2*np.sin(np.radians(1.0/3600)/2)
cosd=np.cos(np.radians(-69.5))
headline_ok=common_valid&bothunsat&finite
def match_report(lab,g):
    if len(g)==0: p(f"{lab}: empty"); return
    per=pd.to_numeric(g.period,errors="coerce").values if "period" in g else np.full(len(g),np.nan)
    p(f"{lab}: ext_n={len(g)} period {q(per)} mag {q(pd.to_numeric(g.mag,errors='coerce').values) if 'mag' in g else 'n/a'}")
    sfac=np.abs(np.sin(np.pi*DT/per)) if np.isfinite(per).any() else np.full(len(g),np.nan)
    if np.isfinite(sfac).any(): p(f"  sfac=|sin(pi*dt/P)| ALL ext {q(sfac)}")
    d,j=tree.query(unit(g.ra.values,g.dec.values),distance_upper_bound=rad); ok=np.isfinite(d)
    p(f"  raw1as matched={int(ok.sum())}")
    dra=dde=0.0
    if ok.sum()>10:
        mm=df.mean1018.values[j[ok]]<19
        if mm.sum()>=10:
            jj=j[ok][mm]; dra=float(np.median((g.ra.values[ok][mm]-df.ra.values[jj])*cosd)); dde=float(np.median(g.dec.values[ok][mm]-df.dec.values[jj]))
    d2,j2=tree.query(unit(g.ra.values-dra/cosd,g.dec.values-dde),distance_upper_bound=rad); ok2=np.isfinite(d2)
    if ok2.sum()==0: p("  offset-corrected matched=0"); return
    jj=j2[ok2]; idx=np.where(ok2)[0]; gg=g.iloc[idx]; pp=per[idx]; sf=sfac[idx]
    sep_as=np.degrees(2*np.arcsin(np.clip(d2[ok2]/2,0,1)))*3600
    # dedup same Roman row: keep nearest (count only here)
    keep=np.ones(len(idx),bool); seen={}
    for oi in np.argsort(sep_as):
        r=int(jj[oi])
        if r in seen: keep[oi]=False
        else: seen[r]=oi
    jj=jj[keep]; pp=pp[keep]; sf=sf[keep]; gg=gg.iloc[keep]
    p(f"  offset=({dra*3600:.3f},{dde*3600:.3f})as corr1as matched(dedup)={len(jj)} dupdropped={int((~keep).sum())} sep_med={np.median(sep_as[keep]):.3f}as max={sep_as[keep].max():.3f}as")
    ho=headline_ok[jj]; cv=common_valid[jj]&finite[jj]; bu=bothunsat[jj]
    p(f"  among matched: common_valid={int(cv.sum())} headline(both-unsat+valid)={int(ho.sum())} saturated_tier={int((cv&~bu).sum())} partial={int((~cv).sum())}")
    if cv.sum():
        p(f"  matched common-valid: P {q(pp[cv])} sfac {q(sf[cv])} mean1018 {q(df.mean1018.values[jj[cv]])}")
        satm=cv&~bu
        if satm.sum(): p(f"  SAT tier: P {q(pp[satm])} sfac {q(sf[satm])} mean1018 {q(df.mean1018.values[jj[satm]])} sat1 {q(df.sat1.values[jj[satm]])} sat2 {q(df.sat2.values[jj[satm]])}")
        if ho.sum(): p(f"  HEADLINE tier: P {q(pp[ho])} sfac {q(sf[ho])} mean1018 {q(df.mean1018.values[jj[ho]])}")
        for lob,hib in [(0,10),(10,50),(50,150),(150,400),(400,1e9)]:
            mb=cv&(pp>=lob)&(pp<hib)
            if mb.sum(): p(f"  Pbin {lob}-{hib}: common_valid={int(mb.sum())} headline={int((mb&ho).sum())} sat={int((mb&~bu).sum())}")
    # overlap sanity: period-finite fraction among common-valid
    if cv.sum(): p(f"  period-finite among common-valid: {int(np.isfinite(pp[cv]).sum())}/{int(cv.sum())}; among SAT: {int(np.isfinite(pp[cv&~bu]).sum())}/{int((cv&~bu).sum())}")

for lab in ["OGLE3_Mira","OGLE3_SRV","OGLE3_OSARG_AGB","OGLE3_OSARG_RGB","OGLE3_LPVall","EROS2_LPV","EROS2_Mira","EROS2_SRV","Gaia_LPV","VSX_M_SR","OGLE4_RRlyr"]:
    match_report(lab,groups[lab])
open(f"{W}/00_stepzero_audit.txt","w").write("\n".join(L))
p("DONE stepzero")
