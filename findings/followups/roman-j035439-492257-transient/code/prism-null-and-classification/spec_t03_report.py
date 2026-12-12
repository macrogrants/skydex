"""Task 8 (T03): combine the per-visit prism extractions of spec_t03_extract.py, quantify what they support, make figures and tables.
usage: spec_t03_report.py      (reads work/transients2/spec/t03/extract_results.pkl)
All errors are empirical: every statistic applied to the target is applied identically to the 300 blank-sky extractions of each visit
(blank j of every visit combined into one pseudo-object), and the epoch difference is calibrated on non-variable field galaxies.
Outputs (work/transients2/spec/t03/): t03_prism_summary.txt, t03_host_prism_spectrum.csv, t03_prism_bands.csv,
fig_t03_prism_2d.png, fig_t03_prism_spectrum.png, fig_t03_prism_controls.png, fig_t03_prism_linesearch.png"""
import sys, os, pickle, json, numpy as np, pandas as pd, warnings
warnings.simplefilter("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spec_lib as L
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
O = L.W + "/t03"; R = pickle.load(open(O + "/extract_results.pkl", "rb")); LOG = []
def say(*a):
    s = " ".join(str(x) for x in a); print(s); LOG.append(s)
VIS = [v for v in ("E1a", "E1b", "E2a", "E2b") if v in R and R[v].get("on_det") and "blend_dn" in R[v]]
E1 = [v for v in VIS if v.startswith("E1")]; E2 = [v for v in VIS if v.startswith("E2")]
DATE = dict(E1a="2026-09-29 03:56 UT WFI01", E1b="2026-09-29 06:54 UT WFI01", E2a="2026-10-11 18:37 UT WFI01", E2b="2026-10-11 22:01 UT WFI10")
BANDS = dict(f087=(760, 977), f106=(927, 1192), f129=(1131, 1454), f158=(1380, 1774))
HOSTCAT = dict(f062=26.26, f087=24.49, f106=23.49, f129=23.06, f158=22.67, f184=22.46)            # Kron AB of the host (imaging)
T03MAG = dict(f087=25.83, f106=25.70, f129=25.76, f158=25.97)                                    # T03 on 2026-10-11 (imaging)
ujy = lambda m: 10 ** ((23.9 - m) / 2.5)
wl = R[VIS[0]]["wl"]; N = 195; good = (wl >= 780) & (wl <= 1790)

def spec(v, key="blend_dn", bias="bias_gal"):       # bias-corrected spectrum of a visit in micro-Jy
    return (R[v][key] - R[v][bias]) * R[v]["ujy_per_dn"]
def blanks(v, kind="gal"):
    return (R[v]["blank_" + kind] - R[v]["bias_" + kind]) * R[v]["ujy_per_dn"]
def err(v, kind="gal"):
    return R[v]["sig_" + kind] * R[v]["ujy_per_dn"]
def combine(vs, f, kind="gal"):
    """inverse-variance mean over visits; f(v) -> [..,195]"""
    w = np.array([1 / err(v, kind) ** 2 for v in vs]); a = np.array([f(v) for v in vs])
    if a.ndim == 3: w = w[:, None, :]
    ok = np.isfinite(a) & np.isfinite(w) & (w > 0); return np.where(ok, a * w, 0).sum(0) / np.maximum(np.where(ok, w, 0).sum(0), 1e-30)
def nbl(vs): return min(len(R[v]["blank_gal"]) for v in vs)
def comb_blank(vs, kind="gal"):
    n = nbl(vs); return combine(vs, lambda v: blanks(v, kind)[:n], kind)
def binned(a, nb):
    n = (N // nb) * nb; return np.nanmean(a[..., :n].reshape(a.shape[:-1] + (n // nb, nb)), axis=-1)
def rsig(a, axis=0):
    return 1.4826 * np.nanmedian(np.abs(a - np.nanmedian(a, axis=axis, keepdims=True)), axis=axis)
def bandavg(a, e):
    o = {}
    for b, (l0, l1) in BANDS.items():
        m = (wl >= l0) & (wl <= l1) & np.isfinite(e) & (e > 0); w = np.where(np.isfinite(a[..., m]), 1 / e[m] ** 2, 0)
        o[b] = (np.nan_to_num(a[..., m]) * w).sum(-1) / w.sum(-1)
    return o

say("T03 / host prism analysis; visits used:", ", ".join("%s (%s, %d x 303 s)" % (v, DATE[v], R[v]["nexp"]) for v in VIS))
for v in ("E1a", "E1b", "E2a", "E2b"):
    if v in R and v not in VIS: say("   visit %s not used: trace not on the detector or not reduced" % v)
for v in VIS:
    r = R[v]; say("  %s: host direct pixel (%.1f, %.1f); trace x %.1f, rows %.1f-%.1f; T03 trace %.1f px across / %+.1f rows along from the host trace; in-situ flux correction %.3f; catalogue traces within 10 px: %d" % (
        v, r["xh"], r["yh"], r["trace_x"], r["trace_y_red"], r["trace_y_blue"], r["cross_sep"], r["along_sep_rows"], r["fcorr"], r["n_neigh"]))
    say("      flux-scale control after correction (prism/catalogue, isolated compact sources): " + "  ".join("%s %.2f+-%.2f (n=%d)" % (b, *x) for b, x in r["known_ratio"].items()))

# ---------------- 1. expected S/N for a 25.7 AB point source
say("\n1. Noise measured at blank positions and the expected signal-to-noise of a 25.7 AB (0.19 micro-Jy) point source")
rows = []
for label, vs in [("one visit (3 x 303 s), %s" % v, [v]) for v in E2] + ([("both 2026-10-11 visits (6 x 303 s)", E2)] if len(E2) > 1 else []):
    B = comb_blank(vs, "ps"); s1 = rsig(B); s2 = rsig(binned(B, 2)); ba = bandavg(B, combine(vs, lambda v: err(v, "ps"), "ps")); rec = dict(case=label)
    for lam in (900, 1100, 1300, 1500, 1700):
        i = int(np.argmin(np.abs(wl - lam))); rec["sig_per_sample_%d" % lam] = s1[i]; rec["sig_resel_%d" % lam] = s2[i // 2]; rec["snr_resel_%d" % lam] = 0.19 / s2[i // 2]
    for b in BANDS: rec["sig_band_" + b] = rsig(ba[b]); rec["snr_band_" + b] = ujy(T03MAG[b]) / rsig(ba[b])
    rows.append(rec)
    say("  %s: 1-sigma per resolution element (2 px) in micro-Jy at 0.9/1.1/1.3/1.5/1.7 um: %s -> S/N of a 0.19 micro-Jy source per resolution element: %s" % (
        label, " ".join("%.2f" % rec["sig_resel_%d" % l] for l in (900, 1100, 1300, 1500, 1700)), " ".join("%.2f" % rec["snr_resel_%d" % l] for l in (900, 1100, 1300, 1500, 1700))))
    say("      whole-band averages: 1-sigma %s micro-Jy -> S/N of T03 at its imaging flux, if it were isolated: %s" % (
        " ".join("%s %.3f" % (b, rec["sig_band_" + b]) for b in BANDS), " ".join("%s %.1f" % (b, rec["snr_band_" + b]) for b in BANDS)))
SN = pd.DataFrame(rows); SN.to_csv(O + "/t03_prism_expected_snr.csv", index=False)

# ---------------- 2. band averages per visit, host flux scale, epoch difference
say("\n2. Band averages of the host+T03 blend (Gaussian sigma 2.0 px on the host trace), micro-Jy, bias-corrected; errors = blank scatter of the visit")
rows = []
for v in VIS:
    ba = bandavg(spec(v), err(v)); bb = bandavg(blanks(v), err(v)); rec = dict(visit=v, date=DATE[v])
    for b in BANDS: rec[b] = float(ba[b]); rec[b + "_err"] = float(rsig(bb[b]))
    rows.append(rec); say("  %s  %s" % (v, "  ".join("%s %.2f +- %.2f" % (b, rec[b], rec[b + "_err"]) for b in BANDS)))
BT = pd.DataFrame(rows)
say("  imaging catalogue, host Kron: " + "  ".join("%s %.2f" % (b, ujy(HOSTCAT[b])) for b in BANDS) + " ; T03 on 2026-10-11: " + "  ".join("%s %.2f" % (b, ujy(T03MAG[b])) for b in BANDS))
DT = None
if E1 and E2:
    G = pd.read_csv(O + "/controls_galaxy_differences.csv")
    say("\n3. Epoch difference of the blend, (each 2026-10-11 visit) - (mean of %s), against the same difference for non-variable field galaxies of AB(F158) 21.7-23.7 on the same detectors" % "+".join(E1))
    rows = []
    for b in BANDS:
        rec = dict(band=b, t03_imaging_ujy=ujy(T03MAG[b])); ds = []; ss = []
        for v2 in E2:
            d = float(BT[BT.visit == v2][b].iloc[0] - BT[BT.visit.isin(E1)][b].mean()); Gv = G[G.src_visit == v2]
            gdv = (Gv[v2 + "_" + b] - Gv[[v + "_" + b for v in E1]].mean(axis=1)).dropna().values; gm = float(np.median(gdv)); gs = float(rsig(gdv))
            rec.update({v2 + "_diff": d, v2 + "_gal_median": gm, v2 + "_gal_sigma": gs, v2 + "_n_gal": len(gdv)}); ds.append(d - gm); ss.append(gs)
            say("  %s %s: blend difference %+.3f micro-Jy ; field galaxies: median %+.3f, robust sigma %.3f (n=%d)" % (b, v2, d, gm, gs, len(gdv)))
        rec["diff_zero_corrected_mean"] = float(np.mean(ds)); rec["sigma_conservative"] = float(np.mean(ss)); rec["nsigma"] = rec["diff_zero_corrected_mean"] / rec["sigma_conservative"]; rec["expected_snr_t03"] = rec["t03_imaging_ujy"] / rec["sigma_conservative"]
        rows.append(rec)
        say("  %s combined (galaxy median removed, mean of the visits; sigma = mean of the per-visit galaxy sigmas, conservative because the pre-event term is shared): %+.3f +- %.3f micro-Jy = %+.1f sigma ; T03 imaging flux %.3f -> expected S/N %.1f" % (
            b, rec["diff_zero_corrected_mean"], rec["sigma_conservative"], rec["nsigma"], rec["t03_imaging_ujy"], rec["expected_snr_t03"]))
    DT = pd.DataFrame(rows); DT.to_csv(O + "/t03_prism_epoch_difference.csv", index=False)
BT.to_csv(O + "/t03_prism_bands.csv", index=False)

# ---------------- 3. host spectrum (all visits; T03 adds ~5-10 per cent on 2026-10-11), binned, with empirical errors
ALL = combine(VIS, spec); BALL = comb_blank(VIS); eall = rsig(BALL)
PRE = combine(E1, spec) if E1 else np.full(N, np.nan); BPRE = comb_blank(E1) if E1 else None
POST = combine(E2, spec) if E2 else np.full(N, np.nan); BPOST = comb_blank(E2) if E2 else None
T = pd.DataFrame(dict(sample=np.arange(N), wl_nm=wl, all_ujy=ALL, all_err=eall, pre_ujy=PRE, pre_err=rsig(BPRE) if BPRE is not None else np.nan, post_ujy=POST, post_err=rsig(BPOST) if BPOST is not None else np.nan))
if E1 and E2:
    n = min(len(BPRE), len(BPOST)); T["diff_ujy"] = POST - PRE; T["diff_err"] = rsig(BPOST[:n] - BPRE[:n])
for v in VIS: T[v + "_ujy"] = spec(v); T[v + "_err"] = err(v)
T.to_csv(O + "/t03_host_prism_spectrum.csv", index=False)
NB = 6; wb = binned(wl, NB); fb = binned(ALL, NB); eb = rsig(binned(BALL, NB)); m = (wb > 790) & (wb < 1785)
say("\n4. Host spectrum, all %d visits (%d s), in bins of %d samples: median S/N per bin %.1f (0.8-1.0 um: %.1f ; 1.0-1.4 um: %.1f ; 1.4-1.78 um: %.1f) ; per resolution element (2 px) median S/N %.1f" % (
    len(VIS), sum(R[v]["nexp"] for v in VIS) * 303, NB, np.nanmedian((fb / eb)[m]), np.nanmedian((fb / eb)[(wb > 800) & (wb < 1000)]), np.nanmedian((fb / eb)[(wb > 1000) & (wb < 1400)]), np.nanmedian((fb / eb)[(wb > 1400) & (wb < 1780)]),
    np.nanmedian((binned(ALL, 2) / rsig(binned(BALL, 2)))[(binned(wl, 2) > 1000) & (binned(wl, 2) < 1780)])))

# ---------------- 4. emission-line search (matched filter on the continuum-subtracted spectrum), null distribution from blanks and field galaxies
from scipy.ndimage import median_filter
def mf(a, e):
    """matched-filter S/N for an unresolved line (Gaussian kernel, sigma 1.0 sample) after removing a running median (21 samples)"""
    a = np.atleast_2d(a); c = np.array([median_filter(np.nan_to_num(x, nan=np.nanmedian(x)), 21, mode="nearest") for x in a]); r = np.nan_to_num(a - c); w = np.where(np.isfinite(e) & (e > 0), 1 / e ** 2, 0)
    k = np.exp(-0.5 * (np.arange(-3, 4) / 1.0) ** 2); num = np.array([np.convolve(x * w, k, mode="same") for x in r]); den = np.sqrt(np.convolve(w, k ** 2, mode="same"))
    return num / np.maximum(den, 1e-30)
def linestat(vs, extra=None):
    A_ = combine(vs, spec); B_ = comb_blank(vs); e_ = rsig(B_); Mb_ = mf(B_, e_); sc = rsig(Mb_); out = [mf(A_, e_)[0] / sc, Mb_ / sc]      # blanks have unit scatter at every sample
    if extra is not None: out.append(mf(extra, e_) / sc)
    return out
Mh, Mb = linestat(VIS); mx = np.nanmax(Mb[:, good], axis=1); thr = np.percentile(mx, [50, 95, 99]); ih = int(np.nanargmax(np.where(good, Mh, -9)))
say("\n5. Emission-line search in the all-visit host spectrum (matched filter, unresolved line): highest peak %.1f at %.0f nm (sample %d) ; maxima of the %d blank pseudo-spectra: median %.1f, 95th %.1f, 99th percentile %.1f ; fraction of blanks with a higher maximum: %.3f" % (
    Mh[ih], wl[ih], ih, len(mx), thr[0], thr[1], thr[2], float((mx >= Mh[ih]).mean())))
gs = R.get("galaxy_spec"); gv = [v for v in R.get("galaxy_spec_visits", []) if v in VIS]; mg = None
if gs is not None and len(gv) >= 2 and all(v in gs for v in gv):
    Gs = combine(gv, lambda v: (gs[v] - R[v]["bias_gal"]) * R[v]["ujy_per_dn"]); Mh3, Mb3, Mg = linestat(gv, Gs); mg = np.nanmax(Mg[:, good], axis=1); h3 = float(np.nanmax(Mh3[good]))
    say("   same statistic on the visits %s for %d field galaxies of similar brightness (continua, real features and trace confusion included): median %.1f, 95th %.1f, 99th %.1f ; the host on the same visits: %.1f ; fraction of galaxies with a higher maximum: %.3f" % (
        "+".join(gv), len(mg), *np.percentile(mg, [50, 95, 99]), h3, float((mg >= h3).mean())))
pk = []
for v in VIS:
    Mv = linestat([v])[0]; pk.append("%s %.1f" % (v, np.nanmax(Mv[max(ih - 2, 0):ih + 3])))
say("   the same peak visit by visit (max within +-2 samples): " + "  ".join(pk))
top = np.argsort(-np.where(good, Mh, -9))[:12]; sel = []
for i in top:
    if all(abs(i - j) > 3 for j in sel): sel.append(int(i))
say("   five highest peaks: " + " ; ".join("%.0f nm (%.1f)" % (wl[i], Mh[i]) for i in sel[:5]))
# line flux sensitivity: 5-sigma (single-trial) line flux for an unresolved line from the blank scatter of the matched-filter amplitude
k = np.exp(-0.5 * (np.arange(-3, 4) / 1.0) ** 2); dl = np.gradient(wl)
def lineflux(a, e):     # amplitude of the kernel (micro-Jy at peak) -> integrated line flux in 1e-17 erg/s/cm2
    a = np.atleast_2d(a); c = np.array([median_filter(np.nan_to_num(x, nan=np.nanmedian(x)), 21, mode="nearest") for x in a]); r = np.nan_to_num(a - c); w = np.where(np.isfinite(e) & (e > 0), 1 / e ** 2, 0)
    amp = np.array([np.convolve(x * w, k, mode="same") for x in r]) / np.maximum(np.convolve(w, k ** 2, mode="same"), 1e-30)
    return amp * 1e-32 * 2.998e8 / (wl * 1e-9) ** 2 * 1e-9 * (np.sqrt(2 * np.pi) * 1.0 * dl) * 1e3 / 1e-17      # micro-Jy -> W m-2 Hz-1 -> W m-2 nm-1 -> x nm -> erg s-1 cm-2
LFb = lineflux(BALL, eall); lf5 = 5 * rsig(LFb); LFh = lineflux(ALL, eall)[0]
say("   5-sigma (single-trial) unresolved-line flux limits from the blanks, 1e-17 erg/s/cm2: " + "  ".join("%.0f nm: %.1f" % (l, lf5[int(np.argmin(np.abs(wl - l)))]) for l in (850, 1000, 1150, 1300, 1450, 1600, 1750)))
ZC = {"photo-z 1.08": 1.08, "Euclid grism candidate 1.253": 1.253, "Euclid grism candidate 1.321": 1.321, "Euclid grism candidate 1.816": 1.816}
LINES = {"[O II] 3727": 372.7, "H-beta": 486.1, "[O III] 5007": 500.7, "H-alpha": 656.3}
rows = []
for zn, z in ZC.items():
    for ln, l0 in LINES.items():
        lo = l0 * (1 + z)
        if 790 < lo < 1785:
            i = int(np.argmin(np.abs(wl - lo))); j = slice(max(i - 9, 0), i + 10); jj = int(np.nanargmax(Mh[j])) + max(i - 9, 0)       # +-9 samples: allowance for the unverified wavelength zero point
            rows.append(dict(redshift=zn, line=ln, expected_nm=round(lo, 1), mf_snr_at_expected=round(float(Mh[i]), 2), max_mf_snr_within_9_samples=round(float(Mh[jj]), 2), at_nm=round(float(wl[jj]), 1),
                             line_flux_1e17=round(float(LFh[i]), 2), limit_5sigma_1e17=round(float(lf5[i]), 2)))
ZT = pd.DataFrame(rows); ZT.to_csv(O + "/t03_host_line_table.csv", index=False)
say("   lines expected at the published redshift candidates (matched-filter S/N at the expected wavelength; highest within +-9 samples; 5-sigma limit in 1e-17 erg/s/cm2):")
for r in ZT.itertuples(): say("     %-30s %-13s %7.1f nm  S/N %+5.1f  (max nearby %+5.1f at %.0f nm)  limit %.1f" % (r.redshift, r.line, r.expected_nm, r.mf_snr_at_expected, r.max_mf_snr_within_9_samples, r.at_nm, r.limit_5sigma_1e17))

# ---------------- 5. continuum break: two-level step fit over 0.80-1.25 um on 4-sample bins, errors from blanks
nb = 4; wq = binned(wl, nb); fq = binned(ALL, nb); Bq = binned(BALL, nb); eq = rsig(Bq); mq = (wq > 790) & (wq < 1300) & np.isfinite(fq)
def stepfit(f):
    best = []
    for kbr in range(2, mq.sum() - 2):
        idx = np.where(mq)[0]; lo = idx[:kbr]; hi = idx[kbr:]; w_lo = 1 / eq[lo] ** 2; w_hi = 1 / eq[hi] ** 2
        a = (f[lo] * w_lo).sum() / w_lo.sum(); b = (f[hi] * w_hi).sum() / w_hi.sum(); chi = (((f[lo] - a) ** 2) * w_lo).sum() + (((f[hi] - b) ** 2) * w_hi).sum(); best.append((chi, 0.5 * (wq[lo[-1]] + wq[hi[0]]), a, b))
    best = np.array(best); w_all = 1 / eq[mq] ** 2; c0 = (((f[mq] - (f[mq] * w_all).sum() / w_all.sum()) ** 2) * w_all).sum(); return best, c0
bf, c0 = stepfit(fq); kb = int(np.argmin(bf[:, 0])); okr = bf[bf[:, 0] < bf[kb, 0] + 1.0][:, 1]
# linear-slope alternative (a smooth red continuum) for comparison
xq = wq[mq]; Wq = 1 / eq[mq] ** 2; Aq = np.c_[np.ones(mq.sum()), xq - xq.mean()]; co = np.linalg.solve(Aq.T @ (Aq * Wq[:, None]), Aq.T @ (fq[mq] * Wq)); clin = (((fq[mq] - Aq @ co) ** 2) * Wq).sum()
say("\n6. Continuum shape 0.79-1.30 um (bins of %d samples, n=%d): chi2 constant %.1f, straight line %.1f, two-level step %.1f at %.0f nm (levels %.2f -> %.2f micro-Jy; delta-chi2 < 1 range %.0f-%.0f nm)" % (
    nb, mq.sum(), c0, clin, bf[kb, 0], bf[kb, 1], bf[kb, 2], bf[kb, 3], okr.min(), okr.max()))
say("   a step is%s preferred over a smooth slope (delta chi2 = %.1f for one extra parameter); if it were the 4000 A break it would put the host at z = %.2f (range %.2f-%.2f)" % (
    "" if clin - bf[kb, 0] > 9 else " NOT significantly", clin - bf[kb, 0], bf[kb, 1] / 400.0 - 1, okr.min() / 400.0 - 1, okr.max() / 400.0 - 1))

# ---------------- figures
fig, ax = plt.subplots(1, len(VIS), figsize=(3.4 * len(VIS), 7.5), squeeze=False)
for a, v in zip(ax[0], VIS):
    r2 = np.load("%s/rect_host_%s.npy" % (O, v)); im = r2 - np.nanmedian(r2[:, np.abs(np.arange(-20, 21)) >= 9], axis=1)[:, None]; s = np.nanmedian(R[v]["sig_gal"]) / 2.5
    a.imshow(im, origin="lower", aspect="auto", cmap="gray_r", vmin=-2 * s, vmax=6 * s, extent=[-20.5, 20.5, -0.5, 194.5]); a.set_title("%s\n%s" % (v, DATE[v]), fontsize=9); a.set_xlabel("cross-dispersion offset from host trace (px)")
    tk = [0, 40, 80, 120, 160, 194]; a.set_yticks(tk); a.set_yticklabels(["%.2f" % (wl[t] / 1e3) for t in tk]); a.axvline(R[v]["cross_sep"], color="r", lw=0.6, ls=":")
ax[0][0].set_ylabel("wavelength (um); red dotted line = T03 trace"); fig.suptitle("Rectified prism stacks at the host of T03 (sky-subtracted, bad pixels blank)", fontsize=10)
fig.savefig(O + "/fig_t03_prism_2d.png", dpi=110, bbox_inches="tight"); plt.close(fig)

fig, ax = plt.subplots(3, 1, figsize=(10, 11), sharex=True)
col = dict(E1a="#1f77b4", E1b="#17becf", E2a="#d62728", E2b="#ff7f0e")
for v in VIS:
    b = binned(spec(v), NB); e = rsig(binned(blanks(v), NB)); ax[0].errorbar(wb[m] / 1e3 + (VIS.index(v) - 1.5) * 0.004, b[m], e[m], fmt="o-", ms=3, lw=0.7, color=col[v], label="%s  %s" % (v, DATE[v]))
piv = dict(f087=0.869, f106=1.056, f129=1.293, f158=1.577)
ax[0].plot([piv[b] for b in BANDS], [ujy(HOSTCAT[b]) for b in BANDS], "ks", ms=9, mfc="none", label="host, imaging catalogue (Kron)")
ax[0].set_ylabel("f_nu (micro-Jy)"); ax[0].legend(fontsize=8, loc="upper left"); ax[0].set_title("Host of T03 (+T03 on 2026-10-11): Roman prism, per visit, bins of %d samples; errors from blank-sky extractions" % NB, fontsize=10); ax[0].axhline(0, color="k", lw=0.5)
ax[1].errorbar(wb[m] / 1e3, fb[m], eb[m], fmt="o-", ms=3, color="k", label="all %d visits" % len(VIS)); ax[1].plot([piv[b] for b in BANDS], [ujy(HOSTCAT[b]) for b in BANDS], "rs", ms=9, mfc="none", label="imaging catalogue (Kron)")
ax[1].axhline(0, color="k", lw=0.5); ax[1].set_ylabel("f_nu (micro-Jy)"); ax[1].legend(fontsize=8, loc="upper left")
if E1 and E2:
    n = min(len(BPRE), len(BPOST)); d = binned(POST - PRE, NB); de = rsig(binned(BPOST[:n] - BPRE[:n], NB)); ax[2].errorbar(wb[m] / 1e3, d[m], de[m], fmt="o", ms=3, color="k", label="2026-10-11 minus 2026-09-29 (blend on host trace); blank-noise errors only")
    ax[2].plot([piv[b] for b in BANDS], [ujy(T03MAG[b]) for b in BANDS], "r*", ms=11, label="T03 imaging photometry 2026-10-11"); ax[2].axhline(0, color="k", lw=0.5); ax[2].legend(fontsize=8); ax[2].set_ylabel("difference (micro-Jy)")
ax[2].set_xlabel("wavelength (um); CRDS prism grid anchored on the red cut-off, zero point not verified with lines")
fig.savefig(O + "/fig_t03_prism_spectrum.png", dpi=110, bbox_inches="tight"); plt.close(fig)

fig, ax = plt.subplots(2, 2, figsize=(12, 8.5))
for v in VIS: ax[0, 0].plot(wl / 1e3, rsig(binned(blanks(v, "ps"), 1)), color=col[v], lw=1, label=v)
ax[0, 0].axhline(0.19, color="r", ls="--", label="T03, 25.7 AB"); ax[0, 0].set_yscale("log"); ax[0, 0].set_ylim(0.05, 20); ax[0, 0].set_xlabel("wavelength (um)"); ax[0, 0].set_ylabel("1-sigma per sample, point-source extraction (micro-Jy)"); ax[0, 0].legend(fontsize=8); ax[0, 0].set_title("(a) blank-sky noise per visit", fontsize=10)
for v in VIS:
    K = pd.read_csv("%s/controls_known_%s.csv" % (O, v)); K = K[K.band.isin(["f106", "f129", "f158"])]; ax[0, 1].loglog(K.cat_ujy, K.prism_ujy, ".", ms=3, color=col[v], label=v)
xx = np.array([0.5, 80]); ax[0, 1].plot(xx, xx, "k-", lw=0.5); ax[0, 1].set_xlabel("catalogue flux (micro-Jy)"); ax[0, 1].set_ylabel("prism band average (micro-Jy)"); ax[0, 1].legend(fontsize=8); ax[0, 1].set_title("(b) isolated compact sources, F106/F129/F158", fontsize=10)
if E1 and E2 and os.path.exists(O + "/controls_galaxy_differences.csv"):
    G = pd.read_csv(O + "/controls_galaxy_differences.csv"); v2 = E2[0]; Gv = G[G.src_visit == v2]
    for b, c in (("f106", "C0"), ("f129", "C2"), ("f158", "C3")):
        gdv = Gv[v2 + "_" + b] - Gv[[v + "_" + b for v in E1]].mean(axis=1); ax[1, 0].hist(gdv.clip(-2, 2), bins=np.arange(-2, 2.01, 0.1), histtype="step", color=c, label="field galaxies %s (n=%d)" % (b, gdv.notna().sum()))
        ax[1, 0].axvline(float(DT[DT.band == b][v2 + "_diff"].iloc[0]), color=c, ls="--")
    ax[1, 0].set_xlabel("band flux, %s minus mean of 2026-09-29 visits (micro-Jy); dashed = T03+host" % v2); ax[1, 0].legend(fontsize=8); ax[1, 0].set_title("(c) epoch difference: T03+host against non-variable galaxies", fontsize=10)
ax[1, 1].hist(mx, bins=np.arange(1, 9, 0.25), histtype="step", color="k", label="blank pseudo-spectra")
if mg is not None: ax[1, 1].hist(mg.clip(0, 8.9), bins=np.arange(1, 9, 0.25), histtype="step", color="C1", label="field galaxies")
ax[1, 1].axvline(Mh[ih], color="r", label="host of T03 (%.1f at %.0f nm)" % (Mh[ih], wl[ih])); ax[1, 1].set_xlabel("highest matched-filter line S/N in the spectrum"); ax[1, 1].legend(fontsize=8); ax[1, 1].set_title("(d) emission-line search: look-elsewhere control", fontsize=10)
fig.savefig(O + "/fig_t03_prism_controls.png", dpi=110, bbox_inches="tight"); plt.close(fig)

fig, ax = plt.subplots(2, 1, figsize=(11, 7), sharex=True)
ax[0].errorbar(wl[good] / 1e3, ALL[good], eall[good], fmt="-", color="k", lw=0.8, elinewidth=0.4, ecolor="0.6"); ax[0].set_ylabel("host f_nu per sample (micro-Jy), all visits"); ax[0].axhline(0, color="k", lw=0.4)
ax[1].plot(wl[good] / 1e3, Mh[good], "k-", lw=0.9); ax[1].axhline(thr[1], color="C1", ls="--", label="95%% of blank maxima (%.1f)" % thr[1]); ax[1].axhline(thr[2], color="r", ls="--", label="99%% (%.1f)" % thr[2])
cz = {"photo-z 1.08": "C0", "Euclid grism candidate 1.253": "C2", "Euclid grism candidate 1.321": "C4", "Euclid grism candidate 1.816": "C5"}
for r in ZT.itertuples(): ax[1].axvline(r.expected_nm / 1e3, color=cz[r.redshift], lw=0.8, ls=":"); ax[1].text(r.expected_nm / 1e3, ax[1].get_ylim()[0] + 0.3 + 0.5 * list(cz).index(r.redshift), r.line.split()[0], color=cz[r.redshift], fontsize=6, rotation=90, va="bottom")
ax[1].set_ylabel("matched-filter line S/N (blank-normalised)"); ax[1].set_xlabel("wavelength (um); dotted: lines at z = 1.08 (blue), 1.253 (green), 1.321 (purple), 1.816 (brown)"); ax[1].legend(fontsize=8)
fig.savefig(O + "/fig_t03_prism_linesearch.png", dpi=110, bbox_inches="tight"); plt.close(fig)
open(O + "/t03_prism_summary.txt", "w").write("\n".join(LOG) + "\n")
