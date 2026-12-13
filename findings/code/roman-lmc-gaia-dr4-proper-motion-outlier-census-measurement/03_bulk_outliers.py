import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Bulk motion + PM outliers per frozen RULES 2026-12-13T06:16Z. Catalogue-level; SIMBAD in 04.
import glob
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from matplotlib.path import Path
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4lmcpm"); RAW=os.path.join(W,"raw"); RES=os.path.join(W,"results")
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
def unit(ra,dec):
    ra=np.radians(np.asarray(ra,float)); dec=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
def load_cone(prefix):
    single=os.path.join(RAW,prefix+".csv")
    tiles=sorted(glob.glob(os.path.join(RAW,prefix+"_tile_*.csv")))
    if tiles:
        frames=[pd.read_csv(f) for f in tiles]
        df=pd.concat(frames,ignore_index=True)
        p("%s tiles=%d rows=%d"%(prefix,len(tiles),len(df)))
    elif os.path.exists(single):
        df=pd.read_csv(single); p("%s single rows=%d"%(prefix,len(df)))
    else:
        p("%s MISSING (no cache) -> empty"%prefix); return None
    nd=int(df.source_id.duplicated().sum())
    df=df.drop_duplicates("source_id",keep="first").reset_index(drop=True)
    p("%s dedup dropped=%d final=%d"%(prefix,nd,len(df)))
    return df
def propagate(df):
    ref_med=float(np.nanmedian(pd.to_numeric(df.ref_epoch,errors="coerce").values)) if "ref_epoch" in df else 2017.5
    ref=np.where(np.isfinite(pd.to_numeric(df.ref_epoch,errors="coerce").values),pd.to_numeric(df.ref_epoch,errors="coerce").values,ref_med)
    pmok=np.isfinite(df.ra.values)&np.isfinite(df.dec.values)&np.isfinite(df.pmra.values)&np.isfinite(df.pmdec.values)
    dt=2026.91-ref; cosd=np.cos(np.radians(df.dec.values))
    ra_p=df.ra.values+np.where(pmok,df.pmra.values*dt/3600000.0/np.where(cosd==0,np.nan,cosd),0.0)
    dec_p=df.dec.values+np.where(pmok,df.pmdec.values*dt/3600000.0,0.0)
    return ra_p,dec_p,pmok,ref,ref_med
def bulk_estimate(pmra,pmdec):
    keep=np.ones(len(pmra),bool)
    for it in range(4):
        cra=float(np.median(pmra[keep])); cdec=float(np.median(pmdec[keep]))
        sra=1.4826*np.median(np.abs(pmra[keep]-cra)); sdec=1.4826*np.median(np.abs(pmdec[keep]-cdec))
        keep=(np.abs(pmra-cra)<=5*sra)&(np.abs(pmdec-cdec)<=5*sdec)
    cra=float(np.median(pmra[keep])); cdec=float(np.median(pmdec[keep]))
    sra=1.4826*np.median(np.abs(pmra[keep]-cra)); sdec=1.4826*np.median(np.abs(pmdec[keep]-cdec))
    return cra,cdec,sra,sdec,keep
main=load_cone("dr4_main_cone"); ctrl=load_cone("dr4_control_cone")
rows=[]
def addrow(section,**kw):
    d=dict(section=section); d.update(kw); rows.append(d)
if main is None:
    p("MAIN CONE MISSING: stop"); open(os.path.join(W,"03_bulk_outliers.log.txt"),"w").write(chr(10).join(L)); raise SystemExit(2)
cen=open(os.path.join(RES,"footprint_centre.txt")).read().split(); ra0,dec0=float(cen[0]),float(cen[1]); cos0=np.cos(np.radians(dec0))
hull=np.load(os.path.join(RES,"footprint_hull_proj.npy")); path=Path(hull)
for lab,df in [("main",main),("control",ctrl)]:
    if df is None: continue
    ra_p,dec_p,pmok,ref,ref_med=propagate(df)
    df=df.copy(); df["ra_prop"]=ra_p; df["dec_prop"]=dec_p; df["pmok"]=pmok; df["ref_epoch_used"]=ref
    proj=np.c_[ (ra_p-ra0)*cos0, dec_p-dec0]
    df["in_hull"]=path.contains_points(proj)&np.isfinite(ra_p)
    if lab=="main": main=df; addrow("main_cone",n=len(df),pmok=int(pmok.sum()),in_hull=int(df.in_hull.sum()),ref_median=ref_med)
    else: ctrl=df; addrow("control_cone",n=len(df),pmok=int(pmok.sum()),in_hull=int(df.in_hull.sum()),ref_median=ref_med)
# bulk sample B
m=main
finite_pm=np.isfinite(m.pmra.values)&np.isfinite(m.pmdec.values)
err_ok=np.isfinite(m.pmra_error.values)&np.isfinite(m.pmdec_error.values)&(m.pmra_error.values>0)&(m.pmdec_error.values>0)
Bmask=m.in_hull.values&finite_pm&err_ok&(m.pmra_error.values<=1.0)&(m.pmdec_error.values<=1.0)&np.isfinite(m.ruwe.values)&(m.ruwe.values<=1.4)
addrow("bulk_sample",n_in_hull_pm=int((m.in_hull.values&finite_pm).sum()),n_B=int(Bmask.sum()),
       n_B_excl_errcut=int((m.in_hull.values&finite_pm&err_ok&~((m.pmra_error.values<=1.0)&(m.pmdec_error.values<=1.0))).sum()),
       n_B_excl_ruwe=int((m.in_hull.values&finite_pm&err_ok&(m.pmra_error.values<=1.0)&(m.pmdec_error.values<=1.0)&~(np.isfinite(m.ruwe.values)&(m.ruwe.values<=1.4))).sum()))
cra,cdec,sra,sdec,keepB=bulk_estimate(m.pmra.values[Bmask],m.pmdec.values[Bmask])
kept_idx=np.where(Bmask)[0][keepB]
med_erra=float(np.median(m.pmra_error.values[kept_idx])); med_errdec=float(np.median(m.pmdec_error.values[kept_idx]))
sint_ra=float(np.sqrt(max(sra**2-med_erra**2,0.02**2))); sint_dec=float(np.sqrt(max(sdec**2-med_errdec**2,0.02**2)))
p("BULK centre=(%.4f,%.4f) S=(%.4f,%.4f) Sint=(%.4f,%.4f) kept=%d/%d mederr=(%.4f,%.4f)"%(cra,cdec,sra,sdec,sint_ra,sint_dec,len(kept_idx),int(Bmask.sum()),med_erra,med_errdec))
addrow("bulk",bulk_ra=cra,bulk_dec=cdec,S_ra=sra,S_dec=sdec,Sint_ra=sint_ra,Sint_dec=sint_dec,n_kept=len(kept_idx),n_B=int(Bmask.sum()),med_erra=med_erra,med_errdec=med_errdec)
# G-bin bulk diagnostics (diagnostic only)
for lo,hi,lab in [(-np.inf,18,"G<18"),(18,19,"G18-19"),(19,20,"G19-20"),(20,np.inf,"G>=20")]:
    sel=Bmask&np.isfinite(m.phot_g_mean_mag.values)&(m.phot_g_mean_mag.values>=lo)&(m.phot_g_mean_mag.values<hi)
    if sel.sum()>=50:
        a,b,sa,sb,k=bulk_estimate(m.pmra.values[sel],m.pmdec.values[sel])
        addrow("bulk_Gbin_"+lab,n=int(sel.sum()),n_kept=int(k.sum()),bulk_ra=a,bulk_dec=b,S_ra=sa,S_dec=sb)
    else: addrow("bulk_Gbin_"+lab,n=int(sel.sum()))
def score(df):
    dra=df.pmra.values-cra; ddec=df.pmdec.values-cdec
    siga=np.sqrt(sint_ra**2+df.pmra_error.values**2); sigd=np.sqrt(sint_dec**2+df.pmdec_error.values**2)
    D=np.sqrt((dra/siga)**2+(ddec/sigd)**2); off=np.hypot(dra,ddec)
    pmsn=np.sqrt((df.pmra.values/df.pmra_error.values)**2+(df.pmdec.values/df.pmdec_error.values)**2)
    return dra,ddec,D,off,pmsn
scored_mask=m.in_hull.values&finite_pm&err_ok
dra,ddec,D,off,pmsn=score(m)
m["dra"]=dra; m["ddec"]=ddec; m["D"]=D; m["offset"]=off; m["pm_sn"]=pmsn; m["scored"]=scored_mask
fin=scored_mask&(D>6)&(off>1.0)&(pmsn>=5)
p("scored in_hull=%d finalists=%d"%(int(scored_mask.sum()),int(fin.sum())))
for lab,cond in [("D>5&off>0.5",scored_mask&(D>5)&(off>0.5)),("D>6&off>0.5",scored_mask&(D>6)&(off>0.5)),
                 ("off>2",scored_mask&(off>2)),("off>5",scored_mask&(off>5)),("off>10",scored_mask&(off>10)),
                 ("D>6&off>1&pmsn>=5",fin)]:
    addrow("context_"+lab,n=int(cond.sum()))
for lo,hi,lab in [(-np.inf,18,"G<18"),(18,19,"G18-19"),(19,20,"G19-20"),(20,np.inf,"G>=20")]:
    sel=scored_mask&(m.phot_g_mean_mag.values>=lo)&(m.phot_g_mean_mag.values<hi)
    addrow("context_Gbin_"+lab,n_scored=int(sel.sum()),n_finalist=int((sel&fin).sum()))
# D quantiles among bulk-kept
addrow("bulkkept_D_quantiles",q50=float(np.quantile(D[kept_idx],.5)),q90=float(np.quantile(D[kept_idx],.9)),q99=float(np.quantile(D[kept_idx],.99)),q999=float(np.quantile(D[kept_idx],.999)),max=float(D[kept_idx].max()))
# control cone scoring (own bulk median diagnostic + scored vs LMC bulk)
if ctrl is not None:
    cfin=np.isfinite(ctrl.pmra.values)&np.isfinite(ctrl.pmdec.values)&np.isfinite(ctrl.pmra_error.values)&np.isfinite(ctrl.pmdec_error.values)&(ctrl.pmra_error.values>0)&(ctrl.pmdec_error.values>0)
    cra_c,cdec_c,sra_c,sdec_c,keep_c=bulk_estimate(ctrl.pmra.values[cfin],ctrl.pmdec.values[cfin]) if cfin.sum()>50 else (np.nan,)*5
    dra_c,ddec_c,D_c,off_c,pmsn_c=score(ctrl)
    cgate=cfin&(D_c>6)&(off_c>1.0)&(pmsn_c>=5)
    addrow("control_cone_scored",n_scored=int(cfin.sum()),n_gatepass=int(cgate.sum()),
           rate_per10k=(10000*float(cgate.sum())/float(cfin.sum())) if cfin.sum() else np.nan,
           own_bulk_ra=cra_c,own_bulk_dec=cdec_c,own_S_ra=sra_c,own_S_dec=sdec_c)
    p("CONTROL scored=%d gatepass=%d rate/10k=%.1f ownbulk=(%.3f,%.3f)"%(int(cfin.sum()),int(cgate.sum()),10000*float(cgate.sum())/max(int(cfin.sum()),1),cra_c,cdec_c))
    ctrl["D"]=D_c; ctrl["offset"]=off_c
addrow("main_gate_rate",n_scored=int(scored_mask.sum()),n_finalist=int(fin.sum()),
       rate_per10k=(10000*float(fin.sum())/float(scored_mask.sum())) if scored_mask.sum() else np.nan)
# Roman matching (real + shifted) for in_hull pmok sources
rdf=pd.read_parquet(os.path.join(ROOT,"work/muse_lmcrgb/matched_all.parquet"))
common=rdf["common"].values.astype(bool); valid=common&(rdf.n1.values>=150)&(rdf.n2.values>=450)
finite=np.isfinite(rdf.m_f106.values)&np.isfinite(rdf.m_f129.values)&np.isfinite(rdf.m_f158.values)
sn10=(rdf.sn_f106.values>=10)&(rdf.sn_f129.values>=10)&(rdf.sn_f158.values>=10)
sharpok=(rdf.sharp.values>=0.35)&(rdf.sharp.values<=1.10)
parentS=valid&finite&sn10&sharpok; satok=(rdf.sat1.values<=0.2)&(rdf.sat2.values<=0.2)
parentP=parentS&satok&(rdf.m_f158.values>=18.0)&(rdf.m_f158.values<=23.0)
rdf["parentS"]=parentS; rdf["parentP"]=parentP
tree=cKDTree(unit(rdf.ra.values,rdf.dec.values))
CH03=2*np.sin(np.radians(0.3/3600)/2)
def match03(ra,dec):
    d,j=tree.query(unit(ra,dec),distance_upper_bound=CH03)
    return d*206265.0,j
pmok_hull=m.in_hull.values&m.pmok.values
sep_r,j_r=match03(m.ra_prop.values,m.dec_prop.values)
sep_raS,j_raS=match03(m.ra_prop.values+10.0/3600.0/np.cos(np.radians(m.dec_prop.values)),m.dec_prop.values)
sep_decS,j_decS=match03(m.ra_prop.values,m.dec_prop.values+10.0/3600.0)
for lab,sep in [("real",sep_r),("shiftRA10as",sep_raS),("shiftDec10as",sep_decS)]:
    addrow("roman_match_"+lab,n_hull_pmok=int(pmok_hull.sum()),n_le03=int((pmok_hull&(sep<=0.3)).sum()),
           n_finalist_le03=int((fin&np.isfinite(sep)&(sep<=0.3)).sum()))
# nearest valid distance for unmatched finalists
tree_val=cKDTree(unit(rdf.ra.values[valid],rdf.dec.values[valid]))
dv,_=tree_val.query(unit(m.ra_prop.values,m.dec_prop.values))
m["dist_nearest_valid_as"]=dv*206265.0
# ext_all disposition for finalists (propagated + catalogue)
ext=pd.read_parquet(os.path.join(ROOT,"work/lmcvar/ext/ext_all.parquet"))
etree=cKDTree(unit(ext.ra.values,ext.dec.values))
CH2=2*np.sin(np.radians(2.0/3600)/2)
def ext_near(ra,dec):
    d,j=etree.query(unit(ra,dec),distance_upper_bound=CH2)
    return d*206265.0,j
fidx=np.where(fin)[0]
sep_ep,j_ep=ext_near(m.ra_prop.values[fidx],m.dec_prop.values[fidx])
sep_ec,j_ec=ext_near(m.ra.values[fidx],m.dec.values[fidx])
# assemble finalists
cols_keep=["source_id","ra","dec","ra_prop","dec_prop","ref_epoch_used","pmra","pmdec","pmra_error","pmdec_error","dra","ddec","D","offset","pm_sn","phot_g_mean_mag","phot_bp_mean_mag","phot_rp_mean_mag","bp_rp","ruwe","parallax","parallax_error","dist_nearest_valid_as"]
F=m.iloc[fidx][[c for c in cols_keep if c in m.columns]].copy().reset_index(drop=True)
jsafe=np.where(np.isfinite(sep_r[fidx]),j_r[fidx],0)
matched=np.isfinite(sep_r[fidx])&(sep_r[fidx]<=0.3)
F["roman_matched03"]=matched; F["roman_sep03_as"]=sep_r[fidx]
for c in ["det","m_f158","mean1018","m_f106","m_f129","m_f062","c106_158","c129_158","c062_158","sat1","sat2","sn_f158","sharp","ext","nn","n1","n2","parentS","parentP"]:
    v=rdf[c].values if c in rdf.columns else np.full(len(rdf),np.nan)
    F["roman_"+c]=np.where(matched,v[jsafe],np.nan)
def tier_of(r):
    if not r.roman_matched03: return "None"
    if str(r.roman_parentP).lower() in ("true","1","1.0"): return "TierP"
    if str(r.roman_parentS).lower() in ("true","1","1.0"): return "TierS"
    return "None"
F["roman_tier"]=F.apply(tier_of,axis=1)
F["parallax_sn"]=F.parallax.values/F.parallax_error.values
def plxtier(r):
    if not np.isfinite(r.parallax): return "missing"
    if not np.isfinite(r.parallax_sn): return "missing_err"
    if r.parallax_sn>=5: return ">=5"
    if r.parallax_sn>=3: return "3-5"
    if r.parallax_sn>0: return "<3_pos"
    return "<=0"
F["parallax_tier"]=F.apply(plxtier,axis=1)
for lab,sep,j in [("prop",sep_ep,j_ep),("cat",sep_ec,j_ec)]:
    ok=np.isfinite(sep)
    F["ext_sep_"+lab]=sep
    F["ext_cat_"+lab]=np.where(ok,ext.cat.values[np.where(ok,j,0)],"")
    F["ext_vtype_"+lab]=np.where(ok,ext.vtype.values[np.where(ok,j,0)],"")
    F["ext_name_"+lab]=np.where(ok,ext["name"].values[np.where(ok,j,0)],"")
F["v_rel_kms_50kpc"]=4.74047*(F.offset.values/1000.0)*50000.0
def verdict_pre(r):
    fg = np.isfinite(r.parallax_sn) and r.parallax_sn>=3 and np.isfinite(r.parallax) and r.parallax>0.10
    if fg: return "foreground-supported","parallax_sn>=3 and parallax>0.10 mas"
    reasons=[]
    if not (np.isfinite(r.ruwe) and r.ruwe<=1.4): reasons.append("ruwe bad/missing")
    if r.roman_tier=="None": reasons.append("no TierP/S Roman counterpart")
    if np.isfinite(r.ext_sep_prop) or np.isfinite(r.ext_sep_cat): reasons.append("ext_all match <2as (prop/cat)")
    if np.isfinite(r.parallax_sn) and r.parallax_sn>=3: reasons.append("parallax_sn>=3 but parallax<=0.10 mas (intermediate)")
    if reasons: return "control-consistent","; ".join(reasons)
    return "runaway candidate (provisional, SIMBAD pending)","passes frozen gates pre-SIMBAD"
vr=[verdict_pre(r) for r in F.itertuples()]
F["verdict_pre"]=[x[0] for x in vr]; F["verdict_reason_pre"]=[x[1] for x in vr]
order_map={"runaway candidate (provisional, SIMBAD pending)":1,"foreground-supported":2,"control-consistent":3}
F["_ord"]=F.verdict_pre.map(order_map)
F=F.sort_values(["_ord","D","source_id"],ascending=[True,False,True]).reset_index(drop=True)
F["rank_pre"]=np.arange(1,len(F)+1)
F.to_csv(os.path.join(RES,"finalists_pre_simbad.csv"),index=False)
m.to_parquet(os.path.join(RES,"scored_main.parquet"))
if ctrl is not None: ctrl.to_parquet(os.path.join(RES,"scored_control.parquet"))
summ=pd.DataFrame(rows); summ.to_csv(os.path.join(RES,"bulk_summary.csv"),index=False)
p(summ.to_string())
p("finalist verdict_pre counts:\n"+F.verdict_pre.value_counts().to_string())
p("finalist tier counts:\n"+F.roman_tier.value_counts().to_string())
# per-detector split
if len(F):
    det_counts=F[F.roman_tier.isin(["TierP","TierS"])].groupby("roman_det").size().rename("n_finalist")
    base_counts=rdf[parentP].groupby("det").size().rename("n_parentP")
    dd=pd.concat([base_counts,det_counts],axis=1).fillna(0); dd["rate_per10k_parentP"]=10000*dd.n_finalist/dd.n_parentP
    dd.reset_index().to_csv(os.path.join(RES,"per_detector.csv"),index=False)
    p(dd.to_string())
open(os.path.join(W,"03_bulk_outliers.log.txt"),"w").write(chr(10).join(L)+chr(10))
print("DONE03 finalists=%d"%len(F))
