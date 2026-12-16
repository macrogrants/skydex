#!/usr/bin/env python3
"""Independent audit of the TIC 19015141 / UCAC4 301-056063 roAp-candidate finding.

Inputs: a clone of https://github.com/Belzedar94/tess-galah-ucac4-301-056063-roap
(commit 6d645751988a204a04e76d6360036d00663f1cb3). Only the raw files under data/ are
read; none of the submission's code or outputs is used.

    python3 audit.py /path/to/tess-galah-ucac4-301-056063-roap [outdir]

Needs numpy, scipy, astropy, matplotlib. Optional: cuperiod (PyPI) for the
pre-whitening cross-check; nssvet (not public) for the Gaia epoch-astrometry section.
Writes audit_numbers.json and audit-summary.png to outdir.
"""
import json
import os
import sys

import numpy as np
from astropy.io import fits
from scipy.ndimage import gaussian_filter1d, maximum_filter1d, median_filter, uniform_filter1d
from scipy.optimize import minimize_scalar

C_KMS = 299792.458
CEN = {35: (6, 6), 99: (6, 5)}            # (row, col) of the pixel holding the target (from the cutout WCS)
WCS_XY = {35: (5.645, 5.875), 99: (5.253, 5.802)}
NEIGHBOUR_XY = {35: (3, 8), 99: (5, 2)}   # brightest other star in each cutout


def hp(t, y, win_d=0.3):
    """Running-median high-pass, applied per continuous segment."""
    k = int(win_d / np.median(np.diff(t))) | 1
    out = np.empty_like(y)
    seg = np.r_[0, np.where(np.diff(t) > 0.2)[0] + 1, len(t)]
    for a, b in zip(seg[:-1], seg[1:]):
        out[a:b] = y[a:b] - median_filter(y[a:b], size=min(k, (b - a) | 1), mode="reflect")
    return out


def clip(y, n=5):
    return np.abs(y - np.median(y)) < n * 1.4826 * np.median(np.abs(y - np.median(y)))


def sinfit(t, y, f):
    A = np.c_[np.sin(2 * np.pi * f * t), np.cos(2 * np.pi * f * t), np.ones_like(t)]
    c = np.linalg.lstsq(A, y, rcond=None)[0]
    r = y - A @ c
    cov = np.linalg.inv(A.T @ A) * r.var(ddof=3)
    return np.hypot(c[0], c[1]), np.sqrt(0.5 * (cov[0, 0] + cov[1, 1])), np.arctan2(c[1], c[0])


def ampspec(t, y, f):
    t0 = t - t.mean()
    out = np.empty(len(f))
    for i in range(0, len(f), 2000):
        out[i:i + 2000] = 2 / len(t) * np.abs((y * np.exp(-2j * np.pi * np.outer(f[i:i + 2000], t0))).sum(axis=1))
    return out


def load_cube(path):
    d = fits.open(path)[1].data
    t, F, q = d["TIME"], d["FLUX"].astype(float), d["QUALITY"]
    ok = np.isfinite(t) & (q == 0) & np.isfinite(F).all(axis=(1, 2))
    return t[ok], F[ok]


def photometry(t, F, cen):
    med = np.median(F, axis=0)
    bkg = np.median(F[:, med <= np.percentile(med, 25)], axis=1)
    r, c = cen
    f = (F - bkg[:, None, None])[:, r - 1:r + 2, c - 1:c + 2].sum(axis=(1, 2))
    y = hp(t, f / np.median(f) - 1)
    m = np.abs(y) < 5 * 1.4826 * np.median(np.abs(y))
    return t[m], y[m] * 1e6, bkg, med - np.percentile(med, 25)


def best_freq(t, y, lo=64.90, hi=65.04):
    tt = t - t.mean()
    r = minimize_scalar(lambda f: -sinfit(tt, y, f)[0], bounds=(lo, hi), method="bounded", options={"xatol": 1e-6})
    A, eA, ph = sinfit(tt, y, r.x)
    return r.x, np.sqrt(6) / np.pi * eA / A / (t[-1] - t[0]), A, eA, ph


def pixel_map(t, F, bkg, f, ph0, tm):
    base = np.c_[np.sin(2 * np.pi * f * (t - tm) + ph0), np.cos(2 * np.pi * f * (t - tm) + ph0), np.ones_like(t)]
    amp = np.zeros(F.shape[1:])
    err = np.zeros(F.shape[1:])
    for r in range(F.shape[1]):
        for c in range(F.shape[2]):
            yp = hp(t, F[:, r, c] - bkg)
            k = np.abs(yp) < 5 * 1.4826 * np.median(np.abs(yp))
            co = np.linalg.lstsq(base[k], yp[k], rcond=None)[0]
            amp[r, c] = co[0]
            err[r, c] = np.sqrt(np.linalg.inv(base[k].T @ base[k])[0, 0] * (yp[k] - base[k] @ co).var())
    return amp, err


def read_galah(path):
    d = fits.open(path)[1].data
    return np.array(d["wave"], float), np.array(d["sob"], float)


def ew(w, s, l, hw=0.30, cw=(0.6, 1.2)):
    m = abs(w - l) < hw
    c = (abs(w - l) > cw[0]) & (abs(w - l) < cw[1])
    return 1e3 * np.trapezoid(1 - s[m] / np.nanpercentile(s[c], 85), w[m])


def main(bundle, outdir):
    D = os.path.join(bundle, "data")
    out = {}
    rng = np.random.default_rng(1)

    # ---------------- TESS pixels ----------------
    LC, MAPS, FQ = {}, {}, {}
    for s, name in [(35, "tesscut_s35_11x11.fits"), (99, "tesscut_s99_11x11.fits")]:
        t, F = load_cube(os.path.join(D, name))
        tl, y, bkg, img = photometry(t, F, CEN[s])
        f, ef, A, eA, ph = best_freq(tl, y)
        FQ[s] = (f, ef, A, eA)
        LC[s] = (tl, y)
        amp, err = pixel_map(t, F, bkg, f, ph, tl.mean())
        MAPS[s] = (amp, err, img)
        r0, c0 = CEN[s]
        sl = (slice(r0 - 2, r0 + 3), slice(c0 - 2, c0 + 3))
        yy, xx = np.mgrid[r0 - 2:r0 + 3, c0 - 2:c0 + 3]
        cen = lambda a: ((a * xx).sum() / a.sum(), (a * yy).sum() / a.sum())
        cx, cy = cen(amp[sl])
        bs = np.array([cen(amp[sl] + rng.normal(0, err[sl])) for _ in range(2000)]).std(0)
        nx, ny = NEIGHBOUR_XY[s]
        Ab, eb, _ = sinfit(t - tl.mean(), hp(t, bkg), f)
        out[f"S{s}"] = dict(
            n=len(tl), freq_cd=round(f, 5), freq_err=round(ef, 5), amp_ppm=round(A, 1), amp_err=round(eA, 1),
            signal_centroid_xy=[round(cx, 2), round(cy, 2)], centroid_err_xy=[round(bs[0], 2), round(bs[1], 2)],
            wcs_target_xy=WCS_XY[s], target_3x3_amp_es=round(amp[r0 - 1:r0 + 2, c0 - 1:c0 + 2].sum(), 2),
            neighbour_3x3_amp_es=round(amp[ny - 1:ny + 2, nx - 1:nx + 2].sum(), 2),
            neighbour_3x3_err_es=round(float(np.sqrt((err[ny - 1:ny + 2, nx - 1:nx + 2] ** 2).sum())), 2),
            background_amp_es=round(Ab, 3), background_amp_err=round(eb, 3))
    f1 = FQ[99][0]
    att = lambda f, texp: abs(np.sinc(f * texp / 86400))   # np.sinc(x) = sin(pi x)/(pi x)
    out["intrinsic_amp_ppm"] = {s: [round(FQ[s][2] / att(FQ[s][0], e), 0), round(FQ[s][3] / att(FQ[s][0], e), 0)]
                                for s, e in ((35, 600), (99, 200))}
    out["freq_diff_S99_minus_S35"] = [round(FQ[99][0] - FQ[35][0], 5), round(float(np.hypot(FQ[35][1], FQ[99][1])), 5)]

    # S99 spectrum, alias, harmonics, sidebands
    t, y = LC[99]
    fg = np.arange(2, 216, 0.004)
    sp0 = ampspec(t, y, fg)
    tt = t - t.mean()
    A_ = np.c_[np.sin(2 * np.pi * f1 * tt), np.cos(2 * np.pi * f1 * tt), np.ones_like(tt)]
    res = y - A_ @ np.linalg.lstsq(A_, y, rcond=None)[0]
    sp = ampspec(t, res, fg)
    at = lambda f: float(sp[np.argmin(abs(fg - f))])
    side = (abs(fg - f1) < 1.5) & (abs(fg - f1) > 0.05)
    out["S99_spectrum"] = dict(amp_at_79p03_alias=round(float(sp0[np.argmin(abs(fg - 79.03))]), 0),
                               mean_noise_40_216=round(float(sp[fg > 40].mean()), 0),
                               resid_at_2f=round(at(2 * f1), 0), resid_at_half_f=round(at(f1 / 2), 0),
                               max_resid_within_1p5cd=round(float(sp[side].max()), 0),
                               highest_resid_peak=[round(float(fg[np.argmax(sp)]), 3), round(float(sp.max()), 0)])
    # coherence across segments
    segs = []
    for s in (35, 99):
        t, y = LC[s]
        cut = np.r_[0, np.where(np.diff(t) > 0.2)[0] + 1, len(t)]
        for a, b in zip(cut[:-1], cut[1:]):
            if b - a > 500:
                A, eA, ph = sinfit(t[a:b] - t.mean(), y[a:b], FQ[s][0])
                segs.append([s, round(float(t[a]), 1), round(A, 0), round(eA, 0), round(ph, 2)])
    out["segments_sector_tstart_amp_err_phase"] = segs

    # Sector 8, 1800 s: the signal should appear aliased, attenuated by |sinc|
    h = fits.open(os.path.join(D, "tess_s08_qlp_1800s.fits"))[1].data
    m = (h["QUALITY"] == 0) & np.isfinite(h["KSPSAP_FLUX"])
    t8 = h["TIME"][m]
    y8 = hp(t8, h["KSPSAP_FLUX"][m] / np.nanmedian(h["KSPSAP_FLUX"][m]) - 1, 0.5) * 1e6
    k = np.abs(y8) < 5 * 1.4826 * np.median(np.abs(y8))
    A8, e8, _ = sinfit(t8[k] - t8[k].mean(), y8[k], f1)
    a8 = att(f1, 1800)
    out["S8_1800s"] = dict(n=int(k.sum()), attenuation=round(a8, 3),
                           predicted_ppm=[round(out["intrinsic_amp_ppm"][35][0] * a8), round(out["intrinsic_amp_ppm"][99][0] * a8)],
                           measured_ppm=[round(A8, 0), round(e8, 0)])

    # archive light curves at the fitted frequency; low-frequency (rotation) search
    h = fits.open(os.path.join(D, "tess_s35_tess_spoc_600s.fits"))[1].data
    m = (h["QUALITY"] == 0) & np.isfinite(h["PDCSAP_FLUX"])
    tp, raw = h["TIME"][m], (h["PDCSAP_FLUX"][m] / np.nanmedian(h["PDCSAP_FLUX"][m]) - 1) * 1e6
    yh = hp(tp, raw)
    k = clip(yh)
    A, eA, _ = sinfit(tp[k] - tp[k].mean(), yh[k], FQ[35][0])
    out["S35_TESS_SPOC_PDCSAP_amp_ppm"] = [round(A, 0), round(eA, 0)]
    k = clip(raw)
    fl = np.arange(0.06, 5, 0.002)
    sl_ = ampspec(tp[k], raw[k] - raw[k].mean(), fl)
    out["S35_PDCSAP_lowfreq_max"] = dict(freq_cd=round(float(fl[np.argmax(sl_)]), 3), amp_ppm=round(float(sl_.max()), 0),
                                         median_level_ppm=round(float(np.median(sl_[fl > 0.5])), 0))

    try:   # optional cross-check with cuPeriod's automatic pre-whitening
        import cuperiod as cup
        st = cup.PreWhitenSettings(maximum_frequency=216.0, minimum_frequency=2.0, snr_window=2.0, backend="cpu")
        sol = cup.prewhiten(LC[99], settings=st)
        out["cuperiod_S99"] = dict(n_components=len(np.atleast_1d(sol.frequency)), freq=np.round(np.atleast_1d(sol.frequency), 5).tolist(),
                                   stop_reason=str(sol.stop_reason))
    except Exception as e:
        out["cuperiod_S99"] = "not run: " + type(e).__name__

    # ---------------- GALAH spectrum ----------------
    cat = json.load(open(os.path.join(D, "gaia_galah_catalog_snapshot.json")))
    wt, st_ = read_galah(os.path.join(D, "galah_target_150429001101153_single_fit_spectrum.fits"))
    TW = []
    for tw in cat["matched_twin_controls"]:
        w, s = read_galah(os.path.join(D, tw["fits_file"]))
        TW.append(np.interp(wt, w, s, left=np.nan, right=np.nan))
    TW = np.array(TW)
    tmed = np.nanmedian(TW, axis=0)
    lines = {"NdIII_5677.18": 5677.178, "NdIII_5802.53": 5802.532, "NdIII_5845.02": 5845.020, "NdIII_5851.54": 5851.542,
             "NdIII_6550.23": 6550.231, "NdIII_6690.83": 6690.830, "EuII_6645.10": 6645.10, "FeI_6494.98": 6494.98,
             "FeII_6516.08": 6516.08, "OI_7771.94": 7771.94, "OI_7774.17": 7774.17, "OI_7775.39": 7775.39, "BaII_5853.67": 5853.67}
    out["ew_mA_target_twinmedian_twinmax"] = {}
    for k_, l in lines.items():
        et = np.array([ew(wt, x, l) for x in TW])
        out["ew_mA_target_twinmedian_twinmax"][k_] = [round(ew(wt, st_, l), 1), round(float(np.median(et)), 1), round(float(et.max()), 1)]
    out["balmer_wing_envelope_target_twinmin_twinmax"] = {}
    for nm, l0 in (("Halpha", 6562.80), ("Hbeta", 4861.33)):
        for a, b in ((3, 6), (6, 10), (10, 16)):
            m = (abs(wt - l0) > a) & (abs(wt - l0) < b)
            dd = [np.nanpercentile(x[m], 90) for x in TW]
            out["balmer_wing_envelope_target_twinmin_twinmax"][f"{nm}_{a}-{b}A"] = [round(float(np.nanpercentile(st_[m], 90)), 3),
                                                                                  round(float(min(dd)), 3), round(float(max(dd)), 3)]
    # HD 101065 template: envelope-normalise, broaden to R = 28,000, cross-correlate with (target - twin median)
    h = fits.open(os.path.join(D, "benchmark_HD101065_uves_red.fits"))[1].data
    hw, hf = np.array(h["WAVE"][0], float), np.array(h["FLUX_REDUCED"][0], float)
    ok = np.isfinite(hf) & (hf > 0)
    hw, hf = hw[ok], hf[ok]
    n8 = int(8 / np.median(np.diff(hw)))
    hn = hf / uniform_filter1d(maximum_filter1d(gaussian_filter1d(hf, 3), n8), n8)
    gln = np.arange(np.log(hw[0]), np.log(hw[-1]), 3e-6)
    hg = gaussian_filter1d(np.interp(gln, np.log(hw), hn), (1 / 28000 / 2.355) / 3e-6)
    vel = np.arange(-300, 300.1, 1.0)

    def ccf(resid, m):
        r = resid[m] - np.nanmean(resid[m])
        o = []
        for v in vel:
            tp_ = np.interp(np.log(wt[m]) - v / C_KMS, gln, hg) - 1
            tp_ -= tp_.mean()
            o.append((r * tp_).sum() / np.sqrt((r ** 2).sum() * (tp_ ** 2).sum()))
        return np.array(o)

    bands = {"5655-5870": (wt > 5655) & (wt < 5870) & np.isfinite(tmed),
             "6480-6735_noHa": (wt > 6480) & (wt < 6735) & ~((wt > 6545) & (wt < 6580)) & np.isfinite(tmed)}
    CC = {}
    for nm, m in bands.items():
        ct = ccf(st_ - tmed, m)
        nulls = np.array([ccf(TW[i] - np.nanmedian(np.delete(TW, i, axis=0), axis=0), m) for i in range(len(TW))])
        CC[nm] = (ct, nulls)
        out[f"ccf_HD101065_{nm}"] = dict(peak_r=round(float(ct.max()), 3), peak_v_kms=float(vel[np.argmax(ct)]),
                                         twins_max_abs_r=round(float(np.abs(nulls).max()), 3))

    # ---------------- Gaia DR4 epochs ----------------
    import pandas as pd
    from scipy import stats
    rv = pd.read_csv(os.path.join(D, "gaia_dr4_rvs_epochs.csv"))
    v, e = rv["radial_velocity"].values, rv["radial_velocity_error"].values
    wm = np.sum(v / e ** 2) / np.sum(1 / e ** 2)
    chi = float(np.sum(((v - wm) / e) ** 2))
    out["gaia_rvs"] = dict(n=len(v), mean_kms=round(float(wm), 2), chi2=round(chi, 1), p=round(float(stats.chi2.sf(chi, len(v) - 1)), 3),
                           median_err_kms=round(float(np.median(e)), 1))
    try:
        from nssvet import epoch as nep, refit as nrf, scanangle as nsa
        ed = nrf.EpochData.from_transits(nep.transits_from_archive(pd.read_csv(os.path.join(D, "gaia_dr4_epoch_astrometry.csv"))))
        f0 = nrf.linear_fit(ed)
        fj = nrf.linear_fit(ed, jitter="ml")
        jit = float(np.atleast_1d(fj.jitter)[0])
        per = np.exp(np.linspace(np.log(3), np.log(4000), 6000))
        pg = nrf.circular_periodogram(ed, per, jitter=jit, n_sims=300, rng=1)
        sa = nsa.fit_scan_angle(ed, jitter=0.0)
        out["gaia_astrometry_nssvet"] = dict(
            n_transits=ed.n, single_star_red_chi2=round(float(np.atleast_1d(f0.chi2)[0]) / (ed.n - 6), 1), ml_jitter_mas=round(jit, 3),
            median_transit_err_mas=round(float(np.median(ed.s)), 3), best_period_d=round(float(pg.best_period), 1),
            best_dchi2=round(float(pg.max_dchi2), 1), sim_max_dchi2_99pct=round(float(np.percentile(pg.sim_max, 99)), 1),
            scan_angle_names=list(sa.names[5:]), scan_angle_coeff_mas=np.round(sa.coeffs, 3).tolist(),
            scan_angle_err_mas=np.round(np.sqrt(np.diag(sa.cov)), 3).tolist())
    except Exception as ex:
        out["gaia_astrometry_nssvet"] = "not run: " + type(ex).__name__

    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, "audit_numbers.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps(out, indent=1))

    # ---------------- figure ----------------
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "axes.titlelocation": "left",
                         "axes.titlesize": 9, "xtick.labelsize": 7, "ytick.labelsize": 7})
    BLUE, GREY, ORANGE = "#1f5fa8", "#6B6B6B", "#c8501e"
    f35 = np.arange(40, 104, 0.004)
    a35 = ampspec(*LC[35], f35)
    fig = plt.figure(figsize=(7.2, 6.0))
    gs = fig.add_gridspec(2, 4, hspace=0.55, wspace=0.9, left=0.08, right=0.98, top=0.93, bottom=0.08)
    ax = fig.add_subplot(gs[0, :2])
    m = (fg > 40) & (fg < 104)
    ax.plot(f35, a35 + 600, color=GREY, lw=0.5)
    ax.plot(fg[m], sp0[m], color=BLUE, lw=0.5)
    ax.axvline(72, color="k", lw=0.6, ls=":")
    ax.text(72.6, 1040, "S35 Nyquist", fontsize=7)
    ax.text(41, 1000, "Sector 35, 600 s (+600)", fontsize=8, color=GREY)
    ax.text(41, 330, "Sector 99, 200 s", fontsize=8, color=BLUE)
    ax.annotate("64.97 d$^{-1}$", (64.97, 455), (46, 480), fontsize=8, arrowprops=dict(arrowstyle="-", lw=0.5))
    ax.annotate("alias 79.03", (79.03, 850), (85, 930), fontsize=8, arrowprops=dict(arrowstyle="-", lw=0.5))
    ax.set(xlabel="Frequency (d$^{-1}$)", ylabel="Amplitude (ppm)", xlim=(40, 104), ylim=(0, 1100),
           title="a  200-s data keep 64.97, drop the 79.03 alias")
    maps_axes = []
    for j, s in enumerate((35, 99)):
        ax = fig.add_subplot(gs[0, 2 + j])
        im = ax.imshow(MAPS[s][0], origin="lower", cmap="RdBu_r", vmin=-0.46, vmax=0.46)
        ax.plot(*WCS_XY[s], marker="+", color="k", ms=9, mew=1.2)
        ax.plot(*NEIGHBOUR_XY[s], marker="o", mfc="none", mec="k", ms=11, mew=0.9)
        ax.set(xticks=[0, 5, 10], yticks=[0, 5, 10], xlabel="Column (px)", title=("b  " if j == 0 else "") + f"Sector {s}")
        if j == 0:
            ax.set_ylabel("Row (px)")
        for sp_ in ax.spines.values():
            sp_.set_visible(True)
        maps_axes.append(ax)
    cb = fig.colorbar(im, ax=maps_axes, orientation="horizontal", fraction=0.06, pad=0.30, aspect=30, ticks=[-0.4, 0, 0.4])
    cb.set_label("In-phase amplitude at 64.97 d$^{-1}$ (e$^-$/s); + target, o bright neighbour", fontsize=7)
    ax = fig.add_subplot(gs[1, :2])
    m = (wt > 5840) & (wt < 5856)
    for x in TW:
        ax.plot(wt[m], x[m], color="#b5b5b5", lw=0.5)
    hwv = np.exp(gln) * (1 + 2 / C_KMS)
    mh = (hwv > 5840) & (hwv < 5856)
    ax.plot(hwv[mh], hg[mh] - 0.45, color=ORANGE, lw=0.8, ls="--")
    ax.plot(wt[m], st_[m], color=BLUE, lw=1.0)
    for l, nm, dx in [(5845.02, "Nd III", 0), (5851.54, "Nd III", -0.5), (5853.67, "Ba II", 0.5)]:
        ax.text(l + dx, 1.07, nm, ha="center", fontsize=7)
        ax.plot([l, l], [1.03, 1.06], color="k", lw=0.5)
    ax.text(5840.2, 0.74, "target", color=BLUE, fontsize=8)
    ax.text(5840.2, 0.66, "12 GALAH twins", color=GREY, fontsize=8)
    ax.text(5840.2, 0.10, "HD 101065 (UVES at R = 28k, \u22120.45)", color="#a03c10", fontsize=8)
    ax.set(xlim=(5840, 5856), ylim=(0.05, 1.14), xlabel="Rest wavelength (\u00c5)", ylabel="Normalised flux",
           title="c  Nd III lines absent in matched twins")
    ax = fig.add_subplot(gs[1, 2:])
    (c0, n0), (c1, _) = CC["5655-5870"], CC["6480-6735_noHa"]
    for n_ in n0:
        ax.plot(vel, n_, color="#b5b5b5", lw=0.5)
    ax.plot(vel, c1, color=ORANGE, lw=0.9, ls="--")
    ax.plot(vel, c0, color=BLUE, lw=1.0)
    ax.text(-290, 0.66, "target, 5655\u20135870 \u00c5", color=BLUE, fontsize=8)
    ax.text(-290, 0.57, "target, 6480\u20136735 \u00c5", color="#a03c10", fontsize=8)
    ax.text(-290, 0.48, "twins (leave-one-out)", color=GREY, fontsize=8)
    ax.set(xlabel="Shift of HD 101065 template (km s$^{-1}$)", ylabel="Correlation coefficient", xlim=(-300, 300),
           ylim=(-0.2, 0.75), title="d  Excess lines match HD 101065")
    fig.savefig(os.path.join(outdir, "audit-summary.png"), dpi=120)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "audit_out")
