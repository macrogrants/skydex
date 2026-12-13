import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import json, numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
OUT=os.path.join(ROOT,"work/muse_m13apclass"); RAW=os.path.join(OUT,"raw"); RES=os.path.join(OUT,"results"); os.makedirs(RES,exist_ok=True)
L=[]
def p(s=""): print(s,flush=True); L.append(str(s))
CRA,CDEC=250.4218,36.4599; COSD=np.cos(np.radians(CDEC)); EPOCH_R=2026.85
BULK=np.array([-3.142,-2.564]); S_SCAT=0.408
def xy(ra,dec): return np.column_stack([(np.asarray(ra,dtype=float)-CRA)*COSD*3600.0,(np.asarray(dec,dtype=float)-CDEC)*3600.0])
def r_arcmin(ra,dec): return np.hypot((np.asarray(ra,dtype=float)-CRA)*COSD,np.asarray(dec,dtype=float)-CDEC)*60.0
def num(df,cols):
    for c in cols:
        if c in df.columns: df[c]=pd.to_numeric(df[c],errors="coerce")
    return df
def loadcone(name):
    f=os.path.join(RAW,name+"_m13cone.csv")
    if not os.path.exists(f): p(f"{name} cone file MISSING ({f}) -> table NOT CHECKED"); return None
    d=pd.read_csv(f,dtype={"source_id":str}); d.columns=[str(x).lower() for x in d.columns]  # TAP aliases come back lowercased
    p(f"{name} cone rows={len(d)} cols={list(d.columns)}"); return d
# ---- denominator: gaiadr4m13 cached cone (read-only) + classified
den=pd.read_csv(os.path.join(ROOT,"work/muse_gaiadr4m13/results/dr4_cone_classified.csv"),dtype={"source_id":str})
num(den,["ra","dec","pmra","pmdec","pmra_error","pmdec_error","parallax","parallax_error","phot_g_mean_mag","phot_bp_mean_mag","phot_rp_mean_mag","bp_rp","ruwe","ref_epoch","chi2_pm","pm_offset"])
p(f"denominator (gaiadr4m13 classified cone) rows={len(den)}")
M=den.copy()
# ---- DSC tables
qso=loadcone("qso"); gal=loadcone("galcand"); apc=loadcone("apclass")
def merge_probs(df,src,prefix,probmap):
    if src is None: return df
    cols={k:v for k,v in probmap.items() if k in src.columns}
    sub=src[["source_id"]+list(cols.keys())].copy() if cols else pd.DataFrame(columns=["source_id"])
    if len(sub)==0: return df
    sub=sub.rename(columns=cols)
    before=len(df); df=df.merge(sub,on="source_id",how="outer",indicator="_m_"+prefix)
    p(f"merge {prefix}: rows {before}->{len(df)} right-only={int((df['_m_'+prefix]=='right_only').sum())}")
    df=df.drop(columns=["_m_"+prefix]); return df
# gs probs: take from apc else qso (all cone files carry them)
gs_src=apc if apc is not None else qso
if gs_src is not None:
    for a,b in [("gs_probq","gs_probQ"),("gs_probg","gs_probG"),("gs_probs","gs_probS")]:
        if a in gs_src.columns:
            sub=gs_src[["source_id",a]].drop_duplicates("source_id").rename(columns={a:b}); M=M.merge(sub,on="source_id",how="left")
M=merge_probs(M,qso,"qso",{"q_classprob_dsc_combmod_quasar":"q_probQ","q_classprob_dsc_combmod_galaxy":"q_probG"})
if qso is not None:
    for cc in ["q_redshift_qsoc","q_redshift_qsoc_prob","q_redshift_qsoc_lower","q_redshift_qsoc_upper","q_vari_agn_membership_score","q_flags_dsc","q_classlabel_dsc_joint"]:
        if cc in qso.columns:
            sub=qso[["source_id",cc]].drop_duplicates("source_id"); M=M.merge(sub,on="source_id",how="left")
M["in_qso_candidates"]=M.q_probQ.notna() if "q_probQ" in M else False
M=merge_probs(M,gal,"galcand",{"gc_classprob_dsc_combmod_galaxy":"gc_probG","gc_classprob_dsc_combmod_quasar":"gc_probQ"})
if gal is not None:
    for cc in ["gc_redshift_ugc","gc_classlabel_dsc_joint"]:
        if cc in gal.columns:
            sub=gal[["source_id",cc]].drop_duplicates("source_id"); M=M.merge(sub,on="source_id",how="left")
M["in_gal_candidates"]=M.gc_probG.notna() if "gc_probG" in M else False
M=merge_probs(M,apc,"apclass",{"ap_classprob_dsc_combmod_quasar":"ap_probQ","ap_classprob_dsc_combmod_galaxy":"ap_probG","ap_classprob_dsc_combmod_star":"ap_probS"})
if apc is not None and "ap_classlabel_dsc_joint" in apc.columns:
    sub=apc[["source_id","ap_classlabel_dsc_joint"]].drop_duplicates("source_id"); M=M.merge(sub,on="source_id",how="left",suffixes=("","_dup"))
M["in_ap_class"]=M.ap_probQ.notna()|M.ap_probG.notna()|M.ap_probS.notna() if "ap_probQ" in M else False
for c in ["q_probQ","q_probG","gc_probG","gc_probQ","ap_probQ","ap_probG","ap_probS","gs_probQ","gs_probG","gs_probS","q_redshift_qsoc","q_redshift_qsoc_prob","gc_redshift_ugc"]:
    if c in M.columns: M[c]=pd.to_numeric(M[c],errors="coerce")
    else: M[c]=np.nan
# rows present only in DSC cones but not denom: keep (flagged), PM from own cone cols where present
M["in_cached_denominator"]=M.source_id.isin(set(den.source_id))
p(f"master union rows={len(M)} in_cached_denominator={int(M.in_cached_denominator.sum())} DSC-only rows={int((~M.in_cached_denominator).sum())}")
p(f"in_qso={int(M.in_qso_candidates.sum())} in_galcand={int(M.in_gal_candidates.sum())} in_apclass={int(M.in_ap_class.sum())}")
# fill Gaia astrometry for DSC-only rows from qso cone file if needed
needfill=~M.in_cached_denominator
if needfill.any() and qso is not None:
    src=qso.set_index("source_id")
    for c in ["ra","dec","pmra","pmdec","pmra_error","pmdec_error","parallax","parallax_error","phot_g_mean_mag","bp_rp","ruwe","ref_epoch"]:
        if c in src.columns:
            vals=[src[c].get(s,np.nan) if s in src.index else np.nan for s in M.loc[needfill,"source_id"]]
            M.loc[needfill,c]=pd.to_numeric(vals,errors="coerce")
M["r_arcmin"]=r_arcmin(M.ra,M.dec)
# ---- DSC tiers (frozen)
def dom(p,d1,d2): return (p>=0.9)&(p>d1)&(p>d2)
def dom50(p,d1,d2): return (p>=0.5)&(p>d1)&(p>d2)
M["AP_Q90"]=dom(M.ap_probQ,M.ap_probG,M.ap_probS); M["AP_Q50"]=dom50(M.ap_probQ,M.ap_probG,M.ap_probS)
M["AP_G90"]=dom(M.ap_probG,M.ap_probQ,M.ap_probS); M["AP_G50"]=dom50(M.ap_probG,M.ap_probQ,M.ap_probS)
M["AP_S90"]=dom(M.ap_probS,M.ap_probQ,M.ap_probG)
M["DQ90"]=(M.q_probQ>=0.9)&(M.q_probQ>M.q_probG); M["DQ50"]=(M.q_probQ>=0.5)&(M.q_probQ>M.q_probG)
M["DQ90Z"]=M.DQ90&np.isfinite(M.q_redshift_qsoc)&(M.q_redshift_qsoc_prob>=0.5)
M["GAL90"]=(M.gc_probG>=0.9)&(M.gc_probG>M.gc_probQ); M["GAL50"]=(M.gc_probG>=0.5)&(M.gc_probG>M.gc_probQ)
M["GS_Q90"]=dom(M.gs_probQ,M.gs_probG,M.gs_probS); M["GS_G90"]=dom(M.gs_probG,M.gs_probQ,M.gs_probS); M["GS_S90"]=dom(M.gs_probS,M.gs_probQ,M.gs_probG)
for t in ["AP_Q90","AP_Q50","AP_G90","AP_G50","AP_S90","DQ90","DQ50","DQ90Z","GAL90","GAL50","GS_Q90","GS_G90","GS_S90"]:
    p(f"tier {t} cone n={int(M[t].sum())}")
# ---- PM tiers (frozen bulk disclosed)
pmok=np.isfinite(M.pmra)&np.isfinite(M.pmdec)&np.isfinite(M.pmra_error)&np.isfinite(M.pmdec_error)&(M.pmra_error>0)&(M.pmdec_error>0)
v1=M.pmra_error.values**2+S_SCAT**2; v2=M.pmdec_error.values**2+S_SCAT**2
chi2=np.where(pmok,(M.pmra.values-BULK[0])**2/v1+(M.pmdec.values-BULK[1])**2/v2,np.nan)
M["chi2_pm_recomp"]=chi2; M["D_BULK"]=np.sqrt(chi2)
M["D_ZERO"]=np.where(pmok,np.hypot(M.pmra.values/np.maximum(M.pmra_error.values,0.05),M.pmdec.values/np.maximum(M.pmdec_error.values,0.05)),np.nan)
def pmtier(db,dz,ok):
    if not ok: return "PM-MISSING"
    if db>3 and dz<3: return "PM-XGAL"
    if db<=3: return "PM-MEMBER"
    return "PM-AMBIG"
M["pm_tier"]=[pmtier(a,b,c) for a,b,c in zip(M.D_BULK,M.D_ZERO,pmok)]
p(f"pm_tier cone={M.pm_tier.value_counts().to_dict()}")
M["poe"]=M.parallax/M.parallax_error
M["FG"]=(M.poe>=3)&(M.parallax>0.10); M["ASTRO_BAD"]=np.isfinite(M.ruwe)&(M.ruwe>1.4)
# ---- propagation to Roman epoch
ref=np.where(np.isfinite(M.ref_epoch.values),M.ref_epoch.values,2017.5); dt=EPOCH_R-ref
haspm=np.isfinite(M.pmra.values)&np.isfinite(M.pmdec.values)
pra=M.ra.values+np.where(haspm,M.pmra.values,0)*dt/3.6e6/np.cos(np.radians(M.dec.values))
pdec=M.dec.values+np.where(haspm,M.pmdec.values,0)*dt/3.6e6
M["ra_prop"]=pra; M["dec_prop"]=pdec; M["propagated"]=haspm
MXY=xy(pra,pdec)
# ---- Roman date1 parent
rcols=["sid","det","ra","dec","mag","r_arcmin","nn","sat_frac","both_dates","m_f062","m_f146","m_f158","m_f213","gaia_source_id"]
R=pd.read_parquet(os.path.join(ROOT,"work/m13/results/startable.parquet"),columns=rcols+["date"])
R=R[R.date==1].reset_index(drop=True); p(f"Roman date1 parent n={len(R)}")
RXY=xy(R.ra,R.dec); rtree=cKDTree(RXY)
d2,idx2=rtree.query(MXY,k=2)
M["roman_sep"]=d2[:,0]; M["roman_sep2"]=d2[:,1]; M["roman_idx"]=idx2[:,0]
M["roman_ambig"]=d2[:,1]<=0.3
for c in ["sid","det","ra","dec","mag","r_arcmin","nn","sat_frac","both_dates","m_f062","m_f146","m_f158","m_f213"]:
    M["roman_"+c]=R[c].values[idx2[:,0]]
M["roman_match03"]=M.roman_sep<=0.3; M["roman_ring"]=M.roman_match03|((M.roman_sep>0.3)&(M.roman_sep<=1.0))
M["roman_c_f062_f146"]=M.roman_m_f062-M.roman_m_f146; M["roman_c_f146_f158"]=M.roman_m_f146-M.roman_m_f158; M["roman_c_f158_f213"]=M.roman_m_f158-M.roman_m_f213
p(f"DSC-master Roman match<=0.3as n={int(M.roman_match03.sum())} ring0.3-1.0 extra={int((M.roman_sep.values[[~x for x in M.roman_match03.values]]<=1.0).sum()) if False else int(((M.roman_sep>0.3)&(M.roman_sep<=1.0)).sum())} median sep matched={float(np.median(M.loc[M.roman_match03,'roman_sep'])):.3f}as")
# ---- known lists nearest (on propagated positions)
known=pd.read_csv(os.path.join(ROOT,"work/m13/ext/known_all.csv"))
simb=pd.read_csv(os.path.join(ROOT,"work/m13/ext/simbad_field_0p75deg.csv"))
def nearest(df,posxy,namecol,typecol=None):
    tr=cKDTree(xy(df.ra,df.dec)); dd,ii=tr.query(posxy,k=1)
    nm=[str(x) for x in df[namecol].values[ii]]
    tp=[str(x) for x in df[typecol].values[ii]] if typecol else [""]*len(dd)
    return dd,nm,tp
dk,nk,tk=nearest(known,MXY,"name","type"); M["known_sep"]=dk; M["known_name"]=nk; M["known_type"]=tk
ds,ns,ts=nearest(simb,MXY,"main_id","otype"); M["simbadfield_sep"]=ds; M["simbadfield_name"]=ns; M["simbadfield_otype"]=ts
M["known_hit2"]=(M.known_sep<=2)|(M.simbadfield_sep<=2)
# ---- family funnel (pre SIMBAD-fresh / Skydex)
def fam_stages(fam):
    if fam=="Q":
        A=M.DQ90&M.AP_Q50; lab="Q"
    else:
        A=M.GAL90&M.AP_G50; lab="G"
    B=A&M.roman_match03
    C=B&M.pm_tier.isin(["PM-XGAL","PM-AMBIG"])
    Dd=C&(~M.FG)&(~M.ASTRO_BAD)
    E=Dd&(~M.known_hit2)
    for nm,mm in [(f"{lab}0 tier+APagree",A),(f"{lab}1 +Roman<=0.3as",B),(f"{lab}2 +PM-XGAL/AMBIG",C),(f"{lab}3 +notFG/notASTROBAD",Dd),(f"{lab}4 +no known<=2as (pool_pre)",E)]:
        p(f"FUNNEL {nm} n={int(mm.sum())}")
    p(f"  {lab} failing gates among tier+agree: RomanFail={int((A&~M.roman_match03).sum())} PM-MEMBER={int((B&(M.pm_tier=='PM-MEMBER')).sum())} PM-MISSING={int((B&(M.pm_tier=='PM-MISSING')).sum())} FG={int((B&M.FG).sum())} ASTROBAD={int((B&M.ASTRO_BAD).sum())} knownHit={int((Dd&M.known_hit2).sum())}")
    return E
poolQ=fam_stages("Q"); poolG=fam_stages("G")
M["poolQ_pre"]=poolQ; M["poolG_pre"]=poolG; M["pool_pre"]=poolQ|poolG
M["fam_prob"]=np.where(M.poolQ_pre,M.q_probQ,np.where(M.poolG_pre,M.gc_probG,np.nan))
M["family"]=np.where(M.poolQ_pre&poolG,"QG",np.where(M.poolQ_pre,"Q",np.where(M.poolG_pre,"G","")))
pool=M[M.pool_pre].copy().sort_values(["fam_prob","roman_sep","source_id"],ascending=[False,True,True]).reset_index(drop=True)
pool["pool_rank"]=np.arange(1,len(pool)+1)
p(f"POOL_PRE union n={len(pool)} (Q={int(poolQ.sum())} G={int(poolG.sum())} both={int((poolQ&poolG).sum())}) top30 cutoff prob={float(pool.fam_prob.iloc[29]) if len(pool)>=30 else 'n/a'}")
p(f"pool_pre PM tiers={pool.pm_tier.value_counts().to_dict()} DQ90Z={(pool.DQ90Z).sum() if 'DQ90Z' in pool else 'n/a'} r<2arcmin={int((pool.r_arcmin<2).sum())} nn<1as={int((pool.roman_nn<1).sum())}")
pool.to_csv(os.path.join(RES,"headline_pool_pre.csv"),index=False)
# ---- shifted controls (+/-10as RA/Dec, 4 shifts) on funnel stages B..E (known gate recomputed shifted)
ktree=cKDTree(xy(known.ra,known.dec)); stree=cKDTree(xy(simb.ra,simb.dec))
def funnel_shifted(dx,dy,label):
    XYs=MXY+np.array([dx,dy]); dd,ii=rtree.query(XYs,k=1)
    dk2,_=ktree.query(XYs,k=1); ds2,_=stree.query(XYs,k=1); kh=(dk2<=2)|(ds2<=2)
    out={}
    for fam,A in [("Q",M.DQ90&M.AP_Q50),("G",M.GAL90&M.AP_G50)]:
        Av=A.values; Bv=Av&(dd<=0.3); Cv=Bv&np.isin(M.pm_tier.values,["PM-XGAL","PM-AMBIG"])
        Dv=Cv&(~M.FG.values)&(~M.ASTRO_BAD.values); Ev=Dv&(~kh)
        out[fam]=(int(Bv.sum()),int(Cv.sum()),int(Dv.sum()),int(Ev.sum()))
        p(f"SHIFT {label} fam{fam} Roman={out[fam][0]} +PM={out[fam][1]} +FGastro={out[fam][2]} pool_pre={out[fam][3]}")
    return out
shrows=[]
for lab,dx,dy in [("ra+10",10.0,0.0),("ra-10",-10.0,0.0),("dec+10",0.0,10.0),("dec-10",0.0,-10.0)]:
    o=funnel_shifted(dx,dy,lab)
    for fam in ["Q","G"]: shrows.append(dict(shift=lab,family=fam,roman=o[fam][0],pm=o[fam][1],fgastro=o[fam][2],pool_pre=o[fam][3]))
pd.DataFrame(shrows).to_csv(os.path.join(RES,"shifted.csv"),index=False)
# ---- planted test
rng=np.random.default_rng(20261213); sel=rng.choice(len(R),size=20,replace=False)
ang=rng.uniform(0,2*np.pi,20); pts=RXY[sel]+np.c_[0.15*np.cos(ang),0.15*np.sin(ang)]
ddp,_=rtree.query(pts,k=1); rec=int((ddp<=0.3).sum())
dds,_=rtree.query(pts+np.array([0.0,60.0]),k=1); recs=int((dds<=0.3).sum())
p(f"PLANTED 0.15as recovered<=0.3as {rec}/20 ; same +60asDec recovered {recs}/20")
# ---- radial strata
ann=[(0,2),(2,5),(5,8),(8,15),(15,30),(30,45),(45,60)]
rows=[]
for lo,hi in ann:
    m=(M.r_arcmin>=lo)&(M.r_arcmin<hi)
    mr=(R.r_arcmin>=lo)&(R.r_arcmin<hi)
    rows.append(dict(rlo=lo,rhi=hi,n_gaia_denom=int((den.r_arcmin if "r_arcmin" in den else r_arcmin(den.ra,den.dec)).between(lo,hi,inclusive="left").sum()) if False else int(m.sum()),n_master=int(m.sum()),
        AP_Q90=int((m&M.AP_Q90).sum()),AP_G90=int((m&M.AP_G90).sum()),AP_S90=int((m&M.AP_S90).sum()),DQ90=int((m&M.DQ90).sum()),GAL90=int((m&M.GAL90).sum()),
        DQ90_roman03=int((m&M.DQ90&M.roman_match03).sum()),GAL90_roman03=int((m&M.GAL90&M.roman_match03).sum()),
        in_qso=int((m&M.in_qso_candidates).sum()),in_galcand=int((m&M.in_gal_candidates).sum()),in_apclass=int((m&M.in_ap_class).sum()),
        pool_pre=int((m&M.pool_pre).sum()),n_roman_date1=int(mr.sum())))
    p(f"STRATA {lo}-{hi}arcmin denom={rows[-1]['n_gaia_denom']} AP_Q90={rows[-1]['AP_Q90']} AP_G90={rows[-1]['AP_G90']} DQ90={rows[-1]['DQ90']} GAL90={rows[-1]['GAL90']} pool_pre={rows[-1]['pool_pre']} roman={rows[-1]['n_roman_date1']}")
pd.DataFrame(rows).to_csv(os.path.join(RES,"strata.csv"),index=False)
# Roman matched fraction by F146 mag bin (gaiadr4m13 matched table, read-only reuse, labelled)
try:
    MM=pd.read_parquet(os.path.join(ROOT,"work/muse_gaiadr4m13/results/roman_dr4_matched.parquet"),columns=["mag","dr4_matched03"])
    for lo,hi in [(0,18),(18,19),(19,20),(20,21),(21,22),(22,23),(23,30)]:
        mm=(MM.mag>=lo)&(MM.mag<hi); p(f"ROMANmagbin F146 {lo}-{hi} n={int(mm.sum())} DR4matched03 frac={float(MM.loc[mm,'dr4_matched03'].mean()):.4f}" if int(mm.sum()) else f"ROMANmagbin {lo}-{hi} n=0")
except Exception as e: p(f"magbin reuse failed {e!r}")
# save master (work only; slim cols)
keep=["source_id","ra","dec","ra_prop","dec_prop","r_arcmin","phot_g_mean_mag","bp_rp","pmra","pmdec","pmra_error","pmdec_error","parallax","parallax_error","poe","ruwe","ref_epoch","propagated","chi2_pm_recomp","D_BULK","D_ZERO","pm_tier","pm_verdict","FG","ASTRO_BAD","in_cached_denominator","in_qso_candidates","in_gal_candidates","in_ap_class","q_probQ","q_probG","q_redshift_qsoc","q_redshift_qsoc_prob","gc_probG","gc_probQ","gc_redshift_ugc","ap_probQ","ap_probG","ap_probS","gs_probQ","gs_probG","gs_probS","AP_Q90","AP_G90","AP_S90","DQ90","DQ90Z","GAL90","GS_Q90","GS_G90","GS_S90","roman_sep","roman_sep2","roman_ambig","roman_match03","roman_sid","roman_det","roman_ra","roman_dec","roman_mag","roman_r_arcmin","roman_nn","roman_sat_frac","roman_both_dates","roman_m_f062","roman_m_f146","roman_m_f158","roman_m_f213","roman_c_f062_f146","roman_c_f146_f158","roman_c_f158_f213","known_sep","known_name","known_type","simbadfield_sep","simbadfield_name","simbadfield_otype","known_hit2","poolQ_pre","poolG_pre","pool_pre","family","fam_prob"]
keep=[c for c in keep if c in M.columns]
M[keep].to_csv(os.path.join(RES,"dsc_master.csv"),index=False)
summ=dict(master=int(len(M)),in_qso=int(M.in_qso_candidates.sum()),in_galcand=int(M.in_gal_candidates.sum()),in_apclass=int(M.in_ap_class.sum()),
 AP_Q90=int(M.AP_Q90.sum()),AP_G90=int(M.AP_G90.sum()),AP_S90=int(M.AP_S90.sum()),DQ90=int(M.DQ90.sum()),DQ50=int(M.DQ50.sum()),DQ90Z=int(M.DQ90Z.sum()),GAL90=int(M.GAL90.sum()),GAL50=int(M.GAL50.sum()),
 poolQ_pre=int(poolQ.sum()),poolG_pre=int(poolG.sum()),pool_pre=int(len(pool)),planted_rec=rec,planted_shift60=recs,
 tiers={t:int(M[t].sum()) for t in ["AP_Q90","AP_Q50","AP_G90","AP_G50","AP_S90","DQ90","DQ50","DQ90Z","GAL90","GAL50","GS_Q90","GS_G90","GS_S90"]})
json.dump(summ,open(os.path.join(RES,"match_summary.json"),"w"),indent=1)
open(os.path.join(RES,"match_summary.txt"),"w").write("\n".join(L)+"\n")
print("MATCH DONE",summ)
