import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import json
import numpy as np, pandas as pd, pyarrow.parquet as pq
from scipy.spatial import cKDTree

SRC = "work/muse_gaiadr4ecliptic"
OUT = "work/muse_eclipticorphan"
os.makedirs(OUT, exist_ok=True)
meta = pd.read_csv(f"{SRC}/roman_sample_meta.csv")

def tan_xy(ra, dec, ra0, dec0):
    dra = (np.asarray(ra, float) - ra0 + 180.0) % 360.0 - 180.0
    return dra * np.cos(np.radians(dec0)) * 3600.0, (np.asarray(dec, float) - dec0) * 3600.0

rows = []
gaia_sizes = {}
for _, m in meta.iterrows():
    field = m.field
    R = pq.read_table(f"{SRC}/roman/sample_{field}.parquet").to_pandas()
    x, y = tan_xy(R.ra.values, R.dec.values, float(m.ra0), float(m.dec0))
    tree = cKDTree(np.c_[x, y])
    d, _ = tree.query(np.c_[x, y], k=2, workers=1)
    nn = d[:, 1]
    R["nn_calc"] = nn
    def cnt(mask):
        return int(mask.sum())
    base = np.isfinite(R.best_ab.values) & np.isfinite(R.ra.values) & np.isfinite(R.dec.values)
    ext_ok = R.ext_best.values <= 0.5
    bright = base & ext_ok & (R.best_ab.values <= 20.0)
    rows.append(dict(
        field=field, prog=int(m.prog), n_sample=len(R), n_ext05_le=int((R.ext_best.values <= 0.5).sum()),
        n_bestle20=int((R.best_ab.values <= 20).sum()),
        n_bright_ext05=int(bright.sum()),
        n_S1_le18=int((bright & (R.best_ab.values <= 18)).sum()),
        n_S2_18_19=int((bright & (R.best_ab.values > 18) & (R.best_ab.values <= 19)).sum()),
        n_S3_19_195=int((bright & (R.best_ab.values > 19) & (R.best_ab.values <= 19.5)).sum()),
        n_S4_195_20=int((bright & (R.best_ab.values > 19.5) & (R.best_ab.values <= 20)).sum()),
        n_faint20_215=int((base & ext_ok & (R.best_ab.values > 20) & (R.best_ab.values <= 21.5)).sum()),
        n_bright_nn_ge2=int((bright & (nn >= 2.0)).sum()),
        n_bright_ext_nan=int(np.isnan(R.ext_best.values).sum()),
        ext_unique_sample=",".join(str(v) for v in np.unique(R.ext_best.values[~np.isnan(R.ext_best.values)])[:12]),
        best_filt_bright=",".join(f"{k}:{v}" for k, v in pd.Series(R.best_filt.values[bright]).value_counts().items()),
    ))
    for short, gname in (("dr4", field), ("dr3", field)):
        fn = {"1083_orion": "1083_orion_irvar", "1083_303": "1083_303stare"}.get(field, field)
        gaia_sizes[f"{short}_{field}"] = int(sum(1 for _ in open(f"{SRC}/gaia/{short}_{fn}.csv")))
    print(field, "sample", len(R), "bright_ext05", int(bright.sum()), flush=True)

df = pd.DataFrame(rows)
df.to_csv(f"{OUT}/stepzero_fields.csv", index=False)
summary = dict(
    total_sample=int(df.n_sample.sum()),
    total_bright_ext05=int(df.n_bright_ext05.sum()),
    strata=dict(S1=int(df.n_S1_le18.sum()), S2=int(df.n_S2_18_19.sum()),
                S3=int(df.n_S3_19_195.sum()), S4=int(df.n_S4_195_20.sum())),
    faint20_215=int(df.n_faint20_215.sum()),
    bright_nn_ge2=int(df.n_bright_nn_ge2.sum()),
    gaia_subset={k: gaia_sizes[k] for k in list(gaia_sizes)[:6]},
    note="aggregates only; no Gaia matching, no orphan list",
)
json.dump(summary, open(f"{OUT}/stepzero.json", "w"), indent=2)
print(json.dumps(summary, indent=2))
print(df.to_string())
