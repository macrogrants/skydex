import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
RNG=np.random.default_rng(20261213)
CRA,CDEC=250.4218,36.4599; COSD=np.cos(np.radians(CDEC)); EPOCH_R=2026.85
RAW="work/muse_gaiadr4m13/raw"; RES="work/muse_gaiadr4m13/results"; os.makedirs(RES,exist_ok=True)
lines=[]
def log(s=""): print(s,flush=True); lines.append(str(s))
def xy(ra,dec): return np.column_stack([(np.asarray(ra)-CRA)*COSD*3600.0,(np.asarray(dec)-CDEC)*3600.0])
def r_arcmin(ra,dec):
    d=np.hypot((np.asarray(ra)-CRA)*COSD,(np.asarray(dec)-CDEC))*60.0; return d
def prop(ra,dec,pmra,pmdec,epoch_from,epoch_to):
    dt=epoch_to-np.asarray(epoch_from,dtype=float)
    ra2=np.asarray(ra,dtype=float)+np.where(np.isfinite(pmra),pmra,0)*dt/3.6e6/np.cos(np.radians(dec))
    dec2=np.asarray(dec,dtype=float)+np.where(np.isfinite(pmdec),pmdec,0)*dt/3.6e6
    return ra2,dec2
# ---- load DR4
G=pd.read_csv(f"{RAW}/gaia_source_m13.csv",dtype={"source_id":str})
for c in ["ra","dec","pmra","pmdec","pmra_error","pmdec_error","parallax","parallax_error","phot_g_mean_mag","phot_bp_mean_mag","phot_rp_mean_mag","bp_rp","ruwe","ref_epoch"]:
    G[c]=pd.to_numeric(G[c],errors="coerce")
G["r_arcmin"]=r_arcmin(G.ra,G.dec)
log(f"DR4 gaia_source cone rows={len(G)} ref_epoch median={G.ref_epoch.median()} G<=20.5 frac={(G.phot_g_mean_mag<=20.5).mean():.3f}")
# ---- bulk motion B1/B2 (before any outlier gate)
bulk_mask=np.isfinite(G.pmra)&np.isfinite(G.pmdec)&np.isfinite(G.pmra_error)&(G.phot_g_mean_mag<=20.5)&(G.r_arcmin<=15)
B=G[bulk_mask]
bulk_ra=float(B.pmra.median()); bulk_dec=float(B.pmdec.median())
res=np.column_stack([B.pmra.values-bulk_ra,B.pmdec.values-bulk_dec])
s_pooled=1.4826*np.median(np.abs(res))
s_scatter=max(float(s_pooled),0.30)
log(f"BULK sample n={len(B)} median pmra={bulk_ra:.3f} pmdec={bulk_dec:.3f} mas/yr MAD-pooled={s_pooled:.3f} s_used(max(MAD,0.30))={s_scatter:.3f}")
def chi2_pm(pmra,pmdec,e1,e2):
    v1=np.asarray(e1,dtype=float)**2+s_scatter**2; v2=np.asarray(e2,dtype=float)**2+s_scatter**2
    return (np.asarray(pmra)-bulk_ra)**2/v1+(np.asarray(pmdec)-bulk_dec)**2/v2
G["chi2_pm"]=chi2_pm(G.pmra,G.pmdec,G.pmra_error,G.pmdec_error)
G["pm_offset"]=np.hypot(G.pmra-bulk_ra,G.pmdec-bulk_dec)
def verdict(row_chi2,row_off):
    if not np.isfinite(row_chi2): return "no_pm"
    if row_chi2<=9: return "member"
    if row_chi2>25 and row_off>=5: return "outlier"
    return "grey"
G["pm_verdict"]=[verdict(c,o) for c,o in zip(G.chi2_pm,G.pm_offset)]
mem=G[G.pm_verdict=="member"]
plx_ref=float(np.nanmedian(mem.parallax)) if len(mem) else np.nan
log(f"Parallax reference (member median) = {plx_ref:.4f} mas from n_member_cone={len(mem)}")
log(f"DR4 cone PM verdicts at fixed bulk: {G.pm_verdict.value_counts().to_dict()}")
G.to_csv(f"{RES}/dr4_cone_classified.csv",index=False)
# ---- Roman parent date1
cols=["sid","ra","dec","mag","r_arcmin","nn","is_ext","sat_frac","both_dates","gaia_source_id","pm_member","qual","det","m_f062","m_f146","m_f158","m_f213","e_f062","e_f146","e_f158","e_f213"]
st=pd.read_parquet("work/m13/results/startable.parquet",columns=cols)
st=st[st.index==st.index]  # no-op
R=st.copy()
# date column not in cols subset? reload date separately
dates=pd.read_parquet("work/m13/results/startable.parquet",columns=["date"])
R["date"]=dates["date"].values
R=R[R.date==1].reset_index(drop=True)
log(f"Roman date1 parent n={len(R)} ra {R.ra.min():.4f}-{R.ra.max():.4f} dec {R.dec.min():.4f}-{R.dec.max():.4f}")
Rxy=xy(R.ra,R.dec)
# ---- DR4 propagated positions to Roman epoch
Gra,Gdec=prop(G.ra,G.dec,G.pmra,G.pmdec,G.ref_epoch.fillna(2017.5),EPOCH_R)
G["ra_p"],G["dec_p"]=Gra,Gdec
haspm=np.isfinite(G.pmra)&np.isfinite(G.pmdec)
def match_to_roman(gxy):
    tree=cKDTree(gxy)
    d,idx=tree.query(Rxy,k=2)
    return d,idx
Gxy_pm=xy(Gra[haspm],Gdec[haspm]); Gpm_idx=np.where(haspm)[0]
d_pm,idx_pm=match_to_roman(Gxy_pm)
Gxy_all=xy(Gra,Gdec)  # no-pm rows at catalogue pos
d_all,idx_all=match_to_roman(Gxy_all)
out=pd.DataFrame({"roman_idx":np.arange(len(R))})
for name,d,idx,gidx in [("pm",d_pm,idx_pm,Gpm_idx),("cat",d_all,idx_all,np.arange(len(G)))]:
    gi=gidx[idx[:,0]]; sep=d[:,0]
    out[f"dr4_{name}_gi"]=gi; out[f"dr4_{name}_sep"]=sep; out[f"dr4_{name}_sep2"]=d[:,1]
prim_pm=out.dr4_pm_sep.values<=0.3
out["dr4_gi"]=np.where(prim_pm,out.dr4_pm_gi.values,out.dr4_cat_gi.values)
out["dr4_sep"]=np.where(prim_pm,out.dr4_pm_sep.values,out.dr4_cat_sep.values)
out["dr4_tier"]=np.where(prim_pm,"primary_pm","catalogue")
out["dr4_matched03"]=(out.dr4_sep.values<=0.3)
out["dr4_matched1"]=(out.dr4_sep.values<=1.0)
out["dr4_ambig"]=out.dr4_pm_sep2.values<=0.3
sel=G.iloc[out.dr4_gi.values]
for c in ["source_id","phot_g_mean_mag","bp_rp","pmra","pmdec","pmra_error","pmdec_error","parallax","parallax_error","chi2_pm","pm_offset","pm_verdict","ref_epoch","ruwe"]:
    out["dr4_"+c]=sel[c].values
out["dr4_r_arcmin"]=sel["r_arcmin"].values
m03=out.dr4_matched03.values
log(f"Roman matched DR4 primary(<=0.3as, pm or cat tier) n={int(m03.sum())} of {len(R)} ({m03.mean():.4f}); pm-tier matches={int((prim_pm&(out.dr4_tier.values=='primary_pm')).sum())}")
log(f"Median primary-match separation = {np.median(out.dr4_sep.values[m03]):.4f} arcsec (units check)")
log(f"Diagnostic 0.3-1.0as tier n={int((out.dr4_matched1.values&~m03).sum())}; ambiguous(nn2<=0.3) among matched n={int((out.dr4_ambig.values&m03).sum())}")
# ---- DR3
D=pd.read_csv("work/m13/ext/gaia_dr3_field.csv",dtype={"source_id":str})
for c in ["ra","dec","pmra","pmdec","pmra_error","pmdec_error","parallax","phot_g_mean_mag","ref_epoch" if "ref_epoch" in D.columns else "ra"]:
    if c in D.columns: D[c]=pd.to_numeric(D[c],errors="coerce")
Dra,Ddec=prop(D.ra,D.dec,D.pmra,D.pmdec,2016.0,EPOCH_R)
Dxy=xy(Dra,Ddec); treeD=cKDTree(Dxy)
dd,di=treeD.query(Rxy,k=1)
out["dr3_sep"]=dd; out["dr3_matched03"]=dd<=0.3; out["dr3_gi"]=di
out["dr3_source_id"]=D.source_id.values[di]
log(f"Roman matched DR3 <=0.3as (propagated) n={int(out.dr3_matched03.sum())}")
# DR4->DR3 catalogue-to-catalogue: DR4 propagated to 2016.0 vs DR3 catalogue positions
Gra16,Gdec16=prop(G.ra,G.dec,G.pmra,G.pmdec,G.ref_epoch.fillna(2017.5),2016.0)
treeDcat=cKDTree(xy(D.ra,D.dec))
dcat,_=treeDcat.query(xy(Gra16,Gdec16),k=1)
out["dr4_dr3cat_sep"]=dcat[out.dr4_gi.values]
out["dr4_dr3cat03"]=out.dr4_dr3cat_sep.values<=0.3
out["dr4_only"]=m03 & (~out.dr3_matched03.values) & (~out.dr4_dr3cat03.values) & np.isfinite(R.mag.values)
log(f"DR4-only (both DR3 tests absent + Roman matched) n={int(out.dr4_only.sum())}")
# ---- merge roman info
M=R.copy()
for c in out.columns: M[c]=out[c].values
# ---- variables
try: S=pd.read_csv(f"{RAW}/vari_summary_m13.csv",dtype={"source_id":str})
except Exception as e: S=pd.DataFrame(columns=["source_id"]); log(f"vari_summary load FAIL {e}")
log(f"vari_summary cone rows={len(S)}")
def load_tab(name):
    try: return pd.read_csv(f"{RAW}/{name}_m13.csv",dtype={"source_id":str})
    except Exception: return pd.DataFrame(columns=["source_id"])
tabs={n:load_tab(n) for n in ["classifier","rrlyrae","cepheid","eclipsing","long_period","short_timescale","rotation"]}
for n,t in tabs.items(): log(f"period/classifier table {n}: {len(t)} rows")
summap={str(k):i for i,k in enumerate(S.source_id.astype(str))} if len(S) else {}
def period_of(sid):
    # precedence frozen
    t=tabs["rrlyrae"]
    if len(t) and sid in set(t.source_id.astype(str)):
        r=t[t.source_id.astype(str)==sid].iloc[0]
        for k in ["pf","p1_o"]:
            if k in r and np.isfinite(pd.to_numeric(r[k],errors="coerce")) and float(r[k])>0: return 1.0/float(r[k]) if k=="pf" else float(r[k]),"rrlyrae"
    t=tabs["cepheid"]
    if len(t) and sid in set(t.source_id.astype(str)):
        r=t[t.source_id.astype(str)==sid].iloc[0]
        for k in ["pf","p1_o"]:
            if k in r and np.isfinite(pd.to_numeric(r[k],errors="coerce")) and float(r[k])>0: return 1.0/float(r[k]) if k=="pf" else float(r[k]),"cepheid"
    for name,fk in [("eclipsing","frequency"),("long_period","model_phot_frequency"),("short_timescale","frequency")]:
        t=tabs[name]
        if len(t) and sid in set(t.source_id.astype(str)):
            r=t[t.source_id.astype(str)==sid].iloc[0]
            if fk in r and np.isfinite(pd.to_numeric(r[fk],errors="coerce")) and float(r[fk])>0: return 1.0/float(r[fk]),name
    t=tabs["rotation"]
    if len(t) and sid in set(t.source_id.astype(str)):
        r=t[t.source_id.astype(str)==sid].iloc[0]
        if "best_rotation_period" in r and np.isfinite(pd.to_numeric(r["best_rotation_period"],errors="coerce")): return float(r["best_rotation_period"]),"rotation"
    return np.nan,""
summarised_set=set(S.source_id.astype(str)) if len(S) else set()
# pre-index period tables by id string for speed
tabmap={}
for n,t in tabs.items():
    tabmap[n]={str(k):r for k,r in zip(t.source_id.astype(str),t.to_dict("records"))} if len(t) else {}
def period_of2(sid):
    sid=str(sid)
    for name,keys,inv in [("rrlyrae",["pf","p1_o"],True),("cepheid",["pf","p1_o"],True)]:
        if sid in tabmap[name]:
            r=tabmap[name][sid]
            for k in keys:
                v=pd.to_numeric(r.get(k),errors="coerce")
                if np.isfinite(v) and v>0: return (1.0/v if inv else v),name
    for name,fk in [("eclipsing","frequency"),("long_period","model_phot_frequency"),("short_timescale","frequency")]:
        if sid in tabmap[name]:
            v=pd.to_numeric(tabmap[name][sid].get(fk),errors="coerce")
            if np.isfinite(v) and v>0: return 1.0/v,name
    if sid in tabmap["rotation"]:
        v=pd.to_numeric(tabmap["rotation"][sid].get("best_rotation_period"),errors="coerce")
        if np.isfinite(v) and v>0: return float(v),"rotation"
    return np.nan,""
M["dr4_is_vari"]=[str(s) in summarised_set for s in M.dr4_source_id.astype(str)]
M["dr4_is_vari"]&=M.dr4_matched03.values
per=[period_of2(s) if v else (np.nan,"") for s,v in zip(M.dr4_source_id,M.dr4_is_vari)]
M["dr4_period_d"]=[p[0] for p in per]; M["dr4_period_table"]=[p[1] for p in per]
cl=tabmap["classifier"]
M["dr4_class"]=[cl.get(str(s),{}).get("classifier_best_class_name","") if v else "" for s,v in zip(M.dr4_source_id,M.dr4_is_vari)]
M["dr4_class_prob"]=[pd.to_numeric(cl.get(str(s),{}).get("classifier_best_class_prob"),errors="coerce") if v else np.nan for s,v in zip(M.dr4_source_id,M.dr4_is_vari)]
# vari table presence flags from summary
flagcols=[c for c in S.columns if c.startswith("in_vari_")] if len(S) else []
sidx={str(k):r for k,r in zip(S.source_id.astype(str),S.to_dict("records"))} if len(S) else {}
for fc in flagcols:
    M["sum_"+fc]=[str(sidx.get(str(s),{}).get(fc,"")) if str(s) in sidx else "" for s in M.dr4_source_id]
# prior selections + known lists (positions)
def load_pos(path,ra_c="ra",dec_c="dec"):
    try:
        d=pd.read_csv(path); return d[[ra_c,dec_c]].dropna()
    except Exception as e:
        log(f"load_pos FAIL {path} {e}"); return pd.DataFrame(columns=[ra_c,dec_c])
prior_files=["work/m13/results/periodic_catalogue.csv","work/m13/results/candidates_final.csv","work/m13/results/new_variable_candidates.csv","skydex/m13var/objects.csv"]
prior=pd.concat([load_pos(p) for p in prior_files],ignore_index=True)
known=load_pos("work/m13/ext/known_all.csv")
simb=load_pos("work/m13/ext/simbad_field_0p75deg.csv")
def near_sep(dfpos):
    if len(dfpos)==0: return np.full(len(M),np.inf)
    tr=cKDTree(xy(dfpos.iloc[:,0],dfpos.iloc[:,1])); d,_=tr.query(Rxy,k=1); return d
M["sep_prior"]=near_sep(prior); M["sep_known"]=near_sep(known); M["sep_simbadfield"]=near_sep(simb)
# DR3 vari positions (catalogue, 2016) within 1as of Roman
import glob as _g
dr3var_pos=[]
for f in _g.glob("work/m13/ext/gaia_vari_*.csv"):
    try:
        d=pd.read_csv(f)
        if "ra" in d.columns and "dec" in d.columns: dr3var_pos.append(d[["ra","dec"]])
    except Exception: pass
dr3var=pd.concat(dr3var_pos,ignore_index=True) if dr3var_pos else pd.DataFrame(columns=["ra","dec"])
M["sep_dr3vari"]=near_sep(dr3var)
log(f"prior rows={len(prior)} known={len(known)} simbadfield={len(simb)} dr3vari={len(dr3var)}")
# V3 gates
M["v3_newvar"]=M.dr4_is_vari.values & (M.sep_prior.values>2) & (M.sep_known.values>2) & (M.sep_simbadfield.values>2) & (M.sep_dr3vari.values>1) & np.isfinite(M.mag.values) & M.dr4_matched03.values
M["blend_flag"]=M.nn.values<1.0
log(f"V3 new-variable candidates (pre-disposition, incl blend-flagged) n={int(M.v3_newvar.sum())} blend-flagged n={int((M.v3_newvar&M.blend_flag).sum())}")
log(f"DR4 variables matched to Roman: {int(M.dr4_is_vari.sum())}; recovered-in-prior (sep_prior<=2) n={int((M.dr4_is_vari&(M.sep_prior<=2)).sum())}")
# by DR4 period table recovery/new
for tname in ["rrlyrae","cepheid","eclipsing","long_period","short_timescale","rotation",""]:
    mm=M.dr4_is_vari&(M.dr4_period_table==tname)
    if mm.sum(): log(f"  vari period_table={tname!r} matched={int(mm.sum())} inprior={int((mm&(M.sep_prior<=2)).sum())} v3={int((mm&M.v3_newvar).sum())}")
for fc in flagcols:
    mm=M.dr4_is_vari&(M["sum_"+fc].astype(str).str.lower()=="true")
    if mm.sum(): log(f"  vari flag {fc} matched={int(mm.sum())} inprior={int((mm&(M.sep_prior<=2)).sum())} v3={int((mm&M.v3_newvar).sum())}")
# positive control: known_all vs DR4 vari_summary (catalogue positions, 1as, DR4 propagated where PM in G)
if len(S):
    tr=cKDTree(xy(*prop(S.ra,S.dec,S.pmra if "pmra" in S else np.nan,S.pmdec if "pmdec" in S else np.nan,2017.5,EPOCH_R)) if "pmra" in S else cKDTree(xy(S.ra,S.dec)))
    dk,_=tr.query(xy(known.iloc[:,0],known.iloc[:,1]),k=1)
    log(f"POSITIVE CONTROL known_all in DR4 vari_summary <=1as: {int((dk<=1).sum())}/{len(known)}")
# ---- shifted controls (+-10as) for V3 + matched counts
def shifted_counts(dx,dy):
    Gxy_s=Gxy_all.copy(); Gxy_s[:,0]+=dx; Gxy_s[:,1]+=dy
    tr=cKDTree(Gxy_s); d,idx=tr.query(Rxy,k=1)
    matched=d<=0.3
    gi=idx
    sid=G.source_id.values[gi]
    isv=np.array([str(s) in summarised_set for s in sid])&matched
    v3=isv&(M.sep_prior.values>2)&(M.sep_known.values>2)&(M.sep_simbadfield.values>2)&(M.sep_dr3vari.values>1)&np.isfinite(M.mag.values)
    only=matched&(~M.dr3_matched03.values)
    # dr3cat test skipped in shifted (position-only diagnostic)
    return int(matched.sum()),int(isv.sum()),int(v3.sum()),int(only.sum())
shift_rows=[]
for dx,dy,lab in [(10,0,"E10"),(-10,0,"W10"),(0,10,"N10"),(0,-10,"S10")]:
    a,b,c,dv=shifted_counts(dx,dy); shift_rows.append((lab,a,b,c,dv)); log(f"SHIFT {lab}: matched03={a} vari_matched={b} v3_analogue={c} matched_noDR3roman={dv}")
# ---- annuli + core completeness
ann=[(0,2),(2,5),(5,8),(8,15),(15,30),(30,45)]
rows=[]
# DR4 matched-to-Roman boolean per DR4 source (primary tier): reverse query Roman tree
trR=cKDTree(Rxy); drap,_=trR.query(xy(Gra,Gdec),k=1); G["roman_sep_p"]=drap
for lo,hi in ann:
    gm=(G.r_arcmin>=lo)&(G.r_arcmin<hi); rm_=(R.r_arcmin>=lo)&(R.r_arcmin<hi)
    sub=G[gm]; subpm=sub[np.isfinite(sub.pmra)]
    rows.append(dict(rlo=lo,rhi=hi,n_dr4=int(gm.sum()),n_dr4_pm=int(len(subpm)),member=int((subpm.pm_verdict=="member").sum()),outlier=int((subpm.pm_verdict=="outlier").sum()),grey=int((subpm.pm_verdict=="grey").sum()),n_roman_date1=int(rm_.sum()),dr4_matched_roman=int((sub.roman_sep_p<=0.3).sum())))
    log(f"ANNULUS {lo}-{hi}arcmin {rows[-1]}")
pd.DataFrame(rows).to_csv(f"{RES}/annuli.csv",index=False)
# matched fraction vs F146 mag bins (Roman date1)
for lo,hi in [(0,18),(18,19),(19,20),(20,21),(21,22),(22,23),(23,30)]:
    mm=(R.mag>=lo)&(R.mag<hi)
    if mm.sum(): log(f"Roman F146 {lo}-{hi}: n={int(mm.sum())} DR4matched03 frac={M.dr4_matched03.values[mm.values].mean():.4f} DR3frac={M.dr3_matched03.values[mm.values].mean():.4f}")
# ---- offset cone outlier density at fixed bulk
try:
    O=pd.read_csv(f"{RAW}/gaia_source_offset.csv",dtype={"source_id":str})
    for c in ["ra","dec","pmra","pmdec","pmra_error","pmdec_error","phot_g_mean_mag","parallax"]:
        O[c]=pd.to_numeric(O[c],errors="coerce")
    O["chi2_pm"]=chi2_pm(O.pmra,O.pmdec,O.pmra_error,O.pmdec_error); O["pm_offset"]=np.hypot(O.pmra-bulk_ra,O.pmdec-bulk_dec)
    O["pm_verdict"]=[verdict(c,o) for c,o in zip(O.chi2_pm,O.pm_offset)]
    log(f"OFFSET cone n={len(O)} verdicts={O.pm_verdict.value_counts().to_dict()} (fixed real-cone bulk)")
    O.to_csv(f"{RES}/offset_classified.csv",index=False)
except Exception as e: log(f"OFFSET FAIL {e}")
# ---- catalogue-level injection
inj=[]
Berr1=B.pmra_error.values; Berr2=B.pmdec_error.values
for kind in ["member","outlier","no_pm"]:
    ok=0; tot=100
    for i in range(tot):
        e1=float(RNG.choice(Berr1)); e2=float(RNG.choice(Berr2))
        if kind=="member": pra=bulk_ra+RNG.normal(0,np.hypot(e1,s_scatter)); pdc=bulk_dec+RNG.normal(0,np.hypot(e2,s_scatter))
        elif kind=="outlier":
            ang=RNG.uniform(0,2*np.pi); off=RNG.uniform(10,30); pra=bulk_ra+off*np.cos(ang); pdc=bulk_dec+off*np.sin(ang)
        else: pra=np.nan; pdc=np.nan
        c2=chi2_pm(pra,pdc,e1,e2) if np.isfinite(pra) else np.nan
        v=verdict(c2,np.hypot(pra-bulk_ra,pdc-bulk_dec) if np.isfinite(pra) else np.nan)
        exp="member" if kind=="member" else ("outlier" if kind=="outlier" else "no_pm")
        if v==exp: ok+=1
    inj.append(dict(kind=kind,n=tot,recovered=ok,frac=ok/tot)); log(f"INJECT {kind}: {ok}/100")
pd.DataFrame(inj).to_csv(f"{RES}/injection.csv",index=False)
pd.DataFrame(shift_rows,columns=["shift","matched03","vari","v3","noDR3"]).to_csv(f"{RES}/shifted.csv",index=False)
M.to_parquet(f"{RES}/roman_dr4_matched.parquet",index=False)
# ---- prelim unknowns union
unk=M[(M.v3_newvar)|(M.dr4_only)|(M.dr4_matched03&(M.dr4_pm_verdict=="outlier"))].copy()
def strongest(r):
    if r.v3_newvar: return "new-variable-candidate"
    if r.dr4_only and r.dr4_pm_verdict=="outlier": return "DR4-only-outlier"
    if r.dr4_only: return r.dr4_pm_verdict+" (DR4-only)"
    return "outlier"
unk["verdict_headline"]=[strongest(r) for r in unk.itertuples()]
cols_u=["ra","dec","mag","r_arcmin","nn","both_dates","is_ext","sat_frac","gaia_source_id","dr4_source_id","dr4_sep","dr4_tier","dr4_phot_g_mean_mag","dr4_bp_rp","dr4_pmra","dr4_pmdec","dr4_pmra_error","dr4_pmdec_error","dr4_parallax","dr4_parallax_error","dr4_chi2_pm","dr4_pm_verdict","dr3_matched03","dr3_sep","dr4_dr3cat_sep","dr4_only","dr4_is_vari","dr4_period_d","dr4_period_table","dr4_class","dr4_class_prob","sep_prior","sep_known","sep_simbadfield","sep_dr3vari","v3_newvar","blend_flag","verdict_headline"]
unk[cols_u].sort_values(["verdict_headline","dr4_phot_g_mean_mag"]).to_csv(f"{RES}/unknowns_prelim.csv",index=False)
log(f"UNKNOWNS prelim union n={len(unk)} by verdict={unk.verdict_headline.value_counts().to_dict()}")
open(f"{RES}/match_summary.txt","w").write("\n".join(lines)+"\n")
log("MATCH DONE")
