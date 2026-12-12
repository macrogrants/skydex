import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Step-zero audit for muse_lmcrgb. Aggregates only: exposure/filter inventory,
# matched-sample size, colour completeness and saturation fractions per mag bin,
# OGLE control-group colour/mag quantiles, Planck model colours, PR898 summary.
# NO RGB/AGB CMD box is counted in this script.
import numpy as np, pandas as pd, re, collections
from scipy.spatial import cKDTree
ROOT="the project root"; W=f"{ROOT}/work/muse_lmcrgb"; os.makedirs(W,exist_ok=True)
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
# inventory
e=pd.read_csv(f"{ROOT}/data/index/exposures_1018.csv")
p(f"1018 exposures rows={len(e)} filters={e.filt.value_counts().to_dict()} dates={e.start.str[:10].value_counts().sort_index().to_dict()}")
p(f"1018 centre median target ra={e.target_ra.median():.4f} dec={e.target_dec.median():.4f}")
cnt=collections.Counter(); cnt6=collections.Counter()
for line in open(f"{ROOT}/data/index/keys.tsv"):
    if "/1018/L4/" in line and "_cat.parquet" in line:
        m=re.search(r"_(f\d+)_cat",line); cnt[m.group(1) if m else "?"]+=1
    if "/1006/L4/" in line and "_cat.parquet" in line:
        m=re.search(r"_(f\d+)_cat",line); cnt6[m.group(1) if m else "?"]+=1
p(f"1018 L4 cat by filter {dict(cnt)}")
p(f"1006 L4 cat by filter {dict(cnt6)}")
try:
    p("lmcbe chosen pointing: "+open(f"{ROOT}/work/muse_lmcbe/chosen_pointing.txt").read().strip())
    et=pd.read_json(f"{ROOT}/work/muse_lmcbe/exposure_times.json",typ="series")
    p(f"lmcbe 1006 exposure_times n={len(et)} min={et.min()} max={et.max()}")
except Exception as ex: p(f"chosen pointing read failed {ex!r}")
# products
col=pd.read_parquet(f"{ROOT}/work/lmcvar/colors.parquet")
p(f"colors.parquet rows={len(col)} cols={list(col.columns)}")
for f in ["f062","f087","f106","f129","f146","f158","f184","f213"]:
    mk="m_"+f; sk="sn_"+f; nk="n_"+f
    m=col[mk]; sn=col[sk]
    fin=int(np.isfinite(m).sum()); n1=int((col[nk]>=1).sum()); s5=int((np.isfinite(m)&(sn>=5)).sum()); s10=int((np.isfinite(m)&(sn>=10)).sum())
    p(f" colors {f}: finite={fin} n>=1={n1} sn>=5 finite={s5} sn>=10 finite={s10}")
ep=pd.read_parquet(f"{ROOT}/work/muse_lmcmira/epochs_all.parquet")
p(f"lmcmira epochs_all rows={len(ep)} cols={list(ep.columns)}")
common=np.isfinite(ep.mean1018.values)&np.isfinite(ep.magE1.values)&np.isfinite(ep.magE2.values)
p(f" epochs common(finite mean1018/magE1/magE2)={int(common.sum())} of {len(ep)}")
# lmcmira reported 815562 mutual <=0.5as; check proxy vs n1/n2
p(f" common&n1>=150&n2>=450={int((common&(ep.n1.values>=150)&(ep.n2.values>=450)).sum())} common&n1>0={int((common&(ep.n1.values>0)).sum())}")
# saturation by mean1018 bin (common, validity subset)
rows=[]
bins=np.arange(13.0,24.51,0.5)
for variant,mask0 in [("common",common),("common_valid",(common&(ep.n1.values>=150)&(ep.n2.values>=450)))]:
    p(f"== saturation variant {variant} by mean1018 bin")
    for lo,hi in zip(bins[:-1],bins[1:]):
        m=mask0&(ep.mean1018.values>=lo)&(ep.mean1018.values<hi); n=int(m.sum())
        if n==0: continue
        s1=ep.sat1.values[m]; s2=ep.sat2.values[m]
        r=dict(variant=variant,lo=lo,hi=hi,n=n,frac_sat1_gt02=float(np.mean(s1>0.2)),frac_sat2_gt02=float(np.mean(s2>0.2)),frac_both_le02=float(np.mean((s1<=0.2)&(s2<=0.2))),frac_either_gt02=float(np.mean((s1>0.2)|(s2>0.2))),med_sat1=float(np.nanmedian(s1)),med_sat2=float(np.nanmedian(s2)))
        rows.append(r); p(f" {lo:.1f}-{hi:.1f} n={n} sat1>0.2={r['frac_sat1_gt02']:.4f} sat2>0.2={r['frac_sat2_gt02']:.4f} both<=0.2={r['frac_both_le02']:.4f}")
pd.DataFrame(rows).to_csv(f"{W}/saturation_by_mag.csv",index=False)
# colour completeness by m_f158 bin, joining sn from colors on det,sid
ep2=ep[["det","sid","ra","dec","x","y","nn","sharp","ext","mean1018","magE1","magE2","n1","n2","sat1","sat2","m_f062","m_f087","m_f106","m_f129","m_f158","m_f184","m_f213","c062_158","c087_158","c106_158","c129_158"]].copy()
sncols=["det","sid"]+[f"sn_{f}" for f in ["f062","f087","f106","f129","f146","f158","f184","f213"]]+[f"n_{f}" for f in ["f062","f087","f106","f129","f146","f158","f184","f213"]]
ep2=ep2.merge(col[sncols],on=["det","sid"],how="left")
p(f"merged epochs+sn rows={len(ep2)} det example={ep2.det.iloc[0]}")
ep2["common"]=common
ep2.to_parquet(f"{W}/matched_all.parquet")
rows=[]
valid=ep2.common.values&(ep2.n1.values>=150)&(ep2.n2.values>=450)
for lo,hi in zip(bins[:-1],bins[1:]):
    m=valid&(ep2.m_f158.values>=lo)&(ep2.m_f158.values<hi); n=int(m.sum())
    if n==0: continue
    def frac(mask): return float(np.mean(mask[m])) if n else np.nan
    r=dict(lo=lo,hi=hi,n_valid_common=n,
      f_finite_106_129_158=frac(np.isfinite(ep2.m_f106.values)&np.isfinite(ep2.m_f129.values)&np.isfinite(ep2.m_f158.values)),
      f_sn10_106_129_158=frac(np.isfinite(ep2.m_f106.values)&np.isfinite(ep2.m_f129.values)&np.isfinite(ep2.m_f158.values)&(ep2.sn_f106.values>=10)&(ep2.sn_f129.values>=10)&(ep2.sn_f158.values>=10)),
      f_sn5_all8=frac(np.isfinite(ep2.m_f062.values)&np.isfinite(ep2.m_f184.values)&np.isfinite(ep2.m_f213.values)),
      f_finite_062=frac(np.isfinite(ep2.m_f062.values)),
      frac_bothsat_le02=frac((ep2.sat1.values<=0.2)&(ep2.sat2.values<=0.2)),
      med_c106_158=float(np.nanmedian(ep2.c106_158.values[m])) if n else np.nan,
      med_c129_158=float(np.nanmedian(ep2.c129_158.values[m])) if n else np.nan,
      med_c062_158=float(np.nanmedian(ep2.c062_158.values[m])) if n else np.nan)
    rows.append(r); p(f" m158 {lo:.1f}-{hi:.1f} nvalidcommon={n} fin106/129/158={r['f_finite_106_129_158']:.3f} sn10={r['f_sn10_106_129_158']:.3f} fin062={r['f_finite_062']:.3f} satbothle02={r['frac_bothsat_le02']:.3f} medc106={r['med_c106_158']:.3f} medc129={r['med_c129_158']:.3f} medc062={r['med_c062_158']:.3f}")
pd.DataFrame(rows).to_csv(f"{W}/colour_completeness_by_mag.csv",index=False)
# lmcbe sample audit (aggregate counts only)
try:
    b=pd.read_parquet(f"{ROOT}/work/muse_lmcbe/sample_01001001_047.parquet",columns=["ra","dec","in1018","f_f158","e_f158","f_f106","e_f106"])
    m158b=31.4-2.5*np.log10(np.where(b.f_f158.values>0,b.f_f158.values,np.nan))
    p(f"lmcbe sample rows={len(b)} in1018={int(b.in1018.sum())} m158 finite={int(np.isfinite(m158b).sum())} m158 q05/med/q95={np.nanquantile(m158b,[.05,.5,.95])}")
except Exception as ex: p(f"lmcbe sample audit failed {ex!r}")
# OGLE control quantiles (aggregate calibration only, matched to common rows)
ext=pd.read_parquet(f"{ROOT}/work/lmcvar/ext/ext_all.parquet")
groups={
 "OGLE3_OSARG_RGB": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("OSARG RGB",na=False)],
 "OGLE3_OSARG_AGB": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("OSARG AGB",na=False)],
 "OGLE3_Mira": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("Mira",na=False)],
 "OGLE3_SRV": ext[(ext.cat=="OGLE3")&ext.vtype.str.contains("SRV",na=False)],
 "EROS2_OSARG_RGB": ext[(ext.cat=="EROS2")&ext.vtype.str.contains("OSARG_RGB|OSARG RGB",na=False)],
 "EROS2_OSARG_AGB": ext[(ext.cat=="EROS2")&ext.vtype.str.contains("OSARG_AGB|OSARG AGB",na=False)],
 "Gaia_LPV": ext[(ext.cat=="GaiaDR3var")&(ext.vtype=="LPV")],
 "OGLE4_RRLYR_neg": ext[(ext.cat=="OGLE4")&ext.vtype.str.contains("rrlyr",na=False)],
}
# match against ep2 common only, within det-agnostic sky (positions differ per det but sky unique)
sub=ep2[ep2.common].reset_index(drop=True)
tree=cKDTree(unit(sub.ra.values,sub.dec.values)); rad=2*np.sin(np.radians(1.0/3600)/2); rad05=2*np.sin(np.radians(0.5/3600)/2)
rows=[]
for lab,g in groups.items():
    d,j=tree.query(unit(g.ra.values,g.dec.values),distance_upper_bound=rad); ok=np.isfinite(d)
    # offset from bright matches
    dra=dde=0.0; cosd=np.cos(np.radians(-69.5))
    if ok.sum()>10:
        mm=sub.m_f158.values[j[ok]]<19
        if mm.sum()>=10:
            jj=j[ok][mm]; dra=float(np.median((g.ra.values[ok][mm]-sub.ra.values[jj])*cosd)); dde=float(np.median(g.dec.values[ok][mm]-sub.dec.values[jj]))
    d2,j2=tree.query(unit(g.ra.values-dra/cosd,g.dec.values-dde),distance_upper_bound=rad); ok2=np.isfinite(d2)
    mrows=sub.iloc[j2[ok2]]
    satok=((mrows.sat1.values<=0.2)&(mrows.sat2.values<=0.2)) if len(mrows) else np.array([],bool)
    r=dict(group=lab,ext_n=len(g),match1as_raw=int(ok.sum()),match1as_corr=int(ok2.sum()),offset_dra_as=dra*3600,offset_ddec_as=dde*3600,frac_satboth_le02=float(satok.mean()) if len(mrows) else np.nan,
      m158_q05=float(np.nanquantile(mrows.m_f158,.05)) if len(mrows) else np.nan,m158_med=float(np.nanmedian(mrows.m_f158)) if len(mrows) else np.nan,m158_q95=float(np.nanquantile(mrows.m_f158,.95)) if len(mrows) else np.nan,
      mean1018_med=float(np.nanmedian(mrows.mean1018)) if len(mrows) else np.nan,
      c106_med=float(np.nanmedian(mrows.c106_158)) if len(mrows) else np.nan,c106_q05=float(np.nanquantile(mrows.c106_158,.05)) if len(mrows) else np.nan,c106_q95=float(np.nanquantile(mrows.c106_158,.95)) if len(mrows) else np.nan,
      c129_med=float(np.nanmedian(mrows.c129_158)) if len(mrows) else np.nan,c129_q05=float(np.nanquantile(mrows.c129_158,.05)) if len(mrows) else np.nan,c129_q95=float(np.nanquantile(mrows.c129_158,.95)) if len(mrows) else np.nan,
      c062_med=float(np.nanmedian(mrows.c062_158)) if len(mrows) else np.nan,c062_q05=float(np.nanquantile(mrows.c062_158,.05)) if len(mrows) else np.nan,c062_q95=float(np.nanquantile(mrows.c062_158,.95)) if len(mrows) else np.nan,
      frac_finite_c106=float(np.mean(np.isfinite(mrows.c106_158))) if len(mrows) else np.nan)
    rows.append(r)
    p(f"OGLE {lab}: ext={len(g)} matchraw1as={int(ok.sum())} matchcorr1as={int(ok2.sum())} off=({dra*3600:.2f},{dde*3600:.2f})as satbothle02frac={r['frac_satboth_le02']:.3f}")
    if len(mrows):
        p(f"  m158 {qstats(mrows.m_f158.values)} mean1018 {qstats(mrows.mean1018.values)}")
        p(f"  c106_158 {qstats(mrows.c106_158.values)} c129_158 {qstats(mrows.c129_158.values)} c062_158 {qstats(mrows.c062_158.values)}")
pd.DataFrame(rows).to_csv(f"{W}/ogle_control_quantiles.csv",index=False)
# Planck model colours
bands={"f062":(480,730,620),"f087":(758,977,868),"f106":(927,1192,1060),"f129":(1130,1454,1293),"f146":(966,1934,1468),"f158":(1380,1774,1580),"f184":(1683,2004,1843),"f213":(1893,2380,2132)}
piv={f:v[2]/1000.0 for f,v in bands.items()}
def planck(T,lam): 
    x=14388.0/(lam*T); return lam**-3/np.expm1(x)
mrows=[]
for T in (3000,3500,4000,4500,5000,6000,8000,10000):
    base={f:planck(T,piv[f]) for f in bands}
    for Av in (0,0.5,1.0):
        fl={f:base[f]*10**(-0.4*Av*(piv[f]/0.55)**-1.7*0.83) for f in bands}
        mm={f:-2.5*np.log10(fl[f]) for f in bands}
        r=dict(T=T,Av=Av,**{f"{a}-{b}":mm[a]-mm[b] for a,b in [("f062","f158"),("f087","f158"),("f106","f158"),("f129","f158"),("f146","f158"),("f158","f184")]})
        mrows.append(r); p(f"BB T={T} Av={Av}: c062={r['f062-f158']:.2f} c087={r['f087-f158']:.2f} c106={r['f106-f158']:.2f} c129={r['f129-f158']:.2f} c146={r['f146-f158']:.2f}")
pd.DataFrame(mrows).to_csv(f"{W}/model_colours.csv",index=False)
# TRGB scale note: LMC DM approx 18.48; audit only prints OGLE bright quantiles above, no box here.
# PR898 crowding read-only summary
try:
    cr=pd.read_csv(f"{ROOT}/work/muse_crowding/catalogue_recovery.csv")
    rel=cr[(cr.kind=="real")&(cr.mag_true<=23.75)]
    p(f"PR898 catalogue_recovery reliable(mag_true<=23.75): frac10 min={rel.frac10.min():.3f} max={rel.frac10.max():.3f} pooled_by_mag:")
    for mt,g in rel.groupby("mag_true"): p(f"  mag {mt}: frac10 mean={g.frac10.mean():.3f} range={g.frac10.min():.3f}-{g.frac10.max():.3f}")
    try:
        pr=pd.read_csv(f"{ROOT}/work/muse_crowding/pixel_recovery_by_mag_qcut.csv"); p("PR898 pixel_recovery_by_mag_qcut head: "+pr.head(20).to_csv(index=False).replace(chr(10)," | "))
    except Exception as ex: p(f"pixel recovery read failed {ex!r}")
except Exception as ex: p(f"PR898 summary failed {ex!r}")
open(f"{W}/stepzero_audit.txt","w").write(chr(10).join(L)+chr(10))
print("DONE00 stepzero aggregates only, no CMD box counted")
