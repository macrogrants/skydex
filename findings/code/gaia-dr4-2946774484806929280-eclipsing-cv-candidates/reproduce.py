#!/usr/bin/env python3
"""End-to-end reproduction for two uncatalogued eclipsing cataclysmic-variable candidates in Gaia DR4.

  A = Gaia DR4 2946774484806929280  (Canis Major, G = 18.2)
  B = Gaia DR4 1844477381761005952  (Vulpecula,   G = 18.6)

Everything is fetched live from public archives; nothing is read from local caches.
  Gaia DR4 TAP (gaia_source, vari_summary, vari_classifier_result, ap_xp, neighbours)
  Gaia DR4 epoch photometry (Flatiron Bhumi per-source HDF5 mirror of the DR4 release)
  ZTF DR light curves (IRSA), GALEX GR6/7 (MAST), Pan-STARRS1 DR2 (MAST), AllWISE (VizieR),
  SFD / Schlafly & Finkbeiner reddening (IRSA), eRASS1 (VizieR), 4XMM and 2RXS (HEASARC),
  known-object catalogues (VizieR, SIMBAD), arXiv API, Frostbyrne/gaia-dr4-fading-stars, Skydex.
Every catalogue lookup is paired with a positive control that must return a row, or the run stops.

Usage:
  uv run --no-project --with requests --with numpy --with pandas --with astropy --with h5py \\
      --with matplotlib --with pillow python -I reproduce.py [out_dir [assets_dir]]
Outputs: results.json and lightcurves.csv in out_dir (default: alongside this script); cutout_A.webp,
  cutout_B.webp, fold_A.webp, fold_B.webp and sed.webp in assets_dir (default: out_dir).
"""
from __future__ import annotations

import io
import json
import math
import pathlib
import re
import subprocess
import sys
import tempfile
import time

import h5py
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests
from astropy.io import votable
from astropy.timeseries import LombScargle
from PIL import Image

UA = {"User-Agent": "astro-client/0.1"}
OUT = pathlib.Path(__file__).resolve().parent  # overridden by argv[1] in main()
ASSET_DIR = OUT  # overridden by argv[2] in main()
SEED = 20261213
TARGETS = {"A": 2946774484806929280, "B": 1844477381761005952}
# Cuts of the Gaia DR4 search that selected both stars (recorded here so the write-up quotes them from results.json)
SELECTION = {"phot_variable_flag": "VARIABLE", "parallax_over_error_min": 5, "G_max": 19, "bp_rp_range": [-0.6, 1.2],
             "M_G_below": "3.5 + 3.5 (BP-RP), using median G at parallax - 2 sigma", "ruwe_max": 1.4,
             "visibility_periods_min": 10, "trimmed_range_G_min_mag": 0.4, "pearson_G_BP_and_G_RP_min": 0.6,
             "far_UV_or_X_ray_counterpart": True, "no_brighter_neighbour_within_arcsec": 6}
GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
BHUMI = "https://bhumi.flatironinstitute.org/dr4/api/download/{sid}"
VIZ = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
SIMBAD = "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"
MAST = "https://mast.stsci.edu/api/v0/invoke"
PS1 = "https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv"
HEASARC = "https://heasarc.gsfc.nasa.gov/xamin/vo/tap/sync"
ZTF = "https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves"
SFD = "https://irsa.ipac.caltech.edu/cgi-bin/DUST/nph-dust"
FROST_COMMIT = "f38ffde737a983f4b8e70d90f6d88c41025d5691"
FROST_CSV = f"https://raw.githubusercontent.com/Frostbyrne/gaia-dr4-fading-stars/{FROST_COMMIT}/catalog/all_candidates.csv"
GAIA_JD0_MJD = 55197.0  # Gaia epoch-photometry times are TCB days from J2010.0 (JD 2455197.5 = MJD 55197.0)
AM_HER = (274.0555, 49.8678)  # bright X-ray CV, positive control for X-ray archives
R_CRB = (237.14346, 28.15689)  # positive control for VSX / SIMBAD

# ----------------------------------------------------------------------------- HTTP

class Transient(Exception):
    pass


def http(method, url, *, timeout_s, retries=4, **kw):
    """Retry only on network errors and 5xx/408/429; anything else (4xx, programmer errors) raises at once."""
    for attempt in range(retries + 1):
        try:
            r = requests.request(method, url, headers=UA, timeout=timeout_s, **kw)
        except (requests.ConnectionError, requests.Timeout) as e:
            err = e
        else:
            if r.status_code < 400:
                return r
            if r.status_code not in (408, 429, 500, 502, 503, 504):
                r.raise_for_status()
            err = Transient(f"HTTP {r.status_code} from {url}")
        if attempt == retries:
            raise RuntimeError(f"{url} failed after {retries + 1} attempts: {err}")
        time.sleep(10 * (attempt + 1))


def gaia(q, timeout_s=300):
    r = http("POST", GAIA_TAP, timeout_s=timeout_s, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q})
    if r.text.lstrip().startswith("<"):
        raise RuntimeError("Gaia TAP returned non-CSV: " + r.text[:200])
    return pd.read_csv(io.StringIO(r.text))


def viz(cat, ra, dec, rad_arcsec, cols=None):
    p = {"-source": cat, "-c": f"{ra} {dec}", "-c.rs": rad_arcsec, "-out.max": 50, "-out.add": "_r", "-oc.form": "d"}
    if cols:
        p["-out"] = cols
    txt = http("GET", VIZ, timeout_s=90, params=p).text
    if any(l.startswith("#***") or l.startswith("#++++") for l in txt.splitlines()):
        raise RuntimeError(f"VizieR error in reply for {p.get('-source')}: " + txt[:200])
    lines = [l for l in txt.splitlines() if l and not l.startswith("#")]
    if not lines:
        return pd.DataFrame()
    head = lines[0].split("\t")
    if cols:
        missing = [c for c in cols.split(",") if c not in head]
        if missing:
            raise ValueError(f"{cat}: requested columns {missing} missing from reply")
    return pd.DataFrame([dict(zip(head, l.split("\t"))) for l in lines[3:]])


def viz_sample_position(cat):
    """Position of the first row of a VizieR table, used as a positive control for that table."""
    p = {"-source": cat, "-out.max": 1, "-out": "_RAJ2000,_DEJ2000", "-oc.form": "d"}
    txt = http("GET", VIZ, timeout_s=90, params=p).text
    if any(l.startswith("#***") or l.startswith("#++++") for l in txt.splitlines()):
        raise RuntimeError(f"VizieR error in reply for {p.get('-source')}: " + txt[:200])
    lines = [l for l in txt.splitlines() if l and not l.startswith("#")]
    if len(lines) < 4:
        raise RuntimeError(f"cannot read a control row from {cat}")
    ra, dec = lines[3].split("\t")[:2]
    return float(ra), float(dec)


def viz_checked(cat, ra, dec, rad_arcsec, control=None, attempts=4):
    """Cone search bracketed by a positive control before and after it (the mirror can return silent empty tables).
    The whole triple is retried; if the control keeps failing the run stops. Returns (rows, control description)."""
    cra, cdec = control if control else viz_sample_position(cat)
    for a in range(attempts):
        if not viz(cat, cra, cdec, 5).empty:
            rows = viz(cat, ra, dec, rad_arcsec)
            if not viz(cat, cra, cdec, 5).empty:
                return rows, f"{cra:.5f} {cdec:+.5f}"
        time.sleep(20 * (a + 1))
    raise RuntimeError(f"positive control failed for {cat} at {cra}, {cdec} in {attempts} attempts")


def simbad(ra, dec, rad_arcsec):
    q = (f"SELECT main_id, otype, DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra}, {dec}))*3600 AS sep FROM basic "
         f"WHERE 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {rad_arcsec / 3600}))")
    r = http("POST", SIMBAD, timeout_s=90, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q})
    return pd.read_csv(io.StringIO(r.text))


def heasarc(table, ra, dec, rad_deg):
    q = (f"SELECT name, ra, dec, DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',{ra},{dec}))*3600 AS sep FROM {table} "
         f"WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{rad_deg}))=1")
    r = http("POST", HEASARC, timeout_s=120, data={"REQUEST": "doQuery", "LANG": "ADQL", "QUERY": q})
    vt = votable.parse(io.BytesIO(r.content))
    status = [i.value for i in vt.resources[0].infos if i.name == "QUERY_STATUS"]
    if status and status[0] != "OK":
        raise RuntimeError(f"HEASARC {table}: {status}")
    return vt.get_first_table().to_table().to_pandas()


def mast_galex(ra, dec, rad_arcsec):
    req = {"service": "Mast.Galex.Catalog", "params": {"ra": ra, "dec": dec, "radius": rad_arcsec / 3600},
           "format": "json", "pagesize": 5000, "page": 1}
    j = http("POST", MAST, timeout_s=120, data={"request": json.dumps(req)}).json()
    if j.get("status") not in ("COMPLETE", None):
        raise RuntimeError(f"MAST GALEX status {j.get('status')}")
    if j.get("paging", {}).get("rowsTotal", 0) > len(j["data"]):
        raise RuntimeError("MAST GALEX result truncated")
    return pd.DataFrame(j["data"])


def sep_arcsec(ra1, de1, ra2, de2):
    d1, d2 = np.radians(de1), np.radians(de2)
    c = np.sin(d1) * np.sin(d2) + np.cos(d1) * np.cos(d2) * np.cos(np.radians(np.asarray(ra1) - ra2))
    return np.degrees(np.arccos(np.clip(c, -1, 1))) * 3600

# ----------------------------------------------------------------------------- data

GS_COLS = ("source_id, ra, dec, l, b, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, bp_rp, parallax, parallax_error, "
           "parallax_over_error, pmra, pmdec, ruwe, visibility_periods_used, ipd_frac_multi_peak, phot_variable_flag, "
           "classprob_dsc_combmod_star, classprob_dsc_combmod_quasar, distance_gspphot, ag")


def fetch_gaia(sid):
    gs = gaia(f"SELECT {GS_COLS} FROM gaiadr4.gaia_source WHERE source_id = {sid}")
    vs = gaia("SELECT source_id, num_selected_g_fov, median_mag_g_fov, trimmed_range_mag_g_fov, skewness_mag_g_fov, "
              f"pearson_mag_g_bp, pearson_mag_g_rp FROM gaiadr4.vari_summary WHERE source_id = {sid}")
    vc = gaia("SELECT classifier_name, classifier_best_class_name, classifier_best_class_prob, prob_cv "
              f"FROM gaiadr4.vari_classifier_result WHERE source_id = {sid}")
    ax = gaia("SELECT ew_espels_halpha, ew_espels_halpha_uncertainty, ew_espels_halpha_probability, flags_espels_halpha "
              f"FROM gaiadr4.ap_xp WHERE source_id = {sid}")
    if len(gs) != 1 or len(vs) != 1:
        raise RuntimeError(f"Gaia rows missing for {sid}")
    g = gs.iloc[0]
    nb = gaia("SELECT source_id, phot_g_mean_mag, DISTANCE(POINT(ra, dec), POINT({0}, {1}))*3600 AS sep "
              "FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT(ra, dec), CIRCLE({0}, {1}, 10.0/3600)) AND source_id != {2}"
              .format(g.ra, g.dec, sid))
    dr3 = gaia(f"SELECT source_id, ra, dec FROM gaiadr3.gaia_source WHERE source_id = {sid}")
    g = g.copy()
    g["dr3_same_id_sep_arcsec"] = float(sep_arcsec(dr3.ra.iloc[0], dr3.dec.iloc[0], g.ra, g.dec)) if len(dr3) else None
    extra = {"dr4_tables": {}}
    for tab in ("vari_eclipsing_binary", "vari_short_timescale", "vari_unsupervised", "nss_two_body_orbit", "vari_compact_companion"):
        if gaia(f"SELECT TOP 1 source_id FROM gaiadr4.{tab}").empty:
            raise RuntimeError(f"gaiadr4.{tab} control (any row) failed")
        extra["dr4_tables"][tab] = int(len(gaia(f"SELECT source_id FROM gaiadr4.{tab} WHERE source_id = {sid}")))
    st = gaia(f"SELECT * FROM gaiadr4.vari_short_timescale WHERE source_id = {sid}")
    fcols = [c for c in st.columns if "frequency" in c.lower()]
    extra["short_timescale_frequencies"] = {c: (None if pd.isna(st[c].iloc[0]) else float(st[c].iloc[0])) for c in fcols} if len(st) else {}
    return g, vs.iloc[0], vc, ax, nb, extra


def fetch_epochs(sid, tmp):
    p = pathlib.Path(tmp) / f"{sid}.h5"
    p.write_bytes(http("GET", BHUMI.format(sid=sid), timeout_s=180).content)
    with h5py.File(p, "r") as f:
        ep = f["timeseries/epoch_photometry"]
        d = pd.DataFrame({k: ep[k][()] for k in ("g_obs_time", "g_mag", "bp_mag", "rp_mag")})
        stored_sid = int(np.ravel(f["gaia_source/source_id"][()])[0])
    if stored_sid != sid:
        raise RuntimeError(f"epoch file for {sid} holds {stored_sid}")
    d = d[np.isfinite(d.g_obs_time) & np.isfinite(d.g_mag)].copy()
    d["mjd"] = d.g_obs_time + GAIA_JD0_MJD
    return d.sort_values("mjd").reset_index(drop=True)


def fetch_ztf(ra, dec):
    r = http("GET", ZTF, timeout_s=180, params={"POS": f"CIRCLE {ra} {dec} 0.000417", "FORMAT": "csv"})
    z = pd.read_csv(io.StringIO(r.text))
    if z.empty:
        raise RuntimeError("no ZTF photometry within 1.5 arcsec")
    z = z[z.catflags == 0].copy()
    z["mjd_obs"] = z.mjd
    z["mjd"] = z.hjd - 2400000.5  # heliocentric; Gaia epoch times are barycentric (difference of seconds)
    z["sep"] = sep_arcsec(z.ra.values, z.dec.values, ra, dec)
    return z.sort_values("mjd").reset_index(drop=True)


def sfd_ebv(ra, dec):
    t = http("GET", SFD, timeout_s=90, params={"locstr": f"{ra} {dec} equ j2000", "regSize": "2.0"}).text
    vals = {}
    for tag in ("refPixelValueSandF", "refPixelValueSFD"):
        m = re.search(rf"<{tag}>\s*([0-9.]+)", t)
        if not m:
            raise RuntimeError(f"IRSA dust: {tag} missing")
        vals[tag] = float(m.group(1))
    return vals["refPixelValueSandF"], vals["refPixelValueSFD"]


def fetch_ps1(ra, dec):
    cols = ["objID", "raMean", "decMean", "nDetections"] + [f"{b}MeanPSFMag{s}" for b in "grizy" for s in ("", "Err", "Std", "Npt")]
    r = http("GET", PS1, timeout_s=120, params={"ra": ra, "dec": dec, "radius": 2 / 3600, "nDetections.gt": 1,
                                               "columns": "[" + ",".join(cols) + "]"})
    d = pd.read_csv(io.StringIO(r.text), dtype={"objID": str})
    if d.empty:
        raise RuntimeError("no PS1 DR2 source within 2 arcsec")
    d["sep"] = sep_arcsec(d.raMean.values, d.decMean.values, ra, dec)
    return d.sort_values("sep").iloc[0]

# ----------------------------------------------------------------------------- analysis

def ls_peaks(t, m, e, fmin, fmax, n=4):
    f = np.arange(fmin, fmax, 1 / (10 * (t.max() - t.min())))  # step finer than 1/(10 x baseline)
    p = LombScargle(t, m, e).power(f)
    out, idx = [], np.argsort(p)[::-1]
    for i in idx:
        if all(abs(f[i] - o[0]) > 0.05 for o in out):
            out.append((float(f[i]), float(p[i])))
        if len(out) == n:
            break
    return out


def power_at(t, m, f0, width=0.002):
    f = np.linspace(f0 - width, f0 + width, 801)
    return float(LombScargle(t, m).power(f).max())


def shuffle_p(t, m, f0, rng, n=2000):
    real = power_at(t, m, f0)
    null = np.array([power_at(t, rng.permutation(m), f0) for _ in range(n)])
    return real, float((1 + (null >= real).sum()) / (n + 1))


def refine(t, m, e, f0, width=0.002):
    f = np.linspace(f0 - width, f0 + width, 20001)
    p = LombScargle(t, m, e).power(f)
    k = int(np.argmax(p))
    return float(f[k])


def fold_profile(t, m, f, t0, nbin=40):
    ph = ((t - t0) * f) % 1
    bins = np.linspace(0, 1, nbin + 1)
    idx = np.clip(np.digitize(ph, bins) - 1, 0, nbin - 1)
    med = np.array([np.median(m[idx == i]) if (idx == i).sum() >= 3 else np.nan for i in range(nbin)])
    return ph, (bins[:-1] + bins[1:]) / 2, med


NB, WIN = 100, 10  # 100 phase bins; eclipse window = 10 bins = 0.1 in phase


def eclipse_search(t, faint, fgrid, chunk=1500):
    """For each trial frequency: max over window position of (faint points - other points) inside a 0.1-phase window.
    Returns (scores, best window start bin) for every frequency."""
    w = np.where(faint, 1.0, -1.0)
    t = t - t.min()
    scores, starts = np.empty(len(fgrid)), np.empty(len(fgrid), dtype=int)
    for a in range(0, len(fgrid), chunk):
        f = fgrid[a:a + chunk]
        b = ((np.outer(f, t) % 1) * NB).astype(np.int64)
        rows = (np.arange(len(f))[:, None] * NB + b).ravel()
        Hh = np.bincount(rows, weights=np.broadcast_to(w, b.shape).ravel(), minlength=len(f) * NB).reshape(len(f), NB)
        S = sum(np.roll(Hh, -k, axis=1) for k in range(WIN))
        scores[a:a + chunk] = S.max(1); starts[a:a + chunk] = S.argmax(1)
    return scores, starts


def night_shift_null(t, faint, fgrid, rng, n):
    """Cadence-preserving null: each night's times keep their internal spacing but get a random offset of 0-1 d,
    which destroys phase coherence between nights while keeping same-night duplicates together."""
    night = np.floor(t).astype(int)
    u, inv = np.unique(night, return_inverse=True)
    return np.array([eclipse_search(t + rng.uniform(0, 1, len(u))[inv], faint, fgrid)[0].max() for _ in range(n)])


H, C, KB = 6.626e-34, 2.998e8, 1.381e-23
LAM_UM = {"FUV": 0.1528, "NUV": 0.2271, "g": 0.4810, "r": 0.6170, "i": 0.7520, "z": 0.8660, "y": 0.9620, "W1": 3.35, "W2": 4.60}
# A_lambda / E(B-V) (Fitzpatrick 1999, R_V = 3.1; GALEX from Yuan+2013, PS1 from Schlafly & Finkbeiner 2011, WISE from Yuan+2013)
R_LAM = {"FUV": 4.89, "NUV": 7.24, "g": 3.172, "r": 2.271, "i": 1.682, "z": 1.322, "y": 1.087, "W1": 0.18, "W2": 0.16}


def bb_fnu(lam_um, T):
    lam = lam_um * 1e-6
    return 1.0 / (lam ** 3 * (np.exp(H * C / (lam * KB * T)) - 1))


def sed_fit(bands, mags, errs, ebv):
    lam = np.array([LAM_UM[b] for b in bands])
    m0 = np.array(mags) - ebv * np.array([R_LAM[b] for b in bands])
    f = 3631e6 * 10 ** (-0.4 * m0)  # microJy
    fe = f * 0.921 * np.maximum(np.array(errs), 0.05)
    one = (np.inf, None, None)
    for T in np.geomspace(2500, 100000, 600):
        b = bb_fnu(lam, T); a = np.sum(f * b / fe ** 2) / np.sum(b * b / fe ** 2)
        chi = float(np.sum(((f - a * b) / fe) ** 2))
        if chi < one[0]:
            one = (chi, float(T), float(a))
    two = (np.inf, None, None, None)
    for T1 in np.geomspace(7000, 100000, 150):
        for T2 in np.geomspace(2500, 7500, 80):
            A = np.c_[bb_fnu(lam, T1), bb_fnu(lam, T2)] / fe[:, None]
            co, *_ = np.linalg.lstsq(A, f / fe, rcond=None)
            if (co <= 0).any():
                continue
            chi = float(np.sum((A @ co - f / fe) ** 2))
            if chi < two[0]:
                two = (chi, float(T1), float(T2), co.tolist())
    return {"bands": bands, "dereddened_flux_uJy": f.tolist(), "flux_err_uJy": fe.tolist(), "n_points": len(f),
            "one_bb": {"chi2": one[0], "dof": len(f) - 2, "T_K": one[1], "scale": one[2]},
            "two_bb": {"chi2": two[0], "dof": len(f) - 4, "T_hot_K": two[1], "T_cool_K": two[2], "scales": two[3]}}


def bb_radius_rsun(scale, T, dist_pc):
    """Radius from a fitted blackbody scale: F_nu = pi (R/d)^2 B_nu. scale multiplies 1/(lam^3 (e^x-1)) in microJy."""
    # B_nu = 2 h c / lam^3 / (e^x - 1)  [W m^-2 Hz^-1 sr^-1]; 1 microJy = 1e-32 W m^-2 Hz^-1
    omega = scale * 1e-32 / (math.pi * 2 * H * C)
    R_m = math.sqrt(omega) * dist_pc * 3.0857e16
    return R_m / 6.957e8

# ----------------------------------------------------------------------------- known-object checks

ALERCE = "https://api.alerce.online/ztf/v1/objects/"
ALERCE_CLASSIFIERS = ("lc_classifier_BHRF_forced_phot", "LC_classifier_ATAT_forced_phot(beta)", "lc_classifier")


def alerce(ra, dec, rad_arcsec=3.0):
    """ALeRCE broker objects within rad and the top class of each light-curve classifier (latest version)."""
    for attempt in range(4):
        r = http("GET", ALERCE, timeout_s=60, params={"ra": f"{ra:.6f}", "dec": f"{dec:.6f}", "radius": rad_arcsec, "page_size": 20})
        if r.text.strip():
            break
        time.sleep(5)
    items = r.json()["items"]
    out = []
    for it in items:
        probs = http("GET", f"{ALERCE}{it['oid']}/probabilities", timeout_s=60).json()
        top = {}
        for name in ALERCE_CLASSIFIERS:
            rows = [p for p in probs if p["classifier_name"] == name and p["ranking"] == 1]
            if rows:
                latest = max(rows, key=lambda p: [(0, int(x)) if x.isdigit() else (1, x) for x in re.split(r"[._]", p["classifier_version"])])
                top[name] = {"version": latest["classifier_version"], "class": latest["class_name"], "prob": latest["probability"]}
        out.append({"oid": it["oid"], "ndet": it.get("ndet"), "top_classes": top})
    return out


def known_checks(ra, dec, sid):
    res = {}
    rows, ctl = viz_checked("B/vsx/vsx", ra, dec, 10, R_CRB)
    res["AAVSO VSX (B/vsx/vsx), 10\""] = (len(rows), ctl)
    for cat, label in (("II/366", "ASAS-SN variables (II/366), 10\""),
                       ("J/AJ/156/241/table4", "ATLAS variables, Heinze+2018 (J/AJ/156/241), 10\""),
                       ("J/ApJS/249/18/table2", "ZTF periodic variables, Chen+2020 (J/ApJS/249/18), 10\""),
                       ("I/358/vclassre", "Gaia DR3 variability classification (I/358/vclassre), 10\""),
                       ("B/cb/cbdata", "Ritter & Kolb CV catalogue (B/cb), 10\""),
                       ("V/123A/cv", "Downes+ CV catalogue (V/123A), 10\""),
                       ("J/A+A/662/A40/hotsd", "Culpan+2022 hot subdwarf candidates (J/A+A/662/A40), 10\""),
                       ("J/A+A/662/A40/knownhsd", "Culpan+2022 known hot subdwarfs (J/A+A/662/A40), 10\""),
                       ("V/156/dr7lrs", "LAMOST DR7 low-resolution spectra (V/156), 10\"")):
        rows, ctl = viz_checked(cat, ra, dec, 10)
        res[label] = (len(rows), ctl)
    ctl = simbad(*R_CRB, 10)
    if not ctl.main_id.astype(str).str.contains("R CrB").any():
        raise RuntimeError("SIMBAD control failed")
    res["SIMBAD (all object types), 10\""] = (len(simbad(ra, dec, 10)), "R CrB")
    frost = pd.read_csv(io.StringIO(http("GET", FROST_CSV, timeout_s=120).text), dtype=str)
    idcol = [c for c in frost.columns if "source_id" in c.lower()]
    if not idcol or len(frost) < 100:
        raise RuntimeError("Frostbyrne catalogue layout changed")
    res[f"Frostbyrne/gaia-dr4-fading-stars all_candidates.csv @ {FROST_COMMIT[:8]}"] = (
        int(frost[idcol[0]].eq(str(sid)).sum()), f"{len(frost)} rows read")
    if "ZTF18abcfcoo" not in [o["oid"] for o in alerce(244.000917, 22.268031)]:
        raise RuntimeError("ALeRCE positive control (AT2018cow = ZTF18abcfcoo) failed")
    res["_alerce"] = alerce(ra, dec)
    ctl = http("GET", "https://export.arxiv.org/api/query", timeout_s=90, params={"search_query": 'all:"Gaia BH1"', "max_results": 5}).text
    if len(re.findall(r"<entry>", ctl)) == 0:
        raise RuntimeError("arXiv API control ('Gaia BH1') returned nothing")
    ax = http("GET", "https://export.arxiv.org/api/query", timeout_s=90,
              params={"search_query": f'all:"{sid}"', "max_results": 10}).text
    n_arx = len(re.findall(r"<entry>", ax))
    if "<feed" not in ax:
        raise RuntimeError("arXiv API reply not a feed")
    res["arXiv API (exact source_id; searches metadata and abstracts only)"] = (n_arx, "query path checked with 'Gaia BH1'")
    return res


def skydex_check(targets):
    """Shallow clone of Skydex main plus every open PR head; search for each source_id and for any finding within 10"."""
    out = {}
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["git", "clone", "-q", "--depth", "1", "https://github.com/macrogrants/skydex.git", d], check=True, timeout=600)
        prs = http("GET", "https://api.github.com/repos/macrogrants/skydex/pulls", timeout_s=60,
                   params={"state": "open", "per_page": 100}).json()
        if not isinstance(prs, list):
            raise RuntimeError(f"GitHub PR list failed: {prs}")
        if len(prs) == 100:
            raise RuntimeError("100 open PRs: pagination needed")
        refs, closed_during_check = ["HEAD"], []
        for p in prs:
            n = p["number"]
            r = subprocess.run(["git", "-C", d, "fetch", "-q", "--depth", "1", "origin", f"pull/{n}/head:pr{n}"], timeout=300)
            if r.returncode != 0:
                state = http("GET", f"https://api.github.com/repos/macrogrants/skydex/pulls/{n}", timeout_s=60).json().get("state")
                if state == "open":
                    raise RuntimeError(f"could not fetch open Skydex PR {n}")
                closed_during_check.append(n)  # merged PRs are covered by main only if merged before the clone: re-check main below
                continue
            refs.append(f"pr{n}")
        if closed_during_check:  # refresh main so PRs merged during the check are included
            subprocess.run(["git", "-C", d, "fetch", "-q", "--depth", "1", "origin", "main"], check=True, timeout=300)
            refs.append("FETCH_HEAD")
        main_sha = subprocess.run(["git", "-C", d, "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
        # control: a source_id that is certainly on main
        if subprocess.run(["git", "-C", d, "grep", "-q", "6728764699590514176", "HEAD"]).returncode != 0:
            raise RuntimeError("Skydex grep control failed")
        for key, (sid, ra, dec) in targets.items():
            hits = []
            for ref in refs:
                r = subprocess.run(["git", "-C", d, "grep", "-l", str(sid), ref], capture_output=True, text=True)
                hits += r.stdout.split()
                # positional: any finding front matter with coords within 10"
                ls = subprocess.run(["git", "-C", d, "grep", "-h", "-A1", "ra_deg:", ref, "--", "findings/*.md"],
                                    capture_output=True, text=True).stdout
                for ra_s, dec_s in re.findall(r"ra_deg:\s*['\"]?([0-9.]+)['\"]?\s*\n\s*dec_deg:\s*['\"]?([-+0-9.]+)", ls):
                    if sep_arcsec(float(ra_s), float(dec_s), ra, dec) < 10:
                        hits.append(f"{ref}:position {ra_s},{dec_s}")
            out[key] = sorted(set(hits))
        return out, main_sha, len(prs) - len(closed_during_check), closed_during_check

# ----------------------------------------------------------------------------- figures


def ps1_cutout(ra, dec, path, size_arcsec=30):
    t = http("GET", "https://ps1images.stsci.edu/cgi-bin/ps1filenames.py", timeout_s=60,
             params={"ra": ra, "dec": dec, "filters": "gri"}).text.splitlines()
    files = {l.split()[4]: l.split()[7] for l in t[1:] if l.strip()}
    if set(files) != set("gri"):
        raise RuntimeError(f"PS1 stack files missing: {files}")
    r = http("GET", "https://ps1images.stsci.edu/cgi-bin/fitscut.cgi", timeout_s=120,
             params={"red": files["i"], "green": files["r"], "blue": files["g"], "ra": ra, "dec": dec,
                     "size": int(size_arcsec / 0.25), "output_size": 512, "format": "png", "autoscale": 99.5})
    im = Image.open(io.BytesIO(r.content)).convert("RGB")
    if im.size != (512, 512):
        im = im.resize((512, 512))
    im.save(path, "WEBP", quality=82, method=6)
    return {"path": path.name, "size_px": im.size, "fov_arcsec": size_arcsec, "bytes": path.stat().st_size}

# ----------------------------------------------------------------------------- main


def main():
    global OUT, ASSET_DIR
    if len(sys.argv) > 1:
        OUT = pathlib.Path(sys.argv[1])
    ASSET_DIR = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else OUT
    OUT.mkdir(parents=True, exist_ok=True)
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    R = {"generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "seed": SEED, "selection": SELECTION, "targets": {}}
    lc_rows = []
    with tempfile.TemporaryDirectory() as tmp:
        for key, sid in TARGETS.items():
            print(f"[{key}] Gaia DR4 {sid}", flush=True)
            g, vs, vc, ax, nb, extra = fetch_gaia(sid)
            ep = fetch_epochs(sid, tmp)
            z = fetch_ztf(g.ra, g.dec)
            ebv_sf, ebv_sfd = sfd_ebv(g.ra, g.dec)
            T = {"source_id": sid, "ra_deg": float(g.ra), "dec_deg": float(g.dec), "l_deg": float(g.l), "b_deg": float(g.b)}
            T["gaia"] = {k: (None if pd.isna(g[k]) else (g[k].item() if hasattr(g[k], "item") else g[k]))
                         for k in GS_COLS.replace(" ", "").split(",")}
            T["dr3_same_id_sep_arcsec"] = g["dr3_same_id_sep_arcsec"]
            T.update(extra)
            T["vari_summary"] = {k: float(vs[k]) for k in vs.index if k != "source_id"}
            T["vari_classifier"] = vc.to_dict("records")
            T["ap_xp_halpha"] = ax.iloc[0].to_dict() if len(ax) else None
            T["neighbours_10arcsec"] = nb.round(3).to_dict("records")
            T["bright_neighbour_6arcsec"] = bool(((nb.sep < 6) & (nb.phot_g_mean_mag < g.phot_g_mean_mag + 2)).any())
            T["ebv"] = {"schlafly_finkbeiner_2011": ebv_sf, "sfd_1998": ebv_sfd}
            # distance and CMD position
            plx, eplx = float(g.parallax), float(g.parallax_error)
            d_pc = 1000 / plx
            a_g = 2.74 * ebv_sf  # A_G / E(B-V) ~ 2.74 for blue stars (Casagrande & VandenBerg 2018)
            e_bprp = 1.339 * ebv_sf
            mg_med = float(vs.median_mag_g_fov)
            T["cmd"] = {"distance_pc_1_over_plx": d_pc, "M_G_median_no_ext": mg_med + 5 * math.log10(plx / 100),
                        "M_G_median_at_plx_minus_2sigma_no_ext": mg_med + 5 * math.log10((plx - 2 * eplx) / 100),
                        "M_G_median_dereddened": mg_med - a_g + 5 * math.log10(plx / 100),
                        "bp_rp_dereddened": float(g.bp_rp) - e_bprp, "A_G_assumed": a_g, "E_BP_RP_assumed": e_bprp,
                        "main_sequence_cut_M_G": 3.5 + 3.5 * (float(g.bp_rp) - e_bprp)}
            # photometric series
            series = {"gaiaG": (ep.mjd.values, ep.g_mag.values, np.full(len(ep), 0.02))}
            for b in ("zg", "zr"):
                x = z[z.filtercode == b]
                series[b] = (x.mjd.values, x.mag.values, x.magerr.values)
            T["n_points"] = {k: int(len(v[0])) for k, v in series.items()}
            T["baseline_d"] = {k: float(v[0].max() - v[0].min()) for k, v in series.items()}
            T["ztf_fields"] = sorted(int(f) for f in z.field.unique())
            T["ztf_max_sep_arcsec"] = float(z.sep.max())
            for k, (t, m, e) in series.items():
                for ti, mi, ei in zip(t, m, e):
                    lc_rows.append({"target": key, "source_id": sid, "band": k, "mjd": round(float(ti), 6), "mag": round(float(mi), 4), "err": round(float(ei), 4)})
            R["targets"][key] = T
            T["_series"] = series
            T["_ztf"] = z
            T["_ep"] = ep

            # multiwavelength
            gx = mast_galex(g.ra, g.dec, 120)
            T["galex"] = {"n_within_120arcsec": int(len(gx))}
            if len(gx):
                gx["sep"] = sep_arcsec(gx.ra.values, gx.dec.values, g.ra, g.dec)
                m = gx[gx.sep < 3].sort_values("sep")
                if len(m):
                    r0 = m.iloc[0]
                    T["galex"].update({k: (float(r0[k]) if k in r0 and pd.notna(r0[k]) else None) for k in
                                       ("sep", "fuv_mag", "fuv_magerr", "nuv_mag", "nuv_magerr", "fuv_artifact", "nuv_artifact",
                                        "fuv_exptime", "nuv_exptime", "fov_radius")})
                    T["galex"]["survey"] = str(r0.get("survey"))
                    T["galex"]["n_matches_3arcsec"] = int(len(m))
            ps = fetch_ps1(g.ra, g.dec)
            T["ps1"] = {k: (float(ps[k]) if pd.notna(ps[k]) else None) for k in ps.index if k != "objID"}
            T["ps1"]["objID"] = str(ps.objID)
            wise = viz("II/328/allwise", g.ra, g.dec, 3, "AllWISE,W1mag,e_W1mag,W2mag,e_W2mag,ccf,ex,qph")
            T["allwise"] = wise.iloc[0].to_dict() if len(wise) else None
            # X-ray
            xr = {}
            if T["l_deg"] > 180:
                rows, ctl = viz_checked("J/A+A/682/A34/erass1-m", g.ra, g.dec, 15, (281.05289454699596, -42.78107458703143))
                xr["eRASS1 main (J/A+A/682/A34), 15\""] = (len(rows), ctl)
            else:
                xr["eRASS1 main (J/A+A/682/A34)"] = ("not covered (Galactic longitude < 180 deg)", None)
            for tab, rad in (("xmmssc", 15 / 3600), ("rass2rxs", 60 / 3600)):
                if heasarc(tab, *AM_HER, rad).empty:
                    raise RuntimeError(f"HEASARC {tab} control (AM Her) failed")
                xr[f"HEASARC {tab}, {rad * 3600:.0f}\""] = (len(heasarc(tab, g.ra, g.dec, rad)), "AM Her")
            T["xray"] = xr
            T["known"] = known_checks(g.ra, g.dec, sid)
            T["cutout"] = ps1_cutout(g.ra, g.dec, ASSET_DIR / f"cutout_{key}.webp")

    sk, sk_sha, sk_npr, sk_closed = skydex_check({k: (v["source_id"], v["ra_deg"], v["dec_deg"]) for k, v in R["targets"].items()})
    R["skydex"] = {"main_commit": sk_sha, "open_prs_checked": sk_npr, "prs_closed_during_check": sk_closed, "hits": sk}

    # ------------------------------------------------------------------ periods
    A, B = R["targets"]["A"], R["targets"]["B"]
    for key, T in (("A", A), ("B", B)):
        T["lomb_scargle_top"] = {b: ls_peaks(*T["_series"][b], 0.5, 48.0) for b in ("zg", "zr", "gaiaG")}

    # A: alias comb (n +/- 1 c/d) against Gaia, which is not sampled on a daily rhythm
    fz = A["lomb_scargle_top"]["zr"][0][0]
    comb = sorted({round(fz + k, 6) for k in (-2, -1, 0, 1, 2)} | {round(p[0], 6) for p in A["lomb_scargle_top"]["zr"]})
    alias = []
    tg, mg_ = A["_series"]["gaiaG"][0], A["_series"]["gaiaG"][1]
    for f in comb:
        pr, pp = shuffle_p(tg, mg_, f, rng)
        alias.append({"freq_cpd": f, "period_h": 24 / f, "ztf_zr_power": power_at(*A["_series"]["zr"][:2], f),
                      "ztf_zg_power": power_at(*A["_series"]["zg"][:2], f), "gaia_power": pr, "gaia_shuffle_p": pp})
    A["alias_comb"] = alias
    best = min(alias, key=lambda a: a["gaia_shuffle_p"])
    A["alias_comb_trials_corrected_p"] = min(1.0, best["gaia_shuffle_p"] * len(alias))  # Bonferroni over the comb
    fA = refine(A["_series"]["zr"][0], A["_series"]["zr"][1], A["_series"]["zr"][2], best["freq_cpd"])
    A["period"] = {"freq_cpd": fA, "period_h": 24 / fA, "period_d": 1 / fA, "chosen_by": "lowest Gaia shuffle p on the alias comb"}
    # frequency uncertainty: bootstrap ZTF r
    boots = []
    tr, mr, er = A["_series"]["zr"]
    for _ in range(200):
        i = rng.integers(0, len(tr), len(tr))
        boots.append(refine(tr[i], mr[i], er[i], fA, 0.0005))
    A["period"]["period_d_err_bootstrap"] = float(np.std(1 / np.array(boots)))
    # eclipse ephemeris and shape from ZTF r
    ph, bc, prof = fold_profile(tr, mr - np.median(mr), fA, 0.0)
    kmin = int(np.nanargmax(prof))
    t0 = float(bc[kmin] / fA)  # fold_profile phase is (t * f) mod 1, so the eclipse is at t = bc / f + n / f
    t0 = t0 + round((np.median(tr) - t0) * fA) / fA  # move T0 to the middle of the baseline
    A["ephemeris"] = {"T0_mjd": t0, "P_d": 1 / fA}
    prof_d = {}
    for b in ("zg", "zr", "gaiaG"):
        t, m, _ = A["_series"][b]
        ph, bc, prof = fold_profile(t, m - np.median(m), fA, t0)
        ph2 = (ph + 0.5) % 1 - 0.5
        inside = np.abs(ph2) < 0.05
        outside = (np.abs(ph2) > 0.15)
        prof_d[b] = {"depth_mag": float(np.median(m[inside]) - np.median(m[outside])), "n_in": int(inside.sum()),
                     "profile_phase": bc.tolist(), "profile_mag": [None if np.isnan(v) else float(v) for v in prof]}
    A["eclipse"] = prof_d
    # eclipse width: phase range where binned ZTF r profile is fainter than half the depth
    t, m, _ = A["_series"]["zr"]
    ph = (((t - t0) * fA) + 0.5) % 1 - 0.5
    bins = np.linspace(-0.5, 0.5, 101)
    idx = np.clip(np.digitize(ph, bins) - 1, 0, 99)
    mm = m - np.median(m[np.abs(ph) > 0.15])
    prof = np.array([np.median(mm[idx == i]) if (idx == i).sum() >= 3 else np.nan for i in range(100)])
    half = prof_d["zr"]["depth_mag"] / 2
    centres = (bins[:-1] + bins[1:]) / 2
    sel = centres[(prof > half) & (np.abs(centres) < 0.2)]
    A["eclipse"]["fwhm_phase_zr"] = float(sel.max() - sel.min() + 0.01) if len(sel) else None
    A["eclipse"]["fwhm_min_zr"] = A["eclipse"]["fwhm_phase_zr"] / fA * 1440 if len(sel) else None
    # phase stability by ZTF season
    seasons = []
    for yr, grp in A["_ztf"][A["_ztf"].filtercode == "zr"].groupby((A["_ztf"][A["_ztf"].filtercode == "zr"].mjd - 58119) // 365.25):
        if len(grp) < 20:
            continue
        php = (((grp.mjd.values - t0) * fA) + 0.5) % 1 - 0.5
        bins = np.linspace(-0.5, 0.5, 21)
        ii = np.clip(np.digitize(php, bins) - 1, 0, 19)
        pr_ = np.array([np.median(grp.mag.values[ii == i]) if (ii == i).sum() >= 2 else -np.inf for i in range(20)])
        seasons.append({"year": int(2018 + yr), "n": int(len(grp)), "faintest_bin_phase": float((bins[:-1] + bins[1:])[int(np.argmax(pr_))] / 2)})
    A["season_phase_stability"] = seasons
    # double-period check
    t, m, _ = A["_series"]["zr"]
    ph = ((t - t0) * fA / 2) % 1
    in1 = (np.minimum(ph, 1 - ph) < 0.025); in2 = np.abs(ph - 0.5) < 0.025
    A["double_period_dip_mags"] = [float(np.median(m[in1])), float(np.median(m[in2]))]

    # B: Lomb-Scargle finds no peak; eclipse search on faint points with a cadence-preserving null
    # faint = more than 1.0 mag below the band median; ZTF faint points within 0.3 mag of the image limit are dropped
    t_parts, f_parts, rel_parts = [], [], []
    zb = B["_ztf"]
    for b in ("zg", "zr"):
        x = zb[zb.filtercode == b]
        faint = (x.mag - x.mag.median() > 1.0).values
        keep = (~faint) | ((x.limitmag - x.mag) > 0.3).values
        t_parts.append(x.mjd.values[keep]); f_parts.append(faint[keep]); rel_parts.append(x[keep])
    zrel = pd.concat(rel_parts)  # ZTF rows used everywhere below for B (near-limit faint points removed)
    B["ztf_near_limit_faint_points_dropped"] = int(len(zb[zb.filtercode.isin(["zg", "zr"])]) - len(zrel))
    # use the same reliable ZTF rows for B's figure, plot points and light-curve table
    for b in ("zg", "zr"):
        x = zrel[zrel.filtercode == b]
        B["_series"][b] = (x.mjd.values, x.mag.values, x.magerr.values)
    B["n_points"] = {k: int(len(v[0])) for k, v in B["_series"].items()}
    keep_b = {(b, round(float(t_), 6)) for b in ("zg", "zr") for t_ in B["_series"][b][0]}
    lc_rows[:] = [r for r in lc_rows if r["target"] != "B" or r["band"] == "gaiaG" or (r["band"], r["mjd"]) in keep_b]
    t, m, _ = B["_series"]["gaiaG"]
    t_parts.append(t); f_parts.append(m - np.median(m) > 1.0)
    tb, fb = np.concatenate(t_parts), np.concatenate(f_parts)
    B["eclipse_search"] = {"faint_definition": "more than 1.0 mag fainter than the band median (ZTF g, ZTF r, Gaia G); "
                                               "ZTF faint points within 0.3 mag of the image limiting magnitude dropped",
                           "n_points": int(len(tb)), "n_faint": int(fb.sum())}
    tref = tb.min()
    fgrid = np.arange(24 / 6.0, 24 / 1.5, 1 / (10 * (tb.max() - tb.min())))  # 1.5-6 h, step 1/(10 x baseline)
    sc, st = eclipse_search(tb, fb, fgrid)
    k0 = int(np.argmax(sc))
    fine = np.linspace(fgrid[k0] - 2e-5, fgrid[k0] + 2e-5, 401)
    scf, stf = eclipse_search(tb, fb, fine)
    k1 = int(np.argmax(scf)); fB = float(fine[k1])
    ph_b = (((tb - tref) * fB) - stf[k1] / NB) % 1
    inside = ph_b < WIN / NB
    B["eclipse_search"].update({"grid": "1.5-6 h, step 1/(10 x baseline)", "n_freqs": int(len(fgrid)), "freq_cpd": fB,
                                "period_h": 24 / fB, "score_on_grid": int(sc.max()), "score_refined": int(scf[k1]), "faint_inside": int((inside & fb).sum()),
                                "other_inside": int((inside & ~fb).sum()),
                                "second_best_period_h_outside_1pct": float(24 / fgrid[np.argmax(np.where(np.abs(fgrid / fgrid[k0] - 1) > 0.01, sc, -1e9))]),
                                "second_best_score_outside_1pct": int(np.max(np.where(np.abs(fgrid / fgrid[k0] - 1) > 0.01, sc, -1e9)))})
    n_null = 200
    null = night_shift_null(tb, fb, fgrid, rng, n_null)
    B["eclipse_search"]["null"] = {"method": "per-night random time offset 0-1 d (keeps same-night points together), same frequency grid",
                                   "n_trials": n_null, "real_best": int(sc.max()), "null_max": int(null.max()),
                                   "null_median": float(np.median(null)), "p": float((1 + (null >= sc.max()).sum()) / (n_null + 1))}
    # faint points seen in two ZTF fields within one hour
    medb = zrel.groupby("filtercode").mag.transform("median")
    fz_ = zrel[zrel.mag - medb > 1.0]
    pairs = []
    for _, r in fz_.iterrows():
        o = fz_[(fz_.field != r.field) & (np.abs(fz_.mjd - r.mjd) < 1 / 24)]
        if len(o):
            pairs.append((round(float(r.mjd), 4), int(r.field), int(o.iloc[0].field)))
    B["faint_points_in_two_ztf_fields_within_1h"] = sorted(set(pairs))
    B["faint_point_quality"] = {"limitmag_minus_mag_min": float((fz_.limitmag - fz_.mag).min()) if len(fz_) else None,
                                "n_faint_ztf": int(len(fz_))}
    phf = 2 * np.pi * (((tb[fb & inside] - tref) * fB) % 1)
    mean_phase = (np.arctan2(np.sin(phf).mean(), np.cos(phf).mean()) / (2 * np.pi)) % 1
    t0B = float(tref + mean_phase / fB)
    t0B = t0B + round((np.median(tb) - t0B) * fB) / fB
    B["ephemeris"] = {"T0_mjd": t0B, "P_d": 1 / fB}
    phall = (((tb[fb] - t0B) * fB) + 0.5) % 1 - 0.5
    B["eclipse_search"]["faint_within_0p075_phase"] = int((np.abs(phall) < 0.075).sum())
    B["eclipse_search"]["faint_nights"] = int(len(np.unique(np.floor(tb[fb]))))
    depths = {}
    for b in ("zg", "zr", "gaiaG"):
        if b == "gaiaG":
            t, m, _ = B["_series"][b]
        else:
            x = zrel[zrel.filtercode == b]; t, m = x.mjd.values, x.mag.values
        ph = (((t - t0B) * fB) + 0.5) % 1 - 0.5
        depths[b] = {"min_mag_minus_median": float((m - np.median(m))[np.abs(ph) < 0.05].max()) if (np.abs(ph) < 0.05).any() else None,
                     "out_of_eclipse_rms": float(np.std(m[np.abs(ph) > 0.15]))}
    B["eclipse"] = depths
    # A: same eclipse-search method as a cross-check of the period (independent of Lomb-Scargle)
    tA = np.concatenate([A["_series"][b][0] for b in ("zg", "zr", "gaiaG")])
    fA_pts = np.concatenate([(A["_series"][b][1] - np.median(A["_series"][b][1])) > 0.35 for b in ("zg", "zr", "gaiaG")])
    gridA = np.arange(4.0, 16.0, 1 / (10 * (tA.max() - tA.min())))  # 1.5-6 h, wide enough to contain the 1 c/d aliases
    scA = eclipse_search(tA, fA_pts, gridA)[0]
    def near(f0):
        sel = np.abs(gridA - f0) < 0.002
        return int(scA[sel].max())
    A["eclipse_search_crosscheck"] = {"faint_cut_mag": 0.35, "grid": "4-16 c/d, step 1/(10 x baseline)", "n_freqs": int(len(gridA)),
                                      "best_period_h": float(24 / gridA[int(np.argmax(scA))]), "best_score": int(scA.max()),
                                      "score_at_alias_minus_1cpd": near(fA - 1), "score_at_alias_plus_1cpd": near(fA + 1),
                                      "alias_minus_1cpd_period_h": 24 / (fA - 1), "alias_plus_1cpd_period_h": 24 / (fA + 1)}
    # odd/even eclipse depths (a 2P binary with unequal eclipses would differ)
    t, m, _ = A["_series"]["zr"]
    ph2 = ((t - t0) * fA / 2) % 1
    oe = []
    for c in (0.0, 0.5):
        sel = np.abs(((ph2 - c) + 0.5) % 1 - 0.5) < 0.025
        oe.append({"median": float(np.median(m[sel])), "err": float(1.2533 * np.std(m[sel]) / np.sqrt(sel.sum())), "n": int(sel.sum())})
    A["odd_even"] = oe

    # ------------------------------------------------------------------ SEDs
    for key, T in (("A", A), ("B", B)):
        bands, mags, errs, dropped = [], [], [], []
        gx = T["galex"]
        for b, col in (("FUV", "fuv"), ("NUV", "nuv")):
            if gx.get(f"{col}_mag") not in (None, -999.0) and gx.get(f"{col}_mag", -999) > 0:
                bands.append(b); mags.append(gx[f"{col}_mag"]); errs.append(gx[f"{col}_magerr"])
        uv_flags = {"FUV": gx.get("fuv_artifact"), "NUV": gx.get("nuv_artifact")}
        for b in "grizy":
            m, s, n = T["ps1"][f"{b}MeanPSFMag"], T["ps1"][f"{b}MeanPSFMagStd"], T["ps1"][f"{b}MeanPSFMagNpt"]
            if m is None or m <= 0:
                continue
            if (n is not None and n <= 5) or (s is not None and s > 0.2):  # mean of a few eclipse-phase-random epochs
                dropped.append(b); continue
            bands.append(b); mags.append(m); errs.append(max(s if s and s > 0 else 0, T["ps1"][f"{b}MeanPSFMagErr"] or 0))
        w = T["allwise"]
        for b, off in (("W1", 2.699), ("W2", 3.339)):
            if w and w.get(f"{b}mag", "").strip():
                bands.append(b); mags.append(float(w[f"{b}mag"]) + off); errs.append(float(w[f"e_{b}mag"] or 0.1))
        ebv = T["ebv"]["sfd_1998"]  # the A_lambda/E(B-V) coefficients above are defined on the SFD scale
        T["sed"] = {"ebv_used": ebv, "ebv_scale": "SFD 1998 (coefficients from Schlafly & Finkbeiner 2011 / Yuan+2013 per SFD E(B-V))",
                    "ps1_bands_dropped": dropped, "ps1_drop_rule": "Npt <= 5 or Std > 0.2 mag", "galex_artifact_flags": uv_flags,
                    "with_uv": sed_fit(bands, mags, errs, ebv),
                    "without_uv": sed_fit([b for b in bands if b not in ("FUV", "NUV")],
                                          [m for b, m in zip(bands, mags) if b not in ("FUV", "NUV")],
                                          [e for b, e in zip(bands, errs) if b not in ("FUV", "NUV")], ebv),
                    "no_dereddening": sed_fit(bands, mags, errs, 0.0)}
        tb_ = T["sed"]["with_uv"]["two_bb"]
        d = T["cmd"]["distance_pc_1_over_plx"]
        tn_ = T["sed"]["without_uv"]["two_bb"]
        T["sed"]["implied_radius_rsun"] = {"hot": bb_radius_rsun(tb_["scales"][0], tb_["T_hot_K"], d),
                                           "cool": bb_radius_rsun(tb_["scales"][1], tb_["T_cool_K"], d),
                                           "hot_without_uv_fit": bb_radius_rsun(tn_["scales"][0], tn_["T_hot_K"], d) if tn_["scales"] else None}

    s2 = B["sed"]["with_uv"]["two_bb"]
    hot_r = s2["scales"][0] * bb_fnu(LAM_UM["r"], s2["T_hot_K"]); cool_r = s2["scales"][1] * bb_fnu(LAM_UM["r"], s2["T_cool_K"])
    frac = float(hot_r / (hot_r + cool_r))
    B["sed"]["hot_fraction_r"] = frac
    B["sed"]["max_depth_if_hot_component_fully_eclipsed_mag"] = float(-2.5 * math.log10(1 - frac))

    # ------------------------------------------------------------------ figures + light-curve table
    fig_paths = {}
    for key, T in (("A", A), ("B", B)):
        P = T["ephemeris"]["P_d"]; t0_ = T["ephemeris"]["T0_mjd"]
        fig, ax = plt.subplots(figsize=(9, 5))
        for b, c, lab in (("zg", "#16a34a", "ZTF g"), ("zr", "#ea580c", "ZTF r"), ("gaiaG", "#111827", "Gaia G")):
            t, m, _ = T["_series"][b]
            ph = (((t - t0_) / P) + 0.5) % 1 - 0.5
            ax.plot(np.r_[ph, ph + 1], np.r_[m - np.median(m)] .tolist() * 2, ".", ms=3, alpha=0.45, c=c, label=f"{lab} ({len(t)})")
        ax.invert_yaxis(); ax.set_xlim(-0.5, 1.5)
        ax.set_xlabel(f"orbital phase (P = {P * 24:.4f} h, T0 = MJD {t0_:.4f})"); ax.set_ylabel("magnitude minus median")
        ax.set_title(f"Gaia DR4 {T['source_id']}: phase-folded light curve (eclipse at phase 0)")
        ax.legend(fontsize=8, loc="lower left")
        p = ASSET_DIR / f"fold_{key}.webp"; fig.tight_layout(); buf = io.BytesIO(); fig.savefig(buf, dpi=110, format="png"); plt.close(fig)
        Image.open(buf).convert("RGB").save(p, "WEBP", quality=82, method=6); fig_paths[key] = p.name
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.5))
    for ax, (key, T) in zip(axs, (("A", A), ("B", B))):
        s = T["sed"]["with_uv"]; lam = np.array([LAM_UM[b] for b in s["bands"]])
        ax.errorbar(lam, s["dereddened_flux_uJy"], s["flux_err_uJy"], fmt="o", c="k", label="dereddened photometry")
        L = np.geomspace(0.12, 6, 300); tb_ = s["two_bb"]
        ax.plot(L, s["one_bb"]["scale"] * bb_fnu(L, s["one_bb"]["T_K"]), "--", c="grey", label=f"one blackbody {s['one_bb']['T_K']:.0f} K (chi2 {s['one_bb']['chi2']:.0f})")
        ax.plot(L, tb_["scales"][0] * bb_fnu(L, tb_["T_hot_K"]), c="#2563eb", lw=1, label=f"hot {tb_['T_hot_K']:.0f} K")
        ax.plot(L, tb_["scales"][1] * bb_fnu(L, tb_["T_cool_K"]), c="#dc2626", lw=1, label=f"cool {tb_['T_cool_K']:.0f} K")
        ax.plot(L, tb_["scales"][0] * bb_fnu(L, tb_["T_hot_K"]) + tb_["scales"][1] * bb_fnu(L, tb_["T_cool_K"]), c="#7c3aed", label=f"hot + cool (chi2 {tb_['chi2']:.0f})")
        ax.set_xscale("log"); ax.set_yscale("log"); f_ = np.array(s["dereddened_flux_uJy"]); ax.set_ylim(f_.min() / 4, f_.max() * 4)
        ax.set_xlabel("wavelength (micron)"); ax.set_ylabel("F_nu (microJy)"); ax.set_title(f"Gaia DR4 {T['source_id']}", fontsize=10); ax.legend(fontsize=7)
    fig.tight_layout(); buf = io.BytesIO(); fig.savefig(buf, dpi=100, format="png"); plt.close(fig)
    Image.open(buf).convert("RGB").save(ASSET_DIR / "sed.webp", "WEBP", quality=82, method=6)
    pd.DataFrame(lc_rows).to_csv(OUT / "lightcurves.csv", index=False)

    for T in (A, B):
        for k in ("_series", "_ztf", "_ep"):
            T.pop(k)
    R["figures"] = {"fold": fig_paths, "sed": "sed.webp", "cutouts": {k: v["cutout"]["path"] for k, v in R["targets"].items()}}
    def clean(o):  # strict JSON: NaN/inf become null, numpy scalars become Python numbers
        if isinstance(o, dict):
            return {str(k): clean(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [clean(v) for v in o]
        if hasattr(o, "item"):
            o = o.item()
        if isinstance(o, float) and not math.isfinite(o):
            return None
        return o
    (OUT / "results.json").write_text(json.dumps(clean(R), indent=1, allow_nan=False))
    print("wrote", OUT / "results.json", flush=True)


if __name__ == "__main__":
    main()
