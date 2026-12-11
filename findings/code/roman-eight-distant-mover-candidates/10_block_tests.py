"""Amendment A4(b) measurements for survivors of stares with only two time blocks (program 1049), plus a summary of the pixel
vetting.  usage: 10_block_tests.py <stare> <tier>
 B1 within-block motion: detections are grouped by filter block. Model 'drift' = one free position per block and ONE common
    velocity fitted from the motion INSIDE the blocks only (so it is independent of the offset between the two blocks).
    v_within, its error, and its component along the full-fit direction (v_par) are compared with the full-fit rate.
    Also chi2 of the full linear fit and of the two-fixed-positions model (same number of parameters when there are 2 blocks).
 B2 static reference: in every 'ref' cut-out (same sky position, other date) the largest 3x3-pixel box S/N within 1" (9 px)
    of the centre; for comparison the same statistic in the 'track' cut-outs. Uses work/movers/vet/<sid>.npz.
 Pixel summary: number of covering exposures, number with forced S/N >= 3 at the predicted position, forced fluxes per filter.
-> work/movers/vet/blocktests_<stare>_<tier>.csv"""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mlib
from scipy.ndimage import uniform_filter
stare, tier = sys.argv[1:3]; SV = pd.read_csv("%s/search/%s_%s_survivors.csv" % (mlib.W, stare, tier)); DT = pd.read_csv("%s/search/%s_%s_survivor_dets.csv" % (mlib.W, stare, tier)); rows = []
def boxpeak(im, r=9):
    md = np.nanmedian(im); sg = 1.4826 * np.nanmedian(np.abs(im - md)); f = np.where(np.isfinite(im), im, md); s = (uniform_filter(f, 3) * 9 - 9 * md) / (3 * sg); yy, xx = np.mgrid[:im.shape[0], :im.shape[1]]
    m = np.hypot(xx - 30, yy - 30) <= r; return float(s[m].max()), float(s[30, 30])
for s in SV.itertuples():
    d = DT[DT.sid == s.sid]; t = (d.mjd.values - d.mjd.values.mean()) * 24; X = np.c_[d.xi.values, d.eta.values]; w = 1 / d.sig.values ** 2; b = pd.factorize(d.filt)[0]; nb = b.max() + 1
    # drift model: per-block centroid removed, common velocity from within-block motion
    tc = t.copy(); Xc = X.copy()
    for k in range(nb):
        m = b == k; tc[m] -= (w[m] * t[m]).sum() / w[m].sum(); Xc[m] -= (w[m][:, None] * X[m]).sum(0) / w[m].sum()
    stt = (w * tc * tc).sum(); r = dict(sid=s.sid, grade=s.grade, n=s.n, nfilt=nb, rate=s.rate, pa=s.pa)
    if stt > 0 and (np.bincount(b) >= 2).any():
        vw = (w[:, None] * tc[:, None] * Xc).sum(0) / stt; sv = 1 / np.sqrt(stt); u = np.array([s.rateE, s.rateN]) / s.rate; chi_2cl = float((w * (Xc ** 2).sum(1)).sum()); chi_dr = float((w * ((Xc - vw[None, :] * tc[:, None]) ** 2).sum(1)).sum())
        r.update(v_within_E=vw[0], v_within_N=vw[1], sig_v_within=sv, v_par=float(vw @ u), v_perp=float(vw @ np.array([-u[1], u[0]])), v_par_over_sig=float(vw @ u) / sv, v_par_minus_rate_over_sig=(float(vw @ u) - s.rate) / sv,
                 chi2_two_fixed=chi_2cl, chi2_linear=s.chi2dof * max(2 * s.n - 4, 1), dof_two_fixed=2 * s.n - 2 * nb)
    f = "%s/vet/%s_forced.csv" % (mlib.W, s.sid)
    if os.path.exists(f):
        F = pd.read_csv(f); tr = F[F.kind == "track"]; rf = F[F.kind == "ref"]; z = np.load("%s/vet/%s.npz" % (mlib.W, s.sid)); pk = {"track": [], "ref": []}
        for k in z.files: pk[k.split("|")[0]].append(boxpeak(z[k]))
        r.update(n_cover=len(tr), n_cat=int(tr.cat_sn.notna().sum()), n_forced_ge3=int((tr.sn >= 3).sum()), forced_sn_track=" ".join("%.1f" % v for v in tr.sn), n_ref=len(rf), forced_sn_ref=" ".join("%.1f" % v for v in rf.sn),
                 ref_peak_max=max([p[0] for p in pk["ref"]]) if pk["ref"] else np.nan, track_peak_median=float(np.median([p[0] for p in pk["track"]])) if pk["track"] else np.nan)
        for flt, g in tr.groupby("filt"): r["forced_ab_" + flt] = float(mlib.abmag((g.flux / g.err ** 2).sum() / (1 / g.err ** 2).sum())) if ((g.flux / g.err ** 2).sum() > 0) else np.nan
        r["nbad_max"] = int(tr.nbad.max())
    rows.append(r)
R = pd.DataFrame(rows); R.to_csv("%s/vet/blocktests_%s_%s.csv" % (mlib.W, stare, tier), index=False); pd.set_option("display.width", 300); pd.set_option("display.max_colwidth", 70)
c1 = [c for c in ["sid", "grade", "n", "rate", "v_par", "sig_v_within", "v_par_over_sig", "v_par_minus_rate_over_sig", "v_perp", "chi2_linear", "chi2_two_fixed"] if c in R]; print(R[c1].round(2).to_string(index=False))
c2 = [c for c in ["sid", "n_cover", "n_cat", "n_forced_ge3", "forced_sn_track", "forced_sn_ref", "ref_peak_max", "track_peak_median", "forced_ab_f062", "forced_ab_f158", "nbad_max"] if c in R]
if len(c2) > 1: print(R[c2].round(2).to_string(index=False))
