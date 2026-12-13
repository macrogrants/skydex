"""Dedupe our 90 targets (and later classifications) vs read-only inspected lists of
muse_arcs, muse_mergers, muse_mergers2, muse_ringgal, muse_ringgalaxies within 10 arcsec."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd

def sep(ra1, dec1, ra2, dec2):
    return 3600 * np.hypot((ra1 - ra2) * np.cos(np.radians(dec1)), dec1 - dec2)

SOURCES = [
    ("arcs_features", "work/muse_arcs/results/features.csv"),
    ("mergers_class", "work/muse_mergers/classifications.csv"),
    ("mergers_targets", "work/muse_mergers/targets.csv"),
    ("mergers2_class", "work/muse_mergers2/classifications.csv"),
    ("mergers2_targets", "work/muse_mergers2/targets.csv"),
    ("ringgal_targets", "work/muse_ringgal/targets.csv"),
    ("ringgal_class", "work/muse_ringgal/classifications.csv"),
    ("ringgalaxies_targets", "work/muse_ringgalaxies/targets.csv"),
    ("ringgalaxies_class", "work/muse_ringgalaxies/classifications.csv"),
]

def coord_cols(df):
    cols = {c.lower(): c for c in df.columns}
    for a, b in [("ra", "dec"), ("ra_pix", "dec_pix"), ("ra_centroid", "dec_centroid"), ("ra_feature", "dec_feature")]:
        if a in cols and b in cols: return cols[a], cols[b]
    return None

ours = pd.read_csv("work/muse_shellgal/targets.csv")
rows = []
for name, path in SOURCES:
    if not os.path.exists(path):
        print("MISSING", name, path); continue
    df = pd.read_csv(path, low_memory=False)
    cc = coord_cols(df)
    if cc is None:
        print("NO COORD", name, list(df.columns)[:12]); continue
    ra_c, dec_c = cc
    sub = df[np.isfinite(pd.to_numeric(df[ra_c], errors="coerce")) & np.isfinite(pd.to_numeric(df[dec_c], errors="coerce"))].copy()
    sub[ra_c] = pd.to_numeric(sub[ra_c], errors="coerce"); sub[dec_c] = pd.to_numeric(sub[dec_c], errors="coerce")
    label_cols = [c for c in ("code", "class", "kind", "cluster", "prog") if c in sub.columns]
    for o in ours.itertuples():
        d = sep(float(o.ra), float(o.dec), sub[ra_c].values, sub[dec_c].values)
        k = int(np.argmin(d))
        if d[k] <= 30.0:
            r = sub.iloc[k]
            rows.append(dict(sg_code=o.code, sg_kind=o.kind, sg_ra=float(o.ra), sg_dec=float(o.dec),
                             source=name, sep_arcsec=float(d[k]),
                             src_code=str(r["code"]) if "code" in sub.columns else "",
                             src_class=str(r["class"]) if "class" in sub.columns else "",
                             src_ra=float(r[ra_c]), src_dec=float(r[dec_c])))
    print(name, "rows", len(sub), "of", len(df), flush=True)

R = pd.DataFrame(rows)
R.to_csv("work/muse_shellgal/dedupe_all.csv", index=False)
near10 = R[R.sep_arcsec <= 10.0] if len(R) else R
print("matches <=30in:", len(R), " <=10in:", len(near10))
if len(near10): print(near10.to_string(index=False))
