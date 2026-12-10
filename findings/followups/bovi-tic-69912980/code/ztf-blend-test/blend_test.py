#!/usr/bin/env python3
"""Bovi (TIC 69912980) blend test on public ZTF DR24 and Pan-STARRS1 DR2 photometry.

Follow-up to the Skydex finding bovi-tic-69912980 by Thomas Marchand (@Th0rgal).
Needs Python 3.9+, NumPy and curl (Matplotlib only for --figure).

    python3 blend_test.py --cache cache_dir [--figure out.png] [--json out.json]

Steps: (1) pair geometry from Gaia DR3 astrometry, (2) eclipse depth the neighbour
would need, (3) fold of the ZTF g-band light curves on the parent ephemeris
(P, P/2 i.e. phase 0.5, and 2P odd/even), (4) null distribution from nearby
periods, (5) injection-recovery through the same code path, (6) split halves,
(7) validation on a known ZTF eclipsing binary, (8) the resolved Pan-STARRS1
detections of the neighbour.
"""
import argparse, csv, io, json, math, subprocess
from pathlib import Path
from urllib.parse import urlencode
import numpy as np

UA = "Mozilla/5.0 (research-script)"
# --- parent ephemeris (certificate-TIC-69912980.json) -------------------------
P = 2.19656                    # d
T0 = 2457000.0 + 1816.36994    # BJD_TDB
DUR = 0.04                     # d (0.96 h)
DEPTH_TESS, DEPTH_TESS_ERR = 296.1e-6, 38.7e-6
TT_MINUS_UTC = 69.184 / 86400  # d, valid 2017-01-01 onward (37 leap s + 32.184 s)

# --- Gaia DR3 (gaiadr3.gaia_source, ref epoch 2016.0) -------------------------
TARGET = dict(name="G 86-28 = TIC 69912980 = Gaia DR3 156150240492946816",
              ra=77.66340440529314, dec=29.78023889010632,
              pmra=-246.89890116230157, pmdec=57.78197178694594, G=11.322462)
NEIGH = dict(name="TIC 69912982 = Gaia DR3 156150236195426944",
             ra=77.66273755937685, dec=29.780737578678455,
             pmra=0.9674710359824277, pmdec=-3.4360986715002433, G=15.606613)
TMAG_T, TMAG_N = 10.1201, 14.7072          # TIC v8.2
PS1_G_T, PS1_G_N = 13.1230, 16.6171        # PS1 DR2 gMeanPSFMag (2010-2014, pair resolved)
SPECKLE_DM832 = 4.93                       # ExoFOP, 2025-01-20, 832 nm

ZTF_API = "https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?"
ZTF_OIDS = {"610114100001138": 392, "658103400012937": 441}   # zg, nobs in DR24
# validation binary: ZTF J193518.63+340641.6, Chen et al. (2020) table 2 row 467476
EB = dict(oid="685109400083221", P=0.4029234, T0_hjd=2400000.5 + 58317.3662581)
PS1_API = "https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/detection.csv?"
PS1_NEIGH_OBJID = "143730776627127498"


def fetch(url, path):
    if not path.exists():
        raw = subprocess.run(["curl", "--fail", "--silent", "--show-error", "--location",
                              "-A", UA, "--retry", "2", "--max-time", "180", url],
                             check=True, stdout=subprocess.PIPE).stdout
        path.write_bytes(raw)
    return list(csv.DictReader(io.StringIO(path.read_text())))


def ztf_curve(cache, oid, expect=None):
    rows = fetch(ZTF_API + urlencode({"ID": oid, "COLLECTION": "ztf_dr24", "FORMAT": "CSV"}),
                 cache / f"ztf_{oid}.csv")
    if expect is not None and len(rows) != expect:
        raise ValueError(f"{oid}: {len(rows)} rows, expected {expect} (data release changed?)")
    if len({r["expid"] for r in rows}) != len(rows):
        raise ValueError("duplicate exposures")
    a = lambda k, t=float: np.array([t(r[k]) for r in rows])
    return dict(hjd=a("hjd"), mjd=a("mjd"), mag=a("mag"), err=a("magerr"),
                flag=a("catflags", int), exptime=a("exptime"), n_all=len(rows))


# ---------------------------------------------------------------- geometry ---
def offset_arcsec(year):
    """Neighbour minus target (east, north) in arcsec at a Julian year, linear motion."""
    dt = year - 2016.0
    cd = math.cos(math.radians(TARGET["dec"]))
    e = (NEIGH["ra"] - TARGET["ra"]) * cd * 3600 + (NEIGH["pmra"] - TARGET["pmra"]) * dt / 1000
    n = (NEIGH["dec"] - TARGET["dec"]) * 3600 + (NEIGH["pmdec"] - TARGET["pmdec"]) * dt / 1000
    return e, n


def sep_pa(year):
    e, n = offset_arcsec(year)
    return math.hypot(e, n), math.degrees(math.atan2(e, n)) % 360


def mjd_to_year(mjd):
    return 2000.0 + (mjd - 51544.5) / 365.25


# ------------------------------------------------------------- photometry ---
def prep(curve, window=200.0):
    """Quality cut, then relative flux normalised by a running median in time.

    The window (days) is much longer than the 58-minute event and is applied
    identically to injected data, so the injection test measures any loss.
    """
    k = (curve["flag"] == 0) & np.isfinite(curve["mag"]) & (curve["err"] > 0)
    t, mag = curve["hjd"][k], curve["mag"][k]
    f = 10 ** (-0.4 * (mag - np.median(mag)))
    base = np.array([np.median(f[np.abs(t - ti) <= window / 2]) for ti in t])
    return t, f / base


def phase(t, period, t0):
    return ((t - t0) / period + 0.5) % 1.0 - 0.5


def depth_stat(t, f, period, t0, dur=DUR, centre=0.0, parity=None):
    """Fractional flux loss in a box of full width `dur` centred on phase `centre`.

    Out-of-eclipse reference: everything further than 1.5 durations from both
    phase 0 and phase 0.5. Returns (depth, n_in).
    """
    ph = phase(t, period, t0)
    half = 0.5 * dur / period
    d0 = np.abs(ph)
    d5 = 0.5 - np.abs(ph)
    dist = d0 if centre == 0.0 else d5
    inn = dist <= half
    if parity is not None:
        cyc = np.round((t - t0) / period - centre).astype(int)
        inn &= (cyc % 2 == parity)
    out = (d0 > 3 * half) & (d5 > 3 * half)
    if inn.sum() == 0:
        return np.nan, 0
    return 1.0 - np.median(f[inn]) / np.median(f[out]), int(inn.sum())


def inject(curve, period, t0, depth, dur=DUR):
    c = dict(curve)
    ph = phase(curve["hjd"], period, t0)
    inn = np.abs(ph) <= 0.5 * dur / period
    c["mag"] = np.where(inn, curve["mag"] - 2.5 * np.log10(1 - depth), curve["mag"])
    return c


def combine(curves):
    ts, fs = zip(*(prep(c) for c in curves))
    return np.concatenate(ts), np.concatenate(fs)


# -------------------------------------------- low-precision heliocentric time ---
def helio_corr_days(jd, ra_deg, dec_deg):
    """HJD - JD from a low-precision solar ephemeris (Astronomical Almanac; ~1 s)."""
    n = jd - 2451545.0
    L = np.radians((280.460 + 0.9856474 * n) % 360)
    g = np.radians((357.528 + 0.9856003 * n) % 360)
    lam = L + np.radians(1.915) * np.sin(g) + np.radians(0.020) * np.sin(2 * g)
    eps = np.radians(23.439 - 4e-7 * n)
    r = 1.00014 - 0.01671 * np.cos(g) - 0.00014 * np.cos(2 * g)
    xs, ys, zs = r * np.cos(lam), r * np.cos(eps) * np.sin(lam), r * np.sin(eps) * np.sin(lam)
    ra, dec = math.radians(ra_deg), math.radians(dec_deg)
    nx, ny, nz = math.cos(dec) * math.cos(ra), math.cos(dec) * math.sin(ra), math.sin(dec)
    return -(xs * nx + ys * ny + zs * nz) * 499.004784 / 86400.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default="cache")
    ap.add_argument("--figure")
    ap.add_argument("--json")
    ap.add_argument("--seed", type=int, default=20261209)
    a = ap.parse_args()
    cache = Path(a.cache); cache.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(a.seed)
    out = {}

    # 1. geometry -----------------------------------------------------------
    print("== 1. Pair geometry (Gaia DR3 positions and proper motions, linear) ==")
    geo = {}
    for label, yr in [("TIC position epoch J2000.0", 2000.0), ("PS1 mid-survey 2012.0", 2012.0),
                      ("Gaia DR3 epoch 2016.0", 2016.0), ("ZTF first epoch 2018-03-27", mjd_to_year(58204.13)),
                      ("TESS S19 2019-12", 2019.95), ("TESS S43-44 2021-10", 2021.80),
                      ("TESS S71 2023-10", 2023.83), ("ZTF last epoch 2024-11-20", mjd_to_year(60634.42)),
                      ("ExoFOP speckle 2025-01-20", 2025.055)]:
        s, pa = sep_pa(yr)
        geo[label] = [round(s, 3), round(pa, 1)]
        print(f"  {label:30s} sep = {s:5.2f} arcsec   PA = {pa:5.1f} deg")
    yrs = np.arange(1990, 2040, 0.01)
    seps = np.array([sep_pa(y)[0] for y in yrs])
    print(f"  closest approach {seps.min():.2f} arcsec at {yrs[seps.argmin()]:.1f}")
    geo["closest_approach"] = [round(float(seps.min()), 3), round(float(yrs[seps.argmin()]), 1)]
    out["geometry_sep_arcsec_pa_deg"] = geo

    # 2. required depth -----------------------------------------------------
    print("== 2. Depth the neighbour would need ==")
    fr_T = 10 ** (-0.4 * (TMAG_N - TMAG_T))
    need = DEPTH_TESS / fr_T                 # PDCSAP is crowding-corrected: depth is relative to target flux
    need_err = DEPTH_TESS_ERR / fr_T
    need_speckle = DEPTH_TESS / 10 ** (-0.4 * SPECKLE_DM832)
    fr_g = 10 ** (-0.4 * (PS1_G_N - PS1_G_T))
    blend_frac_g = fr_g / (1 + fr_g)
    pred_ztf = need * blend_frac_g
    print(f"  TESS-band flux ratio neighbour/target = {fr_T:.5f} (dT = {TMAG_N - TMAG_T:.3f} mag, TIC v8.2)")
    print(f"  neighbour eclipse depth needed = {100*need:.2f} +- {100*need_err:.2f} %  "
          f"({100*need_speckle:.2f} % if dmag = {SPECKLE_DM832} as in the 832 nm speckle entry)")
    print(f"  g-band flux ratio (PS1 DR2 means) = {fr_g:.4f}; neighbour share of the ZTF g blend = {blend_frac_g:.4f}")
    print(f"  predicted dip in the blended ZTF g light curve for a grey eclipse = {1e6*pred_ztf:.0f} ppm "
          f"({1e6*need_speckle*blend_frac_g:.0f} ppm for the speckle dmag)")
    out["required"] = dict(flux_ratio_T=fr_T, neighbour_depth_needed=need, neighbour_depth_needed_err=need_err,
                           neighbour_depth_needed_speckle_dm=need_speckle, flux_ratio_g=fr_g,
                           neighbour_share_of_ztf_g_blend=blend_frac_g, predicted_ztf_g_blend_depth=pred_ztf)

    # 3. ZTF fold -----------------------------------------------------------
    print("== 3. ZTF DR24 g-band blend (target + neighbour in one PSF) ==")
    curves = {oid: ztf_curve(cache, oid, n) for oid, n in ZTF_OIDS.items()}
    # archive mjd = exposure start, hjd = heliocentric mid-exposure
    hc = np.concatenate([c["hjd"] - (c["mjd"] + 2400000.5) - c["exptime"] / 172800 for c in curves.values()])
    mine = np.concatenate([helio_corr_days(c["mjd"] + 2400000.5, TARGET["ra"], TARGET["dec"]) for c in curves.values()])
    print(f"  time check: archive (HJD - JD_start - exptime/2) vs this script's heliocentric correction, "
          f"max |diff| = {86400*np.max(np.abs(hc - mine)):.1f} s")
    out["helio_check_max_diff_s"] = float(86400 * np.max(np.abs(hc - mine)))
    t0_hjd_utc = T0 - TT_MINUS_UTC          # BJD_TDB -> HJD_UTC to within ~4 s
    t, f = combine(curves.values())
    mad = 1.4826 * np.median(np.abs(f - np.median(f)))
    print(f"  {sum(c['n_all'] for c in curves.values())} epochs, {len(t)} with catflags = 0, "
          f"MJD {min(c['mjd'].min() for c in curves.values()):.1f}-{max(c['mjd'].max() for c in curves.values()):.1f}, "
          f"robust scatter {100*mad:.2f} %")
    tests = {"P, phase 0 (the TESS dip)": dict(period=P, centre=0.0),
             "P, phase 0.5 (= second eclipse if true period is P; P/2 fold)": dict(period=P, centre=0.5),
             "2P, even cycles": dict(period=P, centre=0.0, parity=0),
             "2P, odd cycles": dict(period=P, centre=0.0, parity=1),
             "P, phase 0, window 3x duration": dict(period=P, centre=0.0, dur=3 * DUR)}

    def null_depths(tt, ff, n=4000, **kw):
        kw = {k: v for k, v in kw.items() if k != "period"}
        vals = []
        while len(vals) < n:
            per = rng.uniform(0.9 * P, 1.1 * P)
            if abs(per - P) < 2e-3:
                continue
            d, nin = depth_stat(tt, ff, per, t0_hjd_utc + rng.uniform(0, per), **kw)
            if nin >= 3:
                vals.append(d)
        return np.array(vals)

    res = {}
    for name, kw in tests.items():
        d, nin = depth_stat(t, f, t0=t0_hjd_utc, **kw)
        nd = null_depths(t, f, **kw)
        sig = 0.5 * (np.percentile(nd, 84.13) - np.percentile(nd, 15.87))
        p_emp = float((nd >= d).mean())
        ul3 = max(d, 0) + 3 * sig
        res[name] = dict(depth=float(d), n_in=nin, null_sigma=float(sig), null_median=float(np.median(nd)),
                         frac_null_ge=p_emp, ul3_blend=float(ul3), ul3_neighbour_equiv=float(ul3 / blend_frac_g))
        print(f"  {name:62s} depth = {100*d:+.2f} %  n_in = {nin:2d}  null sigma = {100*sig:.2f} %  "
              f"null >= obs: {p_emp:.3f}  3-sigma UL: blend {100*ul3:.2f} %, neighbour-equivalent {100*ul3/blend_frac_g:.0f} %")
    out["ztf_fold"] = res

    # 5. injection-recovery -------------------------------------------------
    print("== 4. Injection-recovery through the full pipeline (random nearby periods and phases) ==")
    nd = null_depths(t, f, n=6000)
    thr = float(np.percentile(nd, 99.865))
    print(f"  null: {len(nd)} random ephemerides, median {100*np.median(nd):+.3f} %, 99.865th percentile {100*thr:.2f} %")
    inj = {}
    for dep in [0.0008, 0.005, 0.01, 0.015, 0.02, 0.03, 0.05]:
        rec, hit = [], 0
        trials = 300
        for _ in range(trials):
            per = rng.uniform(0.9 * P, 1.1 * P); tz = t0_hjd_utc + rng.uniform(0, per)
            ti, fi = combine([inject(c, per, tz, dep) for c in curves.values()])
            d, nin = depth_stat(ti, fi, per, tz)
            if nin >= 3:
                rec.append(d); hit += d > thr
        inj[dep] = dict(median_recovered=float(np.median(rec)), detected_frac=hit / len(rec), n=len(rec))
        print(f"  injected {100*dep:5.2f} % -> median recovered {100*np.median(rec):5.2f} %, "
              f"above the 3-sigma null threshold in {100*hit/len(rec):3.0f} % of {len(rec)} trials")
    out["ztf_null_threshold_3sigma"] = thr
    out["ztf_injection"] = {str(k): v for k, v in inj.items()}
    # same test at the real ephemeris
    ti, fi = combine([inject(c, P, t0_hjd_utc, pred_ztf) for c in curves.values()])
    print(f"  predicted {1e6*pred_ztf:.0f} ppm dip injected at the real ephemeris: recovered "
          f"{100*depth_stat(ti, fi, P, t0_hjd_utc)[0]:+.2f} % (unchanged from the data within noise)")

    # 6. split halves -------------------------------------------------------
    print("== 5. Split halves (P, phase 0) ==")
    sp = {}
    tm = np.median(t)
    parts = {"first half in time": t < tm, "second half in time": t >= tm}
    for oid, c in curves.items():
        tt, ff = prep(c)
        d, nin = depth_stat(tt, ff, P, t0_hjd_utc)
        sp[f"field {oid[:3]} only"] = [float(d), nin]
    for name, m in parts.items():
        d, nin = depth_stat(t[m], f[m], P, t0_hjd_utc)
        sp[name] = [float(d), nin]
    for k, (d, nin) in sp.items():
        print(f"  {k:22s} depth = {100*d:+.2f} %  n_in = {nin}")
    out["ztf_split"] = sp

    # 7. known eclipsing binary --------------------------------------------
    print("== 6. Validation: known ZTF eclipsing binary ZTF J193518.63+340641.6 (EW, P = 0.4029234 d) ==")
    ebc = ztf_curve(cache, EB["oid"])
    te, fe = prep(ebc)
    w = 0.1 * EB["P"]                           # +-0.05 cycles, as in the Chen et al.-based Skydex follow-up
    ph = phase(te, EB["P"], EB["T0_hjd"])
    d_eb = 1 - np.median(fe[np.abs(ph) <= 0.05]) / np.median(fe[np.abs(np.abs(ph) - 0.25) <= 0.05])
    nde = []
    for _ in range(2000):
        per = rng.uniform(0.9 * EB["P"], 1.1 * EB["P"])
        if abs(per - EB["P"]) < 1e-4: continue
        p2 = phase(te, per, EB["T0_hjd"] + rng.uniform(0, per))
        nde.append(1 - np.median(fe[np.abs(p2) <= 0.05]) / np.median(fe[np.abs(np.abs(p2) - 0.25) <= 0.05]))
    nde = np.array(nde)
    print(f"  {len(te)} good g epochs; primary-eclipse flux loss vs quadrature = {100*d_eb:.1f} % "
          f"(null from {len(nde)} wrong periods: median {100*np.median(nde):+.1f} %, max {100*nde.max():.1f} %)")
    out["known_eb"] = dict(depth=float(d_eb), null_median=float(np.median(nde)), null_max=float(nde.max()), n=len(te))

    # 8. Pan-STARRS1 resolved detections of the neighbour -------------------
    print("== 7. Pan-STARRS1 DR2 detections of the neighbour (pair resolved, 2009-2014) ==")
    q = urlencode({"ra": 77.6632, "dec": 29.7803, "radius": 0.003,
                   "columns": "[objID,detectID,filterID,obsTime,ra,dec,psfFlux,psfFluxErr,psfQfPerfect,infoFlag,infoFlag2,infoFlag3,expTime]"})
    rows = [r for r in fetch(PS1_API + q, cache / "ps1_det.csv") if r["objID"] == PS1_NEIGH_OBJID]
    ps = []
    band = {"1": "g", "2": "r", "3": "i", "4": "z", "5": "y"}
    for b in "12345":
        rb = [r for r in rows if r["filterID"] == b and float(r["psfFlux"]) > 0]
        if not rb: continue
        med = np.median([float(r["psfFlux"]) for r in rb])
        for r in rb:
            mjd = float(r["obsTime"]) + float(r["expTime"]) / 2 / 86400
            jd = mjd + 2400000.5
            bjd = jd + helio_corr_days(jd, NEIGH["ra"], NEIGH["dec"]) + (66.184 if mjd < 56109 else 67.184) / 86400
            phs = float(phase(np.array([bjd]), P, T0)[0])
            ps.append(dict(band=band[b], mjd=round(mjd, 5), phase=round(phs, 4), cycles=round((bjd - T0) / P),
                           rel_flux=float(round(float(r["psfFlux"]) / med, 4)),
                           rel_err=float(round(float(r["psfFluxErr"]) / med, 4)), n_band=len(rb),
                           qf=float(r["psfQfPerfect"])))
    half = 0.5 * DUR / P
    near = [p for p in ps if abs(p["phase"]) <= half or 0.5 - abs(p["phase"]) <= half]
    print(f"  {len(ps)} detections with positive PSF flux in grizy; expected in the dip window by chance: "
          f"{len(ps) * DUR / P:.2f}; found within the window at phase 0 or 0.5: {len(near)}")
    for p in sorted(ps, key=lambda p: abs(p["phase"]))[:4]:
        print(f"    nearest to phase 0: {p}")
    print(f"  earliest cycle number {min(p['cycles'] for p in ps)}: a period error of 6e-6 d shifts the predicted time by "
          f"{abs(min(p['cycles'] for p in ps)) * 6e-6 * 24 * 60:.0f} min")
    out["ps1_neighbour"] = dict(n=len(ps), expected_in_window=len(ps) * DUR / P, n_in_window=len(near), detections=ps)

    if a.json:
        Path(a.json).write_text(json.dumps(out, indent=1) + "\n")
    if a.figure:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        plt.rcParams.update({"font.family": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"], "font.size": 9,
                             "axes.spines.top": False, "axes.spines.right": False})
        fig, ax = plt.subplots(1, 3, figsize=(11, 3.3), facecolor="#FAFAFA")
        for x in ax: x.set_facecolor("#FAFAFA")
        yy = np.arange(2009, 2031, 0.05)
        ax[0].plot(yy, [sep_pa(y)[0] for y in yy], color="#4C6A92", lw=1.5)
        ax[0].axhline(6.62, color="#B5654A", ls=":", lw=1); ax[0].text(2020.2, 6.3, "6.6 arcsec: J2000 catalogue positions", color="#B5654A", fontsize=7.5, va="top")
        for lab, y0, y1, c in [("PS1", 2009.9, 2014.2, "#8AA17D"), ("ZTF", 2018.23, 2024.89, "#C9A66B")]:
            ax[0].axvspan(y0, y1, color=c, alpha=0.25, lw=0); ax[0].text((y0 + y1) / 2, 0.25, lab, ha="center", fontsize=8, color="#555")
        for y in [2019.95, 2021.80, 2023.83]:
            ax[0].plot(y, sep_pa(y)[0], "o", color="#333", ms=4)
        ax[0].plot(2025.055, 1.27, "s", color="#B5654A", ms=5); ax[0].text(2025.4, 1.05, "speckle\n(ExoFOP)", fontsize=7, color="#B5654A", va="top")
        ax[0].text(2019.2, 2.45, "TESS sectors", fontsize=7.5, color="#333")
        ax[0].set_xlabel("Year"); ax[0].set_ylabel("Separation of G 86-28 and TIC 69912982 (arcsec)"); ax[0].set_ylim(0, 7); ax[0].set_xlim(2009, 2030)
        ax[0].set_title("The pair was 1.4-2.0 arcsec apart during TESS", fontsize=9, loc="left")
        ph = phase(t, P, t0_hjd_utc)
        ax[1].plot(ph, 100 * (f - 1), ".", color="#9AA5B1", ms=3)
        inn = np.abs(ph) <= half
        ax[1].plot(ph[inn], 100 * (f[inn] - 1), "o", color="#4C6A92", ms=4)
        ax[1].axvspan(-half, half, color="#4C6A92", alpha=0.12, lw=0)
        ax[1].axhline(-100 * pred_ztf, color="#B5654A", lw=1)
        ax[1].set_ylim(-12, 12); ax[1].set_xlim(-0.5, 0.5)
        ax[1].set_xlabel("Phase at P = 2.19656 d"); ax[1].set_ylabel("ZTF g blend, relative flux change (%)")
        ax[1].set_title(f"ZTF g: {int(inn.sum())} points in the dip window", fontsize=9, loc="left")
        ax[1].text(0.48, -11.3, f"red line: predicted blended dip, {100*pred_ztf:.2f} %", color="#B5654A", fontsize=7.5, ha="right", va="bottom")
        ax[2].hist(100 * nd, bins=60, color="#C8CED6")
        d0 = res["P, phase 0 (the TESS dip)"]["depth"]
        ax[2].axvline(100 * d0, color="#4C6A92", lw=1.5); ax[2].axvline(100 * pred_ztf, color="#B5654A", lw=1)
        ax[2].axvline(100 * thr, color="#555", lw=1, ls="--")
        ax[2].set_xlabel("Depth at random nearby periods (%)"); ax[2].set_ylabel("Trials")
        ax[2].set_title("Null distribution", fontsize=9, loc="left")
        ax[2].text(0.98, 0.95, "blue: measured at P\nred: predicted blended dip\ndashed: 3-sigma null threshold", transform=ax[2].transAxes, fontsize=7.5, ha="right", va="top", color="#444")
        fig.tight_layout(); fig.savefig(a.figure, dpi=110, facecolor="#FAFAFA")
        print("figure:", a.figure)


if __name__ == "__main__":
    main()
