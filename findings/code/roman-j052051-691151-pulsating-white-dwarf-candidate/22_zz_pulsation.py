#!/usr/bin/env python
"""ZZ Ceti candidate RLMCV 09-011245 (wfi09 star 11245): robustness of the two short periods.

 1. two-sinusoid fits (f1, f2) to the whole of date B and to each half, in three photometries: catalogue PSF fluxes,
    my pixel apertures r = 1.5 px and r = 2.5 px (strip wfi09_c8); amplitudes with errors from the fit covariance;
 2. each half searched blind over the whole band with its own nuisance model: best and second-best frequency;
 3. the same two frequencies in other stars: Z (maximum within f +- 1/T) of every searched star of the detector within
    0.5 mag, and of the stars within 60 arcsec; histogram of best frequencies of all searched stars of all detectors;
 4. this star's own time-shuffle control (20,000 shuffles) and the catalogue-wide real and shuffled counts above
    150 cycles/day;
 5. the amplitude map: per-pixel S/N expected for a 0.4 percent signal, a PSF-matched (stamp-template) localisation
    statistic at the star and at every other integer shift, and the same statistic at 400 other frequencies (control).
Output: work/lmcvar/zz/pulsation.json, lightcurve.csv, periodogram.csv, neighbours_60arcsec.csv, mf_map.npz
usage (project root): python code/lmcvar/22_zz_pulsation.py
"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys, json, importlib
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
import vlib as V
pv = importlib.import_module("07_pixverify")
ZZ = os.path.join(V.W, "zz"); S1 = os.path.join(V.W, "s1"); DET, SID = "wfi09", 11245; F1, F2 = 205.7277, 261.5806
out = {}; rng = np.random.default_rng(20261211)


def fit2(t, y, Q, npar, freqs, sel=None):
    """Least-squares fit of sinusoids at fixed frequencies to an already projected series y (NaN allowed) on grid t."""
    B = np.column_stack([fn(2 * np.pi * f * t) for f in freqs for fn in (np.cos, np.sin)]); B = Q @ B
    ok = np.isfinite(y)
    if sel is not None: ok &= sel
    Bs = B[ok]; ys = y[ok]; c, *_ = np.linalg.lstsq(Bs, ys, rcond=None); res = ys - Bs @ c
    dof = ok.sum() - npar * ok.sum() / len(t) - len(c); s2 = (res ** 2).sum() / dof; cov = s2 * np.linalg.inv(Bs.T @ Bs)
    r = []
    for i, f in enumerate(freqs):
        a = np.hypot(c[2 * i], c[2 * i + 1]); ea = np.sqrt((cov[2 * i, 2 * i] + cov[2 * i + 1, 2 * i + 1]) / 2)
        r.append(dict(f=f, amp=float(a), amp_err=float(ea), phase=float(np.arctan2(c[2 * i + 1], c[2 * i]) / (2 * np.pi)), snr=float(a / ea)))
    return r, float(np.sqrt(s2)), int(ok.sum())


def scan(t, y, Q, npar, f0, T, sel=None, half=2.0, n=161):
    """Best single frequency within f0 +- half/T: frequency, Z, formal 1-sigma frequency error (delta-chi2 = 1 interval of the scan)."""
    ok = np.isfinite(y)
    if sel is not None: ok &= sel
    fs = f0 + np.linspace(-half, half, n) / T; rss = np.empty(n); yy = (y[ok] ** 2).sum()
    for i, f in enumerate(fs):
        B = (Q @ np.c_[np.cos(2 * np.pi * f * t), np.sin(2 * np.pi * f * t)])[ok]; c, *_ = np.linalg.lstsq(B, y[ok], rcond=None); rss[i] = ((y[ok] - B @ c) ** 2).sum()
    k = np.argmin(rss); dof = ok.sum() - npar * ok.sum() / len(t) - 2; Z = dof / 2 * (yy - rss[k]) / rss[k]
    chi = (rss - rss[k]) / (rss[k] / dof); inside = fs[chi <= 1.0]
    return float(fs[k]), float(Z), float((inside.max() - inside.min()) / 2)


if __name__ == "__main__":
    meta = np.load(os.path.join(S1, f"{DET}_d1_meta.npz")); tfull = meta["t"]; good = meta["good"]; mjd = meta["mjd"]
    inf_all = pd.read_csv(os.path.join(V.LC, f"{DET}_d1_exposures.csv"))
    st = pd.read_parquet(os.path.join(S1, f"{DET}_d1_stars.parquet")); R = np.load(os.path.join(S1, f"{DET}_d1_r.npy"), mmap_mode="r")
    i0 = int(np.where(st.sid.values == SID)[0][0]); s0 = st.iloc[i0]
    nu = V.Nuisance(inf_all, good); t = tfull[good]; T = t.max() - t.min(); Ng = good.sum()
    y_cat = np.asarray(R[i0], "f8")[good]
    cad = np.median(np.diff(tfull)) * 86400; fs_ = 86400 / cad
    cyc = lambda n: float(1.0 / np.median(tfull[n:] - tfull[:-n]))      # measured repeat frequency of an n-exposure pattern (the cadence has irregular gaps, so n x median cadence is wrong)
    out["sampling"] = dict(n_good=int(Ng), T_d=float(T), cadence_s=float(cad), f_sampling=float(fs_), f_nyquist=float(fs_ / 2), f_dither=cyc(12), f_subdither_step=cyc(4), f_cycle108=cyc(108),
                           note="pattern frequencies from the measured time between exposure i and i+n (n = 12, 4, 108); amended 2026-12-11, the first version used n x median cadence and gave 6.849 c/d for the 108-exposure cycle instead of 6.778")
    S = out["sampling"]
    def nearest_comb(f):
        r = {}
        for nm, f0 in (("dither", S["f_dither"]), ("subdither_step", S["f_subdither_step"]), ("cycle108", S["f_cycle108"])):
            k = round(f / f0); r[nm] = dict(ratio=float(f / f0), nearest_harmonic=int(k), offset_cd=float(f - k * f0), offset_in_resolution=float((f - k * f0) * T))
        return r
    out["instrument_frequencies"] = {"f1": nearest_comb(F1), "f2": nearest_comb(F2), "f2_minus_f1": float(F2 - F1), "f1_plus_f2_alias": float(fs_ - F1 - F2), "2f1_alias": float(fs_ - 2 * F1), "2f2_alias": float(2 * F2 - fs_),
                                     "f2-f1_vs_combs": nearest_comb(F2 - F1)}
    # pixel photometry
    z = dict(np.load(os.path.join(pv.PIX, "wfi09_c8.npz"))); inf = inf_all.iloc[z["use"]].reset_index(drop=True)
    stz = st.set_index("sid").loc[z["sid"]].reset_index()
    r15, nup, goodp, quietp, cmexp = pv.strip_lc(z, stz, inf)
    z2 = dict(z); z2["a15"] = z["a25"]; r25, nup2, goodp2, _, _ = pv.strip_lc(z2, stz, inf)
    ip = int(np.where(z["sid"] == SID)[0][0]); tp = (inf.mjd_mid.values - inf.mjd_mid.values[0])
    series = {"catalogue PSF": (t, y_cat, nu), "pixel aperture 1.5 px": (tp[goodp], r15[ip][goodp].astype("f8"), nup), "pixel aperture 2.5 px": (tp[goodp2], r25[ip][goodp2].astype("f8"), nup2)}
    fits = []
    for nm, (tt, y, n_) in series.items():
        h = len(tt) // 2; halves = {"all": None, "first half": np.arange(len(tt)) < h, "second half": np.arange(len(tt)) >= h}
        for hn, sel in halves.items():
            r, sd, n = fit2(tt, y, n_.Q, n_.npar, [F1, F2], sel)
            Th = (tt[sel].max() - tt[sel].min()) if sel is not None else T
            for j, (lab, f0) in enumerate((("f1", F1), ("f2", F2))):
                fb, Zb, ef = scan(tt, y, n_.Q, n_.npar, f0, Th, sel)
                fits.append(dict(photometry=nm, part=hn, n=n, rms=sd, mode=lab, amp=r[j]["amp"], amp_err=r[j]["amp_err"], phase_cyc=r[j]["phase"], f_best=fb, f_err=ef, P_s=86400 / fb, P_err_s=86400 / fb ** 2 * ef, Z_single=Zb))
    Ft = pd.DataFrame(fits); Ft.to_csv(os.path.join(ZZ, "pulsation_fits.csv"), index=False)
    pd.set_option("display.width", 250); print(Ft.round(5).to_string(index=False))
    # 2. blind search of each half with its own nuisance model
    blind = []
    g_idx = np.where(good)[0]; h = len(g_idx) // 2
    for hn, idx in (("first half", g_idx[:h]), ("second half", g_idx[h:])):
        gh = np.zeros(len(good), bool); gh[idx] = True
        nh = V.Nuisance(inf_all, gh); G = V.GLS(tfull, gh, nh)
        rr = np.full((1, len(good)), np.nan, "f4"); rr[0, gh] = np.asarray(R[i0], "f4")[gh]; rr = nh.proj(rr)
        b = G.best(rr); p = G.power(rr)[0]; Zs = (b["nval"][0] - G.npar) / 2 * p / np.maximum(1 - p, 1e-9)
        Z2 = (b["nval"][0] - G.npar) / 2 * b["p2nd"][0] / (1 - b["p2nd"][0])
        # rank of this star's Z among 2000 detector stars of similar magnitude, same half
        blind.append(dict(photometry="catalogue PSF", part=hn, n=int(b["nval"][0]), npar=int(G.npar), f_best=float(b["f"][0]), Z_best=float(b["Z"][0]), f_second=float(b["f2nd"][0]), Z_second=float(Z2),
                          band_lo=float(G.f[G.band].min()), band_hi=float(G.f[G.band].max())))
    out["blind_halves"] = blind; print(pd.DataFrame(blind).round(3).to_string(index=False))
    # whole-night periodogram tables (catalogue and pixel)
    G = V.GLS(tfull, good, nu); rr = np.asarray(R[i0:i0 + 1], "f4"); p = G.power(rr)[0]; nv = np.isfinite(rr[0, good]).sum(); Zc = (nv - G.npar) / 2 * p / np.maximum(1 - p, 1e-9)
    gfull = np.zeros(len(tp), bool); gfull[:] = goodp; Gp = V.GLS(tp, goodp, nup); pp = Gp.power(r15[ip:ip + 1])[0]; Zp = (np.isfinite(r15[ip, goodp]).sum() - Gp.npar) / 2 * pp / np.maximum(1 - pp, 1e-9)
    PG = pd.DataFrame(dict(f_cd=G.f, period_s=86400 / G.f, Z_catalogue=Zc, in_band=G.band, retained=G.ret)); 
    if len(Gp.f) == len(G.f): PG["Z_pixel"] = Zp
    PG.round(4).to_csv(os.path.join(ZZ, "periodogram.csv"), index=False)
    out["ret_f1"] = float(np.interp(F1, G.f, G.ret)); out["ret_f2"] = float(np.interp(F2, G.f, G.ret))
    # light-curve table
    lc = pd.DataFrame(dict(mjd_mid=mjd[good], hours=t * 24, cat_psf=y_cat))
    lp = pd.DataFrame(dict(mjd_mid=inf.mjd_mid.values[goodp], pix_ap15=r15[ip][goodp], pix_ap25=np.where(goodp2, r25[ip], np.nan)[goodp]))
    lc = lc.merge(lp, on="mjd_mid", how="outer").sort_values("mjd_mid"); lc.round(6).to_csv(os.path.join(ZZ, "lightcurve.csv"), index=False)
    # 3. the same frequencies in other stars
    def zat(Gx, rows, f, nvx):
        k = np.where(np.abs(Gx.f - f) <= 1.0 / Gx.T)[0]; pw = Gx.power(rows)[:, k].max(1)
        return (nvx - Gx.npar) / 2 * pw / np.maximum(1 - pw, 1e-9)
    similar = np.where(st.searched.values & (np.abs(st.mag.values - s0.mag) < 0.5))[0]
    Zn1 = np.empty(len(similar)); Zn2 = np.empty(len(similar))
    for a in range(0, len(similar), 4000):
        rows = np.asarray(R[similar[a:a + 4000]], "f4"); nvx = np.isfinite(rows[:, good]).sum(1)
        Zn1[a:a + 4000] = zat(G, rows, F1, nvx); Zn2[a:a + 4000] = zat(G, rows, F2, nvx)
    oth = similar != i0
    q = lambda v: dict(n=int(len(v)), median=float(np.median(v)), p90=float(np.percentile(v, 90)), p99=float(np.percentile(v, 99)), p999=float(np.percentile(v, 99.9)), max=float(v.max()), n_ge_19=int((v >= 19).sum()), n_ge_target=None)
    d1 = q(Zn1[oth]); d1["target"] = float(Zn1[~oth][0]); d1["n_ge_target"] = int((Zn1[oth] >= d1["target"]).sum())
    d2 = q(Zn2[oth]); d2["target"] = float(Zn2[~oth][0]); d2["n_ge_target"] = int((Zn2[oth] >= d2["target"]).sum())
    out["similar_stars_detector"] = dict(definition="searched stars of wfi09 within 0.5 mag of the target; Z = maximum within f +- 1/T", f1=d1, f2=d2)
    print("similar stars:", json.dumps(out["similar_stars_detector"], indent=0)[:900])
    cd = np.cos(np.radians(s0.dec)); sep = np.hypot((st.ra.values - s0.ra) * cd, st.dec.values - s0.dec) * 3600
    nb = np.where((sep < 60) & st.searched.values)[0]; rows = np.asarray(R[nb], "f4"); nvx = np.isfinite(rows[:, good]).sum(1)
    NB = pd.DataFrame(dict(sid=st.sid.values[nb], sep_arcsec=sep[nb], f146=st.mag.values[nb], Z_f1=zat(G, rows, F1, nvx), Z_f2=zat(G, rows, F2, nvx), Z_best=st.Z.values[nb], f_best=st.f.values[nb])).sort_values("sep_arcsec")
    NB.round(4).to_csv(os.path.join(ZZ, "neighbours_60arcsec.csv"), index=False)
    o = NB[NB.sid != SID]
    out["neighbours_60arcsec"] = dict(n=int(len(o)), max_Z_f1=float(o.Z_f1.max()), max_Z_f2=float(o.Z_f2.max()), n_Z_f1_ge_12=int((o.Z_f1 >= 12).sum()), n_Z_f2_ge_12=int((o.Z_f2 >= 12).sum()),
                                      within10=o[o.sep_arcsec < 10].round(3).to_dict("records"))
    print("neighbours within 10 arcsec:\n", o[o.sep_arcsec < 10].round(3).to_string(index=False)); print({k: v for k, v in out["neighbours_60arcsec"].items() if k != "within10"})
    # all detectors: best frequencies near f1, f2; real and shuffled counts above 150 c/d
    A = pd.concat([pd.read_parquet(os.path.join(S1, f"{d}_d1_stars.parquet"), columns=["sid", "det", "mag", "searched", "f", "Z", "sh_f", "sh_Z", "f2nd", "p2nd", "nval"]) for d in V.DETS], ignore_index=True)
    A = A[A.searched]; npar = int(meta["npar"]) + 2; A["Z2"] = (A.nval - npar) / 2 * A.p2nd / (1 - A.p2nd)
    bw = 0.566
    def binc(col, f0, zmin=0):
        v = A[col].values; zz = A["Z" if col == "f" else "sh_Z"].values
        c0 = int(((np.abs(v - f0) <= bw / 2) & (zz >= zmin)).sum()); side = [int(((np.abs(v - (f0 + k * bw)) <= bw / 2) & (zz >= zmin)).sum()) for k in range(-20, 21) if k != 0]
        return dict(count=c0, neighbouring_bins_median=float(np.median(side)), neighbouring_bins_max=int(np.max(side)))
    out["all_detectors"] = dict(n_searched=int(len(A)),
        best_frequency_in_bin_f1=binc("f", F1), best_frequency_in_bin_f2=binc("f", F2), best_frequency_in_bin_f1_Zge12=binc("f", F1, 12), best_frequency_in_bin_f2_Zge12=binc("f", F2, 12),
        real_f_gt_150=dict(n_Z_ge_19=int(((A.f > 150) & (A.Z >= 19)).sum()), n_Z_ge_24=int(((A.f > 150) & (A.Z >= 24)).sum()), n_Z_ge_30=int(((A.f > 150) & (A.Z >= 30)).sum()), n_Z_ge_50=int(((A.f > 150) & (A.Z >= 50)).sum())),
        shuffled_f_gt_150=dict(n_Z_ge_19=int(((A.sh_f > 150) & (A.sh_Z >= 19)).sum()), max_Z=float(A.sh_Z[A.sh_f > 150].max())), shuffled_any_f=dict(n_Z_ge_19=int((A.sh_Z >= 19).sum()), max_Z=float(A.sh_Z.max())),
        real_second_peak=dict(n_Z_ge_19_and_Z2_ge_19_f_gt_150=int(((A.f > 150) & (A.Z >= 19) & (A.Z2 >= 19) & (A.f2nd > 150)).sum())))
    top = A[(A.f > 150) & (A.Z >= 24)].sort_values("Z", ascending=False)[["det", "sid", "mag", "f", "Z", "f2nd", "Z2"]]
    print("all detectors:", json.dumps(out["all_detectors"], indent=0)); print("real stars with f > 150 c/d and Z >= 24:\n", top.round(3).to_string(index=False)); out["real_f_gt_150_Z_ge_24"] = top.round(4).to_dict("records")
    # 4. this star's own shuffles
    NS = 20000; ys = np.asarray(R[i0], "f4")[good]; ok = np.isfinite(ys); mx = np.empty(NS); m1 = np.empty(NS); m2 = np.empty(NS); mx150 = np.empty(NS)
    ib = np.where(G.band)[0]; k1 = np.where(np.abs(G.f - F1) <= 1 / G.T)[0]; k2 = np.where(np.abs(G.f - F2) <= 1 / G.T)[0]; i150 = ib[G.f[ib] > 150]
    for a in range(0, NS, 2000):
        rows = np.full((2000, len(good)), np.nan, "f4"); perm = rng.permuted(np.tile(ys, (2000, 1)), axis=1); rows[:, good] = perm
        pw = G.power(rows); nvx = np.isfinite(perm).sum(1)[:, None]; Zs = (nvx - G.npar) / 2 * pw / np.maximum(1 - pw, 1e-9)
        mx[a:a + 2000] = Zs[:, ib].max(1); mx150[a:a + 2000] = Zs[:, i150].max(1); m1[a:a + 2000] = Zs[:, k1].max(1); m2[a:a + 2000] = Zs[:, k2].max(1)
    # exponential-tail fit to the top 5 percent of the band maximum
    thr = np.percentile(mx, 95); tail = mx[mx > thr] - thr; scale = tail.mean()
    out["own_shuffles"] = dict(n=NS, band_max=dict(median=float(np.median(mx)), p99=float(np.percentile(mx, 99)), max=float(mx.max())), band_gt150_max=dict(max=float(mx150.max())), at_f1=dict(p99=float(np.percentile(m1, 99)), max=float(m1.max())), at_f2=dict(p99=float(np.percentile(m2, 99)), max=float(m2.max())),
                               tail_fit=dict(threshold_95pc=float(thr), e_folding_Z=float(scale), log10_p_band_ge_Z1=float(np.log10(0.05) - (65.4 - thr) / scale / np.log(10)), log10_p_band_ge_Z2=float(np.log10(0.05) - (53.2 - thr) / scale / np.log(10))),
                               note="shuffling destroys the pointing-order structure; the nuisance projection is applied to the basis, not re-fitted to the shuffled series")
    print("own shuffles:", json.dumps(out["own_shuffles"], indent=0))
    # 5. amplitude map and matched filter
    tpos = {s: i for i, s in enumerate(z["tsid"])}; it = tpos[SID]
    Sx = z["stamps"][it].astype("f8") - z["sky"][ip][:, None, None]; Sx = Sx / (1 + cmexp)[:, None, None]
    mean_img = np.nanmean(Sx[goodp], axis=0); tot = float(np.nanmedian(z["a15"][ip]))
    P = Sx[goodp].reshape(goodp.sum(), -1); P = np.where(np.isfinite(P), P, 0); P = nup.Q @ P; tg = tp[goodp]
    def ampmap(f):
        B = nup.Q @ np.c_[np.cos(2 * np.pi * f * tg), np.sin(2 * np.pi * f * tg)]; c, *_ = np.linalg.lstsq(B, P, rcond=None); res = P - B @ c
        noise = res.std(0) / np.sqrt((B ** 2).sum() / 2); return c, noise
    c1, noise = ampmap(F1); A1 = np.hypot(c1[0], c1[1]).reshape(15, 15); SN = A1 / noise.reshape(15, 15)
    # expected per-pixel amplitude S/N if the star itself varies by the fitted aperture amplitude
    a_ap = float(Ft[(Ft.photometry == "pixel aperture 1.5 px") & (Ft.part == "all") & (Ft["mode"] == "f1")].amp.iloc[0])
    exp_sn = a_ap * mean_img / noise.reshape(15, 15); offx = float(np.nanmean(z["off"][it, :, 0])); offy = float(np.nanmean(z["off"][it, :, 1]))
    cy, cx = int(round(7 + offy)), int(round(7 + offx))
    out["amplitude_map"] = dict(star_pixel=[cx, cy], per_pixel_noise_of_amplitude_nJy=float(np.median(noise)), aperture_flux=tot, mean_image_peak=float(mean_img[cy - 1:cy + 2, cx - 1:cx + 2].max()),
                                peak_pixel_fraction_of_aperture_flux=float(mean_img[cy - 1:cy + 2, cx - 1:cx + 2].max() / tot), expected_SN_brightest_pixel=float(exp_sn[cy - 1:cy + 2, cx - 1:cx + 2].max()),
                                observed_SN_at_star_3x3_max=float(SN[cy - 1:cy + 2, cx - 1:cx + 2].max()), map_max_SN=float(SN.max()), map_max_pixel=[int(v) for v in np.unravel_index(np.argmax(SN), SN.shape)][::-1],
                                expected_max_of_225_noise_pixels=float(np.sqrt(2 * np.log(225))), n_pixels=225)
    # matched filter: template = the star's own mean image in a 5x5 box; statistic at integer shifts (dx, dy) of the template
    def mf(c, noise, f=None):
        tmpl = mean_img[cy - 2:cy + 3, cx - 2:cx + 3]; s = np.full((11, 11), np.nan); amp = np.full((11, 11), np.nan)
        for j, dy in enumerate(range(-5, 6)):
            for i, dx in enumerate(range(-5, 6)):
                y0, x0 = cy - 2 + dy, cx - 2 + dx
                if y0 < 0 or x0 < 0 or y0 + 5 > 15 or x0 + 5 > 15: continue
                w = (tmpl / noise.reshape(15, 15)[y0:y0 + 5, x0:x0 + 5] ** 2); den = (tmpl * w).sum()
                a = np.array([(c[q].reshape(15, 15)[y0:y0 + 5, x0:x0 + 5] * w).sum() / den for q in (0, 1)])
                s[j, i] = np.hypot(*a) * np.sqrt(den); amp[j, i] = np.hypot(*a)
        return s, amp
    s1, a1 = mf(c1, noise); c2, noise2 = ampmap(F2); s2, a2 = mf(c2, noise2)
    fc = rng.uniform(170, 355, 400); fc = fc[(np.abs(fc - F1) > 3) & (np.abs(fc - F2) > 3)]; ctl0 = []; ctlmax = []
    for f in fc:
        cc, nn_ = ampmap(f); s, _ = mf(cc, nn_); ctl0.append(s[5, 5]); ctlmax.append(np.nanmax(s))
    ctl0 = np.array(ctl0); ctlmax = np.array(ctlmax)
    def desc(s, a):
        j, i = np.unravel_index(np.nanargmax(s), s.shape); srt = np.sort(s[np.isfinite(s)])[::-1]
        outside = s.copy(); outside[4:7, 4:7] = np.nan
        return dict(S_at_star=float(s[5, 5]), frac_amp_at_star=float(a[5, 5]), max_S=float(s[j, i]), max_at_shift_px=[int(i - 5), int(j - 5)], second_highest_S=float(srt[1]), max_S_beyond_1px=float(np.nanmax(outside)))
    out["matched_filter"] = dict(note="post hoc test, not in the pre-registered rules: 5x5 template of the star's own mean image, statistic = amplitude S/N", f1=desc(s1, a1), f2=desc(s2, a2),
                                 control_other_frequencies=dict(n=int(len(fc)), S_at_star_median=float(np.median(ctl0)), S_at_star_p99=float(np.percentile(ctl0, 99)), S_at_star_max=float(ctl0.max()), map_max_median=float(np.median(ctlmax)), map_max_p99=float(np.percentile(ctlmax, 99)), map_max_max=float(ctlmax.max())))
    print("amplitude map:", json.dumps(out["amplitude_map"], indent=0)); print("matched filter:", json.dumps(out["matched_filter"], indent=0))
    np.savez_compressed(os.path.join(ZZ, "mf_map.npz"), mean_img=mean_img, SN_f1=SN, mf_f1=s1, mf_f2=s2, exp_sn=exp_sn, off=np.array([offx, offy]))
    json.dump(out, open(os.path.join(ZZ, "pulsation.json"), "w"), indent=1)
