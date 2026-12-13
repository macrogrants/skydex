import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Step-zero audit for muse_cephvar18. AGGREGATES ONLY, before RULES freeze:
# match counts, saturation/n tiers, catalogue P/A_I/Tmax distributions, predicted
# (OGLE-ephemeris) phase terms, exposure-time lists, FIELD-star D21 noise scale.
# NO observed Cepheid-matched magE1/magE2/D21 value is printed or used here.
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT="the project root"; W=f"{ROOT}/work/muse_cephvar18"; os.makedirs(W,exist_ok=True)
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
def sex2dec(hms,dms):
    h,m,s=[float(v) for v in hms.split(":")]; ra=15*(h+m/60+s/3600)
    sign=-1 if dms.strip().startswith("-") else 1
    d,mm,ss=[float(v) for v in dms.replace("-","+").split(":")]; dec=sign*(d+mm/60+ss/3600)
    return ra,dec

EXT=f"{ROOT}/work/lmcvar/ext/ogle4"
def load_ogle(pairs, ident_path):
    ident={}
    for line in open(ident_path):
        t=line.split()
        if len(t)>=5 and ":" in t[2] and ":" in t[3]:
            try: ident[t[0]]=(t[1],)+sex2dec(t[2],t[3])
            except Exception: pass
    rows=[]
    for fp,mode in pairs:
        for line in open(fp):
            t=line.split()
            if len(t)<11 or t[0] not in ident: continue
            try:
                Imag=float(t[1]); P=float(t[3]); Perr=float(t[4]); Tmax=float(t[5]); AI=float(t[6])
            except Exception: continue
            md,ra,dec=ident[t[0]]
            rows.append(dict(name=t[0],mode_file=mode,ra=ra,dec=dec,Imag=Imag,P=P,Perr=Perr,Tmax=Tmax,AI=AI))
    return pd.DataFrame(rows)

groups={
 "CEP_F": load_ogle([(f"{EXT}/cep_cepF.dat","F")], f"{EXT}/cep_ident.dat"),
 "CEP_1O": load_ogle([(f"{EXT}/cep_cep1O.dat","1O")], f"{EXT}/cep_ident.dat"),
 "T2CEP": load_ogle([(f"{EXT}/t2cep_t2cep.dat","T2")], f"{EXT}/t2cep_ident.dat"),
 "ACEP_F": load_ogle([(f"{EXT}/acep_acepF.dat","AF")], f"{EXT}/acep_ident.dat"),
 "ACEP_1O": load_ogle([(f"{EXT}/acep_acep1O.dat","A1O")], f"{EXT}/acep_ident.dat"),
 "RRab": load_ogle([(f"{EXT}/rrlyr_RRab.dat","RRab")], f"{EXT}/rrlyr_ident.dat"),
 "RRc": load_ogle([(f"{EXT}/rrlyr_RRc.dat","RRc")], f"{EXT}/rrlyr_ident.dat"),
}
groups["CEP_all"]=pd.concat([groups["CEP_F"],groups["CEP_1O"]],ignore_index=True)
groups["ACEP_all"]=pd.concat([groups["ACEP_F"],groups["ACEP_1O"]],ignore_index=True)
groups["CEPALL_PLUS"]=pd.concat([groups["CEP_all"],groups["T2CEP"],groups["ACEP_all"]],ignore_index=True)

# VMC Cepheid file on disk: inspect only
try:
    vmc=pd.read_csv(f"{ROOT}/work/lmcvar/ext/vmc_cep_ripepi2022.tsv",sep="\t")
    p(f"VMC cep tsv cols={list(vmc.columns)} rows={len(vmc)}")
    p(vmc.head(2).to_string())
except Exception as ex:
    p(f"VMC cep read failed: {ex}")

# exposure times for 1018 (epoch A/B lists) from lmcmira audit medians + index csv
e=pd.read_csv(f"{ROOT}/data/index/exposures_1018.csv")
p(f"1018 exposures cols={list(e.columns)} rows={len(e)}")
p(e.head(3).to_string())
TME_A=61361.81953; TME_B=61374.41738  # median MJDs, lmcmira RULES (read-only)
p(f"epoch median MJD A={TME_A} B={TME_B} dt={TME_B-TME_A:.5f} d")

def sin_mag(t_jd,P,Tmax_JD,AI,Imean):
    phi=((t_jd-Tmax_JD)/P)%1.0
    return Imean-(AI/2.0)*np.cos(2*np.pi*phi)
def pred_terms(g):
    # returns median-MJD sinusoid Dpred_I and dphi for each catalogue row (no obs data)
    tA=TME_A+2400000.5; tB=TME_B+2400000.5; Tm=g.Tmax.values+2450000.0
    mA=sin_mag(tA,g.P.values,Tm,g.AI.values,g.Imag.values)
    mB=sin_mag(tB,g.P.values,Tm,g.AI.values,g.Imag.values)
    dphi=((tB-tA)/g.P.values)%1.0
    return (mB-mA), dphi

# epochs product (read-only, lmcmira positional join; date-B sid key)
cols=["det","sid","ra","dec","magE1","magE2","magE1ap","magE2ap","n1","n2","sat1","sat2","mean1018","m_f158"]
df=pd.read_parquet(f"{ROOT}/work/muse_lmcmira/epochs_all.parquet",columns=cols)
p(f"epochs_all rows={len(df)}")
common_valid=(df.n1.values>=150)&(df.n2.values>=450)
bothunsat=(df.sat1.values<=0.2)&(df.sat2.values<=0.2)
p(f" n1>=150&n2>=450: {int(common_valid.sum())}; both-unsat among them: {int((common_valid&bothunsat).sum())}")

# FIELD-star D21 noise scale (all stars, NOT Cepheid-matched): ensemble calibration only
d21=df.magE2.values-df.magE1.values
for lo,hi in [(13,16),(16,17),(17,18),(18,18.5),(18.5,20),(20,22),(22,24)]:
    m=common_valid&bothunsat&(df.mean1018.values>=lo)&(df.mean1018.values<hi)&np.isfinite(d21)
    if m.sum()>50:
        mad=np.median(np.abs(d21[m]-np.median(d21[m])))*1.4826
        p(f" FIELD both-unsat common-valid mean1018 {lo}-{hi}: n={int(m.sum())} medD21={np.median(d21[m]):+.4f} MADsig={mad:.4f} q95|D21|={np.quantile(np.abs(d21[m]),0.95):.3f}")

tree=cKDTree(unit(df.ra.values,df.dec.values)); rad=2*np.sin(np.radians(1.0/3600)/2)
cosd=np.cos(np.radians(-69.5))
headline_ok=common_valid&bothunsat&np.isfinite(df.magE1.values)&np.isfinite(df.magE2.values)
def match_report(lab,g):
    if len(g)==0: p(f"{lab}: empty"); return
    dpred,dphi=pred_terms(g)
    p(f"{lab}: ext_n={len(g)} P {q(g.P.values)} AI {q(g.AI.values)}")
    p(f"  predD_I(medianMJD sinusoid, ALL ext) {q(dpred)} dphi {q(dphi)}")
    # raw match
    d,j=tree.query(unit(g.ra.values,g.dec.values),distance_upper_bound=rad); ok=np.isfinite(d)
    p(f"  raw1as matched={int(ok.sum())}")
    # per-catalogue offset from bright raw matches (m_f158<19), as lmcceph
    dra=dde=0.0
    if ok.sum()>10:
        mm=df.m_f158.values[j[ok]]<19
        if mm.sum()>=10:
            jj=j[ok][mm]; dra=float(np.median((g.ra.values[ok][mm]-df.ra.values[jj])*cosd)); dde=float(np.median(g.dec.values[ok][mm]-df.dec.values[jj]))
    d2,j2=tree.query(unit(g.ra.values-dra/cosd,g.dec.values-dde),distance_upper_bound=rad); ok2=np.isfinite(d2)
    if ok2.sum()==0: p("  offset-corrected matched=0"); return
    jj=j2[ok2]; gg=g.iloc[np.where(ok2)[0]]; dp=dpred[ok2]; dph=dphi[ok2]
    sep_as=np.degrees(2*np.arcsin(np.clip(d2[ok2]/2,0,1)))*3600
    p(f"  offset=({dra*3600:.3f},{dde*3600:.3f})as corr1as matched={int(ok2.sum())} sep_med={np.median(sep_as):.3f}as max={sep_as.max():.3f}as")
    ho=headline_ok[jj]; cv=common_valid[jj]
    p(f"  among matched: common_valid={int(cv.sum())} headline(both-unsat+valid)={int(ho.sum())} saturated_tier={int((cv&~bothunsat[jj]).sum())}")
    p(f"  matched P {q(gg.P.values)}")
    p(f"  matched predD_I {q(dp)}  |predD_I| {q(np.abs(dp))}")
    p(f"  matched mean1018 {q(df.mean1018.values[jj])} (position-match aggregate only)")
    # headline-eligible subset aggregates (counts + predictions only, NO obs D21)
    if ho.sum()>0:
        p(f"  HEADLINE-eligible n={int(ho.sum())}: P {q(gg.P.values[ho])} predD_I {q(dp[ho])}")
    # period bins among matched common_valid
    for lob,hib in [(0,1),(1,3),(3,10),(10,1e9)]:
        mb=cv&(gg.P.values>=lob)&(gg.P.values<hib)
        if mb.sum(): p(f"  Pbin {lob}-{hib}: common_valid matched={int(mb.sum())} headline={int((mb&ho).sum())}")

for lab in ["CEP_F","CEP_1O","CEP_all","T2CEP","ACEP_F","ACEP_1O","ACEP_all","CEPALL_PLUS","RRab","RRc"]:
    match_report(lab,groups[lab])
open(f"{W}/00_stepzero_audit.txt","w").write("\n".join(L))
p("DONE stepzero")
