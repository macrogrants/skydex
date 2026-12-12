import os
os.environ["OMP_NUM_THREADS"] = "1"; os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"; os.environ["NUMEXPR_NUM_THREADS"] = "1"
import numpy as np, pandas as pd
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "work/muse_oldclusters")
cand = pd.read_csv(os.path.join(OUT, "candidates_known.csv")).reset_index(drop=True)
conf = pd.read_csv(os.path.join(OUT, "confirm_d1.csv")) if os.path.exists(os.path.join(OUT,"confirm_d1.csv")) else pd.DataFrame()
pix = pd.read_csv(os.path.join(OUT, "pixel_checks.csv")) if os.path.exists(os.path.join(OUT,"pixel_checks.csv")) else pd.DataFrame()
wave5 = os.path.join(ROOT, "work/muse_lmcclusters/candidates_merged.csv")
w5 = pd.read_csv(wave5) if os.path.exists(wave5) else pd.DataFrame()
# subset-position to orig_idx map for pixel_checks (06 enumerates its input rows)
subset_to_orig = {}
ca_path = os.path.join(OUT, "candidates_cells_coadd.csv")
if os.path.exists(ca_path) and len(pix):
    ca = pd.read_csv(ca_path).reset_index(drop=True)
    if "orig_idx" in ca.columns:
        subset_to_orig = {int(sp): int(ca.orig_idx.iloc[sp]) for sp in range(len(ca))}
    else:
        for sp, cr in ca.iterrows():
            d = (cand.ra-cr.ra)**2 + (cand.dec-cr.dec)**2
            subset_to_orig[int(sp)] = int(d.idxmin())
rows = []
for i, r in cand.iterrows():
    row = dict(idx=int(i), ra=r.ra, dec=r.dec, channel=r.channel, R_arcsec=r.R_arcsec, S=r.S, excess=r.excess,
               simbad_nearest=r.SIMBAD_nearest, simbad_sep=r.SIMBAD_sep, known120=bool(r.SIMBAD_known120))
    if len(conf) and (conf.idx==i).any():
        row["d1_confirm_pass"] = bool(conf.loc[conf.idx==i, "d1_confirm_pass"].iloc[0])
    else:
        row["d1_confirm_pass"] = False
    # find pixel row: idx may be orig or subset position
    inv = {v:k for k,v in subset_to_orig.items()}
    pix_i = inv.get(i, -999)
    if len(pix) and (pix.idx==pix_i).any():
        pr = pix[pix.idx==pix_i].iloc[0]
        for c in pix.columns: row["pix_"+c] = pr[c]
    ov = ""
    if len(w5):
        d = np.hypot((r.ra-w5.ra.values)*np.cos(np.deg2rad(r.dec))*3600, (r.dec-w5.dec.values)*3600)
        if len(d) and d.min()<=60: ov = "wave5_"+str(w5.channel.iloc[int(np.argmin(d))])+"_sep"+str(round(float(d.min())))+"arcsec"
    row["wave5_overlap60"] = ov
    ratio = row.get("pix_centre_annulus_ratio", np.nan)
    has_ratio = pd.notna(ratio)
    pixel_cluster = bool(has_ratio and float(ratio) >= 1.5)
    row["pixel_cluster_ratio_ge1p5"] = pixel_cluster
    margin = row.get("pix_margin_arcsec", np.nan)
    if row["known120"]:
        cls = "known cluster"
    elif row["d1_confirm_pass"] == False:
        cls = "chance / not confirmed on date B"
    elif has_ratio and pd.notna(margin) and float(margin) < 30:
        cls = "artefact (cell/coverage edge)"
    elif has_ratio and pixel_cluster == False:
        cls = "chance field fluctuation (no central pixel concentration)"
    elif has_ratio == False:
        cls = "unclassified - no pixel metric"
    else:
        cls = "old-cluster candidate (passes all frozen checks)"
    row["classification"] = cls
    rows.append(row)
out = pd.DataFrame(rows); out.to_csv(os.path.join(OUT, "classification.csv"), index=False)
print(out.classification.value_counts().to_string())
print(out.to_string())
