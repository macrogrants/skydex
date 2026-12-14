import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import json, sys
import numpy as np, pandas as pd
sys.path.insert(0, "code/muse_1026brightflux")
from growthlib import robust_sigma
from scipy.spatial import cKDTree

RES = "work/muse_1026brightflux/results"
gcounts = json.load(open(os.path.join(RES, "gaia_counts.json")))
planted = json.load(open(os.path.join(RES, "planted_test.json")))
L = pd.read_csv(os.path.join(RES, "l2_growth.csv"), dtype={"source_id": str})
L = L[L.status.astype(str).str.startswith("ok")].copy()
L["mag30"] = 31.4 - 2.5 * np.log10(L.F_r30.where(L.F_r30 > 0))
for c in ("F_r65", "F_r12"):
    if c not in L.columns: L[c] = np.nan
L["growth65_12"] = L.F_r65 / L.F_r12


def fit_pred(df):
    """Fit (mag30 - G) = a + b*col + c*col^2 with 4x 3.5-sigma clipping. Returns coef, kept mask, scatter."""
    col = df.bp_rp.values.astype(float); y = (df.mag30.values - df.G.values)
    ok = np.isfinite(y) & np.isfinite(col)
    A = np.c_[np.ones(len(df)), col, col ** 2]
    keep = ok.copy()
    coef = np.full(3, np.nan); sg = np.nan
    for _ in range(4):
        coef, *_ = np.linalg.lstsq(A[keep], y[keep], rcond=None)
        r = y - A @ coef
        sg = robust_sigma(r[keep])
        keep = ok & (np.abs(r) < 3.5 * max(sg, 1e-4))
    return coef, keep, sg


C = L[(L["sample"] == "C") & (L.dq_sat_08 == 0) & np.isfinite(L.mag30) & np.isfinite(L.bp_rp)].copy()
coef, keepC, sgC = fit_pred(C)
C["pred_mag"] = C.G.values + coef[0] + coef[1] * C.bp_rp.values + coef[2] * C.bp_rp.values ** 2
C["ratio30"] = C.F_r30.values / (10 ** ((31.4 - C.pred_mag.values) / 2.5))
validity_pass = bool(sgC <= 0.06 and 0.97 <= float(np.median(C.ratio30.values)) <= 1.03)
print(f"C fit: n={len(C)} kept={int(keepC.sum())} coef={coef} scatter={sgC:.4f} "
      f"median_ratio={np.median(C.ratio30):.4f} validity={validity_pass}", flush=True)

# predictions for all measured stars
colall = L.bp_rp.values.astype(float)
L["pred_mag"] = L.G.values + coef[0] + coef[1] * colall + coef[2] * colall ** 2
L["pred_flux30"] = 10 ** ((31.4 - L.pred_mag.values) / 2.5)
L["ratio30"] = L.F_r30.values / L.pred_flux30.values
L["ratio65"] = L.F_r65.values / L.pred_flux30.values
# secondary catalogue cross-check: fit aper16 on the same kept controls
aper_ok = np.isfinite(C.cat_aper16.values) & (C.cat_aper16.values > 0)
Caper = C[aper_ok].copy()
Caper["magA"] = 31.4 - 2.5 * np.log10(Caper.cat_aper16.where(Caper.cat_aper16 > 0))
coefA, keepA, sgA = fit_pred(Caper.drop(columns=["mag30"]).rename(columns={"magA": "mag30"}))
L["pred_mag_aper16"] = L.G.values + coefA[0] + coefA[1] * colall + coefA[2] * colall ** 2
L["ratio_aper16"] = L.cat_aper16.values / (10 ** ((31.4 - L.pred_mag_aper16.values) / 2.5))
print(f"aper16 C fit: n={len(Caper)} scatter={sgA:.4f} coef={coefA}", flush=True)

# gate (vii): no other DR4 source with G < G_target+1 within 7.2 arcsec, for B stars
gm = pd.read_csv(os.path.join(RES, "gaia_matched.csv"), dtype={"source_id": str})


def unit(ra, dec):
    ra = np.radians(ra); dec = np.radians(dec)
    return np.c_[np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)]


gtree = cKDTree(unit(gm.ra_p.values.astype(float), gm.dec_p.values.astype(float)))
rad = 2 * np.sin(np.radians(7.2 / 3600) / 2)
pairs = gtree.query_pairs(rad)
neigh_viol = set()
Garr = gm.phot_g_mean_mag.values.astype(float)
for a, b in pairs:
    if Garr[b] < Garr[a] + 1.0: neigh_viol.add(str(gm.source_id.values[a]))
    if Garr[a] < Garr[b] + 1.0: neigh_viol.add(str(gm.source_id.values[b]))

B = L[L["sample"] == "B"].copy()
B["gate_i_sample"] = (B.G.values < 13.0) & (B.isolated.values.astype(bool)) & np.isfinite(B.bp_rp.values) \
    & (B.bp_rp.values >= -0.5) & (B.bp_rp.values <= 3.5)
B["gate_ii_pred_le15"] = B.pred_mag.values <= 15.0
B["gate_iii_ratio_lt080"] = B.ratio30.values < 0.80
B["gate_iv_dqsat"] = B.dq_sat_08.values >= 1
B["gate_v_growth"] = B.growth65_12.values > 1.15
B["gate_vii_no_neighbour"] = ~B.source_id.astype(str).isin(neigh_viol)
B["gate_vi_validity"] = validity_pass
gate_cols = ["gate_i_sample", "gate_ii_pred_le15", "gate_iii_ratio_lt080", "gate_iv_dqsat",
             "gate_v_growth", "gate_vii_no_neighbour", "gate_vi_validity"]
B["OUTLIER"] = B[gate_cols].all(axis=1) & planted["PASS"]
B = B.sort_values("pred_mag")
B.to_csv(os.path.join(RES, "bright_measurements.csv"), index=False)
print(f"B measured n={len(B)} OUTLIERS={int(B.OUTLIER.sum())}", flush=True)
print(B[gate_cols + ["OUTLIER"]].sum().to_string(), flush=True)
if B.OUTLIER.any():
    print(B[B.OUTLIER][["source_id", "det", "G", "bp_rp", "pred_mag", "ratio30", "ratio65",
                        "growth65_12", "dq_sat_08", "ratio_aper16"]].to_string(index=False), flush=True)

# controls: even/odd detector split fits
split = {}
for lab, msk in (("even_det", (C.det.values % 2 == 0)), ("odd_det", (C.det.values % 2 == 1))):
    sub = C[msk]
    cf, kf, sf = fit_pred(sub)
    split[lab] = dict(n=int(len(sub)), n_kept=int(kf.sum()), coef=[float(x) for x in cf], scatter=float(sf))
print("split fits", json.dumps(split), flush=True)

# mid-band and control ratio summaries by predicted magnitude
summ = []
for lab, df in (("C", C), ("M", L[L["sample"] == "M"]), ("B", B)):
    for lo in np.arange(8.0, 20.0, 1.0):
        s = df[(df.pred_mag >= lo) & (df.pred_mag < lo + 1)]
        if len(s) == 0: continue
        summ.append(dict(sample=lab, pred_lo=lo, n=int(len(s)),
                         med_ratio30=float(np.median(s.ratio30.values)),
                         frac_ratio_lt080=float(np.mean(s.ratio30.values < 0.80)),
                         med_growth65_12=float(np.nanmedian(s.growth65_12.values)) if "growth65_12" in s else np.nan))
summ = pd.DataFrame(summ)
summ.to_csv(os.path.join(RES, "ratio_bins.csv"), index=False)
print(summ.to_string(index=False), flush=True)

# shifted-pixel controls for B (02): flux at shifted position vs predicted
SH = pd.read_csv(os.path.join(RES, "l2_shifted_controls.csv"), dtype={"source_id": str})
pred_map = dict(zip(B.source_id.astype(str), B.pred_flux30.values))
SH["pred_flux30"] = SH.source_id.astype(str).map(pred_map)
SH["shift_ratio"] = SH.F_r30 / SH.pred_flux30
SH.to_csv(os.path.join(RES, "shifted_ratios.csv"), index=False)
print("shifted controls: n", len(SH), "median shift_ratio",
      float(np.nanmedian(SH.shift_ratio.values)) if len(SH) else None,
      "max", float(np.nanmax(SH.shift_ratio.values)) if len(SH) else None, flush=True)

# displaced Gaia (+60") bright-catalogue control (Amendment A3)
CAT = pd.read_parquet(os.path.join(RES, "catalogue_1026.parquet"))
f17 = 10 ** ((31.4 - 17.0) / 2.5)
sub = CAT[np.isfinite(CAT.aper16_flux.values.astype(float)) & (CAT.aper16_flux.values.astype(float) > f17) &
          np.isfinite(CAT.ra_psf.values.astype(float)) & np.isfinite(CAT.dec_psf.values.astype(float))]
ctree = cKDTree(unit(sub.ra_psf.values.astype(float), sub.dec_psf.values.astype(float)))
bpos = gm[(gm.phot_g_mean_mag.values < 13) & (gm.in_footprint.values == True)]
def count_matches(ra, dec):
    d, _ = ctree.query(unit(np.asarray(ra, float), np.asarray(dec, float)), k=1)
    sep = np.degrees(2 * np.arcsin(np.minimum(d / 2, 1))) * 3600
    return int((sep <= 2.0).sum())
disp = dict(n_bright_in_fp=int(len(bpos)),
            real_matches_brightcat=count_matches(bpos.ra_p.values, bpos.dec_p.values),
            displaced60_matches_brightcat=count_matches(bpos.ra_p.values, bpos.dec_p.values.astype(float) + 60 / 3600))
print("displaced control", disp, flush=True)

info = dict(
    planted_pass=bool(planted["PASS"]), planted_clean_recovery=float(planted["clean_R30_recovery"]),
    planted_sat_R30=float(planted["sat_R30_recovery"]), planted_sat_growth=float(planted["sat_F65_over_F12"]),
    C_n_measured=int(len(L[L["sample"] == "C"])), C_n_fit=int(len(C)), C_n_kept=int(keepC.sum()),
    C_coef=[float(x) for x in coef], C_scatter_mag=float(sgC),
    C_median_ratio30=float(np.median(C.ratio30.values)),
    C_frac_ratio_lt080=float(np.mean(C.ratio30.values < 0.80)),
    aper16_C_scatter=float(sgA), aper16_C_coef=[float(x) for x in coefA],
    validity_pass=validity_pass,
    split_fits=split,
    shifted_n=int(len(SH)),
    shifted_median_ratio=float(np.nanmedian(SH.shift_ratio.values)) if len(SH) else None,
    shifted_max_ratio=float(np.nanmax(SH.shift_ratio.values)) if len(SH) else None,
    displaced_control=disp,
    B_n_measured=int(len(B)), B_n_outlier=int(B.OUTLIER.sum()),
    gate_counts={c: int(B[c].sum()) for c in gate_cols},
    gaia_counts=gcounts)
json.dump(info, open(os.path.join(RES, "ratio_summary.json"), "w"), indent=1)
L.to_csv(os.path.join(RES, "all_measurements.csv"), index=False)
print("03 DONE", flush=True)
