"""Final candidate table with a descriptive grade per candidate.  The grade rules were written on 2026-12-11 AFTER
unblinding (the VVV light-curve statistics of the survivors had been seen); they order the evidence, they are not part
of the pre-registered selection.

 flags
  baseline     S3 == pass: VIRAC2 counterpart, per-source Ks statistics quiet, Roman brighter than the VVV median at one
               date and never fainter (cuts.json S3)
  lc_quiet     VIRAC2 Ks time series (18_virac_lc.py): >= 40 epochs, scatter of 30-day medians <= max(0.05, 0.6 x median
               single-epoch error), no 30-day median further than max(0.15, 1.2 x median error) from the overall median
  amp_large    peak F213 excess over the VVV baseline >= 0.4 mag and >= 4 sigma_cal
  achromatic   every measured |D| = |dm(filter) - dm(F213)| for 10-08 -> 10-19 (F184, F062; pixel photometry)
               <= max(3.5 x null sigma of the comparison stars, 0.10 x |dm(F213)|)
  fit_ok       point-lens fit including the VVV baseline point and the 10-12 colour-relation point: p(chi2, dof) >= 0.001
               (only when dof >= 1; 'undetermined' otherwise)
  not_catalogued   no SIMBAD / VSX / local variable-table entry within 2-3 arcsec and no OGLE/KMTNet 2026 event within 3 arcsec
 grade
  A  baseline, lc_quiet, amp_large, achromatic, fit_ok (or undetermined), not_catalogued
  B  baseline, lc_quiet, achromatic, not_catalogued, but amplitude over baseline 0.2-0.4 mag or fit not acceptable
  C  baseline exists but the VVV light curve is not quiet, or the change is chromatic, or the object is catalogued
  U  no usable VVV baseline (no VIRAC2 counterpart or no local calibration): cannot be assessed against a baseline
     (if a VIRAC2 light curve exists without calibration and is not quiet, the grade is C)
  U+ as U, with |pixel dm(F213)| >= 0.5 mag between 10-08 and 10-19 and achromatic
 f062_test = True when F062 is measured well enough to matter (null sigma <= 0.10 mag) and passes the achromatic limit
 bright-channel objects (amendment 3; not blind; saturated-flag measurements) carry channel = 'bright'.
Output: work/bulge2/candidates_final.csv"""
import os, sys, numpy as np, pandas as pd
from scipy.stats import chi2 as chi2d
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
CAND = os.path.join(WORK, "cand")


def rd(p, **k):
    return pd.read_csv(p, low_memory=False, **k) if os.path.exists(p) else pd.DataFrame()


L = rd(os.path.join(WORK, "candidates_list.csv")); A = rd(os.path.join(WORK, "select", "s3_table_all.csv"))
T = L[["id", "channel"]].merge(A.drop_duplicates("id"), on="id", how="left")
for ch, f in (("main", "select/s4_table.csv"), ("bright", "select_bright/s4_table.csv")):
    P = rd(os.path.join(WORK, f)); pc = ["id"] + [c for c in P.columns if c.startswith("pix_")]
    T = T.merge(P[pc].rename(columns={c: c + "_" + ch for c in pc if c != "id"}), on="id", how="left")
for c in [c[:-5] for c in T.columns if c.endswith("_main")]:
    T[c] = T[c + "_main"].combine_first(T[c + "_bright"]) if c + "_bright" in T else T[c + "_main"]
T = T.drop(columns=[c for c in T.columns if c.endswith("_main") or c.endswith("_bright")])
S = rd(os.path.join(CAND, "summary.csv")); CH = rd(os.path.join(CAND, "chromatic.csv"))
VL = pd.concat([rd(os.path.join(CAND, "virac_lc_summary.csv")), rd(os.path.join(CAND, "virac_lc_summary_bright.csv"))], ignore_index=True)
E4 = rd(os.path.join(CAND, "e4.csv")); CX = rd(os.path.join(CAND, "context.csv")); XM = rd(os.path.join(CAND, "xmatch.csv"))
for d, cols in ((S, None), (VL, ["id", "n_ks", "ks_median", "ks_robust_sd", "median_emag", "n_30d_bins", "brightest_30d_bin_minus_median", "faintest_30d_bin_minus_median", "sd_of_30d_bins", "trend_mag_per_yr"]),
                (E4, None), (CX, None), (XM, None)):
    if len(d):
        d = d.drop_duplicates("id"); d = d[[c for c in (cols or d.columns) if c in d.columns and (c == "id" or c not in T.columns)]]
        T = T.merge(d, on="id", how="left")
# chromatic flags from the 10-08 -> 10-19 pair
rows = []
for tid, g in CH.groupby("id") if len(CH) else []:
    g = g[g.pair == "E3->E5"]; r = dict(id=tid)
    ok = True
    for x in g.itertuples():
        r[f"D_{x.filt}"] = x.D; r[f"null_{x.filt}"] = x.null_sigma; r["dm_F213_pix"] = x.dm_F213
        if np.isfinite(x.D) and np.isfinite(x.null_sigma):
            ok &= abs(x.D) <= max(3.5 * x.null_sigma, 0.10 * abs(x.dm_F213))
    r["achromatic"] = bool(ok) if len(g) else np.nan
    f6 = g[g.filt == "F062"]
    r["f062_test"] = bool(len(f6) and np.isfinite(f6.D.iloc[0]) and f6.null_sigma.iloc[0] <= 0.10 and abs(f6.D.iloc[0]) <= max(3.5 * f6.null_sigma.iloc[0], 0.10 * abs(f6.dm_F213.iloc[0])))
    r["f062_measured"] = bool(len(f6) and np.isfinite(f6.D.iloc[0]) and f6.null_sigma.iloc[0] <= 0.10)
    rows.append(r)
if rows:
    T = T.merge(pd.DataFrame(rows), on="id", how="left")
g = lambda c: T[c] if c in T else pd.Series(np.nan, index=T.index)
T["baseline"] = T.S3 == "pass"
em = g("median_emag")
T["lc_quiet"] = (g("n_ks") >= 40) & (g("sd_of_30d_bins") <= np.maximum(0.05, 0.6 * em)) & (g("brightest_30d_bin_minus_median") >= -np.maximum(0.15, 1.2 * em)) & (g("faintest_30d_bin_minus_median") <= np.maximum(0.15, 1.2 * em))
with np.errstate(all="ignore"):
    T["peak_excess"] = -np.nanmin(np.c_[g("exc_E2"), g("exc_E3"), g("exc_E5")], 1)
T["amp_large"] = (T.peak_excess >= 0.4) & (T.peak_excess >= 4 * g("sigma_cal"))
dof = g("dof_vvv"); c2 = g("chi2_pspl_vvv")
T["p_pspl"] = np.where(dof >= 1, chi2d.sf(c2, np.maximum(dof, 1)), np.nan); T["p_bump"] = np.where(dof >= 1, chi2d.sf(g("chi2_gauss_vvv"), np.maximum(dof, 1)), np.nan)
T["fit"] = np.where(~(dof >= 1), "undetermined", np.where(T.p_pspl >= 1e-3, "ok", "poor"))
cat = pd.Series(False, index=T.index)
for c in ("simbad", "vsx", "local_variable_tables", "ogle_kmt_2026"):
    if c in T:
        v = T[c].astype(str); cat |= ~(v.str.startswith("no match") | v.str.startswith("NOT CHECKED") | v.str.startswith("FAILED") | (v == "nan"))
T["catalogued"] = cat
ach = T.achromatic.fillna(False).astype(bool) if "achromatic" in T else pd.Series(False, index=T.index)
big = (g("dm_F213_pix").abs() >= 0.5) if "dm_F213_pix" in T else pd.Series(False, index=T.index)
haslc = g("n_ks") >= 40                                   # a VIRAC2 light curve exists even when the local calibration failed
T["grade"] = np.where(~T.baseline, np.where(haslc & ~T.lc_quiet, "C", np.where(big & ach & ~T.catalogued, "U+", "U")),
              np.where(T.lc_quiet & ach & ~T.catalogued & T.amp_large & (T.fit != "poor"), "A",
              np.where(T.lc_quiet & ach & ~T.catalogued, "B", "C")))
T = T.sort_values(["grade", "peak_excess"], ascending=[True, False])
T.to_csv(os.path.join(WORK, "candidates_final.csv"), index=False)
pd.set_option("display.width", 280); pd.set_option("display.max_rows", 400)
print(pd.crosstab([T.channel, T.cls], T.grade).to_string())
c = ["id", "channel", "cls", "tier", "grade", "ra", "dec", "ref_F213", "D213", "D184", "peak_excess", "sigma_cal", "lc_quiet", "achromatic", "f062_measured", "f062_test", "fit", "p_pspl", "p_bump", "t0_vvv", "tE_vvv", "u0_vvv", "catalogued"]
print(T[[x for x in c if x in T]].round(3).to_string(index=False))
