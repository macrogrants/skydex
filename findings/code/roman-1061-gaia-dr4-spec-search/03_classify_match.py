import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, datetime, pathlib, math, json
sys.path.insert(0,str(pathlib.Path(__file__).parent))
import pandas as pd, numpy as np
from scipy.spatial import cKDTree
from taplib import tapdf, MODE
ROOT=pathlib.Path(__file__).resolve().parents[2]
OUT=ROOT/"work/muse_gaiadr41061spec"; RAW=OUT/"raw"; RAW.mkdir(parents=True,exist_ok=True)
LOG=OUT/"classify_log.txt"; open(LOG,"w").close()
def log(m):
    line="["+datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")+"] "+m
    print(line,flush=True)
    with open(LOG,"a") as f: f.write(line+"\n")
CRA,CDEC=52.67917,-52.53056
canary=(OUT/"canary_verdict.txt").read_text().strip() if (OUT/"canary_verdict.txt").exists() else "MISSING"
def stub_counts(status):
    summary={"status":status,"canary":canary,"spec_union":0,"roman_matched_1as":0,"headline_candidates_H":0,
             "headline_unknown":0,"known":0,"not_checked_known":0,"shifted_roman_matches_1as":0}
    (OUT/"summary_counts.json").write_text(json.dumps(summary,indent=1))
    pd.DataFrame(columns=["source_id","ra","dec","assigned_class","z_assigned","roman_sep_as","headline_H","label"]).to_csv(OUT/"verdicts.csv",index=False)
    (OUT/"planted_test.txt").write_text("NOT RUN (canary NOT_CHECKED path)\n")
    log(f"NOT_CHECKED path summary={summary}")
if canary!="PASS":
    stub_counts("NOT_CHECKED"); raise SystemExit(0)

# ---------- planted test (frozen, offline classifier logic) ----------
def classify_row(p_gal,p_qso,in_gal,in_qso,in_gumgal,in_gumqso,z_ugc,z_qsoc,z_qsoc_prob,star_prob,has_roman):
    # returns (assigned_class, z, H_pass, reason) applying frozen H1/H2/H6/H4 in order
    if star_prob is not None and np.isfinite(star_prob) and star_prob>0.9:
        return ("STELLAR-VETO",None,False,"H6 stellar veto")
    if in_gal or in_qso:
        pg=p_gal if (in_gal and p_gal is not None and np.isfinite(p_gal)) else -1
        pq=p_qso if (in_qso and p_qso is not None and np.isfinite(p_qso)) else -1
        if in_gal and in_qso and abs(pg-pq)<=0.1:
            cls="QSO" if pq>=pg else "GALAXY"; amb="BOTH/AMBIG "
        elif pq>=pg: cls="QSO"; amb=""
        else: cls="GALAXY"; amb=""
        prob=max(pg,pq)
        if cls=="QSO":
            z=z_qsoc
            if z_qsoc_prob is not None and np.isfinite(z_qsoc_prob) and z_qsoc_prob<0.5:
                return (amb+cls,z,False,"H2 qsoc_prob<0.5")
            if amb and not (z is not None and np.isfinite(z)): z=z_ugc
        else:
            z=z_ugc
        if prob<0.5: return (amb+cls,z,False,"H2 prob<0.5")
        if z is None or not np.isfinite(z): return (amb+cls,z,False,"H2 no finite z")
        if not has_roman: return (amb+cls,z,False,"H4 no Roman counterpart")
        return (amb+cls,z,True,"H1-H4 pass (H5/H6 checked caller-side)")
    if in_gumgal: return ("GUM-GALAXY",None,False,"H1 gum-only")
    if in_gumqso: return ("GUM-QSO",None,False,"H1 gum-only")
    return ("GRAVLENS-ONLY",None,False,"H1 gravlens-only")
planted=[
 ("planted_a_qso_pass",dict(p_gal=0.001,p_qso=0.99,in_gal=False,in_qso=True,in_gumgal=False,in_gumqso=False,z_ugc=None,z_qsoc=1.2,z_qsoc_prob=0.99,star_prob=0.001,has_roman=True),True),
 ("planted_b_prob04_fail",dict(p_gal=0.4,p_qso=0.3,in_gal=True,in_qso=False,in_gumgal=False,in_gumqso=False,z_ugc=0.5,z_qsoc=None,z_qsoc_prob=None,star_prob=0.01,has_roman=True),False),
 ("planted_c_stellar_veto",dict(p_gal=0.001,p_qso=0.99,in_gal=False,in_qso=True,in_gumgal=False,in_gumqso=False,z_ugc=None,z_qsoc=1.2,z_qsoc_prob=0.99,star_prob=0.95,has_roman=True),False),
 ("planted_d_no_roman_fail",dict(p_gal=0.99,p_qso=0.001,in_gal=True,in_qso=False,in_gumgal=False,in_gumqso=False,z_ugc=0.06,z_qsoc=None,z_qsoc_prob=None,star_prob=0.001,has_roman=False),False),
 ("planted_e_gumonly_fail",dict(p_gal=None,p_qso=None,in_gal=False,in_qso=False,in_gumgal=True,in_gumqso=False,z_ugc=0.06,z_qsoc=None,z_qsoc_prob=None,star_prob=None,has_roman=True),False),
]
plines=[]; pok=True
for nm,kw,exp in planted:
    cls,z,h,why=classify_row(**kw)
    ok=(h==exp); pok=pok and ok
    plines.append(f"{nm}: class={cls} z={z} H={h} expect={exp} {'PASS' if ok else 'FAIL'} ({why})")
(OUT/"planted_test.txt").write_text("\n".join(plines)+"\n")
log("PLANTED:\n"+"\n".join(plines))
if not pok:
    log("PLANTED TEST FAILED -> stopping before draft"); raise SystemExit(2)

# ---------- load spec unions ----------
def load(nm):
    p=OUT/nm
    if not p.exists(): return pd.DataFrame()
    return pd.read_csv(p,dtype={"source_id":str})
gal=load("spec_galaxy_union.csv"); qso=load("spec_qso_union.csv")
gumgal=load("spec_gumgalaxy.csv"); gumqso=load("spec_gumqso.csv"); grav=load("spec_gravlens.csv")
log(f"gal={len(gal)} qso={len(qso)} gumgal={len(gumgal)} gumqso={len(gumqso)} grav={len(grav)}")
ids=set()
for d in (gal,qso,gumgal,gumqso,grav):
    if len(d) and "source_id" in d: ids.update(d.source_id.astype(str))
log(f"spec union unique ids={len(ids)}")

# ---------- ap_class fetch (chunks 1000, split-on-failure; cached) ----------
APDIR=OUT/"apclass_chunks"; APDIR.mkdir(exist_ok=True)
def chunk_fetch(idlist,tag):
    cache=APDIR/f"{tag}.csv"
    if cache.exists():
        d=pd.read_csv(cache,dtype={"source_id":str}); log(f"apclass {tag} cached n={len(d)}"); return d
    q="SELECT source_id,classlabel_dsc_joint,classprob_dsc_combmod_star,classprob_dsc_combmod_galaxy,classprob_dsc_combmod_quasar FROM gaiadr4.ap_class WHERE source_id IN ("+",".join(idlist)+")"
    d=tapdf(q,tries=3)
    if d is None:
        if len(idlist)>100:
            h=len(idlist)//2; log(f"apclass {tag} len={len(idlist)} FAILED -> split {h}/{len(idlist)-h}")
            a=chunk_fetch(idlist[:h],tag+"_a"); b=chunk_fetch(idlist[h:],tag+"_b")
            parts=[x for x in (a,b) if x is not None]
            d=pd.concat(parts,ignore_index=True) if parts else None
            if d is not None: d.to_csv(cache,index=False)
            return d
        log(f"apclass {tag} FAILED terminal :: fetch_failed"); return None
    d["source_id"]=d.source_id.astype(str); d.to_csv(cache,index=False)
    log(f"apclass {tag} OK n={len(d)} endpoint={MODE[0]}")
    return d
ap_parts=[]; ap_failed_ids=[]
# Amendment A2: ap_class fetch restricted to gal/qso primary ids (only ids that can pass H1);
# chunk 250 (AIP submit proxy timeouts at 500-1000 ids observed 2026-12-14).
ap_ids=set()
for d0 in (gal,qso):
    if len(d0) and "source_id" in d0: ap_ids.update(d0.source_id.astype(str))
if ap_ids:
    idl=sorted(ap_ids)
    for i in range(0,len(idl),250):
        d=chunk_fetch(idl[i:i+250],f"c{i//250:03d}")
        if d is None: ap_failed_ids.extend(idl[i:i+250])
        elif len(d): ap_parts.append(d)
ap=pd.concat(ap_parts,ignore_index=True).drop_duplicates(subset=["source_id"]) if ap_parts else pd.DataFrame(columns=["source_id","classprob_dsc_combmod_star"])
ap.to_csv(OUT/"apclass_matched.csv",index=False)
log(f"ap_class fetched rows={len(ap)} failed_chunk_ids={len(ap_failed_ids)} note=split chunks may be partial, see log")

# ---------- build combined spec table ----------
rows={}
def put(df,src):
    if not len(df): return
    for _,r in df.iterrows():
        sid=str(r.source_id)
        e=rows.setdefault(sid,{"source_id":sid,"ra":np.nan,"dec":np.nan,"ref_epoch":np.nan,"pmra":np.nan,"pmdec":np.nan,
                                "phot_g_mean_mag":np.nan,"in_gal":False,"in_qso":False,"in_gumgal":False,"in_gumqso":False,"in_grav":False,
                                "p_gal":np.nan,"p_qso":np.nan,"z_ugc":np.nan,"z_qsoc":np.nan,"z_qsoc_prob":np.nan,"gum_z":np.nan})
        e["ra"]=float(r.ra); e["dec"]=float(r.dec)
        for c in ("ref_epoch","pmra","pmdec","phot_g_mean_mag"):
            if c in r and pd.notna(r[c]): e[c]=float(r[c])
        if src=="gal":
            e["in_gal"]=True; e["p_gal"]=float(r.classprob_dsc_combmod_galaxy); e["p_qso"]=float(r.classprob_dsc_combmod_quasar); e["z_ugc"]=float(r.redshift_ugc)
        elif src=="qso":
            e["in_qso"]=True
            if not e["in_gal"]: e["p_gal"]=float(r.classprob_dsc_combmod_galaxy); e["p_qso"]=float(r.classprob_dsc_combmod_quasar)
            else: e["p_qso"]=max(e["p_qso"] if np.isfinite(e["p_qso"]) else -1,float(r.classprob_dsc_combmod_quasar))
            e["z_qsoc"]=float(r.redshift_qsoc)
            if "redshift_qsoc_prob" in r and pd.notna(r.redshift_qsoc_prob): e["z_qsoc_prob"]=float(r.redshift_qsoc_prob)
        elif src=="gumgal": e["in_gumgal"]=True; e["gum_z"]=float(r.redshift)
        elif src=="gumqso": e["in_gumqso"]=True; e["gum_z"]=float(r.redshift)
        elif src=="grav": e["in_grav"]=True
put(gal,"gal"); put(qso,"qso"); put(gumgal,"gumgal"); put(gumqso,"gumqso"); put(grav,"grav")
spec=pd.DataFrame(rows.values())
star_map={}
if len(ap) and "classprob_dsc_combmod_star" in ap:
    star_map=dict(zip(ap.source_id.astype(str),ap.classprob_dsc_combmod_star))
spec["ap_star_prob"]=[star_map.get(s,np.nan) for s in spec.source_id]
spec["ap_fetched"]=[s in star_map for s in spec.source_id]
log(f"combined spec rows={len(spec)}")

# ---------- Roman master (frozen sample + 1as grid dedupe) ----------
COLS=["ra","dec","f2_f158","e2_f158","ext_f158","fwhm_f158","f2_f062","e2_f062","f2_f213","e2_f213"]
rom=pd.read_parquet(ROOT/"work/muse_compactgal/master/1061_0.parquet",columns=COLS)
def mag(f): return 31.4-2.5*np.log10(np.where(f>0,f,np.nan))
rom["m158"]=mag(rom.f2_f158.values); rom["m062"]=mag(rom.f2_f062.values); rom["m213"]=mag(rom.f2_f213.values)
rom["snr158"]=rom.f2_f158/rom.e2_f158
m=np.isfinite(rom.m158.values)&np.isfinite(rom.snr158.values)&(rom.snr158.values>=5)
r=rom.loc[m].copy()
log(f"roman master={len(rom)} finite m158 snr>=5={len(r)}")
# grid-bucket 1as dedupe, highest snr first
cosd=math.cos(math.radians(CDEC))
r["xas"]=(r.ra.values-CRA)*cosd*3600.0; r["yas"]=(r.dec.values-CDEC)*3600.0
order=np.argsort(-r.snr158.values)
r_sorted=r.iloc[order]
buckets={}; keep_idx=[]
xs=r_sorted.xas.values; ys=r_sorted.yas.values; idxs=r_sorted.index.values
for k in range(len(r_sorted)):
    bx,by=int(math.floor(xs[k])),int(math.floor(ys[k]))
    dup=False
    for gx in (bx-1,bx,bx+1):
        for gy in (by-1,by,by+1):
            for (px,py) in buckets.get((gx,gy),()):
                if (px-xs[k])**2+(py-ys[k])**2<1.0: dup=True; break
            if dup: break
        if dup: break
    if dup: continue
    buckets.setdefault((bx,by),[]).append((xs[k],ys[k])); keep_idx.append(idxs[k])
romd=rom.loc[keep_idx].copy()
romd["c062_158"]=romd.m062-romd.m158; romd["c158_213"]=romd.m158-romd.m213
romd.to_parquet(OUT/"roman_deduped_sample.parquet",index=False)
log(f"roman deduped sample={len(romd)}")

# ---------- match spec->Roman (PM prop if |pm|>10) ----------
def xyz(ra,dec):
    rr=np.radians(np.asarray(ra,float)); dd=np.radians(np.asarray(dec,float))
    return np.c_[np.cos(dd)*np.cos(rr),np.cos(dd)*np.sin(rr),np.sin(dd)]
tree=cKDTree(xyz(romd.ra.values,romd.dec.values))
def match_positions(ra,dec):
    dist,_=tree.query(xyz(ra,dec),k=1)
    return dist*206265.0
# propagated positions
pra=spec.ra.values.copy(); pdec=spec.dec.values.copy(); propagated=np.zeros(len(spec),bool)
pmra=np.nan_to_num(spec.pmra.values); pmdec=np.nan_to_num(spec.pmdec.values); refe=np.nan_to_num(spec.ref_epoch.values,nan=2017.5)
big=(np.abs(pmra)>10)|(np.abs(pmdec)>10)
if big.any():
    dt=(2026.82-refe[big])
    pdec[big]=pdec[big]+pmdec[big]*dt/3600e3
    pra[big]=pra[big]+pmra[big]*dt/(3600e3*max(cosd,1e-6))
    propagated[big]=True
spec["ra_prop"]=pra; spec["dec_prop"]=pdec; spec["pm_propagated"]=propagated
spec["roman_sep_as"]=match_positions(pra,pdec)
_,nnidx=tree.query(xyz(pra,pdec),k=1)
rd=romd.iloc[nnidx]
spec["roman_m158"]=rd.m158.values; spec["roman_snr158"]=rd.snr158.values
spec["roman_ext_f158"]=rd.ext_f158.values; spec["roman_fwhm_f158"]=rd.fwhm_f158.values
spec["roman_c062_158"]=rd.c062_158.values; spec["roman_c158_213"]=rd.c158_213.values
spec["roman_ra"]=rd.ra.values; spec["roman_dec"]=rd.dec.values
spec["has_roman_1as"]=spec.roman_sep_as.values<=1.0
# shifted control (+60as Dec) on same sample
spec["shift_sep_as"]=match_positions(pra,pdec+60/3600.0)
spec["shift_has_roman_1as"]=spec.shift_sep_as.values<=1.0
spec["shift_has_roman_2as"]=spec.shift_sep_as.values<=2.0

# ---------- H5 dedupe vs gaia4spec A/B/B2 ----------
h5_note="NOT_CHECKED gaia4spec verdicts_AB.csv absent"
h5_flag=np.zeros(len(spec),bool)
vp=ROOT/"work/muse_gaia4spec/verdicts_AB.csv"
if vp.exists():
    v=pd.read_csv(vp)
    cols=[c.lower() for c in v.columns]
    ra_col=v.columns[cols.index("ra")] if "ra" in cols else None
    dec_col=v.columns[cols.index("dec")] if "dec" in cols else None
    if ra_col and dec_col:
        t2=cKDTree(xyz(v[ra_col].values,v[dec_col].values))
        dd,_=t2.query(xyz(pra,pdec),k=1); h5_flag=(dd*206265.0<=1.0)
        h5_note=f"checked vs {len(v)} gaia4spec A/B/B2 positions; within1as={int(h5_flag.sum())}"
log("H5 "+h5_note)
spec["h5_gaia4spec_1as"]=h5_flag

# ---------- frozen classifier + H gates per row ----------
recs=[]
for _,e in spec.iterrows():
    cls,z,hpre,why=classify_row(
        e.p_gal if np.isfinite(e.p_gal) else None, e.p_qso if np.isfinite(e.p_qso) else None,
        bool(e.in_gal),bool(e.in_qso),bool(e.in_gumgal),bool(e.in_gumqso),
        e.z_ugc if np.isfinite(e.z_ugc) else None, e.z_qsoc if np.isfinite(e.z_qsoc) else None,
        e.z_qsoc_prob if np.isfinite(e.z_qsoc_prob) else None,
        e.ap_star_prob if (e.ap_fetched and np.isfinite(e.ap_star_prob)) else None,
        bool(e.has_roman_1as))
    H=bool(hpre and not e.h5_gaia4spec_1as)
    if hpre and e.h5_gaia4spec_1as: why="H5 gaia4spec within1as"
    recs.append((cls,z,H,why))
spec["assigned_class"]=[r[0] for r in recs]; spec["z_assigned"]=[r[1] for r in recs]
spec["headline_H"]=[r[2] for r in recs]; spec["H_reason"]=[r[3] for r in recs]
spec["assigned_prob"]=[max(e.p_gal if np.isfinite(e.p_gal) else -1, e.p_qso if np.isfinite(e.p_qso) else -1) for _,e in spec.iterrows()]
# ranking frozen: roman snr desc, assigned prob desc, source_id asc
cand=spec[spec.headline_H].copy()
cand=cand.sort_values(["roman_snr158","assigned_prob","source_id"],ascending=[False,False,True]).reset_index(drop=True)
cand["rank"]=np.arange(1,len(cand)+1)
cand.to_csv(OUT/"headline_candidates_ranked.csv",index=False)
spec.to_csv(OUT/"spec_union_classified.csv",index=False)
# counts
h13=spec[(spec.in_gal|spec.in_qso)]
summary={"status":"EXECUTED","canary":canary,"endpoint_02_03":MODE[0],
 "gal_rows":int(len(gal)),"qso_rows":int(len(qso)),"gumgal_rows":int(len(gumgal)),"gumqso_rows":int(len(gumqso)),"grav_rows":int(len(grav)),
 "spec_union":int(len(spec)),
 "class_counts":{str(k):int(v) for k,v in spec.assigned_class.value_counts().items()},
 "roman_matched_1as":int(spec.has_roman_1as.sum()),"roman_matched_2as_ring":int(((spec.roman_sep_as>1.0)&(spec.roman_sep_as<=2.0)).sum()),
 "shifted_roman_1as":int(spec.shift_has_roman_1as.sum()),"shifted_roman_2as":int(spec.shift_has_roman_2as.sum()),
 "H13_rows":int(len(h13)),"H13_shifted_1as":int(h13.shift_has_roman_1as.sum()) if len(h13) else 0,
 "headline_candidates_H":int(len(cand)),
 "ap_fetched_rows":int(len(ap)),"ap_star_veto":int((spec.ap_fetched&(spec.ap_star_prob>0.9)).sum()),
 "pm_propagated":int(propagated.sum()),"h5_note":h5_note,
 "roman_master_rows":int(len(rom)),"roman_sample_rows":int(len(romd)),
 "planted_pass":bool(pok)}
(OUT/"summary_counts.json").write_text(json.dumps(summary,indent=1))
log(f"SUMMARY {summary}")
print("DONE",summary,flush=True)
