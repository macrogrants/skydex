import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Match primary DSC qso_candidates tile union to Roman 1087 S1 master. Frozen RULES.
import math, json
import pandas as pd, numpy as np
from scipy.spatial import cKDTree
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
RAW=os.path.join(ROOT,"work/muse_gaiadr4kepqso/raw"); OUT=os.path.join(ROOT,"work/muse_gaiadr4kepqso")
lines=[]
def log(m): lines.append(str(m)); print(m,flush=True)
def sep_as(ra1,dec1,ra2,dec2):
    return np.hypot((np.asarray(ra1,float)-np.asarray(ra2,float))*3600*np.cos(np.radians((np.asarray(dec1,float)+np.asarray(dec2,float))/2)),
                    (np.asarray(dec1,float)-np.asarray(dec2,float))*3600)
# unit sanity (kepleragn recipe)
try:
    A=pd.read_csv(os.path.join(ROOT,"work/muse_linesynth/joint_catalog.csv")); a1=A.set_index("cid")
    sp=float(sep_as(float(a1.loc["pfac_004661","ra"]),float(a1.loc["pfac_004661","dec"]),
                    float(a1.loc["pfac_001139","ra"]),float(a1.loc["pfac_001139","dec"])))
    log("unit sanity known pair sep=%.1f arcsec (expect ~788)"%sp)
except Exception as e:
    log("unit sanity NOT CHECKED %r"%e)
G=pd.read_csv(os.path.join(RAW,"qso_tileunion.csv"),dtype={"source_id":str})
log("qso_candidates tileunion unique n=%d"%len(G))
if len(G)==0:
    log("EMPTY tileunion (ESA TAP NOT CHECKED path, Amendment A2): writing empty tables, no counts claimed")
    cols=["source_id","ra","dec","ra_prop","dec_prop","ref_epoch_used","classprob_dsc_combmod_quasar","classprob_dsc_combmod_galaxy",
          "classlabel_dsc_joint","redshift_qsoc","redshift_qsoc_prob","vari_agn_membership_score","qso_variability","non_qso_variability",
          "ap_probQ","ap_probG","ap_probStar","ap_label","ap_tier","gal_present","variagn_present","DQ50","DQ90","DQ90Z",
          "pmra","pmdec","pmra_error","pmdec_error","D_ZERO","pm_tier","parallax","parallax_over_error","FG","ruwe","ASTRO_BAD",
          "phot_g_mean_mag","bp_rp","roman_idx","roman_ra","roman_dec","roman_sep","roman_sep2","matched_1","matched_03","ring_1_2",
          "sep_shift_dec60","sep_shift_ra60","m_f146","roman_snr","roman_sharp","roman_ext","roman_n_exp","roman_n_good","roman_ndate",
          "many_to_one_candidate","roman_point","in_kepleragn_unk","in_kepvar4","pool_pre_gate","pool_pre"]
    E=pd.DataFrame(columns=cols)
    E.to_csv(os.path.join(OUT,"matched_all.csv"),index=False); E.to_csv(os.path.join(OUT,"candidates_dq90.csv"),index=False)
    E.to_csv(os.path.join(OUT,"headline_pool_pre.csv"),index=False); E.to_csv(os.path.join(OUT,"headline_top60_for_cones.csv"),index=False)
    json.dump(dict(epoch=None,tileunion=0,DQ50=0,DQ90=0,DQ90Z=0,matched1_DQ90=0,roman_point_DQ90=0,pool_gate=0,pool_pre=0,kepagn_dedupe_ok=False,not_checked="ESA TAP unavailable"),
              open(os.path.join(OUT,"match_summary.json"),"w"),indent=1)
    open(os.path.join(OUT,"02_match.log.txt"),"w").write("\n".join(lines)+"\n")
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
# supporting merges (DQ90 by-id; AP tier computed for all rows, AP-MISSING outside DQ90 union)
def load_byid(fn):
    p=os.path.join(RAW,fn)
    if os.path.exists(p):
        d=pd.read_csv(p,dtype={"source_id":str}); log("%s n=%d"%(fn,len(d))); return d
    log("%s ABSENT :: NOT CHECKED"%fn); return pd.DataFrame(columns=["source_id"])
ap=load_byid("apclass_dq90_byid_all.csv")
ap_ok=len(ap)>0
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
# PM / parallax tiers (frozen)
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
# Roman S1 master + epoch
obj=pd.read_parquet(os.path.join(ROOT,"work/pm/kepler1087/obj.parquet"),
                    columns=["idx","rra","rdec","mag","n_exp","n_good","sharp","ext","ndate","snr","tR"])
sub=obj[obj.n_good>0]; EPOCH=float(np.median(sub.tR.to_numpy(float)))
log("S1 Roman epoch median tR=%.4f n_good>0 rows=%d obj rows=%d"%(EPOCH,len(sub),len(obj)))
refmed=float(np.nanmedian(G.ref_epoch)) if G.ref_epoch.notna().any() else 2017.5
ref=G.ref_epoch.fillna(refmed).to_numpy(float); dt=EPOCH-ref
pmra=G.pmra.fillna(0).to_numpy(float); pmdec=G.pmdec.fillna(0).to_numpy(float)
dec0=float(np.median(G.dec.to_numpy(float))); scale=math.cos(math.radians(dec0))
ra_prop=G.ra.to_numpy(float)+(pmra*dt/1000.0)/3600.0/np.cos(np.radians(G.dec.to_numpy(float)))
dec_prop=G.dec.to_numpy(float)+(pmdec*dt/1000.0)/3600.0
G["ra_prop"]=ra_prop; G["dec_prop"]=dec_prop; G["ref_epoch_used"]=ref
tree=cKDTree(np.c_[obj.rra.to_numpy(float)*scale,obj.rdec.to_numpy(float)])
def query(ra_q,dec_q):
    d,idx=tree.query(np.c_[np.asarray(ra_q,float)*scale,np.asarray(dec_q,float)],k=2)
    return d[:,0]*3600,idx[:,0],d[:,1]*3600
sep,idxr,sep2=query(ra_prop,dec_prop)
sep_d=query(ra_prop,dec_prop+60/3600)[0]
sep_r=query(ra_prop+(60/3600)/scale,dec_prop)[0]
G["roman_sep"]=sep; G["roman_sep2"]=sep2; G["matched_1"]=(sep<=1.0); G["matched_03"]=(sep<=0.3)
G["ring_1_2"]=((sep>1.0)&(sep<=2.0))
G["sep_shift_dec60"]=sep_d; G["sep_shift_ra60"]=sep_r
# planted
pra=obj.rra.to_numpy(float)[:20]; pdec=obj.rdec.to_numpy(float)[:20]+0.3/3600
pset=query(pra,pdec)[0]; pshift=query(pra,pdec+60/3600)[0]
log("PLANTED 0.3as recovered<=1as %d/20 (<=0.3as %d/20); shifted+60as recovered<=1as %d/20"%(
    int((pset<=1).sum()),int((pset<=0.3).sum()),int((pshift<=1).sum())))
# roman photometric fields for matched
G["roman_idx"]=np.nan; G["roman_ra"]=np.nan; G["roman_dec"]=np.nan; G["m_f146"]=np.nan
G["roman_snr"]=np.nan; G["roman_sharp"]=np.nan; G["roman_ext"]=np.nan
G["roman_n_exp"]=np.nan; G["roman_n_good"]=np.nan; G["roman_ndate"]=np.nan
mi=np.where(sep<=2.0)[0]
if len(mi):
    mr=obj.iloc[idxr[mi]]
    G.loc[G.index[mi],"roman_idx"]=mr.idx.to_numpy(float); G.loc[G.index[mi],"roman_ra"]=mr.rra.to_numpy(float)
    G.loc[G.index[mi],"roman_dec"]=mr.rdec.to_numpy(float); G.loc[G.index[mi],"m_f146"]=mr.mag.to_numpy(float)
    G.loc[G.index[mi],"roman_snr"]=mr.snr.to_numpy(float); G.loc[G.index[mi],"roman_sharp"]=mr.sharp.to_numpy(float)
    G.loc[G.index[mi],"roman_ext"]=mr.ext.to_numpy(bool); G.loc[G.index[mi],"roman_n_exp"]=mr.n_exp.to_numpy(float)
    G.loc[G.index[mi],"roman_n_good"]=mr.n_good.to_numpy(float); G.loc[G.index[mi],"roman_ndate"]=mr.ndate.to_numpy(float)
many=np.zeros(len(G),bool); many[mi]=sep2[mi]<=1.0
G["many_to_one_candidate"]=many
G["roman_point"]=(G.matched_1&(G.roman_ext==False)&np.isfinite(G.m_f146)&(G.roman_snr>=10))
def funnel(sepcol,label):
    m1=G[sepcol]<=1.0
    rp=m1&(G.roman_ext==False)&np.isfinite(G.m_f146)&(G.roman_snr>=10) if label=="real" else m1
    # for shifted controls ext/snr of the shifted nearest row are not carried; use matched<=1as funnel only for controls (stated)
    stages=[("DQ90",G.DQ90),("DQ90+AP-AGREE",G.DQ90&(G.ap_tier=="AP-AGREE")),
            ("+PM-XGAL",G.DQ90&(G.ap_tier=="AP-AGREE")&(G.pm_tier=="PM-XGAL"))]
    out=[]
    for nm,sel in stages: out.append("%s matched<=1as=%d"%(nm,int((sel&m1).sum())))
    if label=="real": out.append("+ROMAN-POINT=%d"%int((G.DQ90&(G.ap_tier=="AP-AGREE")&(G.pm_tier=="PM-XGAL")&G.roman_point).sum()))
    log("FUNNEL %s: %s"%(label,"; ".join(out)))
funnel("roman_sep","real"); funnel("sep_shift_dec60","shift_dec60"); funnel("sep_shift_ra60","shift_ra60")
log("matched<=1as all-DSC=%d <=0.3as=%d ring1-2=%d many-to-one(2nd<=1as among <=2as)=%d"%(
    int(G.matched_1.sum()),int(G.matched_03.sum()),int(G.ring_1_2.sum()),int(many.sum())))
log("DQ90 matched<=1as=%d <=0.3as=%d ROMAN-POINT(DQ90)=%d"%(int((G.DQ90&G.matched_1).sum()),int((G.DQ90&G.matched_03).sum()),int((G.DQ90&G.roman_point).sum())))
# dedupe sets
kepagn_unk=set(); kepagn_ok=False
try:
    ku=pd.read_csv(os.path.join(ROOT,"work/muse_kepleragn/unknowns_pre_simbad.csv"),dtype={"source_id":str})
    kepagn_unk=set(ku.source_id.astype(str)); kepagn_ok=True
    log("kepleragn unknowns_pre_simbad n=%d (dedupe gate set)"%len(ku))
except Exception as e: log("kepleragn dedupe set NOT CHECKED %r"%e)
kepvar4=set()
try:
    kd=pd.read_csv(os.path.join(ROOT,"work/muse_kepvar4/results/disposition.csv"),dtype={"source_id":str},usecols=["source_id"])
    kepvar4=set(kd.source_id.astype(str)); log("kepvar4 disposition ids n=%d"%len(kd))
except Exception as e: log("kepvar4 overlap NOT CHECKED %r"%e)
G["in_kepleragn_unk"]=G.source_id.isin(kepagn_unk)
G["in_kepvar4"]=G.source_id.isin(kepvar4)
G["pool_pre_gate"]=(G.DQ90&(G.ap_tier=="AP-AGREE")&G.roman_point&(G.pm_tier=="PM-XGAL")&(~G.FG)&(~G.ASTRO_BAD))
G["pool_pre"]=G.pool_pre_gate&(~G.in_kepleragn_unk) if kepagn_ok else False
log("pool_pre (all gates excl disposition/Skydex, incl kepleragn-unk)=%d; excl kepleragn-unk=%d; overlap in kepleragn-unk within gate=%d"%(
    int(G.pool_pre_gate.sum()),int(G.pool_pre.sum()),int((G.pool_pre_gate&G.in_kepleragn_unk).sum())))
log("DQ90 matched in_kepvar4=%d in_kepleragn_unk=%d"%(int((G.DQ90&G.matched_1&G.in_kepvar4).sum()),int((G.DQ90&G.matched_1&G.in_kepleragn_unk).sum())))
cols=["source_id","ra","dec","ra_prop","dec_prop","ref_epoch_used","classprob_dsc_combmod_quasar","classprob_dsc_combmod_galaxy",
      "classlabel_dsc_joint","redshift_qsoc","redshift_qsoc_prob","vari_agn_membership_score","qso_variability","non_qso_variability",
      "ap_probQ","ap_probG","ap_probStar","ap_label","ap_tier","gal_present","variagn_present","DQ50","DQ90","DQ90Z",
      "pmra","pmdec","pmra_error","pmdec_error","D_ZERO","pm_tier","parallax","parallax_over_error","FG","ruwe","ASTRO_BAD",
      "phot_g_mean_mag","bp_rp","roman_idx","roman_ra","roman_dec","roman_sep","roman_sep2","matched_1","matched_03","ring_1_2",
      "sep_shift_dec60","sep_shift_ra60","m_f146","roman_snr","roman_sharp","roman_ext","roman_n_exp","roman_n_good","roman_ndate",
      "many_to_one_candidate","roman_point","in_kepleragn_unk","in_kepvar4","pool_pre_gate","pool_pre"]
M=G[cols].copy()
M.to_csv(os.path.join(OUT,"matched_all.csv"),index=False)
cand=M[M.DQ90].copy(); cand.to_csv(os.path.join(OUT,"candidates_dq90.csv"),index=False)
pool=M[M.pool_pre].copy()
pool=pool.sort_values(["classprob_dsc_combmod_quasar","roman_sep","phot_g_mean_mag","source_id"],
                      ascending=[False,True,True,True]).reset_index(drop=True)
pool["pool_rank"]=np.arange(1,len(pool)+1)
pool.to_csv(os.path.join(OUT,"headline_pool_pre.csv"),index=False)
pool.head(60).to_csv(os.path.join(OUT,"headline_top60_for_cones.csv"),index=False)
log("pool_pre rows=%d top60_coned=%d"%(len(pool),min(60,len(pool))))
summ=dict(epoch=EPOCH,tileunion=int(len(G)),DQ50=int(G.DQ50.sum()),DQ90=int(G.DQ90.sum()),DQ90Z=int(G.DQ90Z.sum()),
          matched1_DQ90=int((G.DQ90&G.matched_1).sum()),roman_point_DQ90=int((G.DQ90&G.roman_point).sum()),
          pool_gate=int(G.pool_pre_gate.sum()),pool_pre=int(G.pool_pre.sum()),kepagn_dedupe_ok=bool(kepagn_ok))
json.dump(summ,open(os.path.join(OUT,"match_summary.json"),"w"),indent=1)
open(os.path.join(OUT,"02_match.log.txt"),"w").write("\n".join(lines)+"\n")
print("DONE02")
