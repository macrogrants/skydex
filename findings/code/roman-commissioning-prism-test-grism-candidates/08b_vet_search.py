import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import glob, numpy as np, pandas as pd
# Pixel vetting of P5 passers in 2-D prism cuts (RULES P5 vetting): knot offset from trace,
# wavelength localisation (centre rows vs sideband rows in the median cut), cmag at knot rows.
S = pd.read_csv("work/muse_prism/search_all.csv")
P = S[(S.max_sn >= 6) & (S.cmag_at > 21) & (S.fnu_ratio_med.between(0.6, 1.7)) & (S.h1_sn >= 2.5) & (S.h2_sn >= 2.5) & (S.n_frames >= 3) & (S.max_sn > S.blank_max_max)].copy()
print("passers:", len(P))
rows = []
for r in P.itertuples():
    lam0 = float(r.lam_max); tol = float(r.tol_nm)
    cuts = []
    for f in sorted(glob.glob("work/muse_prism/spec/ext/PRISM/%s__*.npz" % r.cid)):
        z = np.load(f, allow_pickle=False)
        if "cut" not in z.files: continue
        cuts.append((z["lam"], z["cut"].astype(np.float64), float(np.nanmin(z["cmag"]))))
    if not cuts:
        rows.append(dict(cid=r.cid, n_ext=0)); continue
    n = min(c[1].shape[0] for c in cuts)
    # align by row index (same trace model per exposure differs slightly; median over exposures on min length is approximate but used only for vetting geometry)
    med = np.nanmedian(np.array([c[1][:n] for c in cuts]), axis=0)
    lam = cuts[0][0][:n]
    sm = np.convolve(np.nan_to_num(med[:, 16:25].sum(axis=1)), np.ones(3) / 3, mode="same")
    cen = np.abs(lam - lam0) <= tol / 2
    left = (lam >= lam0 - 2.5 * tol) & (lam < lam0 - tol / 2)
    right = (lam <= lam0 + 2.5 * tol) & (lam > lam0 + tol / 2)
    if cen.sum() < 2 or left.sum() < 2 or right.sum() < 2:
        rows.append(dict(cid=r.cid, n_ext=len(cuts), loc=np.nan)); continue
    cmean = np.nanmedian(sm[cen]); lmean = np.nanmedian(sm[left]); rmean = np.nanmedian(sm[right])
    loc = (cmean - max(lmean, rmean)) / cmean if cmean > 0 else np.nan
    prof = np.nanmedian(med[np.abs(lam - lam0) <= 20], axis=0) if (np.abs(lam - lam0) <= 20).sum() >= 1 else np.full(41, np.nan)
    psm = np.convolve(np.nan_to_num(prof), np.ones(3) / 3, mode="same")
    rows.append(dict(cid=r.cid, n_ext=len(cuts), knot_offset_px=float(int(np.argmax(psm)) - 20), cmag_knot=min(c[2] for c in cuts),
                     loc=float(loc), center_med=float(cmean), side_max=float(max(lmean, rmean))))
V = pd.DataFrame(rows); V.to_csv("work/muse_prism/search_vet.csv", index=False)
M = P.merge(V, on="cid", how="left")
print("loc distribution:"); print(M["loc"].describe().to_string())
print("knot |off|<=6:", int((M.knot_offset_px.abs() <= 6).sum()), " loc>=0.5:", int((M["loc"] >= 0.5).sum()), " both:", int(((M.knot_offset_px.abs() <= 6) & (M["loc"] >= 0.5)).sum()))
print(M[((M.knot_offset_px.abs() <= 6) & (M["loc"] >= 0.5))].sort_values("max_sn", ascending=False)[["cid", "ra", "dec", "m_f158", "max_sn", "lam_max", "line_flux_1e17", "loc", "knot_offset_px", "cmag_at", "fnu_ratio_med", "n_frames"]].head(50).to_string(index=False))
M.to_csv("work/muse_prism/search_passers_vetted.csv", index=False)
