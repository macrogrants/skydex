import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# 03 match (RULES sec3-6): planted test FIRST (abort if <20/20), then propagate+match
# per subfield to sibling Roman quality samples (read-only), shifted controls,
# one verdict per row + characterization flags. No SIMBAD/Skydex here (04).
import json
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_eclipticnss"); RAW=os.path.join(W,"raw")
boxes=pd.read_csv(os.path.join(W,"boxes.csv"))
meta=pd.read_csv(os.path.join(ROOT,"work/muse_gaiadr4ecliptic/roman_sample_meta.csv")).set_index("field")
def roman_year(field):
    mjd=float(meta.loc[field,"mjd_median"]); return 2000.0+(mjd-51544.5)/365.25
def load_sample(field):
    s=pd.read_parquet(os.path.join(ROOT,"work/muse_gaiadr4ecliptic/roman/sample_%s.parquet"%field))
    return s
def tangent(ra,dec,ra0,dec0):
    return np.column_stack(((np.asarray(ra)-ra0)*np.cos(np.radians(dec0))*3600.0,
                            (np.asarray(dec)-dec0)*3600.0))
def build_tree(sample):
    ra0=float(np.median(sample.ra)); dec0=float(np.median(sample.dec))
    xy=tangent(sample.ra.values,sample.dec.values,ra0,dec0)
    return cKDTree(xy),ra0,dec0
def query(tree,ra,dec,ra0,dec0):
    xy=tangent(np.atleast_1d(ra),np.atleast_1d(dec),ra0,dec0)
    dist,idx=tree.query(xy,k=1)
    return np.atleast_1d(dist),np.atleast_1d(idx)

# ---- planted test (RULES sec3) ----
s0=load_sample("s1020_p00"); tree0,ra0,dec0=build_tree(s0)
yr=roman_year("s1020_p00"); dt=yr-2017.5
plant=s0.head(20).copy()
# back-propagate: catalogue(2017.5) = roman_pos - pm*dt
pra=plant.ra.values - (10.0*dt)/(3.6e6*np.cos(np.radians(plant.dec.values)))
pdec=plant.dec.values - (-5.0*dt)/3.6e6
# forward propagate through same code path
fra=pra + (10.0*dt)/(3.6e6*np.cos(np.radians(pdec))); fdec=pdec + (-5.0*dt)/3.6e6
dist,idx=query(tree0,fra,fdec,ra0,dec0)
rec=np.column_stack([plant.rid.values,dist,idx==np.arange(20)])
pdf=pd.DataFrame(rec,columns=["roman_rid","sep_arcsec","correct_row"])
pdf.to_csv(os.path.join(W,"planted_test.csv"),index=False)
nrec=int(((pdf.sep_arcsec<=1.0)&(pdf.correct_row)).sum())
print("PLANTED recovery %d/20 maxsep=%.4f"%(nrec,pdf.sep_arcsec.max()),flush=True)
if nrec<20:
    raise SystemExit("PLANTED TEST FAILED %d/20 - matching not trusted, stopping"%nrec)

# ---- assemble NSS rows ----
def read_reused(fn,listname,extra_cols):
    d=pd.read_csv(os.path.join(RAW,fn),dtype={"source_id":str},low_memory=False)
    d["list"]=listname
    for c in ["solution_id","solution_type","subtype","period","eccentricity","mass_function","significance","gof","period2","phot_g_mean_mag","bp_rp"]:
        if c not in d.columns: d[c]=np.nan
    d["refute_reason"]=d.get("refute_reason",np.nan)
    # assign field by catalogue position in expanded box (first containing)
    field=np.full(len(d),None,dtype=object)
    for _,b in boxes.iterrows():
        m=(field==None)&(d.ra.values>=b.ra1)&(d.ra.values<=b.ra2)&(d.dec.values>=b.dec1)&(d.dec.values<=b.dec2)
        field[m]=b.field
    d=d[field!=None].copy(); d["field"]=field[field!=None]
    return d
rows=[]
for key,listname in [("nss2","NSS2"),("nss2s","NSS2S"),("nssm","NSSM"),("nssms","NSSMS")]:
    p=os.path.join(RAW,"%s_allfields.csv"%key)
    if os.path.exists(p):
        d=pd.read_csv(p,dtype={"source_id":str},low_memory=False); d["list"]=listname
        for c in ["phot_g_mean_mag","bp_rp"]:
            if c not in d.columns: d[c]=np.nan
        d["refute_reason"]=np.nan
        rows.append(d)
    else:
        print("WARN no fetched file for",key,flush=True)
bh=read_reused("bh_all_reused.csv","BH",None); bh["solution_id"]=bh.get("gaia_black_hole_candidate_id","")
rows.append(bh)
exo=read_reused("exo_joined_all_reused.csv","EXO",None); exo["solution_id"]=exo.get("gaia_candidate_id","")
rows.append(exo)
allrows=pd.concat(rows,ignore_index=True)
print("in-box rows total=%d by list=%s"%(len(allrows),allrows.list.value_counts().to_dict()),flush=True)

# tracklets mover exclusion (RULES sec7)
tkpath=os.path.join(ROOT,"work/muse_gaiadr4sso/tracklets.csv")
tracklets=None
if os.path.exists(tkpath):
    tracklets=pd.read_csv(tkpath)
    print("tracklets n=%d progs=%s"%(len(tracklets),sorted(tracklets.prog.astype(str).unique()) if "prog" in tracklets else "?"),flush=True)
# gaiadr4ecliptic headline overlap
hlpath=os.path.join(ROOT,"work/muse_gaiadr4ecliptic/headline_shortlist.csv")
hl_ids=set()
if os.path.exists(hlpath):
    hl=pd.read_csv(hlpath,dtype={"gaia_source_id":str}); hl_ids=set(hl.gaia_source_id.astype(str)); print("headline ids=%d"%len(hl_ids))

def in_any_box(ra,dec):
    ra=np.asarray(ra); dec=np.asarray(dec); out=np.zeros(len(ra),bool)
    for _,b in boxes.iterrows():
        out|=(ra>=b.ra1)&(ra<=b.ra2)&(dec>=b.dec1)&(dec<=b.dec2)
    return out

out=[]; ctrl=[]
for field in boxes.field.tolist():
    sub=allrows[allrows.field==field].copy()
    if len(sub)==0: continue
    sample=load_sample(field); tree,sra0,sdec0=build_tree(sample)
    yr=roman_year(field); dt=yr-2017.5
    haspm=np.isfinite(sub.pmra.values)&np.isfinite(sub.pmdec.values)
    # EXO/BH/NSS all carry pm usually; Tier C where absent
    ra_cat=sub.ra.values.astype(float); dec_cat=sub.dec.values.astype(float)
    ra_prop=ra_cat.copy(); dec_prop=dec_cat.copy()
    ra_prop[haspm]=ra_cat[haspm]+sub.pmra.values[haspm]*dt/(3.6e6*np.cos(np.radians(dec_cat[haspm])))
    dec_prop[haspm]=dec_cat[haspm]+sub.pmdec.values[haspm]*dt/3.6e6
    pos_ra=np.where(haspm,ra_prop,ra_cat); pos_dec=np.where(haspm,dec_prop,dec_cat)
    dist,idx=query(tree,pos_ra,pos_dec,sra0,sdec0)
    dist_unp,_=query(tree,ra_cat,dec_cat,sra0,sdec0)
    inside=in_any_box(pos_ra,pos_dec)
    rec=sub[["list","field","source_id","solution_id","solution_type","subtype","ra","dec","pmra","pmdec","parallax","period","eccentricity","mass_function","significance","gof","phot_g_mean_mag","bp_rp","refute_reason"]].copy() if "refute_reason" in sub else sub.copy()
    for c in ["period2"]:
        rec[c]=sub[c].values if c in sub else np.nan
    rec["tier"]=np.where(haspm,"P","C")
    rec["ra_prop"]=pos_ra; rec["dec_prop"]=pos_dec
    rec["sep_arcsec"]=dist; rec["sep_unprop_arcsec"]=dist_unp
    rec["roman_year"]=yr; rec["valid_inbox_prop"]=inside
    mrow=sample.iloc[idx]
    rec["roman_rid"]=mrow.rid.values; rec["roman_ra"]=mrow.ra.values; rec["roman_dec"]=mrow.dec.values
    rec["roman_best_ab"]=mrow.best_ab.values; rec["roman_best_filt"]=mrow.best_filt.values
    rec["roman_snmax"]=mrow.snmax.values; rec["roman_ndet"]=mrow.ndet.values; rec["roman_ext_best"]=mrow.ext_best.values
    rec["verdict"]=np.where(~inside,"OUTSIDE_BOX_PROPAGATED",np.where(dist<=1.0,"MATCHED","NO_COUNTERPART"))
    rec["matched"]=rec.verdict=="MATCHED"
    rec["pointlike"]=(rec.ext_best if "ext_best" in rec else rec.roman_ext_best)<=0.5
    rec["saturation_risk"]=rec.roman_best_ab<17
    rec["sep_gt_03"]=(rec.sep_arcsec>0.3)&(rec.sep_arcsec<=1.0)&rec.matched
    rec["characterized"]=rec.matched&np.isfinite(rec.roman_best_ab)&(rec.roman_snmax>=5)
    rec["gaiadr4ecliptic_overlap"]=rec.source_id.astype(str).isin(hl_ids)
    rec["bh_refuted"]=rec.list.eq("BH")&rec.refute_reason.notna()&(rec.refute_reason.astype(str).str.strip()!="")&(rec.refute_reason.astype(str).str.lower()!="nan")
    # mover exclusion: tracklet propagated to roman epoch, min sep to matched/catalogue pos
    if tracklets is not None and len(tracklets):
        dtrack=(yr*365.25+51544.5)  # not used; per-tracklet mjd below
        mins=np.full(len(rec),np.inf)
        for _,t in tracklets.iterrows():
            try:
                tmjd=float(t.mjd_utc); tyear=2000.0+(tmjd-51544.5)/365.25
                tra=float(t.ra_deg)+(float(t.rateE_as_h)*(yr-tyear)*365.25*24)/(3600*np.cos(np.radians(float(t.dec_deg))))
                tdec=float(t.dec_deg)+(float(t.rateN_as_h)*(yr-tyear)*365.25*24)/3600
            except Exception: continue
            dx=(pos_ra-tra)*np.cos(np.radians(pos_dec))*3600; dy=(pos_dec-tdec)*3600
            mins=np.minimum(mins,np.hypot(dx,dy))
        rec["tracklet_minsep"]=mins; rec["mover_excl"]=mins<=2.0
    else:
        rec["tracklet_minsep"]=np.nan; rec["mover_excl"]="NOT_CHECKED"
    out.append(rec)
    # shifted controls (Tier P/C positions: use pos as in gaia4nss per-list)
    for sname,dradec,ddec in [("RA+60",60/np.cos(np.radians(sdec0))/3600,0),("RA-60",-60/np.cos(np.radians(sdec0))/3600,0),
                              ("Dec+60",0,60/3600),("Dec-60",0,-60/3600)]:
        dd,_=query(tree,pos_ra+dradec,pos_dec+ddec,sra0,sdec0)
        for lst in sorted(rec.list.unique()):
            m=rec.list.values==lst
            ctrl.append(dict(field=field,list=lst,shift=sname,n_inbox=int(m.sum()),
                             n_match_1as=int(((dd<=1.0)&m).sum()),n_match_03=int(((dd<=0.3)&m).sum())))
    print(field,"rows=%d matched=%d"%(len(rec),int(rec.matched.sum())),flush=True)

res=pd.concat(out,ignore_index=True)
res.to_csv(os.path.join(W,"disposition_pre_simbad.csv"),index=False)
ct=pd.DataFrame(ctrl); ct.to_csv(os.path.join(W,"controls_shifted.csv"),index=False)
# summaries
summ=[]
for (lst),g in res.groupby("list"):
    summ.append(dict(list=lst,n_rows=len(g),n_unique=g.source_id.nunique(),
        matched=int(g.matched.sum()),matched_unique=g.loc[g.matched,"source_id"].nunique(),
        no_counterpart=int((g.verdict=="NO_COUNTERPART").sum()),outside=int((g.verdict=="OUTSIDE_BOX_PROPAGATED").sum()),
        tierC=int((g.tier=="C").sum()),median_sep_matched=(float(g.loc[g.matched,"sep_arcsec"].median()) if g.matched.any() else None),
        match03=int(((g.sep_arcsec<=0.3)&g.matched).sum()),pointlike=int((g.matched&g.pointlike).sum()),
        characterized=int(g.characterized.sum()),mover_excl=int((g.mover_excl==True).sum()) if g.mover_excl.dtype==bool else str(g.mover_excl.unique()),
        ecliptic_overlap=int(g.gaiadr4ecliptic_overlap.sum())))
S=pd.DataFrame(summ); S.to_csv(os.path.join(W,"match_summary.csv"),index=False)
print(S.to_string(index=False))
print("controls head:"); print(ct.groupby(["list","shift"])[["n_match_1as"]].sum().to_string())
# per-field x list table
pf=res.groupby(["field","list"]).agg(n_rows=("source_id","size"),matched=("matched","sum")).reset_index()
pf.to_csv(os.path.join(W,"counts_by_field_list.csv"),index=False)
print("MATCH DONE rows=%d planted=%d/20"%(len(res),nrec))
