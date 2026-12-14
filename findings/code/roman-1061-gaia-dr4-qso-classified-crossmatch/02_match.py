import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Match primary DSC qso_candidates cone union to Roman 1061 compactgal master. Frozen RULES.
import math, json, glob, datetime
import pandas as pd, numpy as np
from scipy.spatial import cKDTree
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
RAWQ=os.path.join(ROOT,"work/muse_gaiadr41061qso/raw"); OUT=os.path.join(ROOT,"work/muse_gaiadr41061qso")
EPOCH=2026.82
lines=[]
def log(m): lines.append(str(m)); print(m,flush=True)
def sep_as(ra1,dec1,ra2,dec2):
    return np.hypot((np.asarray(ra1,float)-np.asarray(ra2,float))*3600*np.cos(np.radians((np.asarray(dec1,float)+np.asarray(dec2,float))/2)),
                    (np.asarray(dec1,float)-np.asarray(dec2,float))*3600)
log("runtime %s UTC"%(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")))
# unit sanity (kepleragn recipe)
try:
    A=pd.read_csv(os.path.join(ROOT,"work/muse_linesynth/joint_catalog.csv")); a1=A.set_index("cid")
    sp=float(sep_as(float(a1.loc["pfac_004661","ra"]),float(a1.loc["pfac_004661","dec"]),
                    float(a1.loc["pfac_001139","ra"]),float(a1.loc["pfac_001139","dec"])))
    log("unit sanity known pair sep=%.1f arcsec (expect ~788)"%sp)
except Exception as e:
    log("unit sanity NOT CHECKED %r"%e)
G=pd.read_csv(os.path.join(RAWQ,"qso_tileunion.csv"),dtype={"source_id":str}) if os.path.exists(os.path.join(RAWQ,"qso_tileunion.csv")) else pd.DataFrame()
log("qso_candidates tileunion unique n=%d"%len(G))
COLS=["source_id","ra","dec","ra_prop","dec_prop","ref_epoch_used","cone_sep_deg","classprob_dsc_combmod_quasar","classprob_dsc_combmod_galaxy",
      "classlabel_dsc_joint","redshift_qsoc","redshift_qsoc_prob","vari_agn_membership_score","qso_variability","non_qso_variability",
      "ap_probQ","ap_probG","ap_probStar","ap_label","ap_tier","gal_present","variagn_present","DQ50","DQ90","DQ90Z",
      "pmra","pmdec","pmra_error","pmdec_error","D_ZERO","pm_tier","parallax","parallax_over_error","FG","ruwe","ASTRO_BAD",
      "phot_g_mean_mag","bp_rp","roman_ra","roman_dec","roman_sep","roman_sep2","matched_1","matched_03","ring_1_2",
      "sep_shift_dec60","sep_shift_ra60","m158","m062","m213","c062_158","c158_213","snr158","fwhm_f158","ext_f158","growth158",
      "many_to_one_candidate","roman_point","in_spec_headline","in_spec_any","in_1061xp","in_qsolmc_unk","pool_pre_gate","pool_pre"]
if len(G)==0:
    log("EMPTY tileunion (Gaia TAP NOT CHECKED path): writing empty tables, no counts claimed")
    E=pd.DataFrame(columns=COLS)
    for fn in ("matched_all.csv","candidates_dq90.csv","headline_pool_pre.csv","headline_top60_for_cones.csv"):
        E.to_csv(os.path.join(OUT,fn),index=False)
    json.dump(dict(epoch=EPOCH,tileunion=0,DQ50=0,DQ90=0,DQ90Z=0,matched1_DQ90=0,roman_point_DQ90=0,pool_gate=0,pool_pre=0,not_checked="Gaia TAP unavailable (ESA+AIP) or canary failed"),
              open(os.path.join(OUT,"match_summary.json"),"w"),indent=1)
    open(os.path.join(OUT,"02_match.log.txt"),"w").write("\n".join(lines)+"\n")
    print("DONE02 (NOT CHECKED path)"); raise SystemExit(0)
numcols=["ra","dec","ref_epoch","pmra","pmdec","pmra_error","pmdec_error","parallax","parallax_error",
         "phot_g_mean_mag","phot_bp_mean_mag","phot_rp_mean_mag","bp_rp","ruwe",
         "classprob_dsc_combmod_quasar","classprob_dsc_combmod_galaxy","redshift_qsoc","redshift_qsoc_prob",
         "vari_agn_membership_score","qso_variability","non_qso_variability","fractional_variability_g"]
for c in numcols:
    if c in G: G[c]=pd.to_numeric(G[c],errors="coerce")
# cone separation (frozen centre, haversine)
r1,d1=np.radians(52.67917),np.radians(-52.53056); r2,d2=np.radians(G.ra.values),np.radians(G.dec.values)
_a=np.sin((d2-d1)/2)**2+np.cos(d1)*np.cos(d2)*np.sin((r2-r1)/2)**2
G["cone_sep_deg"]=np.degrees(2*np.arcsin(np.sqrt(np.clip(_a,0,1))))
G["DQ50"]=(G.classprob_dsc_combmod_quasar>=0.5)&(G.classprob_dsc_combmod_quasar>G.classprob_dsc_combmod_galaxy)
G["DQ90"]=(G.classprob_dsc_combmod_quasar>=0.9)&(G.classprob_dsc_combmod_quasar>G.classprob_dsc_combmod_galaxy)
G["DQ90Z"]=G.DQ90&np.isfinite(G.redshift_qsoc)&(G.redshift_qsoc_prob>=0.5)
log("DQ50=%d DQ90=%d DQ90Z=%d DQ90-NOZ=%d cone<=1.3=%d/%d"%(int(G.DQ50.sum()),int(G.DQ90.sum()),int(G.DQ90Z.sum()),int((G.DQ90&~G.DQ90Z).sum()),int((G.cone_sep_deg<=1.3).sum()),len(G)))
def load_byid(fn):
    p=os.path.join(RAWQ,fn)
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
# PM / parallax tiers (frozen, zero-motion reference)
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
# Roman 1061 compactgal master + frozen sample (finite m158, snr158>=5, 1as dedupe highest snr)
RCOLS=["ra","dec","f2_f062","e2_f062","f2_f158","e2_f158","f4_f158","f2_f213","e2_f213","fwhm_f158","ext_f158"]
obj=pd.read_parquet(os.path.join(ROOT,"work/muse_compactgal/master/1061_0.parquet"),columns=RCOLS)
log("Roman master rows=%d epoch=%.2f"%(len(obj),EPOCH))
def mag(f):
    f=np.asarray(f,float); return np.where(f>0,31.4-2.5*np.log10(np.where(f>0,f,np.nan)),np.nan)
obj["m158"]=mag(obj.f2_f158.values); obj["m062"]=mag(obj.f2_f062.values); obj["m213"]=mag(obj.f2_f213.values)
obj["snr158"]=obj.f2_f158.values/np.where(obj.e2_f158.values==0,np.nan,obj.e2_f158.values)
obj["c062_158"]=obj.m062-obj.m158; obj["c158_213"]=obj.m158-obj.m213
obj["growth158"]=obj.f4_f158.values/np.where(obj.f2_f158.values==0,np.nan,obj.f2_f158.values)
s=obj[np.isfinite(obj.m158.values)&(obj.snr158.values>=5)].copy()
log("Roman sample finite-m158 snr>=5 rows=%d (pre-dedupe)"%len(s))
# greedy 1as dedupe, highest snr158 first (grid-bucket mechanics)
s=s.sort_values("snr158",ascending=False).reset_index(drop=True)
_scale=math.cos(math.radians(float(np.median(s.dec.values))))
_x=s.ra.values*_scale*3600.0; _y=s.dec.values*3600.0; _cell=1.0
_gx=np.floor(_x/_cell).astype(int); _gy=np.floor(_y/_cell).astype(int)
_buckets={}; _keep=[]
for i in range(len(s)):
    gx,gy=int(_gx[i]),int(_gy[i]); ok=True
    for dx in (-1,0,1):
        for dy in (-1,0,1):
            for j in _buckets.get((gx+dx,gy+dy),()):
                if (_x[j]-_x[i])**2+(_y[j]-_y[i])**2 < _cell*_cell:
                    ok=False; break
            if not ok: break
        if not ok: break
    if ok:
        _keep.append(i); _buckets.setdefault((gx,gy),[]).append(i)
obj=s.iloc[sorted(_keep)].copy().reset_index(drop=True)
log("Roman sample after 1as dedupe rows=%d"%len(obj))
# propagate Gaia ref_epoch -> EPOCH when finite PM
refmed=float(np.nanmedian(G.ref_epoch)) if G.ref_epoch.notna().any() else 2017.5
ref=G.ref_epoch.fillna(refmed).to_numpy(float); dt=EPOCH-ref
pmra=G.pmra.fillna(0).to_numpy(float); pmdec=G.pmdec.fillna(0).to_numpy(float)
dec0=float(np.median(G.dec.to_numpy(float))); scale=math.cos(math.radians(dec0))
ra_prop=G.ra.to_numpy(float)+(pmra*dt/1000.0)/3600.0/np.cos(np.radians(G.dec.to_numpy(float)))
dec_prop=G.dec.to_numpy(float)+(pmdec*dt/1000.0)/3600.0
G["ra_prop"]=ra_prop; G["dec_prop"]=dec_prop; G["ref_epoch_used"]=ref
tree=cKDTree(np.c_[obj.ra.to_numpy(float)*scale,obj.dec.to_numpy(float)])
def query(ra_q,dec_q):
    d,idx=tree.query(np.c_[np.asarray(ra_q,float)*scale,np.asarray(dec_q,float)],k=2)
    return d[:,0]*3600,idx[:,0],d[:,1]*3600
sep,idxr,sep2=query(ra_prop,dec_prop)
sep_d=query(ra_prop,dec_prop+60/3600)[0]
sep_r=query(ra_prop+(60/3600)/scale,dec_prop)[0]
G["roman_sep"]=sep; G["roman_sep2"]=sep2; G["matched_1"]=(sep<=1.0); G["matched_03"]=(sep<=0.3)
G["ring_1_2"]=((sep>1.0)&(sep<=2.0))
G["sep_shift_dec60"]=sep_d; G["sep_shift_ra60"]=sep_r
# planted: 20 Roman sample positions offset 0.3as (dedupe >=1as apart makes self the nearest)
pra=obj.ra.to_numpy(float)[:20]; pdec=obj.dec.to_numpy(float)[:20]+0.3/3600
pset=query(pra,pdec)[0]; pshift=query(pra,pdec+60/3600)[0]
log("PLANTED 0.3as recovered<=1as %d/20 (<=0.3as %d/20); shifted+60as recovered<=1as %d/20"%(
    int((pset<=1).sum()),int((pset<=0.3).sum()),int((pshift<=1).sum())))
for c in ["roman_ra","roman_dec","m158","m062","m213","c062_158","c158_213","snr158","fwhm_f158","ext_f158","growth158"]:
    G["rc_"+c]=np.nan
mi=np.where(sep<=2.0)[0]
if len(mi):
    mr=obj.iloc[idxr[mi]]
    G.loc[G.index[mi],"rc_roman_ra"]=mr.ra.to_numpy(float); G.loc[G.index[mi],"rc_roman_dec"]=mr.dec.to_numpy(float)
    G.loc[G.index[mi],"rc_m158"]=mr.m158.to_numpy(float); G.loc[G.index[mi],"rc_m062"]=mr.m062.to_numpy(float)
    G.loc[G.index[mi],"rc_m213"]=mr.m213.to_numpy(float); G.loc[G.index[mi],"rc_c062_158"]=mr.c062_158.to_numpy(float)
    G.loc[G.index[mi],"rc_c158_213"]=mr.c158_213.to_numpy(float); G.loc[G.index[mi],"rc_snr158"]=mr.snr158.to_numpy(float)
    G.loc[G.index[mi],"rc_fwhm_f158"]=mr.fwhm_f158.to_numpy(float); G.loc[G.index[mi],"rc_ext_f158"]=mr.ext_f158.to_numpy(float)
    G.loc[G.index[mi],"rc_growth158"]=mr.growth158.to_numpy(float)
G=G.rename(columns={"rc_roman_ra":"roman_ra","rc_roman_dec":"roman_dec","rc_m158":"m158","rc_m062":"m062","rc_m213":"m213",
                    "rc_c062_158":"c062_158","rc_c158_213":"c158_213","rc_snr158":"snr158","rc_fwhm_f158":"fwhm_f158",
                    "rc_ext_f158":"ext_f158","rc_growth158":"growth158"})
many=np.zeros(len(G),bool); many[mi]=sep2[mi]<=1.0
G["many_to_one_candidate"]=many
G["roman_point"]=(G.matched_1&(G.ext_f158.values==0)&(G.fwhm_f158.values<=0.6)&np.isfinite(G.m158)&(G.snr158.values>=10))
def funnel(sepcol,label):
    m1=G[sepcol]<=1.0
    stages=[("DQ90",G.DQ90),("DQ90+AP-AGREE",G.DQ90&(G.ap_tier=="AP-AGREE")),
            ("+PM-XGAL",G.DQ90&(G.ap_tier=="AP-AGREE")&(G.pm_tier=="PM-XGAL"))]
    out=["%s matched<=1as=%d"%(nm,int((sel&m1).sum())) for nm,sel in stages]
    if label=="real": out.append("+ROMAN-POINT=%d"%int((G.DQ90&(G.ap_tier=="AP-AGREE")&(G.pm_tier=="PM-XGAL")&G.roman_point).sum()))
    log("FUNNEL %s: %s"%(label,"; ".join(out)))
funnel("roman_sep","real"); funnel("sep_shift_dec60","shift_dec60"); funnel("sep_shift_ra60","shift_ra60")
log("matched<=1as all-DSC=%d <=0.3as=%d ring1-2=%d many-to-one(2nd<=1as among <=2as)=%d"%(
    int(G.matched_1.sum()),int(G.matched_03.sum()),int(G.ring_1_2.sum()),int(many.sum())))
log("DQ90 matched<=1as=%d <=0.3as=%d ROMAN-POINT(DQ90)=%d"%(int((G.DQ90&G.matched_1).sum()),int((G.DQ90&G.matched_03).sum()),int((G.DQ90&G.roman_point).sum())))
# prior-selection dedupe sets (runtime scan, frozen)
def ids_from(patterns,dirrel):
    ids=set(); files=[]
    for pat in patterns:
        for p in sorted(glob.glob(os.path.join(ROOT,dirrel,pat))):
            try:
                d=pd.read_csv(p,dtype={"source_id":str},usecols=lambda c: c=="source_id")
                if "source_id" in d: ids.update(d.source_id.astype(str)); files.append(os.path.basename(p)+":%d"%len(d))
            except Exception as e:
                log("dedupe scan NOT CHECKED %s %r"%(os.path.basename(p),e))
    return ids,files
spec_head,_f1=ids_from(["*headline*.csv","*unknown*.csv","known_verdicts.csv"],"work/muse_gaiadr41061spec")
spec_any,_f2=ids_from(["*.csv"],"work/muse_gaiadr41061spec")
xp_any,_f3=ids_from(["*.csv"],"work/muse_gaiadr41061xp")
qsol_unk=set()
try:
    _q=pd.read_csv(os.path.join(ROOT,"work/muse_gaiadr4qsolmc/unknowns_final.csv"),dtype={"source_id":str})
    qsol_unk=set(_q.source_id.astype(str))
except Exception: pass
log("dedupe runtime scan: spec_headline_files=%s ids=%d spec_any ids=%d xp_any ids=%d qsolmc_unk ids=%d"%(_f1,len(spec_head),len(spec_any),len(xp_any),len(qsol_unk)))
if not _f1: log("SPEC-HEADLINE gate: no spec headline/unknown table on disk at runtime (concurrent sibling); rows carry runtime timestamp, coordinator MUST re-scan final spec tables before any PR")
G["in_spec_headline"]=G.source_id.isin(spec_head)
G["in_spec_any"]=G.source_id.isin(spec_any)
G["in_1061xp"]=G.source_id.isin(xp_any)
G["in_qsolmc_unk"]=G.source_id.isin(qsol_unk)
G["pool_pre_gate"]=(G.DQ90&(G.ap_tier=="AP-AGREE")&G.roman_point&(G.pm_tier=="PM-XGAL")&(~G.FG)&(~G.ASTRO_BAD)&(~G.in_spec_headline))
G["pool_pre"]=G.pool_pre_gate
log("pool_pre (all gates excl disposition/Skydex incl spec-headline guard)=%d (pre-guard=%d)"%(
    int(G.pool_pre.sum()),int((G.DQ90&(G.ap_tier=="AP-AGREE")&G.roman_point&(G.pm_tier=="PM-XGAL")&(~G.FG)&(~G.ASTRO_BAD)).sum())))
log("DQ90 matched overlaps: spec_any=%d spec_headline=%d 1061xp=%d qsolmc_unk=%d"%(
    int((G.DQ90&G.matched_1&G.in_spec_any).sum()),int((G.DQ90&G.matched_1&G.in_spec_headline).sum()),
    int((G.DQ90&G.matched_1&G.in_1061xp).sum()),int((G.DQ90&G.matched_1&G.in_qsolmc_unk).sum())))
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
summ=dict(epoch=EPOCH,tileunion=int(len(G)),DQ50=int(G.DQ50.sum()),DQ90=int(G.DQ90.sum()),DQ90Z=int(G.DQ90Z.sum()),
          matched1_DQ90=int((G.DQ90&G.matched_1).sum()),roman_point_DQ90=int((G.DQ90&G.roman_point).sum()),
          pool_gate=int(G.pool_pre_gate.sum()),pool_pre=int(G.pool_pre.sum()),
          spec_headline_on_disk=len(_f1)>0, spec_headline_ids=len(spec_head))
json.dump(summ,open(os.path.join(OUT,"match_summary.json"),"w"),indent=1)
open(os.path.join(OUT,"02_match.log.txt"),"w").write("\n".join(lines)+"\n")
print("DONE02")
