import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# muse_lmcbrightvar measurement: observed epoch-B-minus-A F146 deltas for KNOWN
# non-Cepheid bright LMC variables (OGLE3/EROS2/Gaia/VSX Mira/SRV/OSARG) in the
# saturated tier of program 1018, vs T0-free period scale where a period is on
# disk. Rules frozen in work/muse_lmcbrightvar/RULES.md BEFORE this run
# (Amendment A1 clarifies the injection draw only). Read-only inputs:
# muse_lmcmira epochs_all.parquet, work/lmcvar/ext/ext_all.parquet,
# data/index/exposures_1018.csv.
import numpy as np, pandas as pd, json
from scipy.spatial import cKDTree
from scipy.stats import pearsonr, spearmanr
ROOT="the project root"; W=f"{ROOT}/work/muse_lmcbrightvar"; os.makedirs(W,exist_ok=True)
rng=np.random.default_rng(12345)
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
def unit(ra,dec):
    ra=np.radians(np.asarray(ra,float)); dec=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]

ext=pd.read_parquet(f"{ROOT}/work/lmcvar/ext/ext_all.parquet")
groups={
 "OGLE3_Mira": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("Mira",na=False)].copy(),
 "OGLE3_SRV": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("SRV",na=False)].copy(),
 "OGLE3_OSARG_AGB": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("OSARG AGB",na=False)].copy(),
 "OGLE3_OSARG_RGB": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("OSARG RGB",na=False)].copy(),
 "EROS2_LPV": ext[(ext.cat=="EROS2")&ext.vtype.str.startswith("LPV")].copy(),
 "EROS2_Mira": ext[(ext.cat=="EROS2")&ext.vtype.str.contains("Mira",na=False)].copy(),
 "EROS2_SRV": ext[(ext.cat=="EROS2")&ext.vtype.str.contains("SRV",na=False)].copy(),
 "Gaia_LPV": ext[(ext.cat=="GaiaDR3var")&(ext.vtype=="LPV")].copy(),
 "VSX_M_SR": ext[(ext.cat=="VSX")&ext.vtype.str.startswith(("M","SR"))].copy(),
 "OGLE4_RRlyr": ext[(ext.cat=="OGLE4")&ext.vtype.str.contains("rrlyr",na=False)].copy(),
}
groups["OGLE3_LPVall"]=ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("lpv",na=False)].copy()
PRIMARY=["OGLE3_Mira","OGLE3_SRV","OGLE3_OSARG_AGB","OGLE3_OSARG_RGB","OGLE3_LPVall","EROS2_LPV","EROS2_Mira","EROS2_SRV","Gaia_LPV","VSX_M_SR"]

cols=["det","sid","ra","dec","magE1","magE2","magE1ap","magE2ap","n1","n2","sat1","sat2","mean1018","c106_158","c129_158","nn","sharp"]
df=pd.read_parquet(f"{ROOT}/work/muse_lmcmira/epochs_all.parquet",columns=cols)
exp=pd.read_csv(f"{ROOT}/data/index/exposures_1018.csv")
tA_all=exp.loc[exp.mjd_mid.values<61368,"mjd_mid"].values
tB_all=exp.loc[exp.mjd_mid.values>=61368,"mjd_mid"].values
TME_A=float(np.median(tA_all)); TME_B=float(np.median(tB_all)); DT=TME_B-TME_A
p(f"exposures A n={len(tA_all)} med {TME_A:.5f}; B n={len(tB_all)} med {TME_B:.5f}; DT={DT:.5f}")

common_valid=(df.n1.values>=150)&(df.n2.values>=450)
bothunsat=(df.sat1.values<=0.2)&(df.sat2.values<=0.2)
finite=np.isfinite(df.magE1.values)&np.isfinite(df.magE2.values)
edges=np.array([13,16,17,18,18.5,20,22,24.0])
D21f=df.magE2.values-df.magE1.values; D21apf=df.magE2ap.values-df.magE1ap.values
fieldmask=common_valid&bothunsat&np.isfinite(D21f)
binidx=np.clip(np.digitize(df.mean1018.values,edges)-1,0,len(edges)-2)
off=np.full(len(edges)-1,np.nan); offap=np.full(len(edges)-1,np.nan); fmad=np.full(len(edges)-1,np.nan); fn=np.zeros(len(edges)-1,int)
glob=np.nanmedian(D21f[fieldmask]); globap=np.nanmedian(D21apf[fieldmask&np.isfinite(D21apf)])
for b in range(len(edges)-1):
    m=fieldmask&(binidx==b); fn[b]=int(m.sum())
    if m.sum()>=50:
        off[b]=np.median(D21f[m]); fmad[b]=1.4826*np.median(np.abs(D21f[m]-off[b]))
        ma=m&np.isfinite(D21apf); offap[b]=np.median(D21apf[ma]) if ma.sum()>=50 else globap
    else:
        off[b]=glob; offap[b]=globap
    p(f"FIELD-unsat bin {edges[b]}-{edges[b+1]}: n={fn[b]} medD21={off[b]:+.4f} MADsig={fmad[b]:.4f}")
pd.DataFrame(dict(bin_lo=edges[:-1],bin_hi=edges[1:],n=fn,medD21=off,madsig=fmad,medD21ap=offap)).to_csv(f"{W}/field_noise.csv",index=False)

tree=cKDTree(unit(df.ra.values,df.dec.values)); rad=2*np.sin(np.radians(1.0/3600)/2)
cosd=np.cos(np.radians(-69.5))
def match_group(g):
    d,j=tree.query(unit(g.ra.values,g.dec.values),distance_upper_bound=rad); ok=np.isfinite(d)
    dra=dde=0.0
    if ok.sum()>10:
        mm=df.mean1018.values[j[ok]]<19
        if mm.sum()>=10:
            jj=j[ok][mm]; dra=float(np.median((g.ra.values[ok][mm]-df.ra.values[jj])*cosd)); dde=float(np.median(g.dec.values[ok][mm]-df.dec.values[jj]))
    d2,j2=tree.query(unit((g.ra.values-dra/cosd),(g.dec.values-dde)),distance_upper_bound=rad); ok2=np.isfinite(d2)
    idx=np.where(ok2)[0]; jj=j2[idx]
    sep=np.degrees(2*np.arcsin(np.clip(d2[idx]/2,0,1)))*3600
    keep=np.ones(len(idx),bool); seen={}
    for oi in np.argsort(sep):
        r=int(jj[oi])
        if r in seen: keep[oi]=False
        else: seen[r]=oi
    return idx[keep],jj[keep],sep[keep],dra,dde,int((~keep).sum())

matched_rows=set()
def build_rows(lab,g):
    idx,jj,sep,dra,dde,ndup=match_group(g)
    gg=g.iloc[idx].reset_index(drop=True)
    per=pd.to_numeric(gg.period,errors="coerce").values if "period" in gg else np.full(len(gg),np.nan)
    sfac=np.where(np.isfinite(per)&(per>0),np.abs(np.sin(np.pi*DT/np.where(per>0,per,np.nan))),np.nan)
    cv=common_valid[jj]; bu=bothunsat[jj]; fin=finite[jj]
    tier=np.where(cv&bu&fin,"HEADLINE",np.where(cv&fin,"SAT","PARTIAL"))
    D21=df.magE2.values[jj]-df.magE1.values[jj]; D21ap=df.magE2ap.values[jj]-df.magE1ap.values[jj]
    b=binidx[jj]
    out=pd.DataFrame(dict(
        group=lab,cat=gg.cat.values,name=gg.name.values,vtype=gg.vtype.values,
        ra_cat=gg.ra.values,dec_cat=gg.dec.values,
        ra=df.ra.values[jj],dec=df.dec.values[jj],det=df.det.values[jj],sid=df.sid.values[jj],sep_as=sep,
        period=per,sfac=sfac,ext_mag=pd.to_numeric(gg.mag,errors="coerce").values if "mag" in gg else np.nan,
        magE1=df.magE1.values[jj],magE2=df.magE2.values[jj],D21=D21,dD21=D21-off[b],
        D21ap=D21ap,dD21ap=D21ap-offap[b],mean1018=df.mean1018.values[jj],
        sat1=df.sat1.values[jj],sat2=df.sat2.values[jj],n1=df.n1.values[jj],n2=df.n2.values[jj],
        c106_158=df.c106_158.values[jj],c129_158=df.c129_158.values[jj],nn=df.nn.values[jj],sharp=df.sharp.values[jj],tier=tier))
    p(f"{lab}: ext={len(g)} matched={len(out)} (dup dropped {ndup}) offset=({dra*3600:.3f},{dde*3600:.3f})as HEADLINE={int((tier=='HEADLINE').sum())} SAT={int((tier=='SAT').sum())} PARTIAL={int((tier=='PARTIAL').sum())} periodfinite={int(np.isfinite(per).sum())}")
    return out,jj

allrows={}; matched_jj={}
for lab in PRIMARY+["OGLE4_RRlyr"]:
    r,jj=build_rows(lab,groups[lab]); r.to_csv(f"{W}/matched_{lab}.csv",index=False)
    allrows[lab]=r; matched_jj[lab]=jj
    if lab in PRIMARY or lab=="OGLE4_RRlyr": matched_rows.update(int(x) for x in jj)

# ---- C2 saturated-field control (excl. any matched row, positional only) ----
is_matched=np.zeros(len(df),bool); is_matched[list(matched_rows)]=True
dD21_all=D21f-off[binidx]; dD21ap_all=D21apf-offap[binidx]
satfield_rows=[]
for lo,hi in [(14,15),(15,16),(16,17),(17,18),(18,18.5)]:
    m=common_valid&(~bothunsat)&finite&(df.mean1018.values>=lo)&(df.mean1018.values<hi)&(~is_matched)&np.isfinite(dD21_all)
    dd=dD21_all[m]; da=dD21ap_all[m]
    ok=np.isfinite(da)
    gate=(np.abs(dd)>=0.50)&ok&(np.sign(da)==np.sign(dd))&(np.abs(da)>=0.5*np.abs(dd))
    agr=np.mean(np.sign(da[ok])==np.sign(dd[ok])) if ok.sum() else np.nan
    agr25=np.nan
    sel=ok&(np.abs(dd)>=0.25)
    if sel.sum()>=10: agr25=float(np.mean(np.sign(da[sel])==np.sign(dd[sel])))
    satfield_rows.append(dict(bin=f"{lo}-{hi}",n=int(m.sum()),med_dD21=float(np.median(dd)),madsig=float(1.4826*np.median(np.abs(dd-np.median(dd)))),
        med_abs=float(np.median(np.abs(dd))),rms=float(np.sqrt(np.mean(dd**2))),
        frac_ge025=float(np.mean(np.abs(dd)>=0.25)),frac_ge050=float(np.mean(np.abs(dd)>=0.50)),
        sign_agree=float(agr),sign_agree_ge025=float(agr25),gate_n=int(gate.sum()),gate_frac=float(gate.mean()) if m.sum() else np.nan))
    p(f"C2 SATFIELD {lo}-{hi}: {satfield_rows[-1]}")
pd.DataFrame(satfield_rows).to_csv(f"{W}/satfield_control.csv",index=False)
# pooled 14-18 pool for injection
pool_mask=common_valid&(~bothunsat)&finite&(df.mean1018.values>=14)&(df.mean1018.values<18)&(~is_matched)&np.isfinite(dD21_all)
pool=dD21_all[pool_mask]
p(f"C2 injection pool 14-18 n={len(pool)} med={np.median(pool):+.4f} rms={np.sqrt(np.mean(pool**2)):.4f}")

def stats_block(s):
    d=dict(n=len(s))
    if len(s)<1: return d
    y=s.dD21.values; ya=s.dD21ap.values
    d.update(med_abs_dD21=float(np.median(np.abs(y))),rms_dD21=float(np.sqrt(np.mean(y**2))),
             frac_ge025=float(np.mean(np.abs(y)>=0.25)),frac_ge050=float(np.mean(np.abs(y)>=0.50)),
             med_abs_dD21ap=float(np.nanmedian(np.abs(ya))),rms_dD21ap=float(np.nanmean(ya**2)**0.5))
    ok=np.isfinite(ya)&np.isfinite(y)
    if ok.sum()>=10:
        d["sign_agree"]=float(np.mean(np.sign(ya[ok])==np.sign(y[ok])))
        sel=ok&(np.abs(y)>=0.25)
        d["sign_agree_ge025"]=float(np.mean(np.sign(ya[sel])==np.sign(y[sel]))) if sel.sum()>=3 else np.nan
        d["n_ge025"]=int(sel.sum())
    gate=(np.abs(y)>=0.50)&ok&(np.sign(ya)==np.sign(y))&(np.abs(ya)>=0.5*np.abs(y))
    d["gate_n"]=int(gate.sum()); d["gate_frac"]=float(gate.mean()) if len(s) else np.nan
    per=s.period.values; sf=s.sfac.values
    m=np.isfinite(sf)&np.isfinite(y)
    if m.sum()>=10 and len(np.unique(sf[m]))>3:
        rho,pv=spearmanr(sf[m],np.abs(y[m])); rr,_=pearsonr(sf[m],np.abs(y[m]))
        d.update(spearman_sfac_absd=float(rho),spearman_p=float(pv),pearson_sfac_absd=float(rr),n_period=int(m.sum()))
    return d

statrows=[]
for lab,r in allrows.items():
    for tier in ["HEADLINE","SAT"]:
        s=r[r.tier.values==tier]
        st=stats_block(s); st.update(group=lab,tier=tier); statrows.append(st)
        p(f"STAT {lab} {tier}: {st}")
pd.DataFrame(statrows).to_csv(f"{W}/tier_stats.csv",index=False)

# binned tables
binrows=[]
for lab in ["EROS2_LPV","EROS2_Mira","EROS2_SRV","VSX_M_SR","OGLE3_LPVall","OGLE4_RRlyr"]:
    r=allrows[lab]
    for tier in ["HEADLINE","SAT"]:
        s=r[r.tier.values==tier]
        if len(s)==0: continue
        for lo,hi in [(0,0.1),(0.1,0.25),(0.25,0.5),(0.5,0.75),(0.75,1.01)]:
            m=(s.sfac.values>=lo)&(s.sfac.values<hi)&np.isfinite(s.sfac.values)
            if m.sum(): binrows.append(dict(group=lab,tier=tier,kind="sfac",bin=f"{lo}-{hi}",n=int(m.sum()),
                med_abs_dD21=float(np.median(np.abs(s.dD21.values[m]))),rms_dD21=float(np.sqrt(np.mean(s.dD21.values[m]**2))),
                med_sfac=float(np.median(s.sfac.values[m]))))
        for lo,hi in [(10,50),(50,150),(150,400),(400,np.inf)]:
            m=(s.period.values>=lo)&(s.period.values<hi)
            if m.sum(): binrows.append(dict(group=lab,tier=tier,kind="period",bin=f"{lo}-{hi}",n=int(m.sum()),
                med_abs_dD21=float(np.median(np.abs(s.dD21.values[m]))),rms_dD21=float(np.sqrt(np.mean(s.dD21.values[m]**2))),
                med_sfac=float(np.nanmedian(s.sfac.values[m])) if np.isfinite(s.sfac.values[m]).any() else np.nan))
pd.DataFrame(binrows).to_csv(f"{W}/binned.csv",index=False)
for r_ in binrows: p(f"BIN {r_}")

# permutation controls (frozen C1): Spearman(|dD21|,sfac)
permrows=[]
for lab,tier in [("EROS2_LPV","SAT"),("VSX_M_SR","SAT"),("OGLE4_RRlyr","HEADLINE")]:
    s=allrows[lab]; s=s[s.tier.values==tier]
    m=np.isfinite(s.sfac.values)&np.isfinite(s.dD21.values)
    if m.sum()<10: continue
    x=s.sfac.values[m]; y=np.abs(s.dD21.values[m])
    real=float(spearmanr(x,y)[0])
    prng=np.random.default_rng(999); perms=[]
    for _i in range(1000):
        perms.append(float(spearmanr(prng.permutation(x),y)[0]))
    perms=np.array(perms)
    permrows.append(dict(group=lab,tier=tier,n=int(m.sum()),real_spearman=real,perm_med=float(np.median(perms)),
        perm_q95=float(np.quantile(perms,0.95)),percentile=float(np.mean(perms<=real)*100)))
    p(f"PERM {lab} {tier}: real={real:.3f} perm_med={np.median(perms):.3f} q95={np.quantile(perms,0.95):.3f} pct={np.mean(perms<=real)*100:.1f}")
pd.DataFrame(permrows).to_csv(f"{W}/perm_control.csv",index=False)

# outlier gate (frozen): UNKNOWN table
outrows=[]
for lab in PRIMARY:
    s=allrows[lab]; s=s[s.tier.values=="SAT"]
    ok=np.isfinite(s.dD21ap.values)
    gate=s[ok&(np.abs(s.dD21.values)>=0.50)&(np.sign(s.dD21ap.values)==np.sign(s.dD21.values))&(np.abs(s.dD21ap.values)>=0.5*np.abs(s.dD21.values))].copy()
    gate["UNKNOWN_group"]=lab
    outrows.append(gate)
    p(f"GATE {lab} SAT n={len(s)} pass={len(gate)}")
out_all=pd.concat(outrows,ignore_index=True) if outrows else pd.DataFrame()
cols_out=["group","UNKNOWN_group","name","vtype","ra","dec","det","sid","sep_as","period","sfac","ext_mag","magE1","magE2","dD21","dD21ap","mean1018","sat1","sat2","n1","n2","c106_158","nn"]
if len(out_all): out_all[out_all.columns.intersection(cols_out)].to_csv(f"{W}/outliers_unknown.csv",index=False)
else: pd.DataFrame(columns=cols_out).to_csv(f"{W}/outliers_unknown.csv",index=False)
p(f"UNKNOWN total rows (catalogue duplicates possible)={len(out_all)}")

# injection (frozen + Amendment A1 draw clarification)
eros_sat=allrows["EROS2_LPV"]; eros_sat=eros_sat[eros_sat.tier.values=="SAT"]
n_draw=int(len(eros_sat)) if len(eros_sat)>=10 else 115
per_emp=eros_sat.period.values[np.isfinite(eros_sat.period.values)]
p(f"INJECT n_draw={n_draw} empirical SAT periods n={len(per_emp)}")
irng=np.random.default_rng(4242); inj=[]
for Pgrid,a in [(P_,a_) for P_ in (50,100,200,400) for a_ in (0.25,0.50,1.00)]:
    # per-trial gate recovery at fixed P,a (frozen grid)
    phase=irng.uniform(0,2*np.pi,2000)
    mA=-a*np.cos(phase); mB=-a*np.cos(phase+2*np.pi*DT/Pgrid)
    noise=irng.choice(pool,2000,replace=True)
    dobs=(mB-mA)+noise
    # sample-level Spearman: P drawn per star from empirical EROS SAT periods, a fixed per cell
    rhos=[]
    for _trial in range(200):
        pp=irng.choice(per_emp,n_draw,replace=True)
        ph=irng.uniform(0,2*np.pi,n_draw)
        dtrue=-a*np.cos(ph+2*np.pi*DT/pp)+a*np.cos(ph)
        dd=dtrue+irng.choice(pool,n_draw,replace=True)
        sf=np.abs(np.sin(np.pi*DT/pp))
        rhos.append(float(spearmanr(sf,np.abs(dd))[0]))
    inj.append(dict(P_grid=Pgrid,a_semi=a,n_trials=2000,frac_ge025=float(np.mean(np.abs(dobs)>=0.25)),
        frac_ge050=float(np.mean(np.abs(dobs)>=0.50)),med_spearman_sample=float(np.median(rhos)),
        q25_spearman=float(np.quantile(rhos,0.25)),q75_spearman=float(np.quantile(rhos,0.75)),n_sample=n_draw))
    p(f"INJECT P={Pgrid} a={a}: {inj[-1]}")
pd.DataFrame(inj).to_csv(f"{W}/injections.csv",index=False)

summary=dict(dt=DT,tme_a=TME_A,tme_b=TME_B,n_eros_sat=len(eros_sat),n_pool=len(pool),
             n_unknown_rows=int(len(out_all)),
             groups={lab:dict(matched=int(len(allrows[lab])),HEADLINE=int((allrows[lab].tier.values=="HEADLINE").sum()),
                                SAT=int((allrows[lab].tier.values=="SAT").sum()),PARTIAL=int((allrows[lab].tier.values=="PARTIAL").sum())) for lab in allrows})
json.dump(summary,open(f"{W}/summary.json","w"),indent=1)
p(f"SUMMARY {summary}")
open(f"{W}/01_measure_audit.txt","w").write("\n".join(L))
p("DONE measure")
