import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Step-zero audit for muse_lmcceph. Aggregates only: 1018 inventory, cadence statement
# inputs, matched-sample sizes (read-only lmcrgb matched_all), OGLE Cepheid control
# colour/mag quantiles and PL fits, saturation fractions. NO strip box is counted here.
# Catalogue periods are used ONLY for aggregate PL calibration of controls, disclosed;
# they are never used in the strip selection (selection is CMD box only, frozen later).
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT="the project root"; W=f"{ROOT}/work/muse_lmcceph"; os.makedirs(W,exist_ok=True)
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
def unit(ra,dec):
    ra=np.radians(np.asarray(ra,float)); dec=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
def qstats(x):
    x=np.asarray(x,float); x=x[np.isfinite(x)]
    if len(x)==0: return "n=0"
    qs=np.quantile(x,[0.05,0.25,0.5,0.75,0.95])
    return f"n={len(x)} q05={qs[0]:.3f} q25={qs[1]:.3f} med={qs[2]:.3f} q75={qs[3]:.3f} q95={qs[4]:.3f} min={x.min():.3f} max={x.max():.3f}"
def sex2dec_hms(hms,dms):
    h,m,s=[float(x) for x in hms.split(":")]; ra=15*(h+m/60+s/3600)
    sign=-1 if dms.strip().startswith("-") else 1
    d,mm,ss=[float(x) for x in dms.replace("-","+").split(":")]; dec=sign*(d+mm/60+ss/3600)
    return ra,dec
# 1018 inventory (aggregate)
e=pd.read_csv(f"{ROOT}/data/index/exposures_1018.csv")
p(f"1018 exposures rows={len(e)} filters={e.filt.value_counts().to_dict()} dates={e.start.str[:10].value_counts().sort_index().to_dict()}")
p(f"1018 centre median target ra={e.target_ra.median():.4f} dec={e.target_dec.median():.4f}")
p("CADENCE: 1018 date A 2026-11-17 span 6.88h (216 exp) + date B 2026-11-29/30 span 21.21h (648 exp), median A->B 12.598d, full span 13.182d (lmcmira audit, read-only). 1006 colour epoch 2026-11-09/10 over hours (lmcbe/lmcrgb audit, read-only). Classical/TypeII/anomalous Cepheid periods span ~0.3-50d: two clusters separated by 12.6d with <1d coverage per cluster cannot determine Cepheid periods (aliasing); this task therefore claims NO periods and does no period search. CMD strip census only.")
# matched sample read-only from lmcrgb (itself from lmcmira positional join + lmcvar colours)
df=pd.read_parquet(f"{ROOT}/work/muse_lmcrgb/matched_all.parquet")
p(f"lmcrgb matched_all rows={len(df)} cols={list(df.columns)}")
common=df["common"].values.astype(bool)
valid=common&(df.n1.values>=150)&(df.n2.values>=450)
p(f" common={int(common.sum())} common_valid={int(valid.sum())}")
finite=np.isfinite(df.m_f106.values)&np.isfinite(df.m_f129.values)&np.isfinite(df.m_f158.values)
sn10=(df.sn_f106.values>=10)&(df.sn_f129.values>=10)&(df.sn_f158.values>=10)
sharpok=(df.sharp.values>=0.35)&(df.sharp.values<=1.10)
parentS=valid&finite&sn10&sharpok
satok=(df.sat1.values<=0.2)&(df.sat2.values<=0.2)
p(f" parentS(lmcrgb def)={int(parentS.sum())} parentP(unsat,18-23 F158)={int((parentS&satok&(df.m_f158.values>=18.0)&(df.m_f158.values<=23.0)).sum())}")
# lmcrgb saturation + colour completeness tables read-only (headline saturations)
sat=pd.read_csv(f"{ROOT}/work/muse_lmcrgb/saturation_by_mag.csv")
sv=sat[(sat.variant=="common_valid")]
for lo,hi in [(13.5,18.0),(17.5,18.0),(18.0,18.5),(18.5,22.0)]:
    g=sv[(sv.lo>=lo)&(sv.hi<=hi)]
    if len(g): p(f" READONLY lmcrgb saturation common_valid meanF146 {lo}-{hi}: n={int(g.n.sum())} both<=0.2 frac range {g.frac_both_le02.min():.3f}-{g.frac_both_le02.max():.3f}")
cc=pd.read_csv(f"{ROOT}/work/muse_lmcrgb/colour_completeness_by_mag.csv")
for _,r in cc.iterrows():
    p(f" READONLY colour completeness mF158 {r.lo:.1f}-{r.hi:.1f}: nvalid={int(r.n_valid_common)} f_sn10_106_129_158={r.f_sn10_106_129_158:.3f} f_finite062={r.f_finite_062:.3f} bothsatle02={r.frac_bothsat_le02:.3f} medc106={r.med_c106_158:.3f} medc129={r.med_c129_158:.3f} medc062={r.med_c062_158:.3f}")
# Planck colours read-only from lmcrgb model table (relevant T range for Cepheids 4500-7000K)
mc=pd.read_csv(f"{ROOT}/work/muse_lmcrgb/model_colours.csv")
p(" READONLY Planck colours (lmcrgb model_colours.csv), T/Av rows:")
p(mc[mc[chr(84)].between(4000,10000)].to_string(index=False))
# OGLE Cepheid catalogues on disk (read-only): ident gives RA/Dec+mode; dat gives I,V,P
def load_ogle(pat_files, ident_path):
    ident={}
    for line in open(ident_path):
        t=line.split()
        if len(t)>=5 and ":" in t[2] and ":" in t[3]:
            try: ident[t[0]]=(t[1],)+sex2dec_hms(t[2],t[3])
            except Exception: pass
    rows=[]
    for fp,mode in pat_files:
        for line in open(fp):
            t=line.split()
            if len(t)<5 or t[0] not in ident: continue
            try:
                Imag=float(t[1]); Vmag=float(t[2]) if t[2]!="-" else np.nan; P=float(t[3])
            except Exception: continue
            md,ra,dec=ident[t[0]]
            rows.append(dict(name=t[0],mode_file=mode,mode_ident=md,ra=ra,dec=dec,Imag=Imag,Vmag=Vmag,P=P))
    return pd.DataFrame(rows)
EXT=f"{ROOT}/work/lmcvar/ext/ogle4"
groups={
 "OGLE_CEP_F": load_ogle([(f"{EXT}/cep_cepF.dat","F")], f"{EXT}/cep_ident.dat"),
 "OGLE_CEP_1O": load_ogle([(f"{EXT}/cep_cep1O.dat","1O")], f"{EXT}/cep_ident.dat"),
 "OGLE_T2CEP": load_ogle([(f"{EXT}/t2cep_t2cep.dat","T2")], f"{EXT}/t2cep_ident.dat"),
 "OGLE_ACEP_F": load_ogle([(f"{EXT}/acep_acepF.dat","AF")], f"{EXT}/acep_ident.dat"),
 "OGLE_ACEP_1O": load_ogle([(f"{EXT}/acep_acep1O.dat","A1O")], f"{EXT}/acep_ident.dat"),
}
groups["OGLE_CEP_allclass"]=pd.concat([groups["OGLE_CEP_F"],groups["OGLE_CEP_1O"]],ignore_index=True)
groups["OGLE_ACEP_all"]=pd.concat([groups["OGLE_ACEP_F"],groups["OGLE_ACEP_1O"]],ignore_index=True)
# negative controls from ext_all (read-only)
ext=pd.read_parquet(f"{ROOT}/work/lmcvar/ext/ext_all.parquet")
neg={
 "OGLE4_RRLYR_neg": ext[(ext.cat=="OGLE4")&ext.vtype.str.contains("rrlyr",na=False)].rename(columns={}),
 "OGLE3_OSARG_RGB_neg": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("OSARG RGB",na=False)],
 "OGLE3_OSARG_AGB_neg": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("OSARG AGB",na=False)],
 "ext_CEP_rows": ext[ext.vtype.str.contains("CEP",na=False)],
}
sub=df[common].reset_index(drop=True)
tree=cKDTree(unit(sub.ra.values,sub.dec.values)); rad=2*np.sin(np.radians(1.0/3600)/2)
cosd=np.cos(np.radians(-69.5))
def match_group(g):
    d,j=tree.query(unit(g.ra.values,g.dec.values),distance_upper_bound=rad); ok=np.isfinite(d)
    dra=dde=0.0
    if ok.sum()>10:
        mm=sub.m_f158.values[j[ok]]<19
        if mm.sum()>=10:
            jj=j[ok][mm]; dra=float(np.median((g.ra.values[ok][mm]-sub.ra.values[jj])*cosd)); dde=float(np.median(g.dec.values[ok][mm]-sub.dec.values[jj]))
    d2,j2=tree.query(unit(g.ra.values-dra/cosd,g.dec.values-dde),distance_upper_bound=rad); ok2=np.isfinite(d2)
    return sub.iloc[j2[ok2]], g.iloc[np.where(ok2)[0]], dra, dde
rows=[]
def report(lab,g):
    mrows,g2,dra,dde=match_group(g)
    satokm=((mrows.sat1.values<=0.2)&(mrows.sat2.values<=0.2)) if len(mrows) else np.array([],bool)
    r=dict(group=lab,ext_n=len(g),match1as_corr=len(mrows),offset_dra_as=dra*3600,offset_ddec_as=dde*3600,
      frac_satboth_le02=float(satokm.mean()) if len(mrows) else np.nan,
      n_commonvalid=int(((mrows.n1.values>=150)&(mrows.n2.values>=450)).sum()) if len(mrows) else 0,
      frac_finite_c106=float(np.mean(np.isfinite(mrows.c106_158))) if len(mrows) else np.nan,
      frac_finite_c062=float(np.mean(np.isfinite(mrows.c062_158))) if len(mrows) else np.nan,
      m158_q05=float(np.nanquantile(mrows.m_f158,.05)) if len(mrows) else np.nan,m158_med=float(np.nanmedian(mrows.m_f158)) if len(mrows) else np.nan,m158_q95=float(np.nanquantile(mrows.m_f158,.95)) if len(mrows) else np.nan,
      c106_med=float(np.nanmedian(mrows.c106_158)) if len(mrows) else np.nan,c106_q05=float(np.nanquantile(mrows.c106_158,.05)) if len(mrows) else np.nan,c106_q95=float(np.nanquantile(mrows.c106_158,.95)) if len(mrows) else np.nan,
      c129_med=float(np.nanmedian(mrows.c129_158)) if len(mrows) else np.nan,c129_q05=float(np.nanquantile(mrows.c129_158,.05)) if len(mrows) else np.nan,c129_q95=float(np.nanquantile(mrows.c129_158,.95)) if len(mrows) else np.nan,
      c062_med=float(np.nanmedian(mrows.c062_158)) if len(mrows) else np.nan,c062_q05=float(np.nanquantile(mrows.c062_158,.05)) if len(mrows) else np.nan,c062_q95=float(np.nanquantile(mrows.c062_158,.95)) if len(mrows) else np.nan,
      mean1018_med=float(np.nanmedian(mrows.mean1018)) if len(mrows) else np.nan)
    if "P" in g2.columns:
        r["P_med"]=float(np.nanmedian(g2.P.values)); r["Imag_med"]=float(np.nanmedian(g2.Imag.values))
        fin=np.isfinite(mrows.m_f158.values)&np.isfinite(g2.P.values)&(g2.P.values>0)
        if fin.sum()>=20:
            lp=np.log10(g2.P.values[fin]); mm=mrows.m_f158.values[fin]
            ok=np.isfinite(mm)&np.isfinite(lp)
            A=np.polyfit(lp[ok],mm[ok],1); r["PL_m158_slope"]=float(A[0]); r["PL_m158_intercept_at_logP0"]=float(A[1]); r["PL_n"]=int(ok.sum())
            Ai=np.polyfit(lp[ok],g2.Imag.values[fin][ok],1); r["PL_Imag_slope"]=float(Ai[0]); r["PL_Imag_intercept"]=float(Ai[1])
    rows.append(r)
    p(f"{lab}: ext={len(g)} match1as={len(mrows)} off=({dra*3600:.2f},{dde*3600:.2f})as satbothle02={r['frac_satboth_le02']:.3f} finite_c106={r['frac_finite_c106']:.3f} finite_c062={r['frac_finite_c062']:.3f}")
    if len(mrows):
        _cp=qstats(g2.P.values) if "P" in g2.columns else "n=0"
        _ci=qstats(g2.Imag.values) if "Imag" in g2.columns else "n=0"
        p(f"  catP {_cp} Imag {_ci}")
        p(f"  m158 {qstats(mrows.m_f158.values)} mean1018 {qstats(mrows.mean1018.values)}")
        p(f"  c106 {qstats(mrows.c106_158.values)} c129 {qstats(mrows.c129_158.values)} c062 {qstats(mrows.c062_158.values)}")
        if "PL_m158_slope" in r: p(f"  PLfit m158 = {r['PL_m158_slope']:.3f}*logP + {r['PL_m158_intercept_at_logP0']:.3f} (n={r['PL_n']}); Imag fit slope {r['PL_Imag_slope']:.3f} intercept {r['PL_Imag_intercept']:.3f}")
for lab,g in groups.items(): report(lab,g)
for lab,g in neg.items(): report(lab,g)
pd.DataFrame(rows).to_csv(f"{W}/ogle_cep_quantiles.csv",index=False)
p("PL scale statement: DM(LMC)=18.48 adopted (lmcvar/lmcrgb precedent). Classical F-mode PL in I (fit above, matched sample) is expected near slope -2.9 to -3.1; transform to F158 uses the matched m158-I offset printed per group. At logP=0 (P=1d) to logP=1.7 (P=50d) this spans roughly m158 19 down to 14, i.e. most classical Cepheids lie at m158<18 where the both-unsaturated fraction is ~0 (saturated). Short-period 1O/T2/ACEP extend to m158 18-20, inside the unsaturated window - to be quantified in census Tier P vs Tier S, not assumed.")
p("DONE00 stepzero aggregates only, no CMD strip box counted")
open(f"{W}/stepzero_audit.txt","w").write(chr(10).join(L)+chr(10))
