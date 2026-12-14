import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Match spec entries to Roman quality samples (frozen RULES): propagation
# only if |pm|>10, radii 1.0/2.0as, +60as Dec/RA controls, planted 20/20,
# verdicts, ap_class + grav_lens fetches for matched ids, novelty N1-N5,
# Skydex 5as check on N1+N3 candidates.
import sys, pathlib, json, subprocess
sys.path.insert(0,"code/muse_gaiadr4eclipticspec")
from taplib import tapdf
import pandas as pd, numpy as np
from scipy.spatial import cKDTree
ROOT=pathlib.Path(__file__).resolve().parents[2]
W=ROOT/"work/muse_gaiadr4eclipticspec"; RAW=W/"raw"
can=json.loads((W/"canary.json").read_text())
meta=pd.read_csv(ROOT/"work/muse_gaiadr4ecliptic/roman_sample_meta.csv").set_index("field")
def epoch_year(mjd): return 2000.0+(float(mjd)-51544.5)/365.25
# ---- assemble spec entries (dedupe source_id per kind, prefer first)
def load_tiles(kind):
    dfs=[]
    for fn in sorted(RAW.glob(f"spec_{kind}_*_tile*.csv")):
        if fn.stat().st_size<10: continue
        try: d=pd.read_csv(fn,dtype={"source_id":str})
        except Exception: continue
        if len(d): d["tile_file"]=fn.name; dfs.append(d)
    if not dfs: return pd.DataFrame()
    d=pd.concat(dfs,ignore_index=True).drop_duplicates("source_id",keep="first")
    return d
gal=load_tiles("gal"); qso=load_tiles("qso")
print("gal uniq",len(gal),"qso uniq",len(qso),flush=True)
# Which field does each spec row belong to? Assign by nearest field centre (meta ra0/dec0) - tiles already per field but concatenated lost field.
# Re-derive field from tile filename.
def with_field(df,kind):
    if not len(df): return df
    df=df.copy(); df["field"]=df.tile_file.str.extract(rf"spec_{kind}_(.+)_tile\d+\.csv")[0]
    return df
gal=with_field(gal,"gal"); qso=with_field(qso,"qso")
gum=pd.DataFrame()
gdfs=[]
for fn in sorted(RAW.glob("spec_gum*.csv")):
    d=pd.read_csv(fn,dtype={"source_id":str})
    if len(d):
        kind="gumgal" if "gumgal" in fn.name else "gumqso"
        d["gum_kind"]=kind; d["field"]=fn.stem.replace(f"spec_{kind}_",""); gdfs.append(d)
if gdfs: gum=pd.concat(gdfs,ignore_index=True)
print("gum rows",len(gum),flush=True)
# union spec catalogue keyed source_id+field (a source may appear in 2 fields overlap: keep per field rows)
spec=[]
if len(gal): g=gal.copy(); spec.append(g.assign(in_gal=True)[["source_id","ra","dec","ref_epoch","pmra","pmdec","parallax","phot_g_mean_mag","prob_gal","prob_qso","field","in_gal"]].assign(z=pd.DataFrame({"z":g.get("z_ugc")}).z.values,z_lo=g.get("z_ugc_lo"),z_hi=g.get("z_ugc_hi"),zprob=np.nan,label_dsc=g.get("label_dsc")))
if len(qso): q=qso.copy(); spec.append(q[["source_id","ra","dec","ref_epoch","pmra","pmdec","parallax","phot_g_mean_mag","prob_gal","prob_qso","field"]].assign(in_gal=False,in_qso=True,z=q.get("z_qsoc"),z_lo=q.get("z_qsoc_lo"),z_hi=q.get("z_qsoc_hi"),zprob=q.get("z_qsoc_prob"),label_dsc=q.get("label_dsc")))
# gum-only rows (no gal/qso entry for that source+field)
if len(gum):
    gu=gum.copy()
    keys=set()
    for d in spec: keys|=set(zip(d.source_id.astype(str),d.field.astype(str)))
    gu=gu[[(str(s),str(f)) not in keys for s,f in zip(gu.source_id,gu.field)]]
    if len(gu):
        spec.append(pd.DataFrame(dict(source_id=gu.source_id,ra=gu.ra,dec=gu.dec,ref_epoch=np.nan,pmra=gu.pmra,pmdec=gu.pmdec,parallax=np.nan,phot_g_mean_mag=gu.mag_g,prob_gal=np.where(gu.gum_kind=="gumgal",np.nan,np.nan),prob_qso=np.nan,field=gu.field,in_gal=False,z=gu.redshift,z_lo=np.nan,z_hi=np.nan,zprob=np.nan,label_dsc=gu.gum_kind)))
spec=pd.concat(spec,ignore_index=True) if spec else pd.DataFrame()
# flag gum presence + gum kind, and merge gal/qso duplicates (same source+field in both)
if len(gum):
    gm=gum.copy(); gm["gum_kind2"]=gm.gum_kind
    spec=spec.merge(gm[["source_id","field","gum_kind2"]],on=["source_id","field"],how="left")
else:
    spec["gum_kind2"]=np.nan
# coalesce gal+qso rows same source+field
if "in_qso" in spec:
    pass
spec.to_csv(W/"spec_union_raw.csv",index=False)
print("spec union rows (pre-coalesce)",len(spec),flush=True)
# coalesce: group source+field, qso z wins if present else gal z (frozen BOTH rule for z)
rows=[]
for (sid,field),grp in spec.groupby(["source_id","field"],sort=False):
    r=grp.iloc[0].to_dict()
    if "prob_gal" not in r: r["prob_gal"]=np.nan
    # prob from either row (max per class)
    r["prob_gal"]=float(np.nanmax(grp.prob_gal.values.astype(float))) if grp.prob_gal.notna().any() else np.nan
    r["prob_qso"]=float(np.nanmax(grp.prob_qso.values.astype(float))) if grp.prob_qso.notna().any() else np.nan
    r["in_gal"]=bool(grp.get("in_gal",pd.Series([False]*len(grp))).fillna(False).any()) if "in_gal" in grp else False
    r["in_qso"]=bool((grp.get("in_qso",pd.Series([False]*len(grp))).fillna(False)).any()) if "in_qso" in grp else False
    qs=grp[grp.z.notna()] if "z" in grp else grp
    zrow=None
    qsub=grp[grp.get("in_qso",False)==True] if "in_qso" in grp else pd.DataFrame()
    if len(qsub) and qsub.z.notna().any(): zrow=qsub[qsub.z.notna()].iloc[0]
    elif len(qs): zrow=qs.iloc[0]
    if zrow is not None: r["z"]=zrow.z; r["z_lo"]=zrow.z_lo; r["z_hi"]=zrow.z_hi; r["zprob"]=zrow.zprob
    r["gum_kind2"]=grp.gum_kind2.dropna().iloc[0] if grp.gum_kind2.notna().any() else np.nan
    rows.append(r)
spec=pd.DataFrame(rows)
print("spec coalesced",len(spec),flush=True)
# ---- matching per field
def propagate(df,field):
    df=df.copy(); ey=epoch_year(meta.loc[field,"mjd_median"]) if field in meta.index else 2026.8
    pmra=pd.to_numeric(df.get("pmra"),errors="coerce"); pmdec=pd.to_numeric(df.get("pmdec"),errors="coerce"); ref=pd.to_numeric(df.get("ref_epoch"),errors="coerce")
    big=(pmra.abs()>10)|(pmdec.abs()>10)
    dt=np.where(big&(ref.notna()),ey-ref.values,0.0)
    df["ra_p"]=df.ra.values + np.where(big,pmra.fillna(0).values*dt/3.6e6/np.cos(np.radians(df.dec.values)),0.0)
    df["dec_p"]=df.dec.values + np.where(big,pmdec.fillna(0).values*dt/3.6e6,0.0)
    df["propagated"]=big.fillna(False).values; df["epoch_year"]=ey
    return df
def match_field(sp,roman,shift_dec_as=0.0,shift_ra_as=0.0):
    # tangent plane at field centre (roman median)
    ra0=float(np.median(roman.ra)); dec0=float(np.median(roman.dec)); cd=math.cos(math.radians(dec0)) if False else np.cos(np.radians(dec0))
    def xy(ra,dec): return np.column_stack([ra.values*cd*3600.0,dec.values*3600.0])
    # shift roman positions
    rra=roman.ra.values+shift_ra_as/3600.0/max(cd,0.05); rdec=roman.dec.values+shift_dec_as/3600.0
    rxy=np.column_stack([rra*cd*3600.0,rdec*3600.0])
    tree=cKDTree(rxy)
    sxy=xy(sp.ra_p,sp.dec_p)
    dist,idx=tree.query(sxy,k=1,workers=1)
    out=sp.copy(); out["sep_as"]=dist; out["roman_idx"]=idx
    rr=roman.iloc[idx]; out["roman_rid"]=rr.rid.values; out["roman_best_ab"]=rr.best_ab.values; out["roman_ndet"]=rr.ndet.values; out["roman_best_filt"]=rr.best_filt.values; out["roman_ext_best"]=rr.ext_best.values
    return out
import math
matched=[]; counts={}
planted_ok=0
for field in meta.index:
    sp=spec[spec.field==field]
    roman=pd.read_parquet(ROOT/f"work/muse_gaiadr4ecliptic/roman/sample_{field}.parquet",columns=["rid","ra","dec","ndet","snmax","best_filt","best_ab","ext_best","nn","mjd"])
    if not len(sp): counts[field]={"spec":0}; continue
    sp=propagate(sp,field)
    real=match_field(sp,roman)
    real=real[real.sep_as<=2.0].copy(); real["tier"]=np.where(real.sep_as<=1.0,"primary","ring1_2")
    matched.append(real)
    cdec=match_field(sp,roman,shift_dec_as=60.0); cra=match_field(sp,roman,shift_ra_as=60.0)
    counts[field]={"spec":int(len(sp)),"roman":int(len(roman)),
      "real_le1":int((real.sep_as<=1).sum()),"real_le2":int(len(real)),
      "shiftdec_le1":int((cdec.sep_as<=1).sum()),"shiftdec_le2":int((cdec.sep_as<=2).sum()),
      "shiftra_le1":int((cra.sep_as<=1).sum()),"shiftra_le2":int((cra.sep_as<=2).sum())}
    print(field,counts[field],flush=True)
    if field==meta.index[0]:
        # planted: 20 roman rows, synthetic spec at propagated-back pos
        samp=roman.head(20).copy()
        pmra0,pmdec0,ref0=10.0,-5.0,2017.5; ey=epoch_year(meta.loc[field,"mjd_median"]); dt=ey-ref0
        syn=pd.DataFrame(dict(source_id=[f"PLANTED{i}" for i in range(20)],
            ra=samp.ra.values-pmra0*dt/3.6e6/np.cos(np.radians(samp.dec.values)),
            dec=samp.dec.values-pmdec0*dt/3.6e6,ref_epoch=ref0,pmra=pmra0,pmdec=pmdec0,field=field))
        syn=propagate(syn,field)
        synm=match_field(syn,roman)
        planted_ok=int((synm.sep_as<=1.0).sum())
        synm[["source_id","sep_as","roman_rid"]].to_csv(W/"planted_test.csv",index=False)
        print("PLANTED",planted_ok,"/20",flush=True)
M=pd.concat(matched,ignore_index=True) if matched else pd.DataFrame()
print("matched <=2as",len(M),"planted",planted_ok,flush=True)
# ---- ap_class + grav_lens for matched ids (chunk 1000)
AP_STATUS={}
def fetch_by_ids(table,cols,ids,outname):
    fn=W/outname
    if fn.exists():
        d=pd.read_csv(fn,dtype={"source_id":str}); AP_STATUS[table]=f"cached rows={len(d)}"; return d
    dfs=[]
    for i in range(0,len(ids),1000):
        ch=ids[i:i+1000]; q=f"SELECT {cols} FROM gaiadr4.{table} WHERE source_id IN ({','.join(ch)})"
        d=tapdf(q,dtype={"source_id":str},tries=1)
        print(outname,i,0 if d is None else len(d),flush=True)
        if d is None:
            AP_STATUS[table]="NOT CHECKED (TAP failed at first chunk; guard inert)"
            out=pd.DataFrame(columns=cols.split(",")); out.to_csv(fn,index=False); return out
        if len(d): dfs.append(d)
    out=pd.concat(dfs,ignore_index=True) if dfs else pd.DataFrame(columns=cols.split(","))
    out.to_csv(fn,index=False); return out
if len(M):
    ids=sorted(set(M.source_id.astype(str)))
    apc=fetch_by_ids("ap_class","source_id,classprob_dsc_combmod_star,classprob_dsc_combmod_galaxy,classprob_dsc_combmod_quasar",ids,"apclass_matched.csv")
    gl=fetch_by_ids("grav_lens_redshift","source_id,redshift_ugc,redshift_qsoc",ids,"gravlens_matched.csv")
    M=M.merge(apc.rename(columns={"classprob_dsc_combmod_star":"ap_star","classprob_dsc_combmod_galaxy":"ap_gal","classprob_dsc_combmod_quasar":"ap_qso"}),on="source_id",how="left")
    M=M.merge(gl.rename(columns={"redshift_ugc":"gl_ugc","redshift_qsoc":"gl_qsoc"}),on="source_id",how="left")
else:
    M["ap_star"]=np.nan; M["gl_ugc"]=np.nan
# ---- verdicts frozen
def verdict(r):
    if r.tier!="primary": return "RING1_2"
    pg=r.prob_gal; pq=r.prob_qso
    stellar_guard = pd.notna(r.get("ap_star")) and r.ap_star>0.9 and ((r.get("ap_gal",np.nan) or 0)+(r.get("ap_qso",np.nan) or 0))<0.1
    if stellar_guard and not r.get("in_gal") and not r.get("in_qso"): return "STELLAR-GUARD"
    if r.get("in_gal") and r.get("in_qso") and pd.notna(pg) and pd.notna(pq) and abs(pg-pq)<=0.1: return "BOTH-AMBIG"
    if r.get("in_qso") and (pd.isna(pq) or pd.isna(pg) or pq>=pg): return "CONFIRM-QSO" if pd.notna(r.z) else "CONFIRM-QSO-NOZ"
    if r.get("in_gal"): return "CONFIRM-GALAXY" if pd.notna(r.z) else "CONFIRM-GALAXY-NOZ"
    if str(r.get("gum_kind2",""))=="gumqso": return "GUM-QSO"
    if str(r.get("gum_kind2",""))=="gumgal": return "GUM-GALAXY"
    return "SPEC-UNCLASS"
if len(M):
    M["verdict"]=[verdict(r) for r in M.itertuples(index=False)] if False else [verdict(r) for _,r in M.iterrows()]
M.to_csv(W/"matched_spec.csv",index=False)
# ---- novelty N1,N3,N5 then Skydex N2, dedupe N4
nov=pd.DataFrame()
if len(M):
    p=M[M.tier=="primary"].copy()
    n1 = ((p.in_gal==True)&(p.prob_gal>=0.5)&p.z.notna()) | ((p.in_qso==True)&(p.prob_qso>=0.5)&p.z.notna()&((p.zprob.isna())|(p.zprob>=0.5)))
    n3 = p.roman_best_ab.between(15,26)
    stellar_guard = (p.ap_star>0.9)&(((p.ap_gal.fillna(0))+(p.ap_qso.fillna(0)))<0.1)
    nov=p[n1&n3&(~stellar_guard.fillna(False))].copy()
    nov["novelty_stage"]="N1_N3_N5_PASS"
print("novelty pre-skydex",len(nov),flush=True)
# dedupe lists N4
def load_pos(paths,ra_cols,dec_cols):
    pts=[]
    for path,rc,dc in paths:
        if pathlib.Path(path).exists():
            try:
                d=pd.read_csv(path); pts.append(d[[rc,dc]].values.astype(float))
            except Exception as e: print("dedupe load fail",path,e,flush=True)
    return np.vstack(pts) if pts else np.empty((0,2))
dedup_pts=load_pos([
 (ROOT/"work/muse_gaiadr4ecliptic/headline_shortlist.csv","roman_ra","roman_dec"),
 (ROOT/"work/muse_gaiadr4eclipticxp/pixel_verdicts.csv","ra","dec")],["x","y"],["x","y"]) if False else None
# build properly (load_pos signature misuse avoided)
pts=[]
for path,rc,dc in [(ROOT/"work/muse_gaiadr4ecliptic/headline_shortlist.csv","roman_ra","roman_dec"),(ROOT/"work/muse_gaiadr4eclipticxp/pixel_verdicts.csv","ra","dec")]:
    if pathlib.Path(path).exists():
        d=pd.read_csv(path); pts.append(np.column_stack([d[rc].values.astype(float),d[dc].values.astype(float)]))
dedup_pts=np.vstack(pts) if pts else np.empty((0,2))
def minsep_as(ra,dec,pts):
    if not len(pts): return np.full(len(ra),1e9)
    # chunked brute force (pts small: headline 16 + pixel 30)
    dra=(ra[:,None]-pts[None,:,0])*np.cos(np.radians(dec[:,None]))*3600; ddec=(dec[:,None]-pts[None,:,1])*3600
    return np.hypot(dra,ddec).min(axis=1)
if len(nov):
    nov["dedupe_minsep_as"]=minsep_as(nov.ra.values.astype(float),nov.dec.values.astype(float),dedup_pts)
    nov=nov[nov.dedupe_minsep_as>2.0].copy()
print("novelty post-dedupe",len(nov),flush=True)
if len(nov):
    q=nov[["ra","dec"]].copy(); q["sid"]=nov.source_id.astype(str)
    q.to_csv(W/"skydex_query_novelty.csv",index=False)
    cmd=[".venv/bin/python","code/skydex/match.py","--csv",str(W/"skydex_query_novelty.csv"),"--ra-col","ra","--dec-col","dec","--id-col","sid","--radius","5","--out",str(W/"skydex_matches_novelty.csv")]
    r=subprocess.run(cmd,capture_output=True,text=True,cwd=str(ROOT))
    print("skydex rc",r.returncode,r.stdout[-500:],r.stderr[-500:],flush=True)
    matched_ids=set()
    mp=W/"skydex_matches_novelty.csv"
    if mp.exists():
        try:
            sd=pd.read_csv(mp,dtype=str)
            if len(sd) and "sid" in sd: matched_ids=set(sd.sid.astype(str))
        except Exception as e: print("skydex parse",e,flush=True)
    nov=nov[~nov.source_id.astype(str).isin(matched_ids)].copy()
    nov["novelty_pass"]=True
nov.to_csv(W/"novelty_candidates.csv",index=False)
summary=dict(counts=counts,gal_uniq=int(len(gal)),qso_uniq=int(len(qso)),gum_rows=int(len(gum)),spec_coalesced=int(len(spec)),
  matched_le2=int(len(M)),matched_le1=int((M.tier=="primary").sum()) if len(M) else 0,
  verdicts=(M.verdict.value_counts().to_dict() if len(M) else {}),planted=f"{planted_ok}/20",novelty=int(len(nov)),
  endpoint=can.get("endpoint_final"),ap_fetch_status=AP_STATUS)
(W/"match_summary.json").write_text(json.dumps(summary,indent=1,default=str))
print(json.dumps(summary,indent=1,default=str)[:4000],flush=True)
