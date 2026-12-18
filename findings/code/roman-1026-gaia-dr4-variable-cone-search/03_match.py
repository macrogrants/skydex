import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Propagation, planted matcher test, footprint hull, 0.3as matching, gates N1-N3,
# shifted controls. Frozen RULES 2026-12-14T09:30Z. Planted test runs BEFORE gates.
import json, sys
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
from matplotlib.path import Path
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr41026var"); RAW=os.path.join(W,"raw"); RES=os.path.join(W,"results")
os.makedirs(RES,exist_ok=True)
RA0,DEC0=282.25,38.33334; COSD=np.cos(np.radians(DEC0)); EPOCH=2026.811
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
def proj(ra,dec):
    return ((np.asarray(ra,float)-RA0)*COSD*3600.0,(np.asarray(dec,float)-DEC0)*3600.0)
# --- Roman catalogue (read-only sibling cache) ---
cat=pd.read_parquet(os.path.join(ROOT,"work/muse_1026brightflux/results/catalogue_1026.parquet"))
cat["snr"]=pd.to_numeric(cat.psf_flux,errors="coerce")/pd.to_numeric(cat.psf_flux_err,errors="coerce")
cat["mag_f146"]=31.4-2.5*np.log10(pd.to_numeric(cat.psf_flux,errors="coerce").where(lambda s:s>0))
rx,ry=proj(cat.ra_psf.values,cat.dec_psf.values)
cat["px"]=rx; cat["py"]=ry
valid=np.isfinite(rx)&np.isfinite(ry)
tree_all=cKDTree(np.column_stack([rx[valid],ry[valid]]))
idx_all=np.where(valid)[0]
tree_snr5=cKDTree(np.column_stack([rx[valid&(cat.snr.values>=5)],ry[valid&(cat.snr.values>=5)]]))
p("roman rows=%d valid=%.0f S/N>=5 in tree=%d tree_all=%d"%(len(cat),valid.sum(),len(tree_snr5.data),len(tree_all.data)))
hull=np.load(os.path.join(W,"footprint_hull_proj.npy")); hpath=Path(hull)
def in_hull(x,y):
    return hpath.contains_points(np.column_stack([np.asarray(x,float),np.asarray(y,float)]),radius=1e-9)
def nearest(tree,idx,x,y):
    d,j=tree.query(np.column_stack([x,y]),k=1)
    return d, idx[j]
def pointlike_mask(rows):
    return ((rows.snr.values>=10)&(pd.to_numeric(rows.sharpness,errors="coerce").between(0.3,1.3).values)&(~rows.is_extended.fillna(False).values))
# --- PLANTED TEST (same matcher) ---
rng=np.random.default_rng(1026)
cand_idx=np.where(valid&pointlike_mask(cat))[0]
plant_idx=rng.choice(cand_idx,size=200,replace=False)
px_,py_=rx[plant_idx],ry[plant_idx]
d,j=tree_all.query(np.column_stack([px_,py_]),k=1)
rec=int((d<=0.3).sum()); exact=int((idx_all[j]==plant_idx).sum())
p("PLANTED-A at roman rows: recovered<=0.3as %d/200 exact-row %d/200"%(rec,exact))
if rec<190:
    p("PLANTED GATE FAILED (<95%) abort"); open(os.path.join(W,"03_match.log.txt"),"w").write(chr(10).join(L)+chr(10)); sys.exit(2)
rand_ra=rng.uniform(cat.ra_psf.min(),cat.ra_psf.max(),200); rand_dec=rng.uniform(cat.dec_psf.min(),cat.dec_psf.max(),200)
qx,qy=proj(rand_ra,rand_dec); dq,_=tree_all.query(np.column_stack([qx,qy]),k=1)
p("PLANTED-B random bbox positions: within0.3as=%d/200 within1as=%d/200 (chance diagnostic)"%(int((dq<=0.3).sum()),int((dq<=1.0).sum())))
# --- Load DR4 cone caches ---
status=json.load(open(os.path.join(RAW,"tap_status.json")))
def load(name):
    f=os.path.join(RAW,name+".csv")
    return pd.read_csv(f) if os.path.exists(f) else pd.DataFrame()
specs=["rrlyrae","cepheid","eclipsing_binary","short_timescale","long_period_variable","rotation_modulation"]
tabs={}; base=None
for sp in specs:
    df=load("dr4_vari_"+sp); tabs[sp]=df
    p("table dr4_vari_%s fetched=%d status=%s"%(sp,len(df),status.get("dr4_vari_"+sp,{})))
summ=load("dr4_vari_summary"); p("vari_summary fetched=%d status=%s"%(len(summ),status.get("dr4_vari_summary",{})))
clf=load("dr4_classifier"); p("classifier merged=%d"%len(clf))
ids=set()
for sp,df in tabs.items():
    if len(df): ids|=set(pd.to_numeric(df.source_id,errors="coerce").dropna().astype("int64").tolist())
p("union specific-table cone sources=%d summary cone=%d"%(len(ids),len(summ)))
# base astrometry: first occurrence across specific tables, then summary
frames=[tabs[sp] for sp in specs if len(tabs[sp])]+([summ] if len(summ) else [])
base=pd.concat(frames,ignore_index=True).drop_duplicates("source_id",keep="first")
base=base[base.source_id.isin(ids)].copy()
for c in ["ra","dec","ref_epoch","pmra","pmdec","phot_g_mean_mag","bp_rp","ruwe"]:
    if c not in base.columns: base[c]=np.nan
for c in ["ra","dec","ref_epoch","pmra","pmdec","phot_g_mean_mag","bp_rp","ruwe"]:
    base[c]=pd.to_numeric(base[c],errors="coerce")
base["source_id"]=base.source_id.astype("int64")
for sp in specs:
    s=set(pd.to_numeric(tabs[sp].source_id,errors="coerce").dropna().astype("int64").tolist()) if len(tabs[sp]) else set()
    base["in_"+sp]=base.source_id.isin(s)
# period per source (precedence rr>cep>ecl>short>rot>lpv)
def per_map(sp,expr):
    df=tabs[sp]
    if not len(df): return {}
    out={}
    for _,r in df.iterrows():
        try: v=expr(r)
        except Exception: v=np.nan
        if v is not None and np.isfinite(v): out[int(r.source_id)]=float(v)
    return out
def f1(r,*cols):
    for c in cols:
        if c in r and pd.notna(r[c]):
            try:
                v=float(r[c])
                if np.isfinite(v) and v>0: return v
            except Exception: pass
    return np.nan
def finv(r,c):
    v=f1(r,c); return (1.0/v) if np.isfinite(v) else np.nan
pmaps={
 "rrlyrae":per_map("rrlyrae",lambda r:f1(r,"pf","p1_o")),
 "cepheid":per_map("cepheid",lambda r:f1(r,"pf","p1_o")),
 "eclipsing_binary":per_map("eclipsing_binary",lambda r:finv(r,"frequency")),
 "short_timescale":per_map("short_timescale",lambda r:finv(r,"frequency")),
 "rotation_modulation":per_map("rotation_modulation",lambda r:f1(r,"best_rotation_period")),
 "long_period_variable":per_map("long_period_variable",lambda r:finv(r,"model_phot_frequency")),
}
order=["rrlyrae","cepheid","eclipsing_binary","short_timescale","rotation_modulation","long_period_variable"]
period=[]; psrc=[]
for sid in base.source_id.values:
    v=np.nan; s=""
    for k in order:
        if sid in pmaps[k]: v=pmaps[k][sid]; s=k; break
    period.append(v); psrc.append(s)
base["period_d"]=period; base["period_src"]=psrc
# classifier
clfmap={}
if len(clf):
    for _,r in clf.iterrows():
        try: clfmap[int(r.source_id)]=(str(r.classifier_best_class_name),float(r.classifier_best_class_prob))
        except Exception: pass
base["classifier"]=[clfmap.get(int(s),(None,np.nan))[0] for s in base.source_id.values]
base["classifier_prob"]=[clfmap.get(int(s),(None,np.nan))[1] for s in base.source_id.values]
# propagate to 2026.811
ref=base.ref_epoch.fillna(2017.5).values; dt=EPOCH-ref
ra=base.ra.values.copy(); dec=base.dec.values.copy()
fin=np.isfinite(ra)&np.isfinite(dec)&np.isfinite(base.pmra.values)&np.isfinite(base.pmdec.values)
ra_prop=ra.copy(); dec_prop=dec.copy()
ra_prop[fin]=ra[fin]+base.pmra.values[fin]*dt[fin]/3.6e6/np.cos(np.radians(dec[fin]))
dec_prop[fin]=dec[fin]+base.pmdec.values[fin]*dt[fin]/3.6e6
base["ra_prop"]=ra_prop; base["dec_prop"]=dec_prop; base["pm_finite"]=fin
bx,by=proj(ra_prop,dec_prop)
base["px"]=bx; base["py"]=by
base["in_hull"]=in_hull(bx,by)&fin
base["in_bbox"]=(ra_prop>=cat.ra_psf.min())&(ra_prop<=cat.ra_psf.max())&(dec_prop>=cat.dec_psf.min())&(dec_prop<=cat.dec_psf.max())
# DR3 set / N2 status
dr3=load("dr3_vari_summary"); dr3_ids=set(pd.to_numeric(dr3.source_id,errors="coerce").dropna().astype("int64").tolist()) if len(dr3) else set()
dr3_complete=bool(status.get("dr3_vari_summary",{}).get("complete",False))
base["in_dr3vari"]=base.source_id.isin(dr3_ids)
p("DR3 cone fetched=%d complete=%s N2 checked=%s"%(len(dr3),dr3_complete,dr3_complete))
# matching function (real + shifted)
def do_match(x,y):
    d,j=nearest(tree_all,idx_all,np.asarray(x,float),np.asarray(y,float))
    d5,_=tree_snr5.query(np.column_stack([np.asarray(x,float),np.asarray(y,float)]),k=1)
    mrow=cat.iloc[j]
    pl=pointlike_mask(mrow) if len(mrow) else np.zeros(0,bool)
    return d,j,d5,pl
for label,dx,dy in [("real",0.0,0.0),("shiftx",10.0,0.0),("shifty",0.0,10.0)]:
    d,j,d5,pl=do_match(bx+dx,by+dy)
    base[label+"_sep"]=d; base[label+"_idx"]=j
    base[label+"_near5"]=d5; base[label+"_pointlike"]=pl&(d<=0.3)
# N3 real
matched03=base.real_sep.values<=0.3
n3pass=np.where(matched03,base.real_pointlike.values,True)&base.in_hull.values
# note: N3 evaluated only within N1 (hull) for gate; unmatched outside hull handled by N1 fail
base["n3_pass"]=n3pass
base["n2_pass"]=dr3_complete&(~base.in_dr3vari.values)
base["pre_simbad_pass"]=base.in_hull.values&base.n2_pass.values&n3pass
# shifted analogues (N1 hull from unshifted, N2 same, N3 analogue)
for lab in ("shiftx","shifty"):
    m03=base[lab+"_sep"].values<=0.3
    n3s=np.where(m03,base[lab+"_pointlike"].values,True)
    base[lab+"_pre_pass"]=base.in_hull.values&base.n2_pass.values&n3s
p("N1 in_hull+PM+specific = %d (specific union in hull of base rows)"%int(base.in_hull.sum()))
p("matched<0.3as (all base) = %d ; in hull matched = %d"%(int(matched03.sum()),int((matched03&base.in_hull.values).sum())))
p("pre-SIMBAD passers real=%d shiftx=%d shifty=%d"%(int(base.pre_simbad_pass.sum()),int(base.shiftx_pre_pass.sum()),int(base.shifty_pre_pass.sum())))
p("any-row matches: real=%d shiftx=%d shifty=%d"%(int(matched03.sum()),int((base.shiftx_sep.values<=0.3).sum()),int((base.shifty_sep.values<=0.3).sum())))
# per-table counts
counts={}
for sp in specs:
    m=base["in_"+sp].values
    counts[sp]=dict(cone_fetched=int(status.get("dr4_vari_"+sp,{}).get("n_unique",len(tabs[sp]))),
        cone_count=status.get("dr4_vari_"+sp,{}).get("count"),
        complete=bool(status.get("dr4_vari_"+sp,{}).get("complete",False)),
        truncated=bool(status.get("dr4_vari_"+sp,{}).get("truncated",True)),
        in_hull=int((m&base.in_hull.values).sum()),
        matched03_hull=int((m&base.in_hull.values&matched03).sum()),
        pre_pass=int((m&base.pre_simbad_pass.values).sum()))
    p("TABLE %s %s"%(sp,counts[sp]))
counts["vari_summary"]=dict(cone_fetched=int(status.get("dr4_vari_summary",{}).get("n_unique",len(summ))) if len(summ) else 0,
    cone_count=status.get("dr4_vari_summary",{}).get("count"),complete=bool(status.get("dr4_vari_summary",{}).get("complete",False)),
    truncated=bool(status.get("dr4_vari_summary",{}).get("truncated",True)),
    in_hull=int(base.in_hull.sum()))
for flag in ["in_vari_rrlyrae","in_vari_cepheid","in_vari_eclipsing_binary","in_vari_short_timescale","in_vari_long_period_variable","in_vari_rotation_modulation","in_vari_agn","in_vari_microlensing","in_vari_flaring_star","in_vari_yso"]:
    if flag in summ.columns:
        v=pd.to_numeric(summ[flag],errors="coerce")
        counts["summary_flag_"+flag]=int((v>0).sum()) if v.notna().any() else int(summ[flag].astype(str).str.lower().isin(["true","1"]).sum())
counts["controls"]=dict(real_pre=int(base.pre_simbad_pass.sum()),shiftx_pre=int(base.shiftx_pre_pass.sum()),shifty_pre=int(base.shifty_pre_pass.sum()),
    real_any03=int(matched03.sum()),shiftx_any03=int((base.shiftx_sep.values<=0.3).sum()),shifty_any03=int((base.shifty_sep.values<=0.3).sum()),
    planted_a_recovered=rec,planted_b_within03=int((dq<=0.3).sum()),planted_b_n=200,
    dr3_complete=dr3_complete,dr3_fetched=len(dr3))
counts["headline_controls_ok"]=bool(base.pre_simbad_pass.sum()>base.shiftx_pre_pass.sum() and base.pre_simbad_pass.sum()>base.shifty_pre_pass.sum())
# ranked pre-SIMBAD table (N1-N3 passers)
sub=base[base.pre_simbad_pass].copy()
mrows=cat.iloc[sub.real_idx.values.astype(int)] if len(sub) else cat.iloc[0:0]
sub["roman_mag_f146"]=mrows.mag_f146.values if len(sub) else []
sub["roman_snr"]=mrows.snr.values if len(sub) else []
sub["roman_sharpness"]=mrows.sharpness.values if len(sub) else []
sub["roman_det"]=mrows.det.values if len(sub) else []
sub["roman_x"]=mrows.x_psf.values if len(sub) else []
sub["roman_y"]=mrows.y_psf.values if len(sub) else []
sub["cand_subcase"]=np.where(sub.real_sep.values<=0.3,"matched_pointlike","no_roman_03as")
sub["dist_nearest_snr5_as"]=sub.real_near5.values
sub["sep_any_as"]=sub.real_sep.values
def tier(r):
    if r.in_rrlyrae or r.in_cepheid: return "T1_RR_CEP"
    if r.in_eclipsing_binary: return "T2_ECL"
    if r.in_short_timescale and np.isfinite(r.period_d): return "T3_SHORT"
    if r.in_rotation_modulation: return "T4_ROT"
    if r.cand_subcase=="matched_pointlike": return "T5_MATCHED_POINTLIKE"
    if r.cand_subcase=="no_roman_03as" and r.dist_nearest_snr5_as<=60: return "T6_UNMATCHED_NEAR"
    if r.in_long_period_variable: return "T7_LPV"
    return "T8_REST"
if len(sub):
    sub["tier"]=sub.apply(tier,axis=1)
    orderm={"T1_RR_CEP":1,"T2_ECL":2,"T3_SHORT":3,"T4_ROT":4,"T5_MATCHED_POINTLIKE":5,"T6_UNMATCHED_NEAR":6,"T7_LPV":7,"T8_REST":8}
    sub["_t"]=sub.tier.map(orderm)
    sub=sub.sort_values(["_t","classifier_prob","phot_g_mean_mag","source_id"],ascending=[True,False,True,True],na_position="last").reset_index(drop=True)
    sub["rank"]=np.arange(1,len(sub)+1)
    p("pre-SIMBAD tiers=%s"%sub.tier.value_counts().sort_index().to_dict())
    p("subcases=%s"%sub.cand_subcase.value_counts().to_dict())
cols=["rank","tier","source_id","classifier","classifier_prob","period_d","period_src","phot_g_mean_mag","bp_rp","ruwe",
 "ra_prop","dec_prop","cand_subcase","sep_any_as","dist_nearest_snr5_as","roman_mag_f146","roman_snr","roman_sharpness","roman_det","roman_x","roman_y",
 "in_rrlyrae","in_cepheid","in_eclipsing_binary","in_short_timescale","in_long_period_variable","in_rotation_modulation","in_dr3vari"]
keep=[c for c in cols if c in sub.columns]
sub[keep].to_csv(os.path.join(RES,"candidates_pre_simbad.csv"),index=False)
# slim master for figures (hull rows only)
figd=base[base.in_hull][["source_id","ra_prop","dec_prop","px","py","phot_g_mean_mag","bp_rp","period_d","period_src","classifier","in_rrlyrae","in_cepheid","in_eclipsing_binary","in_short_timescale","in_long_period_variable","in_rotation_modulation","real_sep","pre_simbad_pass"]].copy()
figd.to_csv(os.path.join(RES,"hull_figdata.csv"),index=False)
json.dump(counts,open(os.path.join(RES,"counts.json"),"w"),indent=1)
p("counts.json written headline_controls_ok=%s"%counts["headline_controls_ok"])
p("DONE03")
open(os.path.join(W,"03_match.log.txt"),"w").write(chr(10).join(L)+chr(10))
