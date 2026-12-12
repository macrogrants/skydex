#!/usr/bin/env python
"""Target tables: population label and stellar radius estimate for every light-curve star.

  04_targets.py m13 | lmc | s1092      -> work/exoplanet/targets/<ds>.parquet  (+ <ds>_summary.txt, calibration PNG)

Inputs (all read-only): light-curve reference lists; Roman multi-band catalogues built by other agents
(work/m13/colors/*.parquet: per-visit sky-cell coadd catalogues of program 1055; work/lmcvar/colors.parquet:
program 1006 photometry of the LMC date-B reference stars); Gaia DR3 (work/exoplanet/ext/gaia_*.csv).

Radius estimates
----------------
R(M_Ks): the empirical absolute-K-magnitude to radius relation of main-sequence stars:
    M_Ks >= 4.6 : Mann et al. (2015, ApJ 804, 64), R = 1.9515 - 0.3520 M_Ks + 0.01680 M_Ks^2 (K7-M7 dwarfs, 3 percent scatter,
                  little metallicity dependence over -0.6 < [Fe/H] < 0.5)
    M_Ks <  4.6 : linear interpolation in the dwarf sequence of Pecaut & Mamajek (2013, updated table): F5V to K5V
with Ks(Vega) = F213(AB) - 1.83 (or F184(AB) - 1.68 where only F184 exists; offsets from the AB-Vega difference at the
filter pivot and a 0.1 mag colour term, +-0.05 mag) and the distance from the cluster (M13: 7.1 kpc, Harris 2010) or the
Gaia parallax.  For field stars without a usable parallax the star is assumed to be a dwarf and the radius is taken from
its Gaia BP-RP or Roman colour through the same dwarf sequence.
Uncertainty adopted: 15 percent for M13 main-sequence stars (metal-poor dwarfs are hotter at a given M_Ks, which makes them
about 5-10 percent smaller than this solar-metallicity relation predicts; the relation is not calibrated at [Fe/H] = -1.5),
10 percent plus the parallax error for field dwarfs with parallax S/N > 5, 25 percent for colour-only estimates.  Unresolved
binaries are not covered.  A first attempt to calibrate a surface-brightness-colour relation on Gaia GSP-Phot radii of field
stars in the same Roman catalogues gave a relation 0.09 dex above the solar value with 0.13 dex scatter and was dropped
(the fit is still printed for the record).  Isochrone servers (MIST, PARSEC) could not be reached on 2026-12-11.
"""
import os, sys
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(__file__))
from tlib import *

OUT = os.path.join(WORK, "targets")
EXT = os.path.join(WORK, "ext")
M13_RA, M13_DEC, M13_DM, M13_D = 250.4218, 36.4599, 14.26, 7100.0      # Harris (1996, 2010 edition): 7.1 kpc
M13_PM = (-3.149, -2.574)                                              # Vasiliev & Baumgardt (2021), mas/yr
LMC_PM = (1.85, 0.30)                                                  # bulk LMC motion in this field (measured below)
EPOCH_ROMAN = 2026.85


_PM_MKS = np.array([2.30, 2.75, 3.00, 3.24, 3.45, 3.70, 3.90, 4.20, 4.60])     # F5V F8V G0V G2V G5V G8V K0V K2V K5V
_PM_R = np.array([1.47, 1.22, 1.10, 1.01, 0.96, 0.90, 0.83, 0.76, 0.69])


def r_from_mks(mks):
    """Main-sequence radius (Rsun) from absolute Ks (Vega): Mann et al. (2015) for M_Ks >= 4.6, the Pecaut & Mamajek
    dwarf sequence for brighter stars (clamped at F5V), clamped at M_Ks = 9.8 (0.11 Rsun)."""
    mks = np.asarray(mks, "f8")
    m = np.clip(mks, None, 9.8)
    mann = 1.9515 - 0.3520 * m + 0.01680 * m * m
    return np.where(mks >= 4.6, mann, np.interp(mks, _PM_MKS, _PM_R))


def mass_from_r(r):
    """Rough main-sequence mass (Msun) from radius: M = R^1.25 below 1 Rsun, R^1.0 above (+-25 percent)."""
    r = np.asarray(r, "f8")
    return np.where(r < 1, r ** 1.25, r)


def tangent(ra, dec, ra0, dec0):
    c = np.cos(np.radians(dec0))
    return np.c_[(np.asarray(ra) - ra0) * c * 3600.0, (np.asarray(dec) - dec0) * 3600.0]


def gaia_at_epoch(g, epoch=EPOCH_ROMAN):
    """Gaia DR3 positions (epoch 2016.0) moved to the Roman epoch with the Gaia proper motions."""
    dt = epoch - 2016.0
    pmra = np.nan_to_num(g.pmra.values); pmdec = np.nan_to_num(g.pmdec.values)
    ra = g.ra.values + pmra * dt / 3.6e6 / np.cos(np.radians(g.dec.values))
    dec = g.dec.values + pmdec * dt / 3.6e6
    return ra, dec


def match(ra1, dec1, ra2, dec2, ra0, dec0, rad):
    """Nearest neighbour of each (ra1, dec1) in list 2 within rad arcsec. Returns index (-1 if none), sep."""
    t = cKDTree(tangent(ra2, dec2, ra0, dec0))
    d, j = t.query(tangent(ra1, dec1, ra0, dec0), distance_upper_bound=rad)
    j = np.where(np.isfinite(d), j, -1)
    return j, d


def selfcheck_separation():
    """Unit check of the tangent-plane separation on a known pair: 1 arcsec in Dec and 1 arcsec in RA."""
    a = tangent([250.0, 250.0 + 1 / 3600 / np.cos(np.radians(36.0))], [36.0 + 1 / 3600, 36.0], 250.0, 36.0)
    assert abs(np.hypot(*a[0]) - 1) < 1e-3 and abs(np.hypot(*a[1]) - 1) < 1e-3, a


def fit_poly(x, y, deg=2, nsig=3.0):
    ok = np.isfinite(x) & np.isfinite(y)
    for it in range(4):
        c = np.polyfit(x[ok], y[ok], deg)
        res = y - np.polyval(c, x)
        s = 1.4826 * np.nanmedian(np.abs(res[ok] - np.nanmedian(res[ok])))
        ok = np.isfinite(x) & np.isfinite(y) & (np.abs(res) < nsig * s)
    return c, s, ok


def ridge(mag, col, m0, m1, step=0.25):
    """Running median colour and robust scatter versus magnitude."""
    ms = np.arange(m0, m1, step); med = np.full(len(ms), np.nan); sc = np.full(len(ms), np.nan)
    for i, m in enumerate(ms):
        q = col[(mag >= m) & (mag < m + step)]
        q = q[np.isfinite(q)]
        if len(q) >= 30:
            med[i] = np.median(q); sc[i] = 1.4826 * np.median(np.abs(q - med[i]))
    ok = np.isfinite(med)
    return ms[ok] + step / 2, med[ok], sc[ok]


# ----------------------------------------------------------------------------------------------- M13
def build_m13():
    selfcheck_separation()
    L = DATASETS["m13"]["lcdir"]
    C = os.path.join(ROOT, "work", "m13", "colors")
    def cat(v, f):
        d = pd.read_parquet(os.path.join(C, f"{v}_{f}.parquet"), columns=["ra", "dec", "psf_flux", "is_extended"])
        d = d[np.isfinite(d.psf_flux) & (d.psf_flux > 0)]
        return d.ra.values, d.dec.values, ab_mag(d.psf_flux.values), d.is_extended.values
    bands = {0: {"f087": "v01001001002001", "f146": "v01001001003001", "f158": "v01001001014001", "f213": "v01001001001001"},
             1: {"f062": "v02001001002001", "f087": "v02001001016001", "f106": "v02001001003001", "f129": "v02001001004001",
                 "f146": "v02001001007001", "f184": "v02001001006001", "f213": "v02001001001001"}}
    cats = {(d, f): cat(v, f) for d in bands for f, v in bands[d].items()}
    g = pd.concat([pd.read_csv(os.path.join(EXT, f"gaia_m13{x}.csv")) for x in "ab"]).drop_duplicates("source_id").reset_index(drop=True)
    gra, gdec = gaia_at_epoch(g)
    rows = []
    for date in (0, 1):
        for det in DETS:
            ref = pd.read_parquet(os.path.join(L, f"{det}_d{date}_ref.parquet"),
                                  columns=["sid", "ra", "dec", "x_psf", "y_psf", "psf_flux", "is_extended", "nn_distance", "sharpness"])
            ref["det"] = det; ref["date"] = date; rows.append(ref)
    T = pd.concat(rows, ignore_index=True)
    T["m146_ref"] = ab_mag(T.psf_flux.values)
    T["r_arcmin"] = np.hypot(*tangent(T.ra, T.dec, M13_RA, M13_DEC).T) / 60.0
    # Roman colours: prefer the catalogue of the same date; fall back to the other date
    for f in ("f062", "f087", "f106", "f129", "f146", "f158", "f184", "f213"):
        T["m_" + f] = np.nan
        for dsel in (0, 1):
            for dcat in (dsel, 1 - dsel):
                if (dcat, f) not in cats: continue
                ra, dec, m, ext = cats[(dcat, f)]
                sel = np.flatnonzero((T.date.values == dsel) & ~np.isfinite(T["m_" + f].values))
                j, d = match(T.ra.values[sel], T.dec.values[sel], ra, dec, M13_RA, M13_DEC, 0.10)
                ok = j >= 0
                T.loc[sel[ok], "m_" + f] = m[j[ok]]
    j, d = match(T.ra.values, T.dec.values, gra, gdec, M13_RA, M13_DEC, 0.25)
    ok = j >= 0
    for c in ("source_id", "parallax", "parallax_error", "pmra", "pmra_error", "pmdec", "pmdec_error", "ruwe", "phot_g_mean_mag", "bp_rp",
              "teff_gspphot", "radius_gspphot", "radius_gspphot_lower", "radius_gspphot_upper", "distance_gspphot", "phot_variable_flag"):
        T[c] = pd.Series(np.where(ok, g[c].values[np.clip(j, 0, None)], np.nan if g[c].dtype.kind == "f" else None), dtype=g[c].dtype if g[c].dtype.kind == "f" else object)
    T["source_id"] = np.where(ok, g.source_id.values[np.clip(j, 0, None)], 0).astype("i8")
    T["gaia_sep"] = np.where(ok, d, np.nan)
    # membership: Gaia proper motion relative to the cluster, in units of its error (0.3 mas/yr floor for the
    # internal dispersion and systematics); parallax consistent with 0.14 mas
    spm = np.hypot(np.hypot(T.pmra_error, 0.3), np.hypot(T.pmdec_error, 0.3)) / np.sqrt(2)
    T["dpm"] = np.hypot(T.pmra - M13_PM[0], T.pmdec - M13_PM[1])
    T["dpm_sig"] = T.dpm / spm
    T["plx_sig"] = (T.parallax - 0.141) / T.parallax_error
    col = (T.m_f087 - T.m_f146).values
    T["col"] = col
    mag = T.m146_ref.values
    inner = (T.r_arcmin.values > 1.5) & (T.r_arcmin.values < 8.0)
    rm, rc, rs = ridge(mag[inner], col[inner], 15.5, 24.0)
    T["ridge_col"] = np.interp(mag, rm, rc); T["ridge_sig"] = np.interp(mag, rm, np.maximum(rs, 0.05))
    dcol = (col - T.ridge_col.values) / T.ridge_sig.values
    T["dcol_sig"] = dcol
    pm_known = np.isfinite(T.dpm_sig.values)
    pm_member = pm_known & (T.dpm_sig.values < 3.0) & (np.abs(T.plx_sig.values) < 3.5)
    pm_nonmember = pm_known & ((T.dpm_sig.values > 5.0) | (T.plx_sig.values > 5.0)) & (T.dpm.values > 1.5)
    on_ridge = np.abs(dcol) < 3.0
    star = ~T.is_extended.values.astype(bool)
    TO = 18.6          # F146 AB of the main-sequence turn-off region in these catalogues (bluest point of the ridge is at ~18.3)
    pop = np.full(len(T), "other", dtype=object)
    in_cl = T.r_arcmin.values < 14.0
    memb = in_cl & on_ridge & ~pm_nonmember
    pop[memb & (mag >= TO)] = "m13_ms"
    pop[memb & (mag < TO)] = "m13_evolved"
    # field stars: Gaia non-members anywhere, or point sources off the ridge / outside 14 arcmin without Gaia astrometry
    pop[pm_nonmember & star] = "field_gaia"
    pop[(pop == "other") & star & np.isfinite(col) & (~in_cl | (np.abs(dcol) > 4.0)) & ~pm_member] = "field_colour"
    pop[(pop == "other") & in_cl & ~np.isfinite(col) & ~pm_nonmember] = "m13_nocolour"
    T["pop"] = pop
    # ---- radius calibration: field dwarfs with good Gaia parallaxes and GSP-Phot radii, unsaturated in Roman
    Mabs = T.m_f146.values - 5 * np.log10(1000.0 / T.parallax.values) + 5
    cal = (pm_nonmember & (T.parallax.values / T.parallax_error.values > 10) & np.isfinite(T.radius_gspphot.values) & (T.m_f146.values > 15.8)
           & np.isfinite(col) & (T.ruwe.values < 1.4) & star)
    cal &= ~T.duplicated("source_id").values
    y = np.log10(T.radius_gspphot.values) + 0.2 * Mabs
    c_sbc, s_sbc, ok1 = fit_poly(col[cal], y[cal], 2)
    c_ms, s_ms, ok2 = fit_poly(col[cal], np.log10(T.radius_gspphot.values[cal]), 2)
    crange = (np.nanpercentile(col[cal], 2), np.nanpercentile(col[cal], 98))
    summ = [f"M13 radius calibration: {int(cal.sum())} Gaia field stars (parallax S/N > 10, GSP-Phot radius, F146 > 15.8, RUWE < 1.4)",
            f"  colour = F087 - F146 (AB), calibrated range {crange[0]:.2f} to {crange[1]:.2f}",
            f"  SBC: log R + 0.2 M_F146 = {c_sbc[0]:.4f} c^2 + {c_sbc[1]:.4f} c + {c_sbc[2]:.4f}; robust scatter {s_sbc:.3f} dex",
            f"  MS : log R = {c_ms[0]:.4f} c^2 + {c_ms[1]:.4f} c + {c_ms[2]:.4f}; robust scatter {s_ms:.3f} dex"]
    summ.append("  (the SBC / MS fits above are printed for the record only; radii below use R(M_Ks))")
    ks = T.m_f213.values - 1.83
    R = np.full(len(T), np.nan); eR = np.full(len(T), np.nan); meth = np.full(len(T), "", dtype=object)
    cl = np.isin(pop, ["m13_ms", "m13_evolved"])
    mks_cl = ks - M13_DM
    # ridge of M_Ks versus F146 for members without a usable F213 measurement
    okk = cl & np.isfinite(mks_cl) & (T.r_arcmin.values > 1.5)
    km, kc, ksd = ridge(mag[okk], mks_cl[okk], 18.5, 24.5)
    mks_use = np.where(np.isfinite(mks_cl) & (np.abs(mks_cl - np.interp(mag, km, kc)) < 0.6), mks_cl, np.interp(mag, km, kc))
    R[cl] = r_from_mks(mks_use[cl]); meth[cl] = "mks_cluster"; eR[cl] = 0.15
    R[cl & (mag < TO)] = np.nan                                  # evolved stars: no main-sequence radius
    fld = np.isin(pop, ["field_gaia", "field_colour"])
    poe = T.parallax.values / T.parallax_error.values
    mks_plx = ks - 5 * np.log10(1000.0 / np.where(T.parallax.values > 0, T.parallax.values, np.nan)) + 5
    fp = fld & (poe > 5) & np.isfinite(mks_plx)
    R[fp] = r_from_mks(mks_plx[fp]); meth[fp] = "mks_parallax"; eR[fp] = np.hypot(0.10, 0.46 * 2.0 / poe[fp])
    # colour-only field dwarfs: dwarf sequence in Gaia BP-RP (Pecaut & Mamajek), else Roman colour mapped through the
    # field stars with parallaxes (median M_Ks in bins of F087-F146)
    bprp_t = np.array([0.59, 0.78, 0.82, 0.98, 1.21, 1.48, 1.84, 2.09, 2.39, 2.74, 3.02, 3.30])
    r_t = np.array([1.47, 1.10, 1.01, 0.83, 0.74, 0.69, 0.59, 0.50, 0.42, 0.33, 0.25, 0.19])
    fc = fld & ~fp & np.isfinite(T.bp_rp.values)
    R[fc] = np.interp(T.bp_rp.values[fc], bprp_t, r_t); meth[fc] = "ms_bprp"; eR[fc] = 0.25
    calc = fp & np.isfinite(col) & (R < 1.6)
    if calc.sum() > 30:
        cbin = np.arange(-0.3, 1.4, 0.15); cm_, rm_ = [], []
        for c0 in cbin:
            q = R[calc & (col >= c0) & (col < c0 + 0.15)]
            if len(q) >= 5: cm_.append(c0 + 0.075); rm_.append(np.median(q))
        summ.append("  field dwarfs with parallax: median R(M_Ks) versus F087-F146: " + ", ".join(f"{a:+.2f}:{b:.2f}" for a, b in zip(cm_, rm_)))
        fr = fld & ~fp & ~fc & np.isfinite(col)
        R[fr] = np.interp(col[fr], cm_, rm_); meth[fr] = "ms_romancolour"; eR[fr] = 0.3
    T["rstar"] = R; T["rstar_ferr"] = eR; T["r_method"] = meth; T["mks"] = np.where(cl, mks_use, mks_plx)
    T["mstar"] = mass_from_r(R)
    T["rho_sun"] = T.mstar / np.clip(R, 0.05, None) ** 3
    os.makedirs(OUT, exist_ok=True)
    T.drop(columns=["psf_flux"]).to_parquet(os.path.join(OUT, "m13.parquet"))
    summ.append("population counts (light-curve stars; a star appears once per date/detector it falls on):")
    summ.append(T.groupby(["date", "pop"]).size().unstack(0).fillna(0).astype(int).to_string())
    ms = T[T["pop"] == "m13_ms"]
    summ.append("M13 main sequence: median radius (Rsun) and Jupiter-transit depth by F146 magnitude")
    for m0 in np.arange(18.5, 24.0, 0.5):
        q = ms[(ms.m146_ref >= m0) & (ms.m146_ref < m0 + 0.5)]
        if len(q) < 10: continue
        rr = q.rstar.median()
        summ.append(f"  F146 {m0:.1f}-{m0 + 0.5:.1f}: N={len(q):6d} (date0 {int((q.date == 0).sum())}, date1 {int((q.date == 1).sum())})  colour {q.col.median():+.2f}  "
                    f"R = {rr:.2f} Rsun  depth(1 RJ) = {100 * (1 / RSUN_RJ / rr) ** 2:.2f}%  M_Ks {q.mks.median():.2f}")
    open(os.path.join(OUT, "m13_summary.txt"), "w").write("\n".join(summ) + "\n")
    print("\n".join(summ))
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.6))
    ax[0].plot(col[cal], y[cal], ".", ms=2, color="0.4"); xx = np.linspace(*crange, 50)
    ax[0].plot(xx, np.polyval(c_sbc, xx), "r-"); ax[0].set_xlabel("F087 - F146 (AB)"); ax[0].set_ylabel("log R(Gaia) + 0.2 M_F146")
    ax[0].set_title(f"surface-brightness-colour calibration (scatter {s_sbc:.3f} dex)")
    q = T[(T.r_arcmin < 8) & (T.r_arcmin > 1.5) & (T.date == 1)]
    ax[1].plot(q.col, q.m146_ref, ",", color="0.6"); ax[1].plot(rc, rm, "r-"); ax[1].set_ylim(24, 15); ax[1].set_xlim(-0.8, 1.5)
    ax[1].set_xlabel("F087 - F146"); ax[1].set_ylabel("F146 (AB)"); ax[1].set_title("M13, 1.5-8 arcmin, with ridge")
    ax[2].plot(ms.m146_ref, ms.rstar, ",", color="0.5"); ax[2].set_ylim(0, 2); ax[2].set_xlim(18, 24.5); ax[2].set_xlabel("F146 (AB)"); ax[2].set_ylabel("R (Rsun), M13 main sequence")
    plt.tight_layout(); plt.savefig(os.path.join(OUT, "m13_targets.png"), dpi=110)


BPRP_T = np.array([0.59, 0.78, 0.82, 0.98, 1.21, 1.48, 1.84, 2.09, 2.39, 2.74, 3.02, 3.30])       # Pecaut & Mamajek dwarfs
R_T = np.array([1.47, 1.10, 1.01, 0.83, 0.74, 0.69, 0.59, 0.50, 0.42, 0.33, 0.25, 0.19])
GCOLS = ("parallax", "parallax_error", "pmra", "pmra_error", "pmdec", "pmdec_error", "ruwe", "phot_g_mean_mag", "bp_rp",
         "teff_gspphot", "radius_gspphot", "distance_gspphot")


def attach_gaia(T, g, ra0, dec0, rad=0.25):
    gra, gdec = gaia_at_epoch(g)
    j, d = match(T.ra.values, T.dec.values, gra, gdec, ra0, dec0, rad)
    ok = j >= 0
    for c in GCOLS:
        T[c] = np.where(ok, g[c].values[np.clip(j, 0, None)], np.nan)
    T["source_id"] = np.where(ok, g.source_id.values[np.clip(j, 0, None)], 0).astype("i8")
    T["phot_variable_flag"] = np.where(ok, g.phot_variable_flag.values[np.clip(j, 0, None)], "")
    T["gaia_sep"] = np.where(ok, d, np.nan)
    return T


# ----------------------------------------------------------------------------------------------- LMC
def build_lmc():
    selfcheck_separation()
    L = DATASETS["lmc"]["lcdir"]
    RA0, DEC0, DM = 80.5, -69.5, 18.48                      # LMC distance modulus (Pietrzynski et al. 2019)
    col = pd.read_parquet(os.path.join(ROOT, "work", "lmcvar", "colors.parquet"),
                          columns=["det", "sid", "m_f062", "m_f087", "m_f146", "m_f158", "m_f184", "m_f213"])
    g = pd.read_csv(os.path.join(EXT, "gaia_lmc.csv"))
    ext = pd.read_parquet(os.path.join(ROOT, "work", "lmcvar", "ext", "ext_all.parquet"))
    ecl = ext[ext.vtype.astype(str).str.lower().str.startswith("ecl") & ext.cat.astype(str).str.startswith("OGLE")].reset_index(drop=True)
    rows = []
    for det in DETS:
        r1 = pd.read_parquet(os.path.join(L, f"{det}_d1_ref.parquet"), columns=["sid", "ra", "dec", "x_psf", "y_psf", "psf_flux", "is_extended", "nn_distance"])
        r1["det"] = det; r1["date"] = 1
        r1 = r1.merge(col[col.det == det].drop(columns="det"), on="sid", how="left")
        r0 = pd.read_parquet(os.path.join(L, f"{det}_d0_ref.parquet"), columns=["sid", "ra", "dec", "x_psf", "y_psf", "psf_flux", "is_extended", "nn_distance"])
        r0["det"] = det; r0["date"] = 0
        j, d = match(r0.ra.values, r0.dec.values, r1.ra.values, r1.dec.values, RA0, DEC0, 0.10)
        for c in ("m_f062", "m_f087", "m_f146", "m_f158", "m_f184", "m_f213"):
            r0[c] = np.where(j >= 0, r1[c].values[np.clip(j, 0, None)], np.nan)
        r0["sid_d1"] = np.where(j >= 0, r1.sid.values[np.clip(j, 0, None)], -1); r1["sid_d1"] = r1.sid
        rows += [r0, r1]
    T = pd.concat(rows, ignore_index=True)
    T["m146_ref"] = ab_mag(T.psf_flux.values)
    T = attach_gaia(T, g, RA0, DEC0)
    j, d = match(T.ra.values, T.dec.values, ecl.ra.values, ecl.dec.values, RA0, DEC0, 0.5)
    T["ogle_ecl"] = np.where(j >= 0, ecl.name.values[np.clip(j, 0, None)], "")
    T["ogle_period"] = np.where(j >= 0, ecl.period.values[np.clip(j, 0, None)], np.nan)
    # bulk LMC motion in this field from Gaia stars with small errors
    gq = g[(g.phot_g_mean_mag < 18.5) & (g.pmra_error < 0.2) & (g.parallax < 0.3)]
    pm0 = (gq.pmra.median(), gq.pmdec.median())
    disp = 1.4826 * np.median(np.hypot(gq.pmra - pm0[0], gq.pmdec - pm0[1])) / 1.177
    summ = [f"LMC bulk proper motion in the field (Gaia G < 18.5): pmra {pm0[0]:.2f}, pmdec {pm0[1]:.2f} mas/yr; 1-D robust dispersion {disp:.2f} mas/yr"]
    spm = np.hypot(np.hypot(T.pmra_error, 0.35), np.hypot(T.pmdec_error, 0.35)) / np.sqrt(2)
    T["dpm"] = np.hypot(T.pmra - pm0[0], T.pmdec - pm0[1]); T["dpm_sig"] = T.dpm / spm
    poe = (T.parallax / T.parallax_error).values
    star = ~T.is_extended.values.astype(bool)
    # Foreground dwarfs.  Gaia astrometry alone is not usable here: stars selected by proper motion (> 5 sigma and
    # > 3 mas/yr from the LMC, RUWE < 1.4) or by parallax S/N > 5 have the same F062-F146 colour distribution as LMC
    # members of the same magnitude (median +0.38 against +0.40, blue main-sequence stars included), i.e. they are
    # mostly LMC stars with spurious astrometry in the crowded field.  The colour is therefore required as well:
    #   fg_gaia   : proper motion > 5 sigma and > 3 mas/yr from the LMC, RUWE < 1.4, and F062-F146 > 0.9
    #               (redder than the LMC giant branch), or proper motion > 15 mas/yr and > 8 sigma with F062-F146 > 0.2
    #   fg_colour : F146 >= 19.5, F062-F146 > 1.2 and F087-F146 > 0.45, not a Gaia source moving with the LMC
    # F/G/early-K foreground dwarfs cannot be separated from LMC stars and are not in the sample.
    c62 = (T.m_f062 - T.m_f146).values; c87 = (T.m_f087 - T.m_f146).values
    mag = T.m146_ref.values
    fg_gaia = star & (T.ruwe.values < 1.4) & (((T.dpm_sig.values > 5) & (T.dpm.values > 3.0) & (c62 > 0.9)) |
                                             ((T.dpm_sig.values > 8) & (T.dpm.values > 15.0) & (c62 > 0.2)))
    fg_col = star & ~fg_gaia & (mag >= 19.5) & (c62 > 1.2) & (c87 > 0.45) & np.isfinite(c62) & np.isfinite(c87) & ~((T.dpm_sig.values < 3) & np.isfinite(T.dpm_sig.values) & (T.parallax_error.values < 0.3))
    pop = np.full(len(T), "lmc_or_unknown", dtype=object)
    pop[fg_gaia] = "fg_gaia"; pop[fg_col] = "fg_colour"
    T["pop"] = pop
    ks = np.where(np.isfinite(T.m_f213.values), T.m_f213.values - 1.83, T.m_f184.values - 1.68)
    mks_plx = ks - 5 * np.log10(1000.0 / np.where(T.parallax.values > 0, T.parallax.values, np.nan)) + 5
    R = np.full(len(T), np.nan); eR = np.full(len(T), np.nan); meth = np.full(len(T), "", dtype=object)
    fg = fg_gaia | fg_col
    # dwarf radius from the Roman colour F062 - F146 (AB): sequence built from the Pecaut & Mamajek dwarf colours
    # (V-J, V-H, B-V) with r = V - 0.42 (B-V) + 0.11 (redder for M dwarfs) and F146(AB) = (J + H)/2 + 1.15:
    # G2V 0.0, K0V 0.25, K5V 0.9, M0V 1.5, M2V 1.95, M4V 2.7, M5V 3.35.  Approximate: +-30 percent adopted.
    C62_T = np.array([-0.25, 0.0, 0.25, 0.9, 1.5, 1.95, 2.7, 3.35]); RC_T = np.array([1.3, 1.0, 0.83, 0.70, 0.59, 0.44, 0.27, 0.20])
    r_col = np.interp(c62, C62_T, RC_T)
    fp = fg & (poe > 5) & np.isfinite(mks_plx)
    r_plx = r_from_mks(mks_plx)
    okp = fp & (~np.isfinite(r_col) | ((r_plx > r_col / 1.6) & (r_plx < r_col * 1.6)))       # parallax radius consistent with the colour
    R[okp] = r_plx[okp]; meth[okp] = "mks_parallax"; eR[okp] = np.hypot(0.10, 0.46 * 2.0 / poe[okp])
    fr = fg & ~okp & np.isfinite(c62)
    R[fr] = r_col[fr]; meth[fr] = "ms_romancolour"; eR[fr] = 0.3
    fb = fg & ~okp & ~fr & np.isfinite(T.bp_rp.values)
    R[fb] = np.interp(T.bp_rp.values[fb], BPRP_T, R_T); meth[fb] = "ms_bprp"; eR[fb] = 0.25
    summ.append(f"foreground: Gaia proper-motion selected {int(fg_gaia.sum())} rows, colour selected {int(fg_col.sum())} rows; parallax S/N > 5: {int(fp.sum())}, "
                f"of which consistent with the colour sequence {int(okp.sum())}")
    T["rstar"] = R; T["rstar_ferr"] = eR; T["r_method"] = meth; T["mks"] = mks_plx
    T["mstar"] = mass_from_r(R); T["rho_sun"] = T.mstar / np.clip(R, 0.05, None) ** 3
    T["col"] = c62
    rng = np.random.default_rng(11)
    T["sample"] = rng.random(len(T)) < 0.01
    T["search"] = fg | (T.ogle_ecl.values != "") | T["sample"].values
    os.makedirs(OUT, exist_ok=True)
    T.drop(columns=["psf_flux"]).to_parquet(os.path.join(OUT, "lmc.parquet"))
    summ.append("light-curve stars per date: " + T.groupby(["date", "pop"]).size().unstack(0).to_string().replace("\n", "; "))
    summ.append(f"searched rows (foreground + OGLE eclipsing binaries + 1 percent random sample): {int(T.search.sum())}; OGLE ECL rows {int((T.ogle_ecl != '').sum())}")
    for nm in ("fg_gaia", "fg_colour"):
        q = T[(T["pop"] == nm) & (T.date == 1) & (T.m146_ref >= 18)]
        summ.append(f"{nm} (date 1, F146 >= 18): N = {len(q)}; F146 quartiles {np.round(q.m146_ref.quantile([.25, .5, .75]).values, 2)}; "
                    f"R quartiles {np.round(q.rstar.quantile([.25, .5, .75]).values, 2)}; methods {q.r_method.value_counts().to_dict()}")
    # ---- LMC main sequence: is a Jupiter-size transit detectable?
    prec = pd.read_csv(os.path.join(ROOT, "work", "lmc", "results", "precision_vs_mag.csv"))
    prec = prec[prec.date == "B"].set_index("mag_lo")
    lm = T[(T.date == 1) & (T["pop"] == "lmc_or_unknown") & star]
    summ.append("LMC members (date 1): R(M_Ks) at DM 18.48 for the blue (main-sequence) half of each magnitude bin, Jupiter depth, per-exposure")
    summ.append("scatter (work/lmc/results/precision_vs_mag.csv, date B) and white-noise S/N of one 2.5 h transit (77 exposures):")
    for m0 in np.arange(18.0, 23.5, 0.5):
        q = lm[(lm.m146_ref >= m0) & (lm.m146_ref < m0 + 0.5)]
        ksq = np.where(np.isfinite(q.m_f213), q.m_f213 - 1.83, q.m_f184 - 1.68) - DM
        cq = (q.m_f062 - q.m_f146).values
        blue = cq < np.nanmedian(cq)
        for lab, mk in (("blue half", blue), ("red half", ~blue)):
            mk = mk & np.isfinite(ksq)
            if mk.sum() < 50: continue
            mks = np.nanmedian(ksq[mk])
            # main-sequence relation only valid for dwarfs; brighter than M_Ks 2.3 use R from L ~ surface brightness scaling: R ~ 1.47 * 10^(-0.2 (M_Ks - 2.3))
            Rr = float(r_from_mks(mks)) if mks >= 2.3 else 1.47 * 10 ** (-0.2 * (mks - 2.3))
            dep = (1 / RSUN_RJ / Rr) ** 2
            sg = prec.sigma_med.get(m0, np.nan)
            summ.append(f"  F146 {m0:.1f}-{m0 + 0.5:.1f} {lab}: N={int(mk.sum()):6d}  F062-F146 {np.nanmedian(cq[mk]):+.2f}  M_Ks {mks:+.2f}  R ~ {Rr:5.2f} Rsun  "
                        f"depth(1 RJ) {100 * dep:.3f}%  sigma {100 * sg:.2f}%  S/N(1 RJ) {dep / sg * np.sqrt(77):.1f}  S/N(1.7 RJ) {2.89 * dep / sg * np.sqrt(77):.1f}")
    open(os.path.join(OUT, "lmc_summary.txt"), "w").write("\n".join(summ) + "\n")
    print("\n".join(summ))


# ----------------------------------------------------------------------------------------------- 1092
def build_s1092():
    selfcheck_separation()
    L = DATASETS["s1092"]["lcdir"]
    RA0, DEC0 = 137.854, -70.4166
    g = pd.read_csv(os.path.join(EXT, "gaia_s1092.csv"))
    rows = []
    for det in DETS:
        r = pd.read_parquet(os.path.join(L, f"{det}_d0_ref.parquet"), columns=["sid", "ra", "dec", "x_psf", "y_psf", "psf_flux", "is_extended", "nn_distance", "sharpness"])
        r["det"] = det; r["date"] = 0; rows.append(r)
    T = pd.concat(rows, ignore_index=True)
    T["m184_ref"] = ab_mag(T.psf_flux.values)
    T = attach_gaia(T, g, RA0, DEC0)
    poe = (T.parallax / T.parallax_error).values
    star = ~T.is_extended.values.astype(bool)
    ks = T.m184_ref.values - 1.68
    mks = ks - 5 * np.log10(1000.0 / np.where(T.parallax.values > 0, T.parallax.values, np.nan)) + 5
    R = np.full(len(T), np.nan); eR = np.full(len(T), np.nan); meth = np.full(len(T), "", dtype=object)
    fp = star & (poe > 5) & np.isfinite(mks)
    R[fp] = r_from_mks(mks[fp]); meth[fp] = "mks_parallax"; eR[fp] = np.hypot(0.10, 0.46 * 2.0 / poe[fp])
    # giants / subgiants: more than 1.5 mag brighter in Ks than the dwarf sequence allows for the Gaia colour
    r_col = np.interp(T.bp_rp.values, BPRP_T, R_T)
    evolved = fp & np.isfinite(T.bp_rp.values) & (R > 1.6 * r_col) & (mks < 2.5)
    fb = star & ~fp & np.isfinite(T.bp_rp.values)
    R[fb] = r_col[fb]; meth[fb] = "ms_bprp"; eR[fb] = 0.25
    # no Gaia colour: G - F184 if G exists, else unknown
    gk = (T.phot_g_mean_mag - T.m184_ref).values
    calc = fp & np.isfinite(gk) & (R < 1.6)
    cm_, rm_ = [], []
    for c0 in np.arange(-0.5, 4.0, 0.25):
        q = R[calc & (gk >= c0) & (gk < c0 + 0.25)]
        if len(q) >= 8: cm_.append(c0 + 0.125); rm_.append(np.median(q))
    fgk = star & ~fp & ~fb & np.isfinite(gk)
    R[fgk] = np.interp(gk[fgk], cm_, rm_); meth[fgk] = "ms_g_f184"; eR[fgk] = 0.3
    pop = np.where(star, "field", "extended").astype(object)
    pop[evolved] = "field_evolved"
    T["pop"] = pop
    T["rstar"] = R; T["rstar_ferr"] = eR; T["r_method"] = meth; T["mks"] = mks
    T["mstar"] = mass_from_r(R); T["rho_sun"] = T.mstar / np.clip(R, 0.05, None) ** 3
    T["search"] = True
    os.makedirs(OUT, exist_ok=True)
    T.drop(columns=["psf_flux"]).to_parquet(os.path.join(OUT, "s1092.parquet"))
    summ = [f"1092 stare: {len(T)} reference sources on 18 detectors; point-like {int(star.sum())}; with Gaia match {int((T.source_id > 0).sum())}; "
            f"parallax S/N > 5: {int(fp.sum())}; evolved (flagged) {int(evolved.sum())}",
            "G - F184 versus R(M_Ks) of dwarfs with parallax: " + ", ".join(f"{a:+.2f}:{b:.2f}" for a, b in zip(cm_, rm_)),
            "radius method counts: " + str(pd.Series(meth).value_counts().to_dict())]
    for m0 in np.arange(16, 23.5, 1.0):
        q = T[star & (T.m184_ref >= m0) & (T.m184_ref < m0 + 1)]
        summ.append(f"  F184 {m0:.0f}-{m0 + 1:.0f}: N={len(q):6d}  with radius {int(q.rstar.notna().sum()):6d}  median R {q.rstar.median():.2f}  Gaia {int((q.source_id > 0).sum())}")
    open(os.path.join(OUT, "s1092_summary.txt"), "w").write("\n".join(summ) + "\n")
    print("\n".join(summ))


if __name__ == "__main__":
    which = sys.argv[1]
    {"m13": build_m13, "lmc": build_lmc, "s1092": build_s1092}[which]()
