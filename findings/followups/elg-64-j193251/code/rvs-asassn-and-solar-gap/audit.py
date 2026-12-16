#!/usr/bin/env python3
"""Offline audit of ELG-64 (2MASS J19325118+0817564, Gaia DR4 4296045268408315264).

Checks the 2014-15 eclipse against data the parent finding did not use:
  1. Gaia DR4 epoch photometry of the field stars on the same transits (field-wide systematics?)
  2. the star's solar elongation through the eclipse (why Gaia, and every ground survey, missed the minimum)
  3. Gaia DR3's photometric statistics (an independent processing cycle)
  4. the 27 Gaia DR4 RVS epoch spectra in and out of eclipse (fits made with albireo; numpy cross-check)
  5. ASAS-SN Sky Patrol V3 V and g photometry
  6. Gaia DR4 epoch astrometry: polynomial models, a full orbit search, and eclipse-phased orbits with mass limits

    python3 -I audit.py            print every number quoted in the follow-up
    python3 -I audit.py --figure   also write audit.png (needs matplotlib)

numpy only. The input tables sit beside this script; rebuild.py regenerates them from the archives.
"""
import csv
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SID = 4296045268408315264
RA, DEC = 293.21329, 8.29900
T0_JD = 2455197.5            # Gaia time origin: t = BJD(TCB) - 2455197.5
YR = 365.25
V0 = -52.5                   # out-of-eclipse FoV1 velocity from the albireo stack (km/s)
NC = 0.24                    # AR(1) correlation of neighbouring RVS samples (albireo.gaia_dr4.NOISE_CORRELATION)
ERROR_SCALE = 0.85           # albireo.gaia_dr4.ERROR_SCALE
ECLIPSE_VISITS = {"Sep 21": (1720, 1730), "Oct 26": (1755, 1765), "Dec 4": (1798, 1800),
                  "Dec 12": (1806, 1808), "Feb 24": (1880, 1882)}


def rows(name):
    with open(os.path.join(HERE, name)) as fh:
        return list(csv.DictReader(fh))


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float("nan")


def cal(t):
    """Calendar date of Gaia time t (days from 2010-01-01T00:00)."""
    jd = t + T0_JD + 0.5
    z = int(jd); f = jd - z
    a = z if z < 2299161 else z + 1 + int((z - 1867216.25) / 36524.25) - int(int((z - 1867216.25) / 36524.25) / 4)
    b = a + 1524; c = int((b - 122.1) / 365.25); d = int(365.25 * c); e = int((b - d) / 30.6001)
    day = b - d - int(30.6001 * e) + f; month = e - 1 if e < 14 else e - 13; year = c - 4716 if month > 2 else c - 4715
    return f"{year:04d}-{month:02d}-{int(day):02d}"


# ----------------------------------------------------------------------------------------------
def gaia_field():
    print("\n1. Gaia DR4 epoch photometry: ELG-64 and field stars on the eclipse transits")
    ph = rows("gaia_epoch_phot.csv")
    by = {}
    for r in ph:
        by.setdefault(int(r["source_id"]), []).append((num(r["t"]), num(r["g_mag"]), num(r["bp_mag"]), num(r["rp_mag"]), num(r["sep_arcsec"]), num(r["cat_g"])))
    out = {}
    for sid, a in by.items():
        a = np.array(sorted(a))
        base = a[:, 0] > 1890
        if base.sum() < 10:
            continue
        g0 = np.nanmedian(a[base, 1]); mad = 1.4826 * np.nanmedian(np.abs(a[base, 1] - g0))
        out[sid] = dict(t=a[:, 0], dg=a[:, 1] - g0, mad=mad, sep=a[0, 4], cat_g=a[0, 5])
    tgt = out.pop(SID)
    bundle = os.path.join(HERE, "..", "..", "..", "..", "code", "elg-64-j193251", "data_bundle.json")
    if os.path.exists(bundle):
        import json
        pb = {round(r[0], 3): r[1] for r in json.load(open(bundle))["gaia_dr4_epoch_phot"]}
        mine = {round(x[0], 3): x[1] for x in by[SID]}
        common = sorted(set(pb) & set(mine))
        print(f"   fresh DR4 G of ELG-64 vs the parent's data_bundle.json: {len(common)} common transits, "
              f"max |difference| {max(abs(pb[k] - mine[k]) for k in common):.4f} mag")
    print(f"   ELG-64: {len(tgt['t'])} G transits; field stars with >= 10 transits after 2015.2: {len(out)} "
          f"(G {min(v['cat_g'] for v in out.values()):.1f}-{max(v['cat_g'] for v in out.values()):.1f}, "
          f"{min(v['sep'] for v in out.values()):.1f}-{max(v['sep'] for v in out.values()):.0f}\")")
    res = {}
    flagged = {}
    for name, (lo, hi) in ECLIPSE_VISITS.items():
        mt = (tgt["t"] > lo) & (tgt["t"] < hi)
        dg_t = np.nanmax(tgt["dg"][mt]) if mt.any() else float("nan")
        vals, zs = [], []
        for sid, v in out.items():
            m = (v["t"] > lo) & (v["t"] < hi)
            if m.any():
                d = float(np.nanmedian(v["dg"][m])); vals.append(d); zs.append(d / max(v["mad"], 0.003))
                if abs(zs[-1]) > 5:
                    flagged.setdefault(sid, []).append((name, d))
        vals = np.array(vals); zs = np.array(zs)
        res[name] = (dg_t, vals)
        print(f"   {name:<7} ELG-64 dG = {dg_t:+.3f} | field stars observed: {len(vals):>2}, median dG {np.median(vals):+.4f}, "
              f"max |dG| {np.max(np.abs(vals)):.3f}, |dG| > 0.05: {int(np.sum(np.abs(vals) > 0.05))}, > 5 MAD: {int(np.sum(np.abs(zs) > 5))}")
    allf = np.concatenate([v[1] for v in res.values()])
    print(f"   all eclipse visits: {len(allf)} field-star visit medians, median dG {np.median(allf):+.4f}, "
          f"95th percentile |dG| {np.percentile(np.abs(allf), 95):.3f}")
    for sid, hits in flagged.items():
        v = out[sid]; late = v["t"] > 1890
        print(f"   > 5 MAD: Gaia DR4 {sid} (G {v['cat_g']:.2f}, {v['sep']:.0f}\") on {', '.join(f'{n} ({d:+.2f})' for n, d in hits)}; "
              f"its own MAD {v['mad']:.4f} mag; after 2015.2 it ranges {np.nanmin(v['dg'][late]):+.2f} to {np.nanmax(v['dg'][late]):+.2f} mag")
    return tgt, out


def elongation(t):
    """Solar elongation (deg) of ELG-64 at Gaia time t (low-precision solar ephemeris, ~0.01 deg)."""
    n = t + T0_JD - 2451545.0
    L = np.radians((280.460 + 0.9856474 * n) % 360); g = np.radians((357.528 + 0.9856003 * n) % 360)
    lam = L + np.radians(1.915) * np.sin(g) + np.radians(0.020) * np.sin(2 * g)
    eps = np.radians(23.439 - 4e-7 * n)
    ra = np.arctan2(np.cos(eps) * np.sin(lam), np.cos(lam)); de = np.arcsin(np.sin(eps) * np.sin(lam))
    r0, d0 = np.radians(RA), np.radians(DEC)
    return np.degrees(np.arccos(np.sin(de) * np.sin(d0) + np.cos(de) * np.cos(d0) * np.cos(ra - r0)))


def solar():
    print("\n2. Solar elongation of ELG-64 through the eclipse (Gaia observes only between 45 and 135 deg)")
    t = np.arange(1700.0, 1910.0, 0.25); e = elongation(t)
    for thr in (45, 40, 30):
        m = e < thr
        if m.any():
            print(f"   elongation < {thr} deg: {cal(t[m][0])} to {cal(t[m][-1])} ({m.sum() * 0.25:.0f} d)")
    print(f"   minimum {e.min():.1f} deg on {cal(t[np.argmin(e)])}")
    print(f"   Gaia's gap: last eclipse transit {cal(1807.66)} (elongation {elongation(np.array([1807.66]))[0]:.1f}), "
          f"next {cal(1881.18)} (elongation {elongation(np.array([1881.18]))[0]:.1f}); gap {1881.18 - 1807.66:.1f} d")
    return t, e


def dr3():
    print("\n3. Gaia DR3 photometric statistics (data to 2017-05-28; independent processing)")
    st = rows("dr3_stats.csv")
    s = np.array([1.0857 * math.sqrt(num(r["phot_g_n_obs"])) / num(r["phot_g_mean_flux_over_error"]) for r in st])
    me = [r for r in st if int(r["source_id"]) == SID][0]
    sm = 1.0857 * math.sqrt(num(me["phot_g_n_obs"])) / num(me["phot_g_mean_flux_over_error"])
    print(f"   ELG-64: phot_g_n_obs {me['phot_g_n_obs']} (~{num(me['phot_g_n_obs']) / 9:.0f} transits of 9 CCDs), BP/RP n_obs "
          f"{me['phot_bp_n_obs']}/{me['phot_rp_n_obs']}, variable flag {me['phot_variable_flag']}, ipd_gof_harmonic_amplitude {num(me['ipd_gof_harmonic_amplitude']):.3f}")
    print(f"   per-CCD G scatter proxy 1.0857*sqrt(N)/(flux/err) = {sm:.4f} mag ({sm / 1.0857 * 100:.1f}% in flux); field stars G 15.4-15.95 within 15': n = {len(s)}, "
          f"median {np.median(s):.4f}, ELG-64 above {100 * np.mean(s < sm):.1f}%")
    ph = [r for r in rows("gaia_epoch_phot.csv") if int(r["source_id"]) == SID]
    t = np.array([num(r["t"]) for r in ph]); g = np.array([num(r["g_mag"]) for r in ph])
    w = t <= 2457901.5 - T0_JD
    g0 = np.nanmedian(g[t > 1890]); f = 10 ** (-0.4 * (g - g0))
    print(f"   DR4 transits inside the DR3 window: {w.sum()}, of which in eclipse: {(w & (t < 1890)).sum()}; "
          f"their flux rms would be {np.nanstd(f[w]) / np.nanmean(f[w]):.3f} (all) vs {np.nanstd(f[w & (t > 1890)]) / np.nanmean(f[w & (t > 1890)]):.4f} (out of eclipse)")
    for cut in (0.1, 0.25):
        k = w & ((t > 1890) | (g - g0 < cut))
        print(f"     keeping only eclipse transits with dG < {cut}: n = {k.sum()}, rms {np.nanstd(f[k]) / np.nanmean(f[k]):.3f}")


# ----------------------------------------------------------------------------------------------
def rvs():
    print("\n4. Gaia DR4 RVS epoch spectra (albireo fits; BOSZ 6500/4.0/0.0, DR4 LSF, quadratic continuum)")
    tr = rows("rvs_transits.csv")
    t = np.array([num(r["t_bjd_m2455197p5"]) for r in tr]); fov = np.array([int(r["fov"]) for r in tr])
    snr = np.array([num(r["median_snr_px"]) for r in tr]); dg = np.array([num(r["dG_mag_dr4"]) for r in tr])
    ine = t < 1890
    print(f"   {len(tr)} transits ({ine.sum()} in eclipse: dG {', '.join(f'{x:.2f}' for x in dg[ine])}); median S/N per pixel "
          f"{snr.min():.2f}-{snr.max():.2f}; DR4 epoch velocities valid: {sum(r['dr4_rv_valid'] == 'True' for r in tr)}")
    for r in rows("rvs_stack_velocities.csv"):
        print(f"   stack velocity {r['stack']:<46} {num(r['velocity_kms']):+7.1f} +- {num(r['velocity_err_kms']):.1f} km/s (v sin i {r['vsini_kms']})")
    cv = rows("rvs_chi2_vs_velocity.csv"); v = np.array([num(r["velocity_kms"]) for r in cv])
    for name in ("FoV1 out (9)", "FoV2 out (10)", "FoV1 out; deblended", "FoV1 all in-eclipse (4)", "FoV1 plunge Dec4 (2; debl)"):
        d = np.array([num(r[name]) for r in cv]); i0 = np.argmin(np.abs(v - V0))
        far = np.abs(v - V0) > 60
        print(f"   {name:<28} detection peak dchi2 {d.max():5.1f} at {v[np.argmax(d)]:+5.0f} km/s; at {V0} km/s: {d[i0]:5.1f}; "
              f"best >60 km/s away: {d[far].max():5.1f} at {v[far][np.argmax(d[far])]:+5.0f}")
    vs = rows("rvs_vsini_curves.csv")
    x = np.array([num(r["vsini_kms"]) for r in vs]); y = np.array([num(r["dchi2_fov1_out_not_deblended"]) for r in vs])
    lim = np.interp(4.0, y, x)
    print(f"   v sin i: dchi2 = 4 at {lim:.0f} km/s (FoV1, out of eclipse, not deblended); dchi2 at 100 km/s = {np.interp(100, x, y):.1f}")
    print(f"     -> a 67%-covered disc shifts the lines by at most ~0.57 v sin i = {0.57 * lim:.0f} km/s")
    sf = {r["stack"]: (num(r["line_strength"]), num(r["line_strength_err"])) for r in rows("rvs_stack_fits.csv")}
    for k, (a, s) in sf.items():
        print(f"   line strength {k:<34} {a:+.2f} +- {s:.2f}")
    ao, so = sf["FoV1 out (9)"]; ai, si = sf["FoV1 all in-eclipse (4)"]
    print(f"   in/out of eclipse ratio {ai / ao:.2f} +- {math.hypot(si / ao, ai * so / ao ** 2):.2f}")
    a = np.array([num(r["line_strength_fov1"]) for r in tr]); s = np.array([num(r["line_strength_err_fov1"]) for r in tr])
    o = (fov == 1) & ~ine & np.isfinite(a); i = (fov == 1) & ine & np.isfinite(a)
    mu = np.sum(a[o] / s[o] ** 2) / np.sum(1 / s[o] ** 2)
    c_o = np.sum(((a[o] - mu) / s[o]) ** 2); c_i = np.sum(((a[i] - mu) / s[i]) ** 2)
    print(f"   per-transit FoV1 line strengths: out-of-eclipse chi2 {c_o:.1f}/{o.sum() - 1} about their mean {mu:.2f}; "
          f"in-eclipse chi2 {c_i:.1f}/{i.sum()} ({c_i / (c_o / (o.sum() - 1)):.1f}/{i.sum()} after scaling errors to the out-of-eclipse scatter)")
    k = np.flatnonzero(i)[np.argmax(dg[i])]
    print(f"   deepest in-eclipse transit (dG {dg[k]:.2f}): {a[k]:+.2f} +- {s[k]:.2f}, "
          f"{(mu - a[k]) / (s[k] * math.sqrt(c_o / (o.sum() - 1))):.1f} sigma below the mean with scaled errors")
    pr = rows("rvs_false_peak_pairs.csv")
    marg = np.array([num(r["best_dchi2_beyond_60kms"]) - num(r["dchi2_at_minus52p5"]) for r in pr])
    both = np.array([r["a_deblended"] == "1" and r["b_deblended"] == "1" for r in pr])
    print(f"   false-peak rate: in {np.sum(marg >= 7)} of {len(pr)} pairs of out-of-eclipse FoV1 transits a peak > 60 km/s from {V0} beats it by "
          f"dchi2 >= 7 (>= 9.9 in {np.sum(marg >= 9.9)}); pairs of two deblended transits: {np.sum(both & (marg >= 7))} of {both.sum()}")
    # numpy cross-check of the stacked line strengths with the exported template
    fl = rows("rvs_epoch_flux.csv"); er = rows("rvs_epoch_flux_error.csv")
    wave = np.array([float(k) for k in list(fl[0].keys())[6:]])
    F = np.array([[num(r[k]) for k in list(fl[0].keys())[6:]] for r in fl]); E = np.array([[num(r[k]) for k in list(er[0].keys())[6:]] for r in er]) * ERROR_SCALE
    tt = np.array([num(r["t_bjd_m2455197p5"]) for r in fl]); ff = np.array([int(r["fov"]) for r in fl])
    tm = np.array([num(r["deviation_at_minus52p5_kms"]) for r in rows("albireo_template_on_rvs_grid.csv")])
    corr = math.sqrt((1 + NC) / (1 - NC))

    def stack_fit(keep):
        ok = np.isfinite(F[keep]) & np.isfinite(E[keep]) & (E[keep] > 0)
        wgt = np.where(ok, 1 / np.where(ok, E[keep], 1) ** 2, 0)
        tot = wgt.sum(0); mean = (wgt * np.where(ok, F[keep], 0)).sum(0) / np.maximum(tot, 1e-300)
        good = tot > 0; xx = (wave - wave.mean()) / (np.ptp(wave) / 2)
        A = np.column_stack([tm, np.ones_like(xx), xx, xx ** 2])[good]
        Wt = tot[good]
        cov = np.linalg.inv(A.T @ (A * Wt[:, None])); beta = cov @ (A.T @ (Wt * mean[good]))
        return beta[0], math.sqrt(cov[0, 0]) * corr, wave, mean, 1 / np.sqrt(np.maximum(tot, 1e-300)) * corr

    so_ = stack_fit((ff == 1) & (tt > 1890)); si_ = stack_fit((ff == 1) & (tt < 1890))
    print(f"   numpy cross-check (same template, linear fit, quadratic continuum): FoV1 out {so_[0]:.2f} +- {so_[1]:.2f}, "
          f"FoV1 in eclipse {si_[0]:.2f} +- {si_[1]:.2f}")
    return dict(cv=cv, v=v, vsini=(x, y, np.array([num(r["dchi2_fov1_out_all"]) for r in vs])), a=a, s=s, fov=fov, ine=ine, dg=dg, mu=mu,
                stacks=(so_, si_), tm=tm)


# ----------------------------------------------------------------------------------------------
def asassn():
    print("\n5. ASAS-SN Sky Patrol V3 (star 82786953; Sky Patrol: neighbours supply ~77% of the g light in its 8\" aperture)")
    vv = rows("asassn_v3_V_epochs_to_2015apr.csv")
    bj = np.array([num(r["bjd"]) for r in vv]); fx = np.array([num(r["flux_mjy"]) for r in vv])
    fe = np.array([num(r["flux_err_mjy"]) for r in vv]); q = np.array([int(r["quality"]) for r in vv])
    t = bj - T0_JD
    gap = np.diff(t); k = np.argmax(gap)
    print(f"   V band: longest gap {cal(t[k])} -> {cal(t[k + 1])} ({gap[k]:.0f} d): no V epoch during the 2014 shelf or minimum")
    vmed = 3.8368  # median V flux (mJy) of all 709 quality-0 epochs of field F1930+10_0329, 2012-2018
    m = (q == 0) & (t > 1868) & (t < 1884)
    w = 1 / fe[m] ** 2; mf = np.sum(w * fx[m]) / np.sum(w); me = 1 / math.sqrt(np.sum(w))
    print(f"   V on the egress ({cal(t[m][0])} to {cal(t[m][-1])}, {m.sum()} points): {mf / vmed:.3f} +- {me / vmed:.3f} of the median "
          f"-> ELG-64 (~23% of the aperture) {(1 - mf / vmed) / 0.23 * 100:+.0f} +- {me / vmed / 0.23 * 100:.0f}% fainter; "
          f"Gaia on 2015-02-24: +0.069 mag = 6%")
    b = rows("asassn_v3_g_30d_bins.csv")
    tb = np.array([num(r["bjd_mid"]) for r in b]) - T0_JD; n = np.array([int(r["n_target"]) for r in b])
    tg = np.array([num(r["target"]) for r in b]); en = np.array([num(r["ens_median"]) for r in b]); sc = np.array([num(r["ens_scatter"]) for r in b])
    n3 = np.array([num(r["nb3"]) for r in b]); n6 = np.array([num(r["nb6"]) for r in b])
    ok = n >= 10
    ratio = tg / en
    yr = 2010.0 + tb / 365.25
    print(f"   g band {yr[0]:.2f}-{yr[-1]:.2f}: {n.sum()} quality-0 points in {len(b)} 30-day bins ({ok.sum()} with >= 10 points)")
    j = np.flatnonzero(ok)[np.argmin(ratio[ok])]
    print(f"   target/ensemble in bins with >= 10 points: median {np.median(ratio[ok]):.3f}, min {ratio[j]:.3f} at {yr[j]:.2f} "
          f"(ELG-64 {tg[j]:.3f}, ensemble {en[j]:.3f})")
    low = ok & (tg < 0.96)
    for i in np.flatnonzero(low):
        print(f"     low bin {yr[i]:.2f}: ELG-64 {tg[i]:.3f}, 3\" star {n3[i]:.3f}, 6\" star {n6[i]:.3f}, ensemble {en[i]:.3f} +- {sc[i]:.3f} "
              f"-> target/ensemble {ratio[i]:.3f} ({(ratio[i] - 1) / sc[i]:+.1f} sigma of the comparison scatter)")
    for dep in (0.7, 1.21):
        print(f"   a {dep} mag dimming of ELG-64 would be a {0.23 * (1 - 10 ** (-0.4 * dep)) * 100:.0f}% drop of the aperture flux")
    return dict(yr=yr, ratio=ratio, ok=ok, sc=sc, tv=t, fv=fx / vmed, ev=fe / vmed, qv=q)


# ----------------------------------------------------------------------------------------------
def astrometry():
    print("\n6. Gaia DR4 epoch astrometry: is there an orbit?")
    sys.path.insert(0, HERE)
    import astrometry as A
    cat = {(r["table"], r["column"]): num(r["value"]) for r in rows("catalog.csv")}
    da = A.load(os.path.join(HERE, "transits.csv"), err="s_agis")
    d = A.load(os.path.join(HERE, "transits.csv"), err="s")
    b, cov, c2 = A.wls(A.base(da, 1), da["w"], da["s"]); e = np.sqrt(np.diag(cov))
    print(f"   {d['t'].size} transits ({int(d['n'].sum())} CCDs) = DR4 astrometric_matched_transits {cat[('gaiadr4.all_source_astrometry', 'astrometric_matched_transits')]:.0f} "
          f"/ n_good_obs_al {cat[('gaiadr4.all_source_astrometry', 'astrometric_n_good_obs_al')]:.0f}")
    for k, nm in enumerate(("parallax", "pmra", "pmdec")):
        ref = cat[("gaiadr4.all_source_astrometry", nm)]; rerr = cat[("gaiadr4.all_source_astrometry", nm + "_error")]
        print(f"   AGIS reproduction {nm}: {b[2 + k]:+.4f} +- {e[2 + k]:.4f} vs DR4 {ref:+.4f} +- {rerr:.4f} ({(b[2 + k] - ref) / rerr:+.2f} sigma)")
    jit = {}
    for order, lab in ((1, "single star"), (2, "acceleration"), (3, "jerk")):
        jit[order], _ = A.ml_jitter(d, A.base(d, order))
        print(f"   {lab:<13} ML jitter {jit[order]:.4f} mas")
    print(f"   (AGIS excess noise {cat[('epoch_astrometry', 'agis_source_excess_noise')]:.4f} mas; DR4 has no nss_acceleration_astro row)")
    _, _, c5 = A.wls(A.base(d, 1), d["w"], d["s"]); _, _, c7 = A.wls(A.base(d, 2), d["w"], d["s"]); _, _, c9 = A.wls(A.base(d, 3), d["w"], d["s"])
    print(f"   formal-error chi2: single star {c5:.1f}, acceleration {c7:.1f} (improvement {c5 - c7:.1f} for 2 dof), jerk {c9:.1f} (further {c7 - c9:.1f})")
    sig = np.sqrt(d["s"] ** 2 + jit[1] ** 2)
    tg = d["t"] - A.T_GAIA_TO_J2017P5; ine = tg < 1890
    Xo = A.base(d, 1); bo, _, _ = A.wls(Xo[~ine], d["w"][~ine], sig[~ine]); r = d["w"][ine] - Xo[ine] @ bo; wt = 1 / sig[ine] ** 2
    print(f"   {ine.sum()} eclipse transits vs a fit to the other {(~ine).sum()}: weighted mean residual {np.sum(wt * r) / np.sum(wt):+.4f} +- {1 / np.sqrt(np.sum(wt)):.4f} mas, chi2 {np.sum(r ** 2 * wt):.1f}/{ine.sum()}")
    m3 = d["t"] < (2457901.5 - T0_JD) + A.T_GAIA_TO_J2017P5
    d3 = {k: (v[m3] if isinstance(v, np.ndarray) else v) for k, v in d.items()}
    j3, _ = A.ml_jitter(d3, A.base(d3, 1))
    print(f"   DR3 window: {m3.sum()} transits, single-star jitter {j3:.3f} mas (DR3 RUWE {cat[('gaiadr3.gaia_source', 'ruwe')]:.3f})")
    # general orbit search
    P_grid = np.geomspace(30.0, 40 * 365.25, 360)
    pg, best = A.periodogram(d, sig, P_grid)
    k = int(np.argmax(pg))
    print(f"   orbit periodogram 30 d - 40 yr (e and periastron free): best dchi2 {pg[k]:.1f} at P = {P_grid[k]:.0f} d (e {best[k][0]:.2f})")
    for lo, hi in ((365.25 * 5.5, 365.25 * 40),):
        m = (P_grid >= lo) & (P_grid <= hi); print(f"     for P > 5.5 yr the best is dchi2 {pg[m].max():.1f} at {P_grid[m][np.argmax(pg[m])] / 365.25:.1f} yr")
    X5 = A.base(d, 1); b5, _, _ = A.wls(X5, d["w"], sig)
    rng = np.random.default_rng(64); P_mc = P_grid[::3]; mx = []
    for _ in range(100):
        y = X5 @ b5 + rng.normal(0, sig)
        p, _ = A.periodogram(d, sig, P_mc, y=y, n_tp=8, e_grid=(0.0, 0.4, 0.8)); mx.append(p.max())
    mx = np.array(mx); pc, _ = A.periodogram(d, sig, P_mc, n_tp=8, e_grid=(0.0, 0.4, 0.8))
    print(f"   100 noise-only simulations on a coarser grid: best dchi2 median {np.median(mx):.1f}, 95th {np.percentile(mx, 95):.1f}, "
          f"99th {np.percentile(mx, 99):.1f}; the data reach {pc.max():.1f} on that grid -> false-alarm probability {np.mean(mx >= pc.max()):.2f}")
    # eclipse-phased orbits
    plx = cat[("gaiadr4.all_source_astrometry", "parallax")] - cat[("gaiadr4.all_source_astrometry", "tentative_parallax_bias")]
    d_kpc, M1 = 1 / plx, 1.40
    tcs = [(y - 2017.5) * YR for y in (2014.97, 2015.05, 2015.13)]
    P_list = [11.1, 12.0, 13.0, 15.0, 17.5, 20.0, 25.0, 30.0]
    grid = []
    for P in P_list:
        for e_ in (0.0, 0.2, 0.4, 0.5, 0.6, 0.8):
            for om in (np.radians(np.arange(0, 360, 10)) if e_ > 0 else [0.0]):
                for tc in tcs:
                    a, sm, dc = A.eclipse_fit(d, sig, P, e_, om, tc)
                    grid.append((P, e_, math.degrees(om), tc, a, sm, dc, A.m2_from_a1(a + 3 * sm, P, M1, d_kpc)))
    g = np.array(grid)
    kb = np.argmax(g[:, 6])
    print(f"   eclipse-phased orbits (i = 90, conjunction at 2014.97-2015.13, d = {d_kpc:.3f} kpc, M1 = {M1}): best dchi2 {g[kb, 6]:.2f} "
          f"(P {g[kb, 0]:.1f} yr, e {g[kb, 1]:.1f}), a1 = {g[kb, 4]:.3f} +- {g[kb, 5]:.3f} mas")
    print("   3-sigma dark-companion mass limit (Msun):  P   circular   e<=0.4 median / worst omega   e=0.5 median / worst / page's apastron case")
    out = {}
    for P in P_list:
        m = g[:, 0] == P
        circ = g[m & (g[:, 1] == 0), 7].max()
        m4 = m & (g[:, 1] <= 0.4); m5 = m & (g[:, 1] == 0.5)
        per_om5 = [g[m5 & (g[:, 2] == om), 7].max() for om in np.unique(g[m5, 2])]
        ap = g[m5 & (g[:, 2] == 270) & (np.abs(g[:, 3] - tcs[1]) < 1e-6), 7][0]
        per_om4 = [g[m4 & (g[:, 2] == om) & (g[:, 1] == ee), 7].max() for ee in (0.0, 0.2, 0.4) for om in np.unique(g[m4 & (g[:, 1] == ee), 2])]
        out[P] = (circ, np.median(per_om4), max(per_om4), np.median(per_om5), max(per_om5), ap)
        print(f"     {P:5.1f}   {circ:6.2f}   {np.median(per_om4):6.2f} / {max(per_om4):7.2f}   {np.median(per_om5):6.2f} / {max(per_om5):7.2f} / {ap:6.2f}")
    for P in (11.1, 15.0):
        m5 = (g[:, 0] == P) & (g[:, 1] == 0.5)
        per_om5 = np.array([g[m5 & (g[:, 2] == om), 7].max() for om in np.unique(g[m5, 2])])
        print(f"   P = {P} yr, e = 0.5: share of orientations excluding 0.6 / 1.4 Msun: {np.mean(per_om5 < 0.6):.2f} / {np.mean(per_om5 < 1.4):.2f}")
    return dict(P=P_grid, pg=pg, mc=mx, lim=out)


def figure(tgt, field, sol, rv, asn, ast):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False})
    fig, ax = plt.subplots(3, 2, figsize=(7.2, 8.4))
    a = ax[0, 0]
    t, e = sol
    a.axvspan(t[e < 45][0], t[e < 45][-1], color="0.88", lw=0)
    for v in field.values():
        m = v["t"] < 1960
        a.plot(v["t"][m], v["dg"][m], ".", ms=2, color="0.55", alpha=0.6)
    m = tgt["t"] < 1960
    a.plot(tgt["t"][m], tgt["dg"][m], "o", ms=3.5, color="#c0392b", label="ELG-64")
    a.plot([], [], ".", color="0.55", label=f"{len(field)} field stars, G 14.5-17")
    a.invert_yaxis(); a.set_xlim(1715, 1960); a.set_ylim(1.35, -0.12)
    a.set_xlabel("BJD - 2455197.5 (d)"); a.set_ylabel("Gaia DR4 G - baseline (mag)")
    a.text(1844, 0.55, "Sun < 45°\n(Gaia cannot\nobserve)", ha="center", fontsize=7, color="0.35")
    a.legend(loc="lower right", fontsize=7)
    a = ax[0, 1]
    ok = asn["ok"]
    a.errorbar(asn["yr"][ok], asn["ratio"][ok], yerr=asn["sc"][ok], fmt="o", ms=2.5, lw=0.6, color="#2c7fb8", label="ASAS-SN g, 30-d bins / ensemble")
    mv = asn["qv"] == 0
    a.errorbar(2010 + asn["tv"][mv] / 365.25, asn["fv"][mv], yerr=asn["ev"][mv], fmt="s", ms=2, lw=0.5, color="#7f7f7f", label="ASAS-SN V, single epochs")
    for dep, ls in ((0.7, "--"), (1.21, ":")):
        a.axhline(1 - 0.23 * (1 - 10 ** (-0.4 * dep)), color="#c0392b", lw=0.7, ls=ls)
    a.axvspan(2012.21, 2015.11, color="0.90", lw=0, zorder=0)
    a.text(2013.66, 1.12, "no ASAS-SN\nV epochs", fontsize=6.5, color="0.35", ha="center")
    a.axvspan(2014.72, 2015.15, color="#c0392b", alpha=0.25, lw=0)
    a.text(2014.6, 0.74, "2014-15\neclipse", fontsize=7, color="#c0392b", ha="right")
    a.text(2012.3, 0.900, "ELG-64 0.7 mag fainter", fontsize=6.5, color="#c0392b", ha="left", va="bottom")
    a.text(2012.3, 0.838, "ELG-64 1.21 mag fainter", fontsize=6.5, color="#c0392b", ha="left", va="top")
    a.set_xlim(2011.8, 2027.1); a.set_ylim(0.70, 1.22)
    a.set_xlabel("Year"); a.set_ylabel("Aperture flux / median (blended)")
    a.legend(loc="lower right", fontsize=6.5)
    a = ax[1, 0]
    cv, v = rv["cv"], rv["v"]
    for name, col, lab in (("FoV1 out (9)", "#2c7fb8", "FoV1, out of eclipse (9)"), ("FoV2 out (10)", "#7f7f7f", "FoV2, out of eclipse (10)"),
                           ("FoV1 all in-eclipse (4)", "#c0392b", "FoV1, in eclipse (4)")):
        a.plot(v, [num(r[name]) for r in cv], lw=1.0, color=col, label=lab)
    a.axvline(V0, color="k", lw=0.6, ls="--", ymax=0.78)
    a.set_xlim(-400, 300); a.set_ylim(-2, 72); a.set_xlabel("RVS template velocity (km/s)"); a.set_ylabel("Δχ² vs no template")
    a.legend(loc="upper right", fontsize=6.5)
    a = ax[1, 1]
    f1 = rv["fov"] == 1; o = f1 & ~rv["ine"]; i = f1 & rv["ine"]
    a.axhline(rv["mu"], color="#2c7fb8", lw=0.8)
    a.errorbar(rv["dg"][o] + np.linspace(-0.025, 0.025, o.sum()), rv["a"][o], yerr=rv["s"][o], fmt="o", ms=3, lw=0.6, color="#2c7fb8", label="out of eclipse")
    a.errorbar(rv["dg"][i], rv["a"][i], yerr=rv["s"][i], fmt="s", ms=3.5, lw=0.6, color="#c0392b", label="in eclipse")
    a.set_xlim(-0.1, 1.3); a.set_ylim(-4.2, 3.8); a.set_xlabel("Eclipse depth ΔG at the transit (mag)")
    a.set_ylabel("RVS line strength (FoV1, at -52.5 km/s)"); a.legend(loc="lower left", fontsize=6.5)
    a = ax[2, 0]
    a.plot(ast["P"] / YR, ast["pg"], color="k", lw=0.8)
    for q, ls in ((95, "--"), (99, ":")):
        a.axhline(np.percentile(ast["mc"], q), color="#7f7f7f", lw=0.7, ls=ls)
    a.text(0.09, np.percentile(ast["mc"], 99) + 0.4, "noise-only best, 95th / 99th percentile", fontsize=6.5, color="0.35")
    a.axvspan(11.08, 40, color="#c0392b", alpha=0.08, lw=0)
    a.text(16, 26.5, "allowed by the\nphotometry (P > 11.08 yr)", fontsize=6.5, color="#c0392b", ha="center", va="top")
    a.set_xscale("log"); a.set_xlim(30 / YR, 40); a.set_ylim(0, 28)
    a.set_xlabel("Orbital period (yr)"); a.set_ylabel("Δχ² of best orbit vs single star")
    a = ax[2, 1]
    Ps = sorted(ast["lim"]); L = np.array([ast["lim"][P] for P in Ps])
    a.plot(Ps, L[:, 0], "o-", ms=3, color="k", lw=1.0, label="circular")
    a.plot(Ps, L[:, 1], "s-", ms=3, color="#2c7fb8", lw=1.0, label="e ≤ 0.4, median orientation")
    a.plot(Ps, L[:, 2], "s--", ms=3, color="#2c7fb8", lw=1.0, label="e ≤ 0.4, worst orientation")
    a.plot(Ps, L[:, 4], "^--", ms=3, color="#c0392b", lw=1.0, label="e = 0.5, worst orientation")
    a.plot(Ps, L[:, 5], "^:", ms=3, color="#c0392b", lw=1.0, label="e = 0.5, eclipse at apastron (page)")
    for m, lab in ((0.6, "0.6 M☉ WD"), (1.4, "1.4 M☉ NS")):
        a.axhline(m, color="0.6", lw=0.5, ls=":"); a.text(29.5, m * 1.07, lab, fontsize=6, color="0.4", ha="right")
    a.set_yscale("log"); a.set_xlim(10.5, 31); a.set_ylim(0.1, 3000)
    a.set_xlabel("Orbital period (yr)"); a.set_ylabel("3σ dark-companion mass limit (M☉)")
    a.legend(loc="upper left", fontsize=6)
    for k, a in zip("abcdef", ax.flat):
        a.text(-0.16, 1.03, k, transform=a.transAxes, fontweight="bold", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, "audit.png"), dpi=220)
    print("\nwrote audit.png")


if __name__ == "__main__":
    np.seterr(all="ignore")
    tgt, field = gaia_field()
    sol = solar()
    dr3()
    rv = rvs()
    asn = asassn()
    ast = astrometry()
    if "--figure" in sys.argv:
        figure(tgt, field, sol, rv, asn, ast)
