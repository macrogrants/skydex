import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# muse_lmchb step-zero audit: aggregates ONLY, no HB box counted.
# Provenance: matched flow reused READ-ONLY from muse_lmcrgb work/muse_lmcrgb/matched_all.parquet
# (lmcmira positional epoch join + lmcvar colors.parquet 1006 S/N joined on date-B sid,det).
# Also read-only: muse_lmcrgb saturation_by_mag.csv, colour_completeness_by_mag.csv,
# ogle_control_quantiles.csv, model_colours.csv, stepzero_audit.txt.
import numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_lmchb"); os.makedirs(W,exist_ok=True)
WR=os.path.join(ROOT,"work/muse_lmcrgb")
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
# inventory exposures (cheap csv)
e=pd.read_csv(os.path.join(ROOT,"data/index/exposures_1018.csv"))
p(f"1018 exposures rows={len(e)} filters={e.filt.value_counts().to_dict()} dates={e.start.str[:10].value_counts().sort_index().to_dict()}")
p(f"1018 centre median target ra={e.target_ra.median():.4f} dec={e.target_dec.median():.4f}")
p("1018 L4 cat by filter (lmcrgb stepzero_audit.txt read-only): f146=101345, no other filter; 1006 L4: 17082-17083 per filter x8")
try:
    lines=open(os.path.join(WR,"stepzero_audit.txt")).read().splitlines()
    for ln in lines[:6]: p("LMCRGB_AUDIT: "+ln)
except Exception as ex: p(f"lmcrgb audit read failed {ex!r}")
# saturation tables read-only, HB window excerpt
sat=pd.read_csv(os.path.join(WR,"saturation_by_mag.csv"))
sel=sat[(sat.variant=="common_valid")&(sat.lo>=17.5)&(sat.lo<=21.0)]
p("LMCRGB saturation_by_mag.csv common_valid mean1018 bins 17.5-21.5 (read-only):")
for r in sel.itertuples(): p(f" sat meanF146 {r.lo:.1f}-{r.hi:.1f} n={int(r.n)} both_le02={r.frac_both_le02:.3f} either_gt02={r.frac_either_gt02:.3f}")
cc=pd.read_csv(os.path.join(WR,"colour_completeness_by_mag.csv"))
sel2=cc[(cc.lo>=17.5)&(cc.lo<=21.0)]
p("LMCRGB colour_completeness_by_mag.csv by m_f158 (read-only):")
for r in sel2.itertuples(): p(f" cc m158 {r.lo:.1f}-{r.hi:.1f} nvalid={int(r.n_valid_common)} sn10fin={r.f_sn10_106_129_158:.3f} satbothle02={r.frac_bothsat_le02:.3f} medc106={r.med_c106_158:.3f} medc129={r.med_c129_158:.3f} medc062={r.med_c062_158:.3f}")
og=pd.read_csv(os.path.join(WR,"ogle_control_quantiles.csv"))
rr=og[og.group=="OGLE4_RRLYR_neg"].iloc[0]
p(f"LMCRGB OGLE RR Lyrae quantiles (read-only): ext={int(rr.ext_n)} matchcorr={int(rr.match1as_corr)} satbothle02={rr.frac_satboth_le02:.3f} m158 q05/med/q95={rr.m158_q05:.2f}/{rr.m158_med:.2f}/{rr.m158_q95:.2f} M_f158(DM18.48) med={rr.m158_med-18.48:.2f} q05-q95={rr.m158_q05-18.48:.2f}..{rr.m158_q95-18.48:.2f}")
p(f" RR c106 med={rr.c106_med:.3f} q05={rr.c106_q05:.3f} q95={rr.c106_q95:.3f}; c129 med={rr.c129_med:.3f} q05={rr.c129_q05:.3f} q95={rr.c129_q95:.3f}; c062 med={rr.c062_med:.3f} q05={rr.c062_q05:.3f} q95={rr.c062_q95:.3f}")
for gname in ["OGLE3_OSARG_RGB","OGLE3_OSARG_AGB"]:
    r=og[og.group==gname].iloc[0]
    p(f" LMCRGB {gname}: m158 med={r.m158_med:.2f} c106 med={r.c106_med:.3f} satbothle02={r.frac_satboth_le02:.3f}")
mc=pd.read_csv(os.path.join(WR,"model_colours.csv"))
sel3=mc[mc.iloc[:,0].isin([4500,5000,6000,8000,10000])]
p("LMCRGB Planck model colours T=4500-10000 (read-only):")
for idx,r in sel3.iterrows(): p(f" BB T={r.iloc[0]} Av={r.iloc[1]}: c062={r.iloc[2]:.2f} c087={r.iloc[3]:.2f} c106={r.iloc[4]:.2f} c129={r.iloc[5]:.2f}")
# matched_all audit aggregates (same parentP definition as lmcrgb, no HB box)
df=pd.read_parquet(os.path.join(WR,"matched_all.parquet"))
p(f"matched_all (lmcrgb, read-only) rows={len(df)} cols={list(df.columns)}")
common=df["common"].values.astype(bool)
valid=common&(df.n1.values>=150)&(df.n2.values>=450)
finite=np.isfinite(df.m_f106.values)&np.isfinite(df.m_f129.values)&np.isfinite(df.m_f158.values)
sn10=(df.sn_f106.values>=10)&(df.sn_f129.values>=10)&(df.sn_f158.values>=10)
sharpok=(df.sharp.values>=0.35)&(df.sharp.values<=1.10)
satok=(df.sat1.values<=0.2)&(df.sat2.values<=0.2)
parentP=valid&finite&sn10&sharpok&satok&(df.m_f158.values>=18.0)&(df.m_f158.values<=23.0)
p(f"cutflow matched={len(df)} common={int(common.sum())} common_valid={int(valid.sum())} parentP(18-23,unsat)={int(parentP.sum())}")
# saturation by m_f158 in valid sample (recomputed aggregate, HB window focus)
rows=[]
for lo in np.arange(17.5,22.01,0.5):
    hi=lo+0.5; m=valid&(df.m_f158.values>=lo)&(df.m_f158.values<hi); n=int(m.sum())
    if n==0: continue
    bb=float(np.mean(satok[m])); ee=float(np.mean(~satok[m])); ff=float(np.mean(finite[m]&sn10[m])); mm=float(np.nanmedian(df.c106_158.values[m]))
    r=dict(mag_lo=float(lo),mag_hi=float(hi),n_valid=n,frac_bothsat_le02=bb,frac_either_sat_gt02=ee,f_sn10_finite=ff,med_c106=mm,med_c129=float(np.nanmedian(df.c129_158.values[m])),med_c062=float(np.nanmedian(df.c062_158.values[m])))
    rows.append(r); p(f" satByM158 {lo:.1f}-{hi:.1f} nvalid={n} bothsatle02={bb:.3f} eithergt02={ee:.3f} sn10fin={ff:.3f} medc106={mm:.3f}")
pd.DataFrame(rows).to_csv(os.path.join(W,"saturation_hbwindow_by_mag.csv"),index=False)
# coarse CMD audit histogram in parentP: per 0.5mag x coarse c106 bins (audit aggregate, seen before freeze; NOT the frozen HB box count)
sub=df[parentP]
cb=[-np.inf,-0.65,-0.5,-0.35,-0.15,0.0,0.15,0.70,np.inf]
rows=[]
for lo in np.arange(17.5,23.01,0.5):
    hi=lo+0.5; g=sub[(sub.m_f158.values>=lo)&(sub.m_f158.values<hi)]
    Cn=[int(np.sum((g.c106_158.values>=a)&(g.c106_158.values<b))) for a,b in zip(cb[:-1],cb[1:])]
    rows.append(dict(mag_lo=float(lo),mag_hi=float(hi),n_parentP=len(g),**{f"c106_bin{i}":Cn[i] for i in range(len(Cn))}))
    p(f" auditCMDparentP m158 {lo:.1f}-{hi:.1f} n={len(g)} c106bins(<-0.65,-0.65..-0.5,-0.5..-0.35,-0.35..-0.15,-0.15..0,0..0.15,0.15..0.70,>0.70)={Cn} medc129={float(np.nanmedian(g.c129_158.values)) if len(g) else float("nan"):.3f} medc062={float(np.nanmedian(g.c062_158.values)) if len(g) else float("nan"):.3f}")
pd.DataFrame(rows).to_csv(os.path.join(W,"audit_cmd_coarse.csv"),index=False)
# radius extent audit
ra0,dec0=80.3472,-69.5552; cosd=np.cos(np.radians(dec0))
rad=np.hypot((sub.ra.values-ra0)*cosd,sub.dec.values-dec0)
p(f"parentP radius quantiles {np.quantile(rad,[0,.5,.95,1])} frac_lt0.4={float(np.mean(rad<0.4)):.4f}")
open(os.path.join(W,"stepzero_audit.txt"),"w").write(chr(10).join(L)+chr(10))
print("DONE00 stepzero")
