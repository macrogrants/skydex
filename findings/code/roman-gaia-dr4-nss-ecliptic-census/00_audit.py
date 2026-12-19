import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# 00 audit (RULES sec1): boxes from sibling footprint_audit.csv +0.1deg; coverage from
# on-disk exposure indices only; novelty grep audit. No NSS query, no counts of NSS.
import hashlib, json
import numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_eclipticnss"); os.makedirs(W,exist_ok=True)
def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda: f.read(1<<20), b""): h.update(b)
    return h.hexdigest()
audit=pd.read_csv(os.path.join(ROOT,"work/muse_gaiadr4ecliptic/footprint_audit.csv"))
meta=pd.read_csv(os.path.join(ROOT,"work/muse_gaiadr4ecliptic/roman_sample_meta.csv"))
boxes=[]
for _,r in audit.iterrows():
    field=r["field"]
    # audit field names: s1020_pXX, 1083_orion_irvar, 1083_303stare -> normalize
    if field.startswith("1083_orion"): field="1083_orion"
    if field.startswith("1083_303"): field="1083_303"
    boxes.append(dict(field=field, prog1020_1083=r["prog"],
        ra1=r.ra_min-0.1, ra2=r.ra_max+0.1, dec1=r.dec_min-0.1, dec2=r.dec_max+0.1,
        master_nrows=int(r.nrows), master_nquality=(None if pd.isna(r.n_quality_sn10_n3) else int(r.n_quality_sn10_n3)),
        mjd_median_audit=r.mjd_median))
boxes=pd.DataFrame(boxes)
# sample meta merge
mm=meta.set_index("field")
boxes["roman_sample_n"]=[int(mm.loc[f,"n_sample"]) if f in mm.index else None for f in boxes.field]
boxes["mjd_median_sample"]=[float(mm.loc[f,"mjd_median"]) if f in mm.index else None for f in boxes.field]
boxes["box_area_deg2"]=(boxes.ra2-boxes.ra1)*np.cos(np.radians((boxes.dec1+boxes.dec2)/2))*(boxes.dec2-boxes.dec1)
boxes.to_csv(os.path.join(W,"boxes.csv"),index=False)

# exposure-index coverage
rows=[]
# 1020
e1020=pd.read_csv(os.path.join(ROOT,"data/index/exposures_1020.csv"))
unassigned=0
for _,b in boxes[boxes.field.str.startswith("s1020")].iterrows():
    m=e1020[(e1020.target_ra>=b.ra1)&(e1020.target_ra<=b.ra2)&(e1020.target_dec>=b.dec1)&(e1020.target_dec<=b.dec2)]
    rows.append(dict(field=b.field, prog="1020", n_exposures=len(m), filters=";".join(sorted(m.filt.astype(str).unique())) if len(m) else "",
                     date_min=(m.mjd_mid.min() if len(m) else None), date_max=(m.mjd_mid.max() if len(m) else None),
                     quality_ok=int((m.quality=="OK").sum()) if len(m) else 0))
assigned=set()
for _,b in boxes[boxes.field.str.startswith("s1020")].iterrows():
    m=e1020[(e1020.target_ra>=b.ra1)&(e1020.target_ra<=b.ra2)&(e1020.target_dec>=b.dec1)&(e1020.target_dec<=b.dec2)]
    assigned.update(m.index.tolist())
unassigned=len(e1020)-len(assigned)
# 1083 Orion
boi=pd.read_csv(os.path.join(ROOT,"work/irvar/l4/orion_index.csv"))
# unique exposures: stem before _wfiNN_<filt>
stem=boi["file"].astype(str).str.replace(r"_wfi\d+_.*$","",regex=True)
rows.append(dict(field="1083_orion", prog="1083", n_exposures=int(stem.nunique()),
                 filters=";".join(sorted(boi["instrument.optical_element"].astype(str).unique())),
                 date_min=boi["exposure.start_time"].min(), date_max=boi["exposure.start_time"].max(),
                 quality_ok=int((boi["exposure.engineering_quality"]=="OK").sum())))
# 1083 303
b303=pd.read_csv(os.path.join(ROOT,"work/trapezium/l2_index_1083.csv"))
# l2_index_1083 also carries the Orion visit (r0108303...); 303 stare = r0108301... prefixes only
b303=b303[b303["file"].astype(str).str.startswith("r0108301")].copy()
stem303=b303["file"].astype(str).str.replace(r"_wfi\d+_.*$","",regex=True)
rows.append(dict(field="1083_303", prog="1083", n_exposures=int(stem303.nunique()),
                 filters=";".join(sorted(b303.filt.astype(str).unique())),
                 date_min=b303.start.min(), date_max=b303.start.max(),
                 quality_ok=int((b303.quality=="OK").sum()) if "quality" in b303 else int(len(b303))))
cov=pd.DataFrame(rows)
cov=cov.merge(boxes[["field","box_area_deg2","master_nrows","roman_sample_n"]],on="field",how="left")
cov["sample_density_per_deg2_box"]=cov.roman_sample_n/cov.box_area_deg2
cov.to_csv(os.path.join(W,"coverage.csv"),index=False)
print(cov.to_string(index=False))
print("1020 exposures total=%d assigned=%d unassigned(to any box)=%d"%(len(e1020),len(assigned),unassigned))
print("1083_303 detector-rows=%d unique-exposures=%d"%(len(b303),stem303.nunique()))
print("LABELS: 1020 n_exposures=unique exp ids in exposures_1020.csv by target-in-box; "
      "1083_orion n_exposures=unique stems, quality_ok=detector-rows OK; 1083_303 n_exposures=unique stems, quality_ok=detector-rows OK")

# novelty grep audit (recorded, no inference beyond text)
def grep_count(path, pats):
    if not os.path.exists(path): return {}
    txt=open(path,errors="ignore").read()
    return {p:int(txt.count(p)) for p in pats}
pats=["nss_two_body_orbit","bh_two_body_orbit","nss_multiple_orbits","1020","1083"]
nov={}
for name,path in [("gaiadr4ecliptic_RULES","work/muse_gaiadr4ecliptic/RULES.md"),
                  ("gaia4nss_RULES","work/muse_gaia4nss/RULES.md"),
                  ("kepnss4_RULES","work/muse_kepnss4/RULES.md")]:
    nov[name]=grep_count(os.path.join(ROOT,path),pats)
tk=os.path.join(ROOT,"work/muse_gaiadr4sso/tracklets.csv")
nov["tracklets_exists"]=os.path.exists(tk)
if os.path.exists(tk):
    t=pd.read_csv(tk); nov["tracklets_n"]=len(t); nov["tracklets_prog"]=sorted(t.prog.astype(str).unique().tolist()) if "prog" in t else []
hl=os.path.join(ROOT,"work/muse_gaiadr4ecliptic/headline_shortlist.csv")
nov["gaiadr4ecliptic_headline_exists"]=os.path.exists(hl)
if os.path.exists(hl):
    h=pd.read_csv(hl); nov["gaiadr4ecliptic_headline_n"]=len(h)
nov["sibling_footprint_audit_sha256"]=sha(os.path.join(ROOT,"work/muse_gaiadr4ecliptic/footprint_audit.csv"))
nov["bh_cache_sha256"]=sha(os.path.join(ROOT,"work/muse_gaia4nss/raw/bh_all.csv"))
nov["exo_cache_sha256"]=sha(os.path.join(ROOT,"work/muse_gaia4nss/raw/exo_joined_all.csv"))
json.dump(nov,open(os.path.join(W,"novelty_audit.json"),"w"),indent=1,default=str)
print(json.dumps(nov,indent=1,default=str))
print("AUDIT DONE")
