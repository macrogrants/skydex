import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import warnings, glob, re
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from scipy.spatial import cKDTree

# 01b_cells.py: per-prog F158 cell list (chosen visit = max nsrc), L3 keys,
# assign samples to nearest cell centre. Saves cells_<prog>.csv and
# samples prog columns via samples_withcell.csv (all progs).

OUT = "work/muse_jellyfish/results"
S = pd.read_csv(f"{OUT}/samples.csv")

# L3 f158 keys per prog from index (stream once per prog)
keypat = re.compile(r"^roman/public/(\d+)/L3/r\d+_p_v(\d+)_(.+)_f158_coadd\.asdf$")
l3keys = {}
for line in open("data/index/keys.tsv"):
    m = keypat.match(line.split("\t")[0])
    if m:
        l3keys[(m.group(1), m.group(3), m.group(2))] = line.split("\t")[0]
print("l3 f158 keys", len(l3keys), flush=True)

def highz_meta(prog):
    parts = []
    for f in glob.glob(f"work/highz/cat/{prog}/meta_*.csv"):
        try:
            d = pd.read_csv(f, dtype=str)
        except Exception:
            continue
        if "ra_c" in d and "filt" in d:
            parts.append(d[d.filt.str.lower() == "f158"])
    m = pd.concat(parts, ignore_index=True).drop_duplicates(["cell", "visit", "filt"])
    m["nsrc"] = pd.to_numeric(m["nsrc"], errors="coerce")
    m = m.sort_values("nsrc", ascending=False).drop_duplicates("cell", keep="first")
    return pd.DataFrame(dict(cell=m.cell.values, visit=m.visit.values,
                             ra_c=pd.to_numeric(m.ra_c, errors="coerce").values,
                             dec_c=pd.to_numeric(m.dec_c, errors="coerce").values))

def meta1061():
    m = pd.read_csv("work/muse_clusters/catraw/1061/meta_0.csv", dtype=str)
    m = m[m.filt.str.lower() == "f158"].copy()
    m["nsrc"] = pd.to_numeric(m["nsrc"], errors="coerce")
    m = m.sort_values("nsrc", ascending=False).drop_duplicates("cell", keep="first")
    # centres: median f158 ra/dec per cell from catraw parquets
    rows = []
    for r in m.itertuples():
        f = f"work/muse_clusters/catraw/1061/{r.cell}.parquet"
        try:
            d = pd.read_parquet(f, columns=["ra", "dec", "filt"])
            d = d[d.filt.astype(str).str.lower() == "f158"]
            rows.append((r.cell, r.visit, float(np.median(d.ra.values)), float(np.median(d.dec.values))))
        except Exception as e:
            print("1061 centre fail", r.cell, e, flush=True)
    return pd.DataFrame(rows, columns=["cell", "visit", "ra_c", "dec_c"])

for prog in ["1049", "1062", "1084", "1061"]:
    if prog == "1061":
        cells = meta1061()
    else:
        cells = highz_meta(prog)
    cells["prog"] = prog
    def findkey(c, v):
        vs = str(v).strip()
        return l3keys.get((prog, c, vs.zfill(14))) or l3keys.get((prog, c, vs))
    cells["key"] = [findkey(c, v) for c, v in zip(cells.cell, cells.visit)]
    # visit strings in meta may lack leading zeros vs key regex (\d{14}); retry unpadded/padded handled above
    print(prog, "cells", len(cells), "with key", int(cells.key.notna().sum()), flush=True)
    if cells.key.isna().any():
        print(cells[cells.key.isna()].head(10).to_string(), flush=True)
    cells.to_csv(f"{OUT}/cells_{prog}.csv", index=False)
    sub = S[S.prog.astype(str) == prog]
    dec0 = np.radians(np.median(sub.dec.values))
    tree = cKDTree(np.column_stack([cells.ra_c.values * np.cos(dec0), cells.dec_c.values]))
    dist, idx = tree.query(np.column_stack([sub.ra.values * np.cos(dec0), sub.dec.values]))
    S.loc[sub.index, "cell"] = cells.cell.values[idx]
    S.loc[sub.index, "cell_visit"] = cells.visit.values[idx]
    S.loc[sub.index, "cell_dist_arcsec"] = dist * 3600.0
    sub = S[S.prog.astype(str) == prog]
    memcells = set(S.loc[(S.prog.astype(str) == prog) & (S.kind == "member"), "cell"])
    print(prog, "member cells", len(memcells), "members", int((sub.kind == "member").sum()),
          "field in member cells", int(((sub.kind == "field") & sub.cell.isin(memcells)).sum()), flush=True)

# injection targets (A3): seeded permutation over measured-field galaxies
rng = np.random.default_rng(20261212)
S["inject_target"] = False
for prog in ["1049", "1062", "1084", "1061"]:
    memcells = set(S.loc[(S.prog.astype(str) == prog) & (S.kind == "member"), "cell"])
    cand = S.index[(S.prog.astype(str) == prog) & (S.kind == "field") & S.cell.isin(memcells)
                   & (S.m158 >= 19) & (S.m158 <= 21)].values
    if len(cand):
        pick = rng.permutation(cand)[:50]
        S.loc[pick, "inject_target"] = True
    print(prog, "inject targets measured-field", int(S.loc[S.prog.astype(str) == prog, "inject_target"].sum()),
          "from pool", len(cand), flush=True)
S.to_csv(f"{OUT}/samples_withcell.csv", index=False)
print("saved samples_withcell", len(S))
