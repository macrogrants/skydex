import os
os.environ["OMP_NUM_THREADS"] = "1"; os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"; os.environ["NUMEXPR_NUM_THREADS"] = "1"
# Audit classification (2026-12-12): dispositions every merged above-threshold group.
# 45 with SIMBAD cluster <=120 arcsec: known cluster. 15 without: artefact/chance,
# not claimed, unless BOTH the independent date-B density passes the frozen
# own-channel threshold AND the L3 coadd pixel profile is centrally concentrated
# (mean 0-15 arcsec > 1.3 x mean 90-180 arcsec with >=80% coverage of the inner disk).
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "work/muse_lmcclusters")
cand = pd.read_csv(os.path.join(OUT, "candidates_known.csv")).reset_index(drop=True)
conf = pd.read_csv(os.path.join(OUT, "confirm_d1.csv")).set_index("idx")
cells = pd.read_csv(os.path.join(OUT, "candidates_cells.csv")).reset_index(drop=True)
prof = pd.read_csv(os.path.join(OUT, "pixel_profiles.csv")).set_index("idx") if os.path.exists(os.path.join(OUT, "pixel_profiles.csv")) else pd.DataFrame()
samp = pd.read_parquet(os.path.join(OUT, "sample.parquet"))
samp1 = pd.read_parquet(os.path.join(OUT, "sample_d1.parquet"))
tree1 = cKDTree(np.column_stack([samp1.xi, samp1.eta]))
tree = cKDTree(np.column_stack([samp.xi, samp.eta]))
rows = []
for i, r in cand.iterrows():
    ch = r.channel; R = float(r.R_arcsec)
    if ch == "A": d1S, d1E, thr = conf.loc[i, "d1_A_S"], conf.loc[i, "d1_A_excess"], (7.0, 25.0)
    else: d1S, d1E, thr = conf.loc[i, "d1_B_S"], conf.loc[i, "d1_B_excess"], (6.0, 12.0)
    d1pass = bool(d1S >= thr[0] and d1E >= thr[1])
    ii = tree.query_ball_point([r.xi, r.eta], R)
    sub = samp.iloc[ii]
    mean015 = ratio = cov015 = np.nan; margin = float(cells.margin_arcsec[i])
    if i in prof.index:
        pr = prof.loc[i]
        # area-weighted 0-15 mean and coverage from the three profile bins
        w = np.array([4.0, 7.5**2-2**2, 15**2-7.5**2])
        mv = np.array([pr["mean_0_2"], pr["mean_2_7.5"], pr["mean_7.5_15"]])
        cv = np.array([pr["cov_0_2"], pr["cov_2_7.5"], pr["cov_7.5_15"]])
        if np.isfinite(mv).all(): mean015 = float(np.sum(w*mv)/w.sum())
        if np.isfinite(cv).all(): cov015 = float(np.sum(w*cv)/w.sum())
        if np.isfinite(mean015) and pr["mean_90_180"] > 0: ratio = float(pr["mean_90_180"]/mean015)
        margin = float(pr["margin_arcsec"])
    concentrated = bool(np.isfinite(ratio) and ratio < 1/1.3 and np.isfinite(cov015) and cov015 >= 0.8)
    known = str(r.SIMBAD_known120) == "True"
    d1_n15 = len(tree1.query_ball_point([r.xi, r.eta], 15.0))
    if known: disp = "known SIMBAD cluster"
    elif concentrated: disp = "bright-star grouping - not claimed"
    else: disp = "artefact/chance - not claimed"
    rows.append(dict(idx=int(i), ra=r.ra, dec=r.dec, channel=ch, R_arcsec=R, S=round(float(r.S),2),
        excess=round(float(r.excess),1), disposition=disp, simbad_nearest=r.SIMBAD_nearest,
        simbad_sep_arcsec=round(float(r.SIMBAD_sep),1), known120=known,
        d1_own_S=float(d1S), d1_own_excess=float(d1E), d1_passes_frozen=d1pass,
        pixel_stamp=f"pixels/cand{i:02d}.png", pixel_stamp_exists=os.path.exists(os.path.join(OUT, "pixels", f"cand{i:02d}.png")),
        pixel_margin_arcsec=round(margin,1), mean_0_15=mean015,
        mean_90_180_over_mean_0_15=ratio, cov_0_15=cov015, pixel_concentrated=concentrated,
        n_in_R=len(ii), n_bright_in_R=int((sub.mag <= 20.5).sum()) if len(ii) else 0,
        d1_n_within_15arcsec=int(d1_n15), d1_centre_gap=bool(d1_n15 == 0),
        brightest_mag_in_R=float(sub.mag.min()) if len(ii) else np.nan,
        basis=("SIMBAD known120" if known else "no SIMBAD <=120arcsec; dateB_pass=%s; pixel_concentrated=%s; d1_centre_gap=%s" % (d1pass, concentrated, d1_n15 == 0))))
out = pd.DataFrame(rows)
out.to_csv(os.path.join(OUT, "classification.csv"), index=False)
print(out.disposition.value_counts().to_string())
print(out[out.disposition.str.startswith("artefact")][["idx","channel","R_arcsec","simbad_sep_arcsec","d1_own_S","d1_passes_frozen","mean_90_180_over_mean_0_15","cov_0_15","pixel_concentrated"]].to_string(index=False))
