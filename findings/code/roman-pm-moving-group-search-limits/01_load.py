import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
import hashlib, json
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

ROOT = "."
OUT = f"{ROOT}/work/muse_movinggroups"

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def dedupe_flags(df, ref_ra, ref_dec, radius_arcsec=2.0):
    if len(ref_ra) == 0:
        return np.zeros(len(df), dtype=bool)
    cosd = np.cos(np.radians(np.median(df["dec"].to_numpy())))
    tree = cKDTree(np.column_stack([ref_ra * cosd * 3600.0, ref_dec * 3600.0]))
    d, _ = tree.query(np.column_stack([df["ra"].to_numpy() * cosd * 3600.0,
                                       df["dec"].to_numpy() * 3600.0]), k=1)
    return d <= radius_arcsec

prov = {}

# COSMOS bulk
p = f"{ROOT}/work/pm/cosmos/products/cosmos_pm_stars.csv"
prov["cosmos_pm_stars"] = {"path": p, "sha256": sha(p)}
c = pd.read_csv(p, usecols=["name", "ra_roman", "dec_roman", "t_roman",
                            "pmra_cosdec", "pmdec", "pm_err"])
c = c.rename(columns={"ra_roman": "ra", "dec_roman": "dec",
                      "pmra_cosdec": "pmra", "t_roman": "t_roman"})
c.insert(0, "field", "COSMOS"); c["id"] = c["name"].astype(str)
prov["cosmos_n_raw"] = int(len(c))

# Kepler second-pass bulk
p2 = f"{ROOT}/work/pm/kepler_p1/products/kepler_confirmed_all.csv"
prov["kepler_confirmed_all_p1"] = {"path": p2, "sha256": sha(p2)}
k = pd.read_csv(p2, usecols=["idx", "rra", "rdec", "pmE", "pmN", "sE", "sN"])
k = k.rename(columns={"rra": "ra", "rdec": "dec", "pmE": "pmra", "pmN": "pmdec"})
k.insert(0, "field", "Kepler"); k["id"] = "K" + k["idx"].astype(str)
k["t_roman"] = 2026.8  # field epoch 2026-10-09/11-03 (pm HANDOFF); only used if a finalist triggers Gaia
k["pm_err"] = np.sqrt((k["sE"] ** 2 + k["sN"] ** 2) / 2.0)
prov["kepler_n_raw"] = int(len(k))

dfs = []
for df in (c, k):
    before = len(df)
    ok = np.isfinite(df[["ra", "dec", "pmra", "pmdec"]].to_numpy()).all(axis=1)
    df2 = df[ok].copy()
    prov[f"{df['field'].iloc[0]}_dropped_nonfinite"] = int(before - len(df2))
    dfs.append(df2)

# --- dedupe flags (published subsets; flagged, never re-claimed) ---
# (i) COSMOS final vetted list by name
cf = pd.read_csv(f"{ROOT}/work/pm/cosmos/products/cosmos_candidates_final.csv",
                 usecols=["name"])
cosmos_final = set(cf["name"].astype(str))
# (ii) Kepler 772-list by position <=2"
k772 = pd.read_csv(f"{ROOT}/work/pm/kepler_p1/products/kepler_candidates.csv",
                   usecols=["rra", "rdec"])
# (iii) muse_widepairs published pairs (all passing tables), by position <=2"
wp_ra, wp_dec = [], []
for fn in ["pairs_passing_primary.csv"]:
    fp = f"{ROOT}/work/muse_widepairs/tables/{fn}"
    if os.path.exists(fp):
        t = pd.read_csv(fp)
        for ac, dc in [("ra_a", "dec_a"), ("ra_b", "dec_b")]:
            if ac in t.columns:
                wp_ra.append(t[ac].to_numpy(float)); wp_dec.append(t[dc].to_numpy(float))
wp_ra = np.concatenate(wp_ra) if wp_ra else np.array([])
wp_dec = np.concatenate(wp_dec) if wp_dec else np.array([])

for df in dfs:
    if df["field"].iloc[0] == "COSMOS":
        df["in_cosmos_final"] = df["name"].astype(str).isin(cosmos_final)
        df["in_kepler772"] = False
    else:
        df["in_cosmos_final"] = False
        df["in_kepler772"] = dedupe_flags(df, k772["rra"].to_numpy(float),
                                          k772["rdec"].to_numpy(float))
    df["in_widepairs"] = dedupe_flags(df, wp_ra, wp_dec)

all_df = pd.concat(dfs, ignore_index=True)
all_df.to_parquet(f"{OUT}/samples.parquet", index=False)
prov["n_final"] = {f: int((all_df["field"] == f).sum()) for f in ["COSMOS", "Kepler"]}
prov["dedupe_counts"] = {
    f: {col: int(all_df.loc[all_df["field"] == f, col].sum())
        for col in ["in_cosmos_final", "in_kepler772", "in_widepairs"]}
    for f in ["COSMOS", "Kepler"]}
with open(f"{OUT}/provenance.json", "w") as f:
    json.dump(prov, f, indent=1)
print(json.dumps(prov, indent=1))
