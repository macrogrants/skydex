import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Match primary DSC qso_candidates cone union to Roman 1007 sample master. Frozen RULES.
import math, json, glob
import pandas as pd, numpy as np
from scipy.spatial import cKDTree
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
RAW=os.path.join(ROOT,"work/muse_gaiadr41007qso/raw"); OUT=os.path.join(ROOT,"work/muse_gaiadr41007qso")
lines=[]
def log(m): lines.append(str(m)); print(m,flush=True)
def sep_as(ra1,dec1,ra2,dec2):
    return np.hypot((np.asarray(ra1,float)-np.asarray(ra2,float))*3600*np.cos(np.radians((np.asarray(dec1,float)+np.asarray(dec2,float))/2)),
                    (np.asarray(dec1,float)-np.asarray(dec2,float))*3600)
try:
    A=pd.read_csv(os.path.join(ROOT,"work/muse_linesynth/joint_catalog.csv")); a1=A.set_index("cid")
    sp=float(sep_as(float(a1.loc["pfac_004661","ra"]),float(a1.loc["pfac_004661","dec"]),
                    float(a1.loc["pfac_001139","ra"]),float(a1.loc["pfac_001139","dec"])))
    log("unit sanity known pair sep=%.1f arcsec (expect ~788)"%sp)
except Exception as e:
    log("unit sanity NOT CHECKED %r"%e)
COLS=["source_id","ra","dec","ra_prop","dec_prop","ref_epoch_used","classprob_dsc_combmod_quasar","classprob_dsc_combmod_galaxy",
      "classlabel_dsc_joint","redshift_qsoc","redshift_qsoc_prob","vari_agn_membership_score","qso_variability","non_qso_variability",
      "ap_probQ","ap_probG","ap_probStar","ap_label","ap_tier","gal_present","variagn_present","DQ50","DQ90","DQ90Z",
      "pmra","pmdec","pmra_error","pmdec_error","D_ZERO","pm_tier","parallax","parallax_over_error","FG","ruwe","ASTRO_BAD",
      "phot_g_mean_mag","bp_rp","roman_rid","roman_ra","roman_dec","roman_sep","roman_sep2","matched_1","matched_03","ring_1_2",
      "sep_shift_dec60","sep_shift_ra60","m_f146","roman_sharp","roman_nn","roman_n_det","roman_n_exp","roman_n_visits",
      "roman_best_exp","roman_best_det","roman_best_x","roman_best_y",
      "many_to_one_candidate","roman_point","point_shift_dec60","point_shift_ra60",
      "in_kepleragn_unk","in_orphan_unk","dedupe_pass","in_kepqso_pool","in_1007nss","in_1007xp_any","in_varnative_unk","pool_pre_gate","pool_pre"]
def write_empty():
    E=pd.DataFrame(columns=COLS)
    E.to_csv(os.path.join(OUT,"matched_all.csv"),index=False); E.to_csv(os.path.join(OUT,"candidates_dq90.csv"),index=False)
    E.to_csv(os.path.join(OUT,"headline_pool_pre.csv"),index=False); E.to_csv(os.path.join(OUT,"headline_top60_for_cones.csv"),index=False)
    json.dump(dict(epoch=None,coneunion=0,DQ50=0,DQ90=0,DQ90Z=0,matched1_DQ90=0,roman_point_DQ90=0,pool_gate=0,pool_pre=0,dedupe_ok=False,not_checked="ESA TAP unavailable"),
              open(os.path.join(OUT,"match_summary.json"),"w"),indent=1)
    open(os.path.join(OUT,"02_match.log.txt"),"w").write("\n".join(lines)+"\n")
G=pd.read_csv(os.path.join(RAW,"qso_coneunion.csv"),dtype={"source_id":str})
log("qso_candidates coneunion unique n=%d"%len(G))
if len(G)==0:
    log("EMPTY coneunion (ESA TAP NOT CHECKED path): writing empty tables, no counts claimed"); write_empty()
    print("DONE02 (NOT CHECKED path)"); raise SystemExit(0)
numcols=["ra","dec","ref_epoch","pmra","pmdec","pmra_error","pmdec_error","parallax","parallax_error",
         "phot_g_mean_mag","phot_bp_mean_mag","phot_rp_mean_mag","bp_rp","ruwe",
         "classprob_dsc_combmod_quasar","classprob_dsc_combmod_galaxy","redshift_qsoc","redshift_qsoc_prob",
         "vari_agn_membership_score","qso_variability","non_qso_variability","fractional_variability_g"]
for c in numcols:
    if c in G: G[c]=pd.to_numeric(G[c],errors="coerce")
G["DQ50"]=(G.classprob_dsc_combmod_quasar>=0.5)&(G.classprob_dsc_combmod_quasar>G.classprob_dsc_combmod_galaxy)
G["DQ90"]=(G.classprob_dsc_combmod_quasar>=0.9)&(G.classprob_dsc_combmod_quasar>G.classprob_dsc_combmod_galaxy)
G["DQ90Z"]=G.DQ90&np.isfinite(G.redshift_qsoc)&(G.redshift_qsoc_prob>=0.5)
log("DQ50=%d DQ90=%d DQ90Z=%d DQ90-NOZ=%d"%(int(G.DQ50.sum()),int(G.DQ90.sum()),int(G.DQ90Z.sum()),int((G.DQ90&~G.DQ90Z).sum())))
def load_byid(fn):
    p=os.path.join(RAW,fn)
    if os.path.exists(p):
        d=pd.read_csv(p,dtype={"source_id":str}); log("%s n=%d"%(fn,len(d))); return d
    log("%s ABSENT :: NOT CHECKED"%fn); return pd.DataFrame(columns=["source_id"])
ap=load_byid("apclass_dq90_byid_all.csv"); ap_ok=len(ap)>0
for c in ["classprob_dsc_combmod_quasar","classprob_dsc_combmod_galaxy","classprob_dsc_combmod_star"]:
    if c in ap: ap[c]=pd.to_numeric(ap[c],errors="coerce")
ap=ap.rename(columns={"classprob_dsc_combmod_quasar":"ap_probQ","classprob_dsc_combmod_galaxy":"ap_probG",
                      "classprob_dsc_combmod_star":"ap_probStar","classlabel_dsc_joint":"ap_label"})
G=G.merge(ap,on="source_id",how="left")
def aptier(r):
    if not ap_ok: return "AP-NOT-CHECKED"
    q=r.get("ap_probQ",np.nan)
    if q is None or (isinstance(q,float) and not np.isfinite(q)): return "AP-MISSING"
    gg=r.get("ap_probG",np.nan); s=r.get("ap_probStar",np.nan)
    if np.isfinite(q) and q>=0.5 and q>gg and q>s: return "AP-AGREE"
    if np.isfinite(s) and s>=0.5 and s>q: return "AP-DISAGREE-STAR"
    return "AP-OTHER"
G["ap_tier"]=[aptier(r) for r in G.to_dict("records")]
gal=load_byid("galcand_dq90_byid_all.csv"); G["gal_present"]=G.source_id.isin(set(gal.source_id.astype(str))) if len(gal) else False
va=load_byid("variagn_dq90_byid_all.csv"); G["variagn_present"]=G.source_id.isin(set(va.source_id.astype(str))) if len(va) else False
log("DQ90 tiers: AP-AGREE=%d AP-DISAGREE-STAR=%d AP-OTHER=%d AP-MISSING=%d AP-NOT-CHECKED=%d GAL-PRESENT(DQ90)=%d VARIAGN-PRESENT(DQ90)=%d"%(
    int(((G.DQ90)&(G.ap_tier=="AP-AGREE")).sum()),int(((G.DQ90)&(G.ap_tier=="AP-DISAGREE-STAR")).sum()),
    int(((G.DQ90)&(G.ap_tier=="AP-OTHER")).sum()),int(((G.DQ90)&(G.ap_tier=="AP-MISSING")).sum()),
    int(((G.DQ90)&(G.ap_tier=="AP-NOT-CHECKED")).sum()),int((G.DQ90&G.gal_present).sum()),int((G.DQ90&G.variagn_present).sum())))
pmok=(np.isfinite(G.pmra)&np.isfinite(G.pmdec)&np.isfinite(G.pmra_error)&np.isfinite(G.pmdec_error)&(G.pmra_error>0)&(G.pmdec_error>0))
G["D_ZERO"]=np.where(pmok,np.hypot(G.pmra/np.maximum(G.pmra_error,0.05),G.pmdec/np.maximum(G.pmdec_error,0.05)),np.nan)
def pmtier(d,ok):
    if not ok: return "PM-MISSING"
    return "PM-XGAL" if d<3 else "PM-MOVING"
G["pm_tier"]=[pmtier(d,bool(o)) for d,o in zip(G.D_ZERO,pmok)]
poe=np.where(np.isfinite(G.parallax)&np.isfinite(G.parallax_error)&(G.parallax_error>0),G.parallax/G.parallax_error,np.nan)
G["parallax_over_error"]=poe
G["FG"]=(np.isfinite(poe)&(poe>=3)&(G.parallax>0.10))
G["ASTRO_BAD"]=(np.isfinite(G.ruwe)&(G.ruwe>1.4))
log("DQ90 PM: PM-XGAL=%d PM-MOVING=%d PM-MISSING=%d FG=%d ASTRO-BAD=%d"%(
    int(((G.DQ90)&(G.pm_tier=="PM-XGAL")).sum()),int(((G.DQ90)&(G.pm_tier=="PM-MOVING")).sum()),
    int(((G.DQ90)&(G.pm_tier=="PM-MISSING")).sum()),int((G.DQ90&G.FG).sum()),int((G.DQ90&G.ASTRO_BAD).sum())))
# Roman 1007 master + epoch
obj=pd.read_parquet(os.path.join(ROOT,"work/muse_1007orphan/sample_1007.parquet"))
log("Roman sample rows=%d cols=%s"%(len(obj),list(obj.columns)))
mjd0=pd.Timestamp("1858-11-17"); med_mjd=float(np.nanmedian(obj.epoch_mjd.to_numpy(float)))
ts=mjd0+pd.Timedelta(days=med_mjd); jan1=pd.Timestamp(ts.year,1,1); jan1n=pd.Timestamp(ts.year+1,1,1)
EPOCH=float(ts.year+(ts-jan1)/(jan1n-jan1))
log("Roman epoch median epoch_mjd=%.5f -> %.4f (%s)"%(med_mjd,EPOCH,ts.isoformat()))
refmed=float(np.nanmedian(G.ref_epoch)) if G.ref_epoch.notna().any() else 2017.5
ref=G.ref_epoch.fillna(refmed).to_numpy(float); dt=EPOCH-ref
pmra=G.pmra.fillna(0).to_numpy(float); pmdec=G.pmdec.fillna(0).to_numpy(float)
dec0=float(np.median(obj.dec.to_numpy(float))); scale=math.cos(math.radians(dec0))
ra_prop=G.ra.to_numpy(float)+(pmra*dt/1000.0)/3600.0/np.cos(np.radians(G.dec.to_numpy(float)))
dec_prop=G.dec.to_numpy(float)+(pmdec*dt/1000.0)/3600.0
G["ra_prop"]=ra_prop; G["dec_prop"]=dec_prop; G["ref_epoch_used"]=ref
tree=cKDTree(np.c_[obj.ra.to_numpy(float)*scale,obj.dec.to_numpy(float)])
def query(ra_q,dec_q):
    d,idx=tree.query(np.c_[np.asarray(ra_q,float)*scale,np.asarray(dec_q,float)],k=2)
    return d[:,0]*3600,idx[:,0],d[:,1]*3600
sep,idxr,sep2=query(ra_prop,dec_prop)
sep_d,idx_d,_d2=query(ra_prop,dec_prop+60/3600)
sep_r,idx_r,_r2=query(ra_prop+(60/3600)/scale,dec_prop)
G["roman_sep"]=sep; G["roman_sep2"]=sep2; G["matched_1"]=(sep<=1.0); G["matched_03"]=(sep<=0.3)
G["ring_1_2"]=((sep>1.0)&(sep<=2.0))
G["sep_shift_dec60"]=sep_d; G["sep_shift_ra60"]=sep_r
pra=obj.ra.to_numpy(float)[:20]; pdec=obj.dec.to_numpy(float)[:20]+0.3/3600
pset=query(pra,pdec)[0]; pshift=query(pra,pdec+60/3600)[0]
log("PLANTED 0.3as recovered<=1as %d/20 (<=0.3as %d/20); shifted+60as recovered<=1as %d/20"%(
    int((pset<=1).sum()),int((pset<=0.3).sum()),int((pshift<=1).sum())))
def attach(idxarr):
    mr=obj.iloc[idxarr]
    return dict(rid=mr.rid.to_numpy(float),ra=mr.ra.to_numpy(float),dec=mr.dec.to_numpy(float),mag=mr.mag.to_numpy(float),
                sharp=mr.sharp_med.to_numpy(float),nn=mr.nn_arcsec.to_numpy(float),ndet=mr.n_det.to_numpy(float),
                nexp=mr.n_exp.to_numpy(float),nvis=mr.n_visits.to_numpy(float),
                bexp=mr.best_exp.astype(str).to_numpy(),bdet=mr.best_det.to_numpy(float),bx=mr.best_x.to_numpy(float),by=mr.best_y.to_numpy(float))
def point_mask(sep_arr,info):
    return (sep_arr<=1.0)&np.isfinite(info["mag"])&(info["mag"]>=15.0)&(info["sharp"]>=0.3)&(info["sharp"]<=1.3)&(info["nn"]>=2.0)&(info["ndet"]>=3)
info=attach(idxr)
G["roman_rid"]=np.nan; G["roman_ra"]=np.nan; G["roman_dec"]=np.nan; G["m_f146"]=np.nan; G["roman_sharp"]=np.nan
G["roman_nn"]=np.nan; G["roman_n_det"]=np.nan; G["roman_n_exp"]=np.nan; G["roman_n_visits"]=np.nan
G["roman_best_exp"]=""; G["roman_best_det"]=np.nan; G["roman_best_x"]=np.nan; G["roman_best_y"]=np.nan
mi=np.where(sep<=2.0)[0]
if len(mi):
    for col,key in (("roman_rid","rid"),("roman_ra","ra"),("roman_dec","dec"),("m_f146","mag"),("roman_sharp","sharp"),
                    ("roman_nn","nn"),("roman_n_det","ndet"),("roman_n_exp","nexp"),("roman_n_visits","nvis"),
                    ("roman_best_det","bdet"),("roman_best_x","bx"),("roman_best_y","by")):
        G.loc[G.index[mi],col]=info[key][mi]
    G.loc[G.index[mi],"roman_best_exp"]=info["bexp"][mi]
many=np.zeros(len(G),bool); many[mi]=sep2[mi]<=1.0
G["many_to_one_candidate"]=many
G["roman_point"]=point_mask(sep,info)
G["point_shift_dec60"]=point_mask(sep_d,attach(idx_d))
G["point_shift_ra60"]=point_mask(sep_r,attach(idx_r))
def funnel(pointcol,label):
    stages=[("DQ90",G.DQ90),("DQ90+AP-AGREE",G.DQ90&(G.ap_tier=="AP-AGREE")),
            ("+PM-XGAL",G.DQ90&(G.ap_tier=="AP-AGREE")&(G.pm_tier=="PM-XGAL")),
            ("+ROMAN-POINT",G.DQ90&(G.ap_tier=="AP-AGREE")&(G.pm_tier=="PM-XGAL")&G[pointcol])]
    log("FUNNEL %s: %s"%(label,"; ".join("%s=%d"%(nm,int(sel.sum())) for nm,sel in stages)))
funnel("roman_point","real"); funnel("point_shift_dec60","shift_dec60"); funnel("point_shift_ra60","shift_ra60")
log("matched<=1as all-DSC=%d <=0.3as=%d ring1-2=%d many-to-one(2nd<=1as among <=2as)=%d"%(
    int(G.matched_1.sum()),int(G.matched_03.sum()),int(G.ring_1_2.sum()),int(many.sum())))
log("DQ90 matched<=1as=%d <=0.3as=%d ROMAN-POINT(DQ90)=%d"%(int((G.DQ90&G.matched_1).sum()),int((G.DQ90&G.matched_03).sum()),int((G.DQ90&G.roman_point).sum())))
log("Roman sample mag range %.2f-%.2f sharp_med(matched DQ90) median=%s"%(
    float(np.nanmin(obj.mag)),float(np.nanmax(obj.mag)),
    ("%.3f"%float(np.nanmedian(G.loc[G.DQ90&G.matched_1,"roman_sharp"]))) if (G.DQ90&G.matched_1).any() else "NA"))
# dedupe sets (frozen)
def sidset(path,label,col="source_id"):
    try:
        d=pd.read_csv(path,dtype={col:str}); s=set(d[col].astype(str)); log("%s n=%d (%s)"%(label,len(d),os.path.basename(path))); return s,True
    except Exception as e: log("%s NOT CHECKED %r (%s)"%(label,e,os.path.basename(path))); return set(),False
kepagn_unk,kepagn_ok=sidset(os.path.join(ROOT,"work/muse_kepleragn/unknowns_pre_simbad.csv"),"kepleragn unknowns_pre_simbad")
orphan_rids=set(); orphan_ok=False
try:
    od=pd.read_csv(os.path.join(ROOT,"work/muse_1007orphan/unknown_objects.csv")); orphan_rids=set(od.rid.astype(int)); orphan_ok=True
    log("1007orphan unknown_objects rids n=%d"%len(od))
except Exception as e: log("1007orphan dedupe set NOT CHECKED %r"%e)
G["in_kepleragn_unk"]=G.source_id.isin(kepagn_unk)
G["in_orphan_unk"]=G.roman_rid.isin(list(orphan_rids)) if orphan_rids else False
dedupe_ok=bool(kepagn_ok and orphan_ok)
G["dedupe_pass"]=(~G.in_kepleragn_unk)&(~G.in_orphan_unk) if dedupe_ok else False
kepqso_pool,_o1=sidset(os.path.join(ROOT,"work/muse_gaiadr4kepqso/headline_pool_pre.csv"),"gaiadr4kepqso headline_pool_pre (overlap only)")
nss_sids,_o2=sidset(os.path.join(ROOT,"work/muse_1007nss/disposition.csv"),"1007nss disposition (overlap only)")
xp_sids=set()
for pat in ("work/muse_gaiadr41007xp/classified_unique_dedupe.csv","work/muse_gaiadr41007xp/apxp_matched.csv"):
    s,ok=sidset(os.path.join(ROOT,pat),"1007xp table (overlap only)")
    if ok: xp_sids|=s
if not xp_sids: log("1007xp classified tables absent/unreadable :: overlap NOT CHECKED for that list only (logged)")
G["in_kepqso_pool"]=G.source_id.isin(kepqso_pool); G["in_1007nss"]=G.source_id.isin(nss_sids); G["in_1007xp_any"]=G.source_id.isin(xp_sids)
varn=set()
try:
    vd=pd.read_csv(os.path.join(ROOT,"work/muse_1007varnative/results/unknown_objects.csv"))
    if len(vd):
        vt=cKDTree(np.c_[vd.ra_med.to_numpy(float)*scale,vd.dec_med.to_numpy(float)])
        dd,_i=vt.query(np.c_[G.roman_ra.fillna(1e9).to_numpy(float)*scale,G.roman_dec.fillna(1e9).to_numpy(float)])
        varn_pos=(dd*3600<=1.0)&G.matched_1.to_numpy(bool)
        G["in_varnative_unk"]=varn_pos
        log("1007varnative unknown_objects n=%d position-match<=1as among matched=%d"%(len(vd),int(varn_pos.sum())))
    else: G["in_varnative_unk"]=False
except Exception as e:
    log("1007varnative overlap NOT CHECKED %r"%e); G["in_varnative_unk"]=False
G["pool_pre_gate"]=(G.DQ90&(G.ap_tier=="AP-AGREE")&G.roman_point&(G.pm_tier=="PM-XGAL")&(~G.FG)&(~G.ASTRO_BAD)&G.dedupe_pass)
G["pool_pre"]=G.pool_pre_gate
log("pool_pre (all gates excl disposition/Skydex/pixel, dedupe_ok=%s)=%d; gate-but-dedupe-fail=%d"%(
    dedupe_ok,int(G.pool_pre.sum()),
    int((G.DQ90&(G.ap_tier=="AP-AGREE")&G.roman_point&(G.pm_tier=="PM-XGAL")&(~G.FG)&(~G.ASTRO_BAD)).sum()-G.pool_pre.sum())))
log("DQ90 matched overlaps: kepleragn_unk=%d orphan_unk=%d kepqso_pool=%d nss=%d xp_any=%d varnative=%d"%(
    int((G.DQ90&G.matched_1&G.in_kepleragn_unk).sum()),int((G.DQ90&G.matched_1&G.in_orphan_unk).sum()),
    int((G.DQ90&G.matched_1&G.in_kepqso_pool).sum()),int((G.DQ90&G.matched_1&G.in_1007nss).sum()),
    int((G.DQ90&G.matched_1&G.in_1007xp_any).sum()),int((G.DQ90&G.matched_1&G.in_varnative_unk).sum())))
M=G[COLS].copy()
M.to_csv(os.path.join(OUT,"matched_all.csv"),index=False)
cand=M[M.DQ90].copy(); cand.to_csv(os.path.join(OUT,"candidates_dq90.csv"),index=False)
pool=M[M.pool_pre].copy()
pool=pool.sort_values(["classprob_dsc_combmod_quasar","roman_sep","phot_g_mean_mag","source_id"],
                      ascending=[False,True,True,True]).reset_index(drop=True)
pool["pool_rank"]=np.arange(1,len(pool)+1)
pool.to_csv(os.path.join(OUT,"headline_pool_pre.csv"),index=False)
pool.head(60).to_csv(os.path.join(OUT,"headline_top60_for_cones.csv"),index=False)
log("pool_pre rows=%d top60_coned=%d"%(len(pool),min(60,len(pool))))
summ=dict(epoch=EPOCH,epoch_mjd_median=med_mjd,coneunion=int(len(G)),DQ50=int(G.DQ50.sum()),DQ90=int(G.DQ90.sum()),DQ90Z=int(G.DQ90Z.sum()),
          matched1_DQ90=int((G.DQ90&G.matched_1).sum()),roman_point_DQ90=int((G.DQ90&G.roman_point).sum()),
          pool_gate=int(G.pool_pre_gate.sum()),pool_pre=int(G.pool_pre.sum()),dedupe_ok=bool(dedupe_ok),
          funnel_shift_dec60=int((G.DQ90&(G.ap_tier=="AP-AGREE")&(G.pm_tier=="PM-XGAL")&G.point_shift_dec60).sum()),
          funnel_shift_ra60=int((G.DQ90&(G.ap_tier=="AP-AGREE")&(G.pm_tier=="PM-XGAL")&G.point_shift_ra60).sum()))
json.dump(summ,open(os.path.join(OUT,"match_summary.json"),"w"),indent=1)
open(os.path.join(OUT,"02_match.log.txt"),"w").write("\n".join(lines)+"\n")
print("DONE02")
