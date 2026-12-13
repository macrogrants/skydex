import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import glob, json, re
import pandas as pd, numpy as np, pyarrow.parquet as pq

OUT="work/muse_gaiadr4ecliptic"
rows=[]
# 1020 ucd masters
for p in sorted(glob.glob("work/ucd/s1020_p*/master.parquet")):
    field=p.split("/")[-2]
    cols=["ra","dec","n","nep","nexp","ndpos","nn"]
    pf=pq.ParquetFile(p)
    names=pf.schema_arrow.names
    sncols=[c for c in names if c.startswith("snmax_")]
    extcols=[c for c in names if c.startswith("ext_")]
    t=pq.read_table(p, columns=[c for c in cols+sncols+extcols if c in names]).to_pandas()
    snmax=t[sncols].max(axis=1) if sncols else pd.Series(np.nan,index=t.index)
    q = (snmax>=10) & (t["n"]>=3)
    rows.append(dict(field=field, prog="1020", source=p, nrows=len(t),
        ra_min=float(t.ra.min()), ra_max=float(t.ra.max()), dec_min=float(t.dec.min()), dec_max=float(t.dec.max()),
        n_quality_sn10_n3=int(q.sum()), mjd_median=float(pq.read_table(p, columns=["mjd"])["mjd"].to_pandas().median()) if "mjd" in names else np.nan))
    print(rows[-1], flush=True)
# Orion 1083 irvar master
p="work/irvar/master/orion_master.parquet"
pf=pq.ParquetFile(p); names=pf.schema_arrow.names
print("orion cols sample", names[:30], flush=True)
cols=[c for c in ["ra","dec","ndet"] if c in names]
t=pq.read_table(p, columns=cols).to_pandas()
# sn per filter from f/e
fcols=[c for c in names if c.startswith("f_") and not c.startswith("fmin") and not c.startswith("fmax")]
ecols=["e_"+c[2:] for c in fcols if "e_"+c[2:] in names]
snmax=None
for fc,ec in zip(fcols,ecols):
    s=pq.read_table(p, columns=[fc,ec]).to_pandas()
    v=s[fc].values/s[ec].values
    snmax=v if snmax is None else np.fmax(snmax, np.where(np.isfinite(v), v, -np.inf))
q=(snmax>=10) & (t["ndet"].values>=2)
rows.append(dict(field="1083_orion_irvar", prog="1083", source=p, nrows=len(t),
    ra_min=float(t.ra.min()), ra_max=float(t.ra.max()), dec_min=float(t.dec.min()), dec_max=float(t.dec.max()),
    n_quality_sn10_n3=int(q.sum()), mjd_median=np.nan))
print(rows[-1], flush=True)
# 303 field footprint from trapezium s_region polygons (detector outlines, one exposure used as representative; all exposures same pointing)
tz=pd.read_csv("work/trapezium/l2_index_1083.csv")
sub=tz[tz.ra_ref>200].copy()
print("303 detexposures", len(sub), "exposures", sub.file.str.rsplit("_wfi",n=1).str[0].nunique(), flush=True)
def parse_poly(s):
    nums=[float(x) for x in re.findall(r"-?\d+\.\d+", s.split("POLYGON ICRS")[1])] if "POLYGON" in s else []
    return list(zip(nums[0::2], nums[1::2]))
allpts=[]
for s in sub.s_region.dropna().unique():
    allpts += parse_poly(s)
pts=np.array(allpts)
print("303 polygon extent ra", pts[:,0].min(), pts[:,0].max(), "dec", pts[:,1].min(), pts[:,1].max(), flush=True)
rows.append(dict(field="1083_303stare", prog="1083", source="work/trapezium/l2_index_1083.csv s_region union (all detector-exposures)",
    nrows=int(sub.file.nunique()), ra_min=float(pts[:,0].min()), ra_max=float(pts[:,0].max()),
    dec_min=float(pts[:,1].min()), dec_max=float(pts[:,1].max()), n_quality_sn10_n3=-1, mjd_median=np.nan))
# sibling scope files existence / fields mentioned
checks=[]
for name,path in [("gaia4new","work/muse_gaia4new/RULES.md"),("gaia4var","work/muse_gaia4var/RULES.md"),("gaia4pm","work/muse_gaia4pm/RULES.md"),("gaiadr4sso_handoff","work/muse_gaiadr4sso/HANDOFF.md")]:
    try:
        txt=open(path).read()
    except Exception as e:
        txt=f"<missing {e}>"
    checks.append(dict(name=name,path=path,
        has1049="1049" in txt, has1062="1062" in txt, has1084="1084" in txt, has1020="1020" in txt, has1083="1083" in txt,
        firstlines=" | ".join(txt.splitlines()[:3])[:300]))
    print(checks[-1], flush=True)
pd.DataFrame(rows).to_csv(f"{OUT}/footprint_audit.csv", index=False)
json.dump(checks, open(f"{OUT}/sibling_scope_audit.json","w"), indent=1)
print("AUDIT DONE")
