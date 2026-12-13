import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Step-zero audit for muse_lmcrsg. Aggregates only: NO RSG box is defined or counted here.
# Read-only inputs: work/muse_lmcrgb/matched_all.parquet (lmcmira positional epochs_all
# joined to lmcvar colors.parquet on date-B det,sid; lmcrgb 00_stepzero.py provenance),
# work/lmcvar/ext/ext_all.parquet, data/index/exposures_1018.csv, lmcrgb stepzero_audit.txt.
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_lmcrsg"); os.makedirs(W,exist_ok=True)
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
# inventory (cheap; L4 filter counts read from lmcrgb audit, read-only)
try:
    e=pd.read_csv(os.path.join(ROOT,"data/index/exposures_1018.csv"))
    p(f"1018 exposures rows={len(e)} filters={e.filt.value_counts().to_dict()} dates={e.start.str[:10].value_counts().sort_index().to_dict()}")
    p(f"1018 centre median target ra={e.target_ra.median():.4f} dec={e.target_dec.median():.4f}")
except Exception as ex: p(f"1018 index read failed {ex!r}")
try:
    audit=open(os.path.join(ROOT,"work/muse_lmcrgb/stepzero_audit.txt")).read().splitlines()
    for ln in audit[:6]: p("lmcrgb-audit: "+ln)
except Exception as ex: p(f"lmcrgb audit read failed {ex!r}")
try:
    ql=pd.read_csv(os.path.join(ROOT,"work/lmcvar/ext/query_log.csv"))
    p(f"ext query_log rows={len(ql)} names={sorted(set(ql.name))}")
except Exception as ex: p(f"query_log read failed {ex!r}")
df=pd.read_parquet(os.path.join(ROOT,"work/muse_lmcrgb/matched_all.parquet"))
p(f"matched_all (lmcrgb, read-only) rows={len(df)} cols={list(df.columns)}")
common=df["common"].values.astype(bool)
valid=common&(df.n1.values>=150)&(df.n2.values>=450)
p(f"common={int(common.sum())} common_valid={int(valid.sum())}")
# bright-end inventory by m158 bin (all rows and common_valid)
rows=[]
bins=np.arange(12.0,19.01,0.5)
for lo,hi in zip(bins[:-1],bins[1:]):
    mall=np.isfinite(df.m_f158.values)&(df.m_f158.values>=lo)&(df.m_f158.values<hi)
    mv=valid&mall
    r=dict(mag_lo=float(lo),mag_hi=float(hi),n_all_finite=int(mall.sum()),n_common_valid=int(mv.sum()))
    if mv.sum():
        r.update(
          frac_sat1_gt02=float(np.mean(df.sat1.values[mv]>0.2)), frac_sat2_gt02=float(np.mean(df.sat2.values[mv]>0.2)),
          frac_both_le02=float(np.mean((df.sat1.values[mv]<=0.2)&(df.sat2.values[mv]<=0.2))),
          frac_either_gt02=float(np.mean((df.sat1.values[mv]>0.2)|(df.sat2.values[mv]>0.2))),
          med_sat1=float(np.nanmedian(df.sat1.values[mv])), med_sat2=float(np.nanmedian(df.sat2.values[mv])),
          f_finite_106_129_158=float(np.mean(np.isfinite(df.m_f106.values[mv])&np.isfinite(df.m_f129.values[mv])&np.isfinite(df.m_f158.values[mv]))),
          f_sn10_106_129_158=float(np.mean(np.isfinite(df.m_f106.values[mv])&np.isfinite(df.m_f129.values[mv])&np.isfinite(df.m_f158.values[mv])&(df.sn_f106.values[mv]>=10)&(df.sn_f129.values[mv]>=10)&(df.sn_f158.values[mv]>=10))),
          f_finite_062=float(np.mean(np.isfinite(df.m_f062.values[mv]))),
          med_c106=float(np.nanmedian(df.c106_158.values[mv])), med_c129=float(np.nanmedian(df.c129_158.values[mv])),
          med_c062=float(np.nanmedian(df.c062_158.values[mv])),
          q05_c106=float(np.nanquantile(df.c106_158.values[mv],.05)), q95_c106=float(np.nanquantile(df.c106_158.values[mv],.95)),
          q05_c129=float(np.nanquantile(df.c129_158.values[mv],.05)), q95_c129=float(np.nanquantile(df.c129_158.values[mv],.95)),
          q05_c062=float(np.nanquantile(df.c062_158.values[mv],.05)), q95_c062=float(np.nanquantile(df.c062_158.values[mv],.95)),
          med_mean1018=float(np.nanmedian(df.mean1018.values[mv])))
    rows.append(r)
    p(f" m158 {lo:.1f}-{hi:.1f} all={r['n_all_finite']} valid={r['n_common_valid']} bothsatle02={r.get('frac_both_le02',np.nan):.4f} sn10fin={r.get('f_sn10_106_129_158',np.nan):.3f} fin062={r.get('f_finite_062',np.nan):.3f} medc106={r.get('med_c106',np.nan):.3f} medc129={r.get('med_c129',np.nan):.3f} medc062={r.get('med_c062',np.nan):.3f}")
pd.DataFrame(rows).to_csv(os.path.join(W,"bright_saturation_by_mag.csv"),index=False)
p(f"m158<12 finite all rows={int((df.m_f158.values<12).sum())} m158<13={int((df.m_f158.values<13).sum())}")
p(f"m158 finite min={np.nanmin(df.m_f158.values):.3f} quantiles bright: {qstats(df.m_f158.values[df.m_f158.values<18])}")
# saturation by mean1018 (bright focus)
rows=[]
for lo,hi in zip(np.arange(13.0,19.01,0.5)[:-1],np.arange(13.0,19.01,0.5)[1:]):
    m=valid&(df.mean1018.values>=lo)&(df.mean1018.values<hi); n=int(m.sum())
    if n==0: continue
    r=dict(mag_lo=float(lo),mag_hi=float(hi),n_valid=n,frac_both_le02=float(np.mean((df.sat1.values[m]<=0.2)&(df.sat2.values[m]<=0.2))),frac_either_gt02=float(np.mean((df.sat1.values[m]>0.2)|(df.sat2.values[m]>0.2))))
    rows.append(r); p(f" mean1018 {lo:.1f}-{hi:.1f} n={n} bothle02={r['frac_both_le02']:.4f} eithergt02={r['frac_either_gt02']:.4f}")
pd.DataFrame(rows).to_csv(os.path.join(W,"bright_saturation_by_mean1018.csv"),index=False)
# ext control quantiles + RSG/YSO disposition groups (matched to common rows, 1as offset-corrected)
ext=pd.read_parquet(os.path.join(ROOT,"work/lmcvar/ext/ext_all.parquet"))
p(f"ext_all rows={len(ext)} cats={ext.cat.value_counts().to_dict()}")
p(f"ext vtype containing SG/supergiant/RSG: {int(ext.vtype.str.contains('SG|supergiant|RSG',case=False,na=False).sum())}")
groups={
 "OGLE3_OSARG_RGB": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("OSARG RGB",na=False)],
 "OGLE3_OSARG_AGB": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("OSARG AGB",na=False)],
 "EROS2_OSARG_RGB": ext[(ext.cat=="EROS2")&ext.vtype.str.contains("RGB",na=False)&ext.vtype.str.contains("OSARG",na=False)],
 "EROS2_OSARG_AGB": ext[(ext.cat=="EROS2")&ext.vtype.str.contains("AGB",na=False)&ext.vtype.str.contains("OSARG",na=False)],
 "OGLE3_Mira": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("Mira",na=False)],
 "OGLE3_SRV": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("SRV",na=False)],
 "Gaia_LPV": ext[(ext.cat=="GaiaDR3var")&(ext.vtype=="LPV")],
 "OGLE4_RRLYR_neg": ext[(ext.cat=="OGLE4")&ext.vtype.str.contains("rrlyr",na=False)],
 "SIMBAD_YSO_YstarO": ext[(ext.cat=="SIMBAD")&(ext.vtype=="Y*O")],
 "SIMBAD_YSO_YstarQ": ext[(ext.cat=="SIMBAD")&(ext.vtype=="Y*?")],
 "VSX_YSO": ext[(ext.cat=="VSX")&(ext.vtype=="YSO")],
 "SIMBAD_WR": ext[(ext.cat=="SIMBAD")&(ext.vtype=="WR*")],
 "SIMBAD_sgm_sgb": ext[(ext.cat=="SIMBAD")&ext.vtype.str.contains("s\\*r|s\\*b",na=False)],
}
sub=df[common].reset_index(drop=True)
tree=cKDTree(unit(sub.ra.values,sub.dec.values)); rad1=2*np.sin(np.radians(1.0/3600)/2)
rows=[]
for lab,g in groups.items():
    dra=dde=0.0; cosd=np.cos(np.radians(-69.5))
    d,j=tree.query(unit(g.ra.values,g.dec.values),distance_upper_bound=rad1); ok=np.isfinite(d)
    if ok.sum()>10:
        mm=sub.m_f158.values[j[ok]]<19
        if mm.sum()>=10:
            jj=j[ok][mm]; dra=float(np.median((g.ra.values[ok][mm]-sub.ra.values[jj])*cosd)); dde=float(np.median(g.dec.values[ok][mm]-sub.dec.values[jj]))
    d2,j2=tree.query(unit(g.ra.values-dra/cosd,g.dec.values-dde),distance_upper_bound=rad1); ok2=np.isfinite(d2)
    m=sub.iloc[j2[ok2]] if ok2.sum() else sub.iloc[0:0]
    satok=((m.sat1.values<=0.2)&(m.sat2.values<=0.2)) if len(m) else np.array([],bool)
    r=dict(group=lab,ext_n=len(g),match_raw1as=int(ok.sum()),match_corr1as=int(ok2.sum()),offset_dra_as=dra*3600,offset_ddec_as=dde*3600,
      frac_bothsat_le02=float(satok.mean()) if len(m) else np.nan,
      frac_m158_lt18=float(np.mean(m.m_f158.values<18)) if len(m) else np.nan,
      frac_m158_lt15=float(np.mean(m.m_f158.values<15)) if len(m) else np.nan,
      frac_m158_lt16p5=float(np.mean(m.m_f158.values<16.5)) if len(m) else np.nan,
      m158_q05=float(np.nanquantile(m.m_f158,.05)) if len(m) else np.nan,m158_med=float(np.nanmedian(m.m_f158)) if len(m) else np.nan,m158_q95=float(np.nanquantile(m.m_f158,.95)) if len(m) else np.nan,
      c106_med=float(np.nanmedian(m.c106_158)) if len(m) else np.nan,c106_q05=float(np.nanquantile(m.c106_158,.05)) if len(m) else np.nan,c106_q95=float(np.nanquantile(m.c106_158,.95)) if len(m) else np.nan,
      c129_med=float(np.nanmedian(m.c129_158)) if len(m) else np.nan,c129_q05=float(np.nanquantile(m.c129_158,.05)) if len(m) else np.nan,c129_q95=float(np.nanquantile(m.c129_158,.95)) if len(m) else np.nan,
      c062_med=float(np.nanmedian(m.c062_158)) if len(m) else np.nan,c062_q05=float(np.nanquantile(m.c062_158,.05)) if len(m) else np.nan,c062_q95=float(np.nanquantile(m.c062_158,.95)) if len(m) else np.nan)
    rows.append(r)
    p(f"EXT {lab}: ext={len(g)} matchraw={int(ok.sum())} matchcorr={int(ok2.sum())} off=({dra*3600:.2f},{dde*3600:.2f})as satbothle02={r['frac_bothsat_le02']:.3f} frac_m158<18={r['frac_m158_lt18']:.3f} frac<15={r['frac_m158_lt15']:.3f}")
    if len(m): p(f"  m158 {qstats(m.m_f158.values)} c106 {qstats(m.c106_158.values)} c129 {qstats(m.c129_158.values)} c062 {qstats(m.c062_158.values)}")
pd.DataFrame(rows).to_csv(os.path.join(W,"ext_control_quantiles_bright.csv"),index=False)
# Planck colours (same pivot approximation as lmcrgb step-zero)
bands={"f062":(480,730,620),"f087":(758,977,868),"f106":(927,1192,1060),"f129":(1130,1454,1293),"f146":(966,1934,1468),"f158":(1380,1774,1580),"f184":(1683,2004,1843),"f213":(1893,2380,2132)}
piv={f:v[2]/1000.0 for f,v in bands.items()}
def planck(T,lam):
    x=14388.0/(lam*T); return lam**-3/np.expm1(x)
mrows=[]
for T in (3000,3500,4000,4500,5000):
    base={f:planck(T,piv[f]) for f in bands}
    for Av in (0,0.5,1.0):
        fl={f:base[f]*10**(-0.4*Av*(piv[f]/0.55)**-1.7*0.83) for f in bands}
        mm={f:-2.5*np.log10(fl[f]) for f in bands}
        r=dict(T=T,Av=Av,**{f"{a}-{b}":mm[a]-mm[b] for a,b in [("f062","f158"),("f106","f158"),("f129","f158")]})
        mrows.append(r); p(f"BB T={T} Av={Av}: c062={r['f062-f158']:.2f} c106={r['f106-f158']:.2f} c129={r['f129-f158']:.2f}")
pd.DataFrame(mrows).to_csv(os.path.join(W,"model_colours.csv"),index=False)
open(os.path.join(W,"stepzero_audit.txt"),"w").write(chr(10).join(L)+chr(10))
print("DONE00 stepzero aggregates only, no RSG box counted")
