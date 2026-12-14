import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
# Counts/schema/magnitude-range inventory ONLY. No Gaia residual, no curvature.
import numpy as np, pandas as pd, json, glob
import pyarrow.parquet as pq
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "work/muse_m13nonlin/audit.txt")
W = os.path.join(ROOT, "work/muse_m13nonlin"); os.makedirs(W, exist_ok=True)
lines = []
def p(s=""):
    print(s, flush=True); lines.append(str(s))

def schema(path):
    pf = pq.ParquetFile(path)
    return pf.schema_arrow.names, pf.metadata.num_rows

for label, path in [
    ("startable", "work/m13/results/startable.parquet"),
    ("dr4matched", "work/muse_gaiadr4m13/results/roman_dr4_matched.parquet"),
    ("control_pool_bf", "work/muse_m13brightflux/results/control_pool.csv"),
]:
    full = os.path.join(ROOT, path)
    if path.endswith(".parquet"):
        names, n = schema(full); p(f"{label}: {path} rows={n} cols={len(names)}")
        p(" cols=" + ",".join(names))
    else:
        p(f"{label}: {path} exists={os.path.exists(full)}")

st_path = os.path.join(ROOT, "work/m13/results/startable.parquet")
cols = ["sid","ra","dec","x","y","mag","m_f146","e_f146","med_psf","med_ap02","med_ap04",
        "nn","sat_frac","qual","is_ext","sharp","det","date","r_arcmin","both_dates","nvalid"]
cols = [c for c in cols if c in pq.ParquetFile(st_path).schema_arrow.names]
st = pd.read_parquet(st_path, columns=cols)
p(f"startable read cols={cols} n={len(st)}")
for c in ["date","det"]:
    if c in st: p(f" counts by {c}:\n{st[c].value_counts(dropna=False).sort_index().to_string()}")
if "date" in st and "det" in st:
    p(" counts by date x det:\n" + st.groupby(["date","det"]).size().unstack(fill_value=0).to_string())
for c in ["mag","m_f146","sat_frac","nn","sharp","r_arcmin"]:
    if c in st and pd.api.types.is_numeric_dtype(st[c]):
        v = pd.to_numeric(st[c], errors="coerce").values
        q = np.nanpercentile(v, [0,1,5,25,50,75,95,99,100]) if np.isfinite(v).any() else []
        p(f" {c}: quantiles 0,1,5,25,50,75,95,99,100 = {np.round(q,3)} finite={np.isfinite(v).sum()}")
if "m_f146" in st:
    for lo,hi in [(14,16),(16,17),(17,18),(18,19),(19,20),(20,21),(21,22)]:
        m = (st.m_f146>=lo)&(st.m_f146<hi)
        extra = ""
        if "sat_frac" in st: extra += f" sat0={(st.sat_frac[m]==0).sum()}"
        if "nn" in st: extra += f" nn>=2.5={(st.nn[m]>=2.5).sum()} nn>=1.5={(st.nn[m]>=1.5).sum()}"
        if "date" in st:
            for d in sorted(st.date.dropna().unique()):
                mm = m & (st.date==d); extra += f" d{d}={mm.sum()}"
        p(f" m_f146 [{lo},{hi}): n={m.sum()}{extra}")
for c in ["qual","is_ext","both_dates"]:
    if c in st: p(f" {c}: {st[c].value_counts(dropna=False).head(8).to_dict()}")

dr_path = os.path.join(ROOT, "work/muse_gaiadr4m13/results/roman_dr4_matched.parquet")
drnames = pq.ParquetFile(dr_path).schema_arrow.names
drc = [c for c in ["dr4_matched03","dr4_ambig","dr4_sep","dr4_phot_g_mean_mag","dr4_bp_rp","dr4_source_id","dr4_is_vari","roman_idx","ra","dec","sid","det"] if c in drnames]
dr = pd.read_parquet(dr_path, columns=drc)
p(f"dr4matched n={len(dr)} cols={drc}")
for c in ["dr4_matched03","dr4_ambig","dr4_is_vari"]:
    if c in dr: p(f" {c}: {dr[c].value_counts(dropna=False).head(5).to_dict()}")
for c in ["dr4_phot_g_mean_mag","dr4_bp_rp","dr4_sep"]:
    if c in dr:
        v = pd.to_numeric(dr[c], errors="coerce").values
        p(f" {c}: finite={np.isfinite(v).sum()} quantiles={np.round(np.nanpercentile(v,[0,1,5,50,95,99,100]),3) if np.isfinite(v).any() else []}")

# exposures index summary (counts only)
try:
    e = pd.read_csv(os.path.join(ROOT, "data/index/exposures_1055.csv"))
    p(f"exposures_1055 rows={len(e)}")
    p(e.groupby(["filt","dither"]).size().to_string())
    p(" F146 NONE by date-prefix:\n" + e[(e.filt=="F146")].assign(pre=e.exp.str[:15]).groupby("pre").size().to_string())
    p(f" exptimes unique={sorted(e.exptime.unique())}")
except Exception as ex:
    p(f"exposures read failed: {ex}")

# m13bf slim inventory (counts/files only)
slim = sorted(glob.glob(os.path.join(ROOT, "work/muse_m13bf/cat_slim1055/*")))
p(f"m13bf cat_slim1055 files={len(slim)} total_bytes={sum(os.path.getsize(s) for s in slim)}")
if slim[:3]:
    for s in slim[:3]: p(" slim sample: " + os.path.basename(s))
    try:
        pf = pq.ParquetFile(slim[0]); p(f" slim0 cols={pf.schema_arrow.names} rows={pf.metadata.num_rows}")
    except Exception as ex: p(f" slim0 read failed {ex}")
# brightflux transform (quoted, read-only input)
try:
    info = json.load(open(os.path.join(ROOT, "work/muse_m13brightflux/results/catalogue_info.json")))
    p(f"brightflux coef_mf146={info.get('coef_mf146')} sigma={info.get('sigma_ctrl')} n_C={info.get('n_C')}")
except Exception as ex:
    p(f"brightflux info failed {ex}")

open(OUT, "w").write("\n".join(lines)+"\n")
p("DONE audit")
