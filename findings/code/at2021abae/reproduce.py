#!/usr/bin/env python3
"""Live, end-to-end reproduction of every number in the AT2021abae finding.

AT2021abae = ZTF21achaksc = ATLAS21bmhe = Gaia21evo, in SDSS J110516.51+323725.0.

Fetches everything from public archives (no logins), caches each source in its own
directory under --cache (resumable: a file that exists is reused), and writes
results.json next to this script.

Sources (all public, anonymous):
  ALeRCE ZTF API ........ detections, non-detections, object, classifier probabilities
  IRSA DUST ............. Milky Way E(B-V) (SFD 1998 map, Schlafly & Finkbeiner 2011 recalibration)
  SVO Filter Profile .... ZTF g/r and WISE W1/W2 transmission curves
  NOIRLab Data Lab TAP .. Legacy Surveys DR10 Tractor catalog (host centre, controls, field sources)
  SDSS SkyServer DR18 ... SpecObj, MPA-JHU galSpecLine/galSpecExtra, Portsmouth emissionLinesPort
  MPA-JHU DR7 page ...... emission-line error scale factors (parsed from the page)
  Zenodo 12519870 ....... Superphot+ photometric-set probabilities (de Soto et al. 2024, ApJ 974, 169)
  IRSA TAP .............. NEOWISE-R single exposures, AllWISE source + field catalogs
  IRSA IBE (--images) ... NEOWISE-R L1b frame cutouts for the difference image
  Legacy Survey viewer .. DR10 grz JPEG cutout (figures only)

Usage:
  python -I reproduce.py [--cache DIR] [--images] [--assets DIR] [--nboot N]
"""
from __future__ import annotations

import argparse
import io
import json
import math
import os
import pathlib
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import requests

# ----------------------------------------------------------------------------------------------
# Named constants (method inputs and literature values, each with its source)
# ----------------------------------------------------------------------------------------------
UA = {"User-Agent": "skydex-reproduce/1.0"}
ZTF_ID = "ZTF21achaksc"
TNS_NAME = "AT2021abae"
ALIASES = ["AT2021abae", "ZTF21achaksc", "ATLAS21bmhe", "Gaia21evo"]
HOST_NAME_SDSS = "SDSS J110516.51+323725.0"
HOST_NAME_WISE = "WISEA J110516.50+323725.1"
SDSS_PLATE_MJD_FIBER = (2106, 53714, 499)
SUPERPHOT_ZENODO_RECORD = 12519870
SUPERPHOT_FILE = "probs_photometric_v2.mrt"
SUPERPHOT_CITATION = "de Soto et al. 2024, ApJ 974, 169 (Superphot+), Zenodo record 12519870"

# WISE zero-magnitude flux densities for F_nu = const spectra (WISE All-Sky Explanatory Supplement
# Sec. IV.4.h, Table 1, column F_nu0). Fluxes are then band-averaged (see synthetic photometry below).
WISE_F0_JY = {1: 309.540, 2: 171.787}
WISE_F0_SOURCE = "WISE All-Sky Explanatory Supplement Sec. IV.4.h Table 1 (F_nu0, constant F_nu)"
# Milky Way extinction: A_band = R_band * E(B-V)_SFD with R from Schlafly & Finkbeiner 2011 (ApJ 737, 103),
# Table 6, R_V = 3.1 column, PS1 g and r (used for ZTF g and r).
SF11_R = {1: 3.172, 2: 2.271}
SF11_SOURCE = "Schlafly & Finkbeiner 2011, ApJ 737, 103, Table 6 (R_V=3.1; PS1 g=3.172, r=2.271)"
# Literature comparison: SN 2010jl dust component from two-blackbody SED fits.
# Fransson et al. 2014, ApJ 797, 118 (arXiv:1312.6617), Table 5: epoch (days after first detection),
# T_dust (K), R_dust (1e16 cm). Dust luminosity is computed here as 4 pi R^2 sigma T^4.
SN2010JL_TABLE5 = [(92, 1685, 1.60), (238, 1830, 1.44), (465, 2040, 2.21),
                   (586, 1790, 2.61), (750, 1520, 3.24), (880, 1410, 3.43)]
EPOCH_WINDOW_D = (250, 600)  # epoch-matched comparison window (days)
LIT_TABLE = "sn_ir_luminosity_table.csv"  # cited compilation of published SN dust luminosities (paper + table per row)
SN2010JL_SOURCE = "Fransson et al. 2014, ApJ 797, 118 (arXiv:1312.6617), Table 5 (T_dust, R_dust)"
# Superphot+ performance on the spectroscopic set without redshift (de Soto et al. 2024, ApJ 974, 169; arXiv:2403.07975,
# Sec. 5 text and Fig. 6 completeness/purity matrices): SN IIn completeness (recall) and purity (precision).
SUPERPHOT_IIN_PERF = {"completeness": 0.52, "completeness_err": [0.05, 0.07], "purity": 0.51, "purity_err": [0.10, 0.07],
                      "source": "de Soto et al. 2024 (arXiv:2403.07975), Fig. 6, no-redshift classifier, spectroscopic set"}
SHARMA2023 = "Sharma et al. 2023, ApJ (arXiv:2301.04637): 9 of 10 BTS SNe Ia-CSM observed by NEOWISE have 3-sigma mid-IR detections"
# Known-positive test objects (pre-registered): NEOWISE mid-IR detections reported by Sharma et al. 2023 (Table 1 / Fig. 4)
KNOWN_POSITIVES = [{"name": "SN 2018crl", "ztf": "ZTF18aaykjei", "z": 0.097}, {"name": "SN 2019ibk", "ztf": "ZTF19abidbqp", "z": 0.04016}]
KNOWN_POSITIVE_RULE = "PASS if at least one post-peak NEOWISE visit (0 < dt <= 1000 d) has W1 or W2 z_scat >= 3 with the same cuts and code"
# Dust grains for the echo-temperature test: absorption efficiency Q(lambda) = min(1, 2 pi a / lambda) (stated approximation)
GRAIN_SIZES_UM = [None, 0.1, 0.01]  # None = blackbody grains (Q = 1)
H0_PLANCK18 = None  # filled from astropy Planck18 at run time
ZTF_NONDET_DEPTH_MARGIN_MAG = 0.5
# Reference ejecta/shell speed used only to frame the new-dust test. This is a stated assumption
# (order of magnitude for fast SN ejecta), not a measurement.
V_REF_KMS = 10000.0

# NEOWISE cuts and visit model
GAP_DAYS = 30.0
PRE_GAP_DAYS = 45.0
FLOOR = {1: 0.015, 2: 0.020}
HI_WINDOW_D = (300.0, 1000.0)
CTRL_RADIUS_DEG = 0.5
CTRL_W1_VEGA = (13.0, 15.7)
CTRL_DW1_MAX = 0.7
CTRL_N = 30
CTRL_MIN = 20
CTRL_CONE_ARCSEC = 4.0
TARGET_CONE_ARCSEC = 6.0
WISE_AB_MINUS_VEGA = {1: 2.699, 2: 3.339}  # Explanatory Supplement Sec. IV.4.h Table 3

C_CGS = 2.99792458e10
H_CGS = 6.62607015e-27
K_CGS = 1.380649e-16
SIGMA_SB = 5.670374419e-5
C_KMS = 299792.458
DAY_S = 86400.0
RNG_SEED = 20261217

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
OUT_JSON = SCRIPT_DIR / "results.json"


# ----------------------------------------------------------------------------------------------
# Fetch helpers: one directory per source, atomic writes, loud failures
# ----------------------------------------------------------------------------------------------
class FetchError(RuntimeError):
    pass


CACHE: pathlib.Path = pathlib.Path()
FETCH_LOG: list[dict] = []


def _get(url, params=None, data=None, timeout_s=120.0, retries=3):
    last = None
    for k in range(retries):
        try:
            if data is not None:
                r = requests.post(url, data=data, headers=UA, timeout=timeout_s)
            else:
                r = requests.get(url, params=params, headers=UA, timeout=timeout_s)
            if r.status_code in (429, 500, 502, 503, 504):
                last = FetchError(f"HTTP {r.status_code} from {url}")
                time.sleep(3 * (k + 1))
                continue
            if r.status_code != 200:
                raise FetchError(f"HTTP {r.status_code} from {url}: {r.text[:300]}")
            return r.content
        except requests.RequestException as e:
            last = e
            time.sleep(3 * (k + 1))
    raise FetchError(f"failed after {retries} tries: {url}: {last}")


def fetch(source, name, url, params=None, data=None, validate=None, timeout_s=120.0, retries=3):
    """Return bytes from cache/<source>/<name>, downloading if absent. validate(bytes) must raise on bad content."""
    d = CACHE / source
    d.mkdir(parents=True, exist_ok=True)
    p = d / name
    if p.exists() and p.stat().st_size > 0:
        b = p.read_bytes()
        if validate:
            validate(b)
        FETCH_LOG.append({"source": source, "file": name, "url": url, "cached": True, "bytes": len(b)})
        return b
    b = _get(url, params=params, data=data, timeout_s=timeout_s, retries=retries)
    if validate:
        validate(b)
    tmp = p.with_suffix(p.suffix + ".part")
    tmp.write_bytes(b)
    os.replace(tmp, p)
    FETCH_LOG.append({"source": source, "file": name, "url": url, "cached": False, "bytes": len(b)})
    return b


TAP_BUSY_RETRIES = 6
TAP_BUSY_WAIT_S = 60.0
TAP_BUSY_MARKERS = ("Could not get JDBC Connection", "too many clients", "Cannot get a connection")


def tap_csv(source, name, endpoint, adql, allow_empty=False, maxrec=200000, extra=None, timeout_s=900.0):
    data = {"QUERY": adql, "FORMAT": "csv", "LANG": "ADQL", "REQUEST": "doQuery", "MAXREC": str(maxrec)}
    if extra:
        data.update(extra)

    def ok(b):
        t = b.decode("utf-8", "replace")
        if t.lstrip().startswith("<"):
            raise FetchError(f"{source}/{name}: TAP returned XML (error/overflow): {t[:600]}")
        n = max(0, len(t.strip().splitlines()) - 1)
        if n == 0 and not allow_empty:
            raise FetchError(f"{source}/{name}: ZERO rows for {adql}")
        if n >= maxrec:
            raise FetchError(f"{source}/{name}: MAXREC {maxrec} reached, output truncated")

    # a TAP server that is out of database connections answers HTTP 200 with an XML error: retry that case only, then fail loudly
    for k in range(TAP_BUSY_RETRIES + 1):
        try:
            b = fetch(source, name, endpoint, data=data, validate=ok, timeout_s=timeout_s)
            break
        except FetchError as e:
            if k == TAP_BUSY_RETRIES or not any(m in str(e) for m in TAP_BUSY_MARKERS):
                raise
            FETCH_LOG.append({"source": source, "file": name, "url": endpoint, "cached": False, "bytes": 0, "busy_retry": k + 1})
            time.sleep(TAP_BUSY_WAIT_S * (k + 1))
    return pd.read_csv(io.BytesIO(b))


def sdss_sql(name, sql):
    url = "https://skyserver.sdss.org/dr18/SkyServerWS/SearchTools/SqlSearch"

    def ok(b):
        t = b.decode("utf-8", "replace")
        if not t.startswith("#Table1"):
            raise FetchError(f"SkyServer error for {name}: {t[:400]}")
        if len(t.strip().splitlines()) < 3:
            raise FetchError(f"SkyServer ZERO rows for {name}")

    b = fetch("sdss_skyserver_dr18", name, url, params={"cmd": sql, "format": "csv"}, validate=ok)
    return pd.read_csv(io.BytesIO(b), skiprows=1)


def jload(b):
    return json.loads(b.decode("utf-8"))


def nonempty_json(b):
    x = json.loads(b.decode("utf-8"))
    if x in (None, [], {}):
        raise FetchError("empty JSON")


# ----------------------------------------------------------------------------------------------
# Physics helpers
# ----------------------------------------------------------------------------------------------
def planck_nu(nu, T):
    x = H_CGS * nu / (K_CGS * T)
    with np.errstate(over="ignore"):
        return 2 * H_CGS * nu ** 3 / C_CGS ** 2 / np.expm1(x)


class Band:
    """Photon-counting band average <F_nu> = int F_nu T dlam/lam / int T dlam/lam (exact for flat F_nu)."""

    def __init__(self, lam_A, trans, pivot_A, name):
        m = trans > 0
        self.lam = lam_A[m] * 1e-8
        self.T = trans[m]
        self.nu = C_CGS / self.lam
        self.w = self.T / self.lam
        self.norm = np.trapezoid(self.w, self.lam)
        self.pivot_A = pivot_A
        self.name = name

    def avg(self, fnu_of_nu):
        return np.trapezoid(fnu_of_nu(self.nu) * self.w, self.lam) / self.norm


def svo_band(filter_id):
    url = "https://svo2.cab.inta-csic.es/theory/fps/fps.php"

    def ok(b):
        if b"<TABLE" not in b or b"Transmission" not in b:
            raise FetchError(f"SVO: no transmission table for {filter_id}")

    b = fetch("svo_fps", filter_id.replace("/", "_") + ".xml", url, params={"ID": filter_id}, validate=ok)
    from astropy.io.votable import parse
    vt = parse(io.BytesIO(b))
    tab = vt.get_first_table()
    arr = tab.array
    piv = None
    for p in tab.params:
        if p.name == "WavelengthPivot":
            piv = float(p.value)
    if piv is None:
        raise FetchError(f"SVO {filter_id}: no WavelengthPivot")
    return Band(np.asarray(arr["Wavelength"], float), np.asarray(arr["Transmission"], float), piv, filter_id)


def wlsq(x, y, e):
    """Weighted linear fit y = a x + b. Returns slope, its error (inflated by sqrt(chi2_red) if > 1), chi2_red, n."""
    w = 1 / e ** 2
    A = np.vstack([x, np.ones_like(x)]).T
    cov = np.linalg.inv(A.T @ (A * w[:, None]))
    beta = cov @ (A.T @ (w * y))
    res = y - A @ beta
    dof = max(len(x) - 2, 1)
    chi2r = float(np.sum(w * res ** 2) / dof)
    err = float(np.sqrt(cov[0, 0]) * max(1.0, math.sqrt(chi2r)))
    return float(beta[0]), err, chi2r, int(len(x)), float(np.sqrt(cov[0, 0]))


def rmad(a):
    a = np.asarray(a, float)
    return float(1.4826 * np.median(np.abs(a - np.median(a))))


# ----------------------------------------------------------------------------------------------
# NEOWISE light-curve helpers (cuts, visits, z-scores)
# ----------------------------------------------------------------------------------------------
def moon_str(x):
    return (str(int(x)) if pd.notna(x) else "NA").zfill(2)


def flag_table(d):
    ms = d["moon_masked"].map(moon_str)
    cuts = {
        "qual_frame<=0": d["qual_frame"] <= 0, "qi_fact<0.5": d["qi_fact"] < 0.5, "saa_sep<5": d["saa_sep"] < 5,
        "moon_masked!=00": ms != "00", "cc_flags!=0000": ~d["cc_flags"].astype(str).str.strip().isin(["0", "0000", "00"]),
        "nb>1": d["nb"] > 1, "na>0": d["na"] > 0, "w1rchi2>3": d["w1rchi2"] > 3,
        "w1sigmpro null": d["w1sigmpro"].isna(), "w2sigmpro null": d["w2sigmpro"].isna(),
    }
    notna = {c: int(d[c].notna().sum()) for c in ["qual_frame", "qi_fact", "saa_sep", "moon_masked", "cc_flags", "nb", "na",
                                                   "w1sat", "w2sat", "w1rchi2", "w1mpro", "w1sigmpro", "w2mpro", "w2sigmpro"]}
    return {"n_total": int(len(d)), "removed_by_flag_alone": {k: int(v.sum()) for k, v in cuts.items()}, "notna_counts": notna}


def apply_cuts(d, level):
    """Null flags fail the cut (never filled with zero)."""
    keep = pd.Series(True, index=d.index)
    if level in ("session", "strict"):
        keep &= (d["qual_frame"] > 0) & (d["qi_fact"] >= 0.5) & (d["saa_sep"] >= 5)
        keep &= d["moon_masked"].map(moon_str) == "00"
    if level == "strict":
        keep &= d["cc_flags"].astype(str).str.strip().isin(["0", "0000", "00"])
        keep &= (d["nb"] == 1) & (d["na"] == 0) & (d["w1sat"] == 0) & (d["w2sat"] == 0)
    return d[keep.fillna(False).astype(bool)]


def visit_groups(t):
    order = np.argsort(t)
    br = np.where(np.diff(t[order]) > GAP_DAYS)[0] + 1
    return [order[g] for g in np.split(np.arange(len(t)), br)]


def visits(d, band, floored, min_n=3):
    m, e = f"w{band}mpro", f"w{band}sigmpro"
    x = d[d[m].notna() & d[e].notna()].sort_values("mjd").reset_index(drop=True)
    if len(x) == 0:
        return []
    t = x["mjd"].to_numpy()
    f = WISE_F0_JY[band] * 1e6 * 10 ** (-0.4 * x[m].to_numpy())
    out = []
    for idx in visit_groups(t):
        if len(idx) < min_n:
            continue
        fv = f[idx]
        med = float(np.median(fv))
        sem = float(1.4826 * np.median(np.abs(fv - med)) / np.sqrt(len(idx)))
        out.append({"mjd": float(np.median(t[idx])), "n": int(len(idx)), "flux_ujy": med,
                    "err_ujy": max(sem, FLOOR[band] * med) if floored else sem, "sem_ujy": sem,
                    "ra_med": float(np.median(x["ra"].to_numpy()[idx])), "dec_med": float(np.median(x["dec"].to_numpy()[idx])),
                    "exp_flux_ujy": fv.tolist()})
    return out


def zscores(vis, t_peak):
    if not vis:
        raise ValueError("no visits")
    t = np.array([v["mjd"] for v in vis]); f = np.array([v["flux_ujy"] for v in vis]); e = np.array([v["err_ujy"] for v in vis])
    pre = t < t_peak - PRE_GAP_DAYS
    if pre.sum() < 4:
        raise ValueError(f"only {pre.sum()} pre-peak visits")
    B = float(np.median(f[pre])); sig = rmad(f[pre]); eB = 1.2533 * sig / np.sqrt(pre.sum())
    zm = (f - B) / np.sqrt(e ** 2 + eB ** 2); zs = (f - B) / sig
    post = t > t_peak
    res = {"baseline_ujy": B, "sigma_pre_scatter_ujy": sig, "err_baseline_ujy": float(eB), "n_pre": int(pre.sum()),
           "n_post": int(post.sum()),
           "visits": [{k: v[k] for k in ("mjd", "n", "flux_ujy", "err_ujy", "sem_ujy")} |
                      {"dt_days": float(v["mjd"] - t_peak), "excess_ujy": float(v["flux_ujy"] - B),
                       "frac_excess": float((v["flux_ujy"] - B) / B), "z_meas": float(a), "z_scat": float(b)}
                      for v, a, b in zip(vis, zm, zs)]}
    for nm, z in (("z_meas", zm), ("z_scat", zs)):
        res[f"pre_max_abs_{nm}"] = float(np.max(np.abs(z[pre])))
        i = int(np.argmax(np.where(post, z, -np.inf)))
        res[f"peak_post_{nm}"] = float(z[i]); res[f"peak_post_{nm}_dt"] = float(t[i] - t_peak)
        first = [float(t[j] - t_peak) for j in range(len(t)) if post[j] and z[j] >= 3]
        res[f"first_post_3sig_{nm}_dt"] = first[0] if first else None
        res[f"n_post_ge3_{nm}"] = int(np.sum(post & (z >= 3)))
    fr = (f - B) / B
    i = int(np.argmax(np.where(post, fr, -np.inf)))
    res["peak_frac_excess"] = float(fr[i]); res["peak_frac_excess_dt"] = float(t[i] - t_peak)
    res["peak_frac_excess_z_meas"] = float(zm[i]); res["peak_frac_excess_z_scat"] = float(zs[i])
    return res


def ctrl_stats(z):
    hi = [x["frac_excess"] for x in z["visits"] if HI_WINDOW_D[0] <= x["dt_days"] <= HI_WINDOW_D[1]]
    return {"S_frac": float(np.mean(hi)) if hi else None, "n_hi": len(hi), "S_zscat": z["peak_post_z_scat"],
            "S_zmeas": z["peak_post_z_meas"]}


# ----------------------------------------------------------------------------------------------
# Stages
# ----------------------------------------------------------------------------------------------
def stage_ztf(R, cosmo):
    obj = jload(fetch("alerce", "object.json", f"https://api.alerce.online/ztf/v1/objects/{ZTF_ID}", validate=nonempty_json))
    det = jload(fetch("alerce", "detections.json", f"https://api.alerce.online/ztf/v1/objects/{ZTF_ID}/detections",
                      validate=nonempty_json))
    nd = jload(fetch("alerce", "non_detections.json", f"https://api.alerce.online/ztf/v1/objects/{ZTF_ID}/non_detections",
                     validate=nonempty_json))
    probs = jload(fetch("alerce", "probabilities.json", f"https://api.alerce.online/ztf/v1/objects/{ZTF_ID}/probabilities",
                        validate=nonempty_json))
    R["ztf"] = {"alerce_object": {k: obj.get(k) for k in ("oid", "ndet", "ndethist", "ncovhist", "firstmjd", "lastmjd",
                                                          "meanra", "meandec")}}
    # classifier probabilities
    lc = sorted([p for p in probs if p["classifier_name"] == "lc_classifier_transient"], key=lambda p: p["ranking"])
    if not lc:
        raise FetchError("ALeRCE: no lc_classifier_transient probabilities")
    st = [p for p in probs if p["classifier_name"] == "stamp_classifier"]
    R["classifiers"] = {"alerce_lc_classifier_transient": [{"class": p["class_name"], "p": p["probability"],
                                                            "rank": p["ranking"], "version": p["classifier_version"]} for p in lc],
                        "alerce_stamp_classifier": [{"class": p["class_name"], "p": p["probability"], "rank": p["ranking"]}
                                                    for p in sorted(st, key=lambda p: p["ranking"])]}
    return det, nd, obj


def stage_dust(ra, dec):
    url = "https://irsa.ipac.caltech.edu/cgi-bin/DUST/nph-dust"

    def ok(b):
        if b"refPixelValueSFD" not in b:
            raise FetchError("IRSA DUST: no refPixelValueSFD")

    b = fetch("irsa_dust", "dust.xml", url, params={"locstr": f"{ra:.6f} {dec:.6f} equ j2000", "regSize": "2.0"}, validate=ok)
    t = b.decode()
    sfd = float(re.search(r"<refPixelValueSFD>\s*([0-9.]+)", t).group(1))
    sandf = float(re.search(r"<refPixelValueSandF>\s*([0-9.]+)", t).group(1))
    return {"ebv_sfd": sfd, "ebv_sandf": sandf, "A_g": SF11_R[1] * sfd, "A_r": SF11_R[2] * sfd,
            "R_coeffs": {"g": SF11_R[1], "r": SF11_R[2]}, "source": SF11_SOURCE}


def stage_legacy_host(ra, dec, sdss_ra, sdss_dec):
    half = 10.0 / 3600
    q = (f"SELECT ls_id,ra,dec,type,shape_r,sersic,ra_ivar,dec_ivar,flux_r,mag_r,maskbits FROM ls_dr10.tractor "
         f"WHERE ra BETWEEN {ra - half / math.cos(math.radians(dec)):.6f} AND {ra + half / math.cos(math.radians(dec)):.6f} "
         f"AND dec BETWEEN {dec - half:.6f} AND {dec + half:.6f}")
    t = tap_csv("noirlab_datalab", "tractor_box10.csv", "https://datalab.noirlab.edu/tap/sync", q)
    t = t[t.type != "PSF"].copy()
    from astropy.coordinates import SkyCoord
    s = SkyCoord(t.ra.values, t.dec.values, unit="deg").separation(SkyCoord(sdss_ra, sdss_dec, unit="deg")).arcsec
    i = int(np.argmin(s))
    h = t.iloc[i]
    return {"ls_id": int(h.ls_id), "ra": float(h.ra), "dec": float(h.dec), "type": str(h.type), "shape_r": float(h.shape_r),
            "sersic": float(h.sersic), "pos_err_arcsec": float(3600 * math.sqrt(1 / h.ra_ivar + 1 / h.dec_ivar)),
            "sep_from_sdss_fibre_arcsec": float(s[i])}


def stage_sdss(R, cosmo):
    p, m, f = SDSS_PLATE_MJD_FIBER
    so = sdss_sql("specobj.csv", f"SELECT specobjid,plate,mjd,fiberid,ra,dec,z,zerr,zwarning,class,subclass,run2d "
                                 f"FROM SpecObj WHERE plate={p} AND mjd={m} AND fiberid={f}")
    if len(so) != 1:
        raise FetchError(f"SpecObj: expected 1 row, got {len(so)}")
    s = so.iloc[0]
    sid = int(s.specobjid)
    lines = ["h_beta", "oiii_5007", "oi_6300", "h_alpha", "nii_6584", "sii_6717", "sii_6731"]
    cols = ",".join([f"l.{k}_flux,l.{k}_flux_err" for k in lines]) + ",l.h_alpha_reqw,l.h_alpha_reqw_err,l.sigma_balmer,l.sigma_forbidden"
    ln = sdss_sql("galspecline.csv", f"SELECT {cols} FROM galSpecLine l WHERE l.specobjid={sid}")
    ex = sdss_sql("galspecextra.csv", f"SELECT bptclass,lgm_tot_p50,sfr_tot_p50 FROM galSpecExtra WHERE specobjid={sid}")
    po = sdss_sql("port.csv", f"SELECT bpt,Flux_Ha_6562,Flux_Hb_4861,Flux_OIII_5006,Flux_NII_6583,EW_Ha_6562 "
                              f"FROM emissionLinesPort WHERE specobjid={sid}")
    # MPA-JHU error scale factors, parsed from their DR7 page
    page = fetch("mpajhu_page", "raw_data.html", "https://wwwmpa.mpa-garching.mpg.de/SDSS/DR7/raw_data.html",
                 validate=lambda b: None if b"Scale uncertainty" in b else (_ for _ in ()).throw(FetchError("MPA-JHU page changed")))
    txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", page.decode("latin-1")))
    names = {"h_beta": r"Hbeta", "oiii_5007": r"\[O III\]5007", "oi_6300": r"\[O I\]6300", "h_alpha": r"Halpha",
             "nii_6584": r"\[N II\]6584", "sii_6717": r"\[S II\]6716", "sii_6731": r"\[S II\]6731"}
    scale = {}
    for k, rx in names.items():
        mm = re.search(rx + r"\s+([0-9.]+)", txt)
        if not mm:
            raise FetchError(f"MPA-JHU scale factor not found for {k}")
        scale[k] = float(mm.group(1))
    L = ln.iloc[0]
    F = {k: float(L[f"{k}_flux"]) for k in lines}
    E = {k: float(L[f"{k}_flux_err"]) * scale[k] for k in lines}
    F["sii"] = F["sii_6717"] + F["sii_6731"]; E["sii"] = math.hypot(E["sii_6717"], E["sii_6731"])
    snr = {k: F[k] / E[k] for k in F}

    def lr(a, b):
        return math.log10(F[a] / F[b]), math.hypot(E[a] / F[a], E[b] / F[b]) / math.log(10)

    x_n2, ex_n2 = lr("nii_6584", "h_alpha"); y_o3, ey_o3 = lr("oiii_5007", "h_beta"); x_s2, ex_s2 = lr("sii", "h_alpha")
    o3_ul = F["oiii_5007"] + 3 * E["oiii_5007"] if snr["oiii_5007"] < 3 else None
    y_o3_ul = math.log10(o3_ul / F["h_beta"]) if o3_ul else None
    oi_ul = max(F["oi_6300"], 0) + 3 * E["oi_6300"] if snr["oi_6300"] < 3 else None
    x_o1 = math.log10((oi_ul or F["oi_6300"]) / F["h_alpha"])
    kauff = lambda x: 0.61 / (x - 0.05) + 1.3          # Kauffmann et al. 2003
    kew_n2 = lambda x: 0.61 / (x - 0.47) + 1.19        # Kewley et al. 2001
    kew_s2 = lambda x: 0.72 / (x - 0.32) + 1.30
    kew_o1 = lambda x: 0.73 / (x + 0.59) + 1.33
    y_cls = y_o3_ul if y_o3_ul is not None else y_o3
    n2 = "star-forming" if (x_n2 < 0.05 and y_cls < kauff(x_n2)) else ("composite" if (x_n2 < 0.47 and y_cls < kew_n2(x_n2)) else "AGN")
    s2 = "star-forming" if (x_s2 < 0.32 and y_cls < kew_s2(x_s2)) else "AGN/LINER"
    o1 = "star-forming" if (x_o1 < -0.59 and y_cls < kew_o1(x_o1)) else "AGN/LINER"
    ew = -float(L.h_alpha_reqw); ew_err = float(L.h_alpha_reqw_err)
    whan = "passive" if ew < 0.5 else ("retired" if ew < 3 else ("star-forming" if x_n2 < -0.4 else ("strong AGN" if ew > 6 else "weak AGN")))
    z = float(s.z)
    dl = cosmo.luminosity_distance(z).to("Mpc").value
    kpc_per_arcsec = cosmo.kpc_proper_per_arcmin(z).value / 60.0
    bptmap = {1: "star-forming", 2: "low S/N star-forming", 3: "composite", 4: "AGN (non-LINER)", 5: "low S/N LINER", -1: "unclassifiable"}
    R["host"] = {
        "sdss": {"plate_mjd_fiber": [int(s.plate), int(s.mjd), int(s.fiberid)], "specobjid": str(sid), "ra": float(s.ra),
                 "dec": float(s.dec), "z": z, "zerr": float(s.zerr), "zwarning": int(s.zwarning), "class": str(s["class"]),
                 "subclass": str(s.subclass), "run2d": str(s.run2d)},
        "lines_1e-17cgs": {k: {"flux": F[k], "err_scaled": E[k], "snr": snr[k]} for k in F},
        "mpajhu_err_scale": scale,
        "log_nii_ha": x_n2, "log_nii_ha_err": ex_n2, "log_oiii_hb": y_o3, "log_oiii_hb_err": ey_o3,
        "log_oiii_hb_3sig_upper": y_o3_ul, "log_sii_ha": x_s2, "log_sii_ha_err": ex_s2, "log_oi_ha_3sig_upper": x_o1,
        "kauffmann03_at_x": kauff(x_n2), "kewley01_at_x": kew_n2(x_n2), "dex_below_kauffmann": kauff(x_n2) - y_cls,
        "class_N2_BPT": n2, "class_S2_BPT": s2, "class_O1_BPT": o1, "ew_halpha_A": ew, "ew_halpha_err_A": ew_err,
        "class_WHAN": whan, "whan_x_minus_boundary_dex": x_n2 + 0.4,
        "mpajhu_bptclass": int(ex.iloc[0].bptclass), "mpajhu_bptclass_meaning": bptmap.get(int(ex.iloc[0].bptclass), "?"),
        "mpajhu_logmstar": float(ex.iloc[0].lgm_tot_p50), "mpajhu_logsfr": float(ex.iloc[0].sfr_tot_p50),
        "portsmouth_bpt": str(po.iloc[0].bpt), "sigma_balmer_kms": float(L.sigma_balmer),
        "sigma_forbidden_kms": float(L.sigma_forbidden),
        "cosmology": "astropy Planck18", "D_L_Mpc": float(dl), "kpc_per_arcsec": float(kpc_per_arcsec),
        "kpc_per_5arcsec": float(5 * kpc_per_arcsec),
        "distance_modulus": float(5 * math.log10(dl * 1e5)),
        "citations": {"BPT": "Kauffmann et al. 2003; Kewley et al. 2001", "WHAN": "Cid Fernandes et al. 2011",
                      "MPA-JHU err scale": "wwwmpa.mpa-garching.mpg.de/SDSS/DR7/raw_data.html"},
    }
    return z, dl, kpc_per_arcsec, float(s.ra), float(s.dec)


def stage_superphot(R):
    rec = jload(fetch("zenodo_superphot", "record.json", f"https://zenodo.org/api/records/{SUPERPHOT_ZENODO_RECORD}",
                      validate=nonempty_json))
    files = {f["key"]: f for f in rec["files"]}
    if SUPERPHOT_FILE not in files:
        raise FetchError(f"{SUPERPHOT_FILE} not in Zenodo record")
    link = files[SUPERPHOT_FILE]["links"]["self"]
    b = fetch("zenodo_superphot", SUPERPHOT_FILE, link, validate=lambda b: None if b"Superphot+" in b[:400]
              else (_ for _ in ()).throw(FetchError("unexpected MRT header")))
    txt = b.decode("utf-8", "replace").splitlines()
    # parse byte-by-byte description
    spec = []
    for l in txt:
        mm = re.match(r"^\s*(\d+)-\s*(\d+)\s+(\S+)\s+(\S+)\s+(\S.*?)(?:\s{2,}|\s+(?=\[))(.*)$", l)
        if mm:
            spec.append((int(mm.group(1)), int(mm.group(2)), mm.group(5).strip(), mm.group(6).strip()))
    if len(spec) < 9:
        raise FetchError(f"MRT byte description not parsed ({len(spec)} columns)")
    row = [l for l in txt if l.startswith(ZTF_ID)]
    if len(row) != 1:
        raise FetchError(f"Superphot+: {len(row)} rows for {ZTF_ID}")
    vals = {lab: row[0][a - 1:b].strip() for a, b, lab, _ in spec}
    probs = {lab: float(v) for lab, v in vals.items() if lab.startswith("$p(")}
    clean = {re.sub(r"[\$\\{}]|mathrm", "", k).replace("p(", "").replace(")", "").strip(): v for k, v in probs.items()}
    top = max(clean, key=clean.get)
    R["classifiers"]["superphot_plus"] = {"probabilities": clean, "top_class": top, "p_top": clean[top],
                                          "fit_reduced_chi2": float(vals[[l for l in vals if "chi" in l][0]]),
                                          "alerce_label_column": vals[[l for l in vals if "ALeRCE" in l][0]],
                                          "iau_name": vals[[l for l in vals if "IAU" in l][0]],
                                          "source": SUPERPHOT_CITATION, "file": SUPERPHOT_FILE}


def stage_ztf_analysis(R, det, nd, dust, z, dl, kpc_as, host, bands):
    rows0 = [d for d in det if d["fid"] in (1, 2) and d["magpsf"] is not None and d.get("isdiffpos") in (1, "1", "t", True)]
    seen, rows = set(), []
    for d in sorted(rows0, key=lambda d: (d["mjd"], d["fid"], d["candid"])):
        k = (round(d["mjd"], 5), d["fid"])
        if k not in seen:
            seen.add(k); rows.append(d)
    n_dup = len(rows0) - len(rows)
    if len(rows) < 10:
        raise ValueError(f"only {len(rows)} usable ZTF detections")
    mjd = np.array([d["mjd"] for d in rows]); fid = np.array([d["fid"] for d in rows])
    A = {1: dust["A_g"], 2: dust["A_r"]}
    m = np.array([d["magpsf"] - A[d["fid"]] for d in rows]); e = np.array([d["sigmapsf"] for d in rows])
    mu = 5 * math.log10(dl * 1e5)
    kcorr = -2.5 * math.log10(1 + z)  # flat-F_nu K-correction: M = m - mu - K
    out = {"n_det": int(len(rows)), "n_g": int((fid == 1).sum()), "n_r": int((fid == 2).sum()),
           "n_det_all": int(len(det)), "n_isdiffpos_neg": int(sum(1 for d in det if d.get("isdiffpos") not in (1, "1", "t", True))),
           "mjd_first": float(mjd.min()), "mjd_last": float(mjd.max()), "K_corr_mag": kcorr,
           "K_corr_rule": "K = -2.5 log10(1+z) (flat F_nu across the band)", "mu": mu, "dust": dust,
           "n_duplicates_removed": n_dup, "dedupe_rule": "repeat alerts with the same (MJD to 1e-5 d, filter) kept once",
           "alert_bias_note": "alert photometry only: late faint epochs are detections above the alert threshold, biased bright"}
    pk = {}
    for f, n in ((1, "g"), (2, "r")):
        s = fid == f
        i = np.argmin(m[s])
        pk[f] = (float(mjd[s][i]), float(m[s][i]), float(e[s][i]))
        out[f"peak_{n}"] = {"mjd": pk[f][0], "mag_mwcorr": pk[f][1], "err": pk[f][2], "M": pk[f][1] - mu - kcorr,
                            "rule": "brightest alert detection"}
    t_peak = pk[2][0]
    out["t_peak_mjd_r"] = t_peak
    from astropy.time import Time
    out["first_det_date"] = Time(float(mjd.min()), format="mjd").iso[:10]
    out["last_det_date"] = Time(float(mjd.max()), format="mjd").iso[:10]
    out["r_peak_date"] = Time(float(t_peak), format="mjd").iso[:10]
    pre_nd = [x for x in nd if x["mjd"] < mjd.min()]
    last_nd = max(x["mjd"] for x in pre_nd) if pre_nd else None
    out["last_nondet_before_first_det_mjd"] = last_nd
    out["last_nondet_limit_mag"] = [x["diffmaglim"] for x in pre_nd if x["mjd"] == last_nd][0] if last_nd else None
    first_mag = float(m[np.argmin(mjd)] + A[int(fid[np.argmin(mjd)])])  # as observed (no MW correction), to compare with limits
    deep = [x for x in pre_nd if x["diffmaglim"] is not None and x["diffmaglim"] >= first_mag + ZTF_NONDET_DEPTH_MARGIN_MAG]
    out["first_det_mag_obs"] = first_mag
    out["deepest_prior_nondet_mag"] = max(x["diffmaglim"] for x in pre_nd) if pre_nd else None
    out["last_deep_nondet_mjd"] = max(x["mjd"] for x in deep) if deep else None
    out["explosion_limit_weak"] = not deep
    out["nondet_rule"] = f"a non-detection anchors the explosion only if its limit is >= {ZTF_NONDET_DEPTH_MARGIN_MAG} mag deeper than the first detection"
    out["rise_first_det_to_rpeak_rest_d"] = (t_peak - mjd.min()) / (1 + z)
    out["last_det_rest_d_after_rpeak"] = (mjd.max() - t_peak) / (1 + z)
    out["last_det_M_r"] = float(m[fid == 2][np.argmax(mjd[fid == 2])] - mu - kcorr)
    # synthetic BB colours through the real ZTF filters (observed frame, redshifted BB)
    bg, br = bands["g"], bands["r"]

    def gr_bb(T):
        fg = bg.avg(lambda nu: planck_nu(nu * (1 + z), T)); fr = br.avg(lambda nu: planck_nu(nu * (1 + z), T))
        return -2.5 * math.log10(fg / fr)

    Tg = np.logspace(math.log10(2500), math.log10(2e5), 500)
    GR = np.array([gr_bb(T) for T in Tg])
    if not np.all(np.diff(GR) < 0):
        raise ValueError("g-r(T) not monotonic")

    def T_of(c):
        if c <= GR.min():
            return float("inf")
        if c >= GR.max():
            return float(Tg[0])
        return float(np.interp(c, GR[::-1], Tg[::-1]))

    pairs = []
    for i in np.where(fid == 1)[0]:
        j = np.where((fid == 2) & (np.abs(mjd - mjd[i]) < 1.0))[0]
        if not len(j):
            continue
        jj = j[np.argmin(np.abs(mjd[j] - mjd[i]))]
        gr = float(m[i] - m[jj]); egr = float(math.hypot(e[i], e[jj]))
        T = T_of(gr)
        # BB radius & luminosity from the r flux at this T
        fr_obs = 3631e-23 * 10 ** (-0.4 * m[jj])
        Bbar = br.avg(lambda nu: planck_nu(nu * (1 + z), T))
        Rph = math.sqrt(fr_obs * (dl * 3.0857e24) ** 2 / ((1 + z) * math.pi * Bbar))
        pairs.append({"mjd": float(mjd[i]), "t_rest": float((mjd[i] - t_peak) / (1 + z)), "gr": gr, "egr": egr, "T": T,
                      "T_lo": T_of(gr + egr), "T_hi": T_of(gr - egr), "R_cm": Rph, "L_erg_s": 4 * math.pi * Rph ** 2 * SIGMA_SB * T ** 4})
    tp = np.array([p["t_rest"] for p in pairs]); cp = np.array([p["gr"] for p in pairs]); ec = np.array([p["egr"] for p in pairs])
    post = tp >= 0
    sl, sle, chi2r, npair, sle_formal = wlsq(tp[post], cp[post], ec[post])
    ip = int(np.argmin(np.abs(tp)))
    ipg = int(np.argmin(np.abs(np.array([p["mjd"] for p in pairs]) - pk[1][0])))
    ifirst = int(np.argmin(tp))
    late = [p for p in pairs if p["t_rest"] > 150]
    out["colour"] = {"pairs": pairs, "n_pairs": len(pairs), "n_pairs_post": npair, "slope_mag_per_100d": 100 * sl,
                     "slope_err_mag_per_100d": 100 * sle, "slope_err_formal": 100 * sle_formal, "slope_chi2_red": chi2r,
                     "slope_sigma": sl / sle, "at_peak": pairs[ip], "at_g_peak": pairs[ipg], "first_pair": pairs[ifirst],
                     "late_median_T": float(np.median([p["T"] for p in late])) if late else None,
                     "late_median_gr": float(np.median([p["gr"] for p in late])) if late else None,
                     "late_window_rest_d": 150, "rule": "same-night pairs: nearest r within 1.0 d of each g; T from synthetic "
                     "g-r of a redshifted blackbody through the SVO ZTF g/r curves"}
    # optical BB energy over the sampled span (lower limit in time; BB only)
    tt = np.array([p["t_rest"] for p in pairs]) * DAY_S; Ll = np.array([p["L_erg_s"] for p in pairs])
    o = np.argsort(tt)
    out["colour"]["L_opt_peak_pair_erg_s"] = pairs[ip]["L_erg_s"]
    out["colour"]["E_opt_sampled_erg"] = float(np.trapezoid(Ll[o], tt[o]))
    out["colour"]["E_opt_span_rest_d"] = [float(tt.min() / DAY_S), float(tt.max() / DAY_S)]
    il = int(np.argmax(Ll))
    out["colour"]["L_opt_max_pair_erg_s"] = float(Ll[il]); out["colour"]["L_opt_max_pair_T"] = float(pairs[il]["T"])
    out["colour"]["L_opt_max_pair_t_rest"] = float(pairs[il]["t_rest"])
    # blackbody K-correction for the r band at the r-peak colour temperature: m = M + mu + K
    Tk = pairs[ip]["T"]
    K_bb = -2.5 * math.log10((1 + z) * br.avg(lambda nu: planck_nu(nu * (1 + z), Tk)) / br.avg(lambda nu: planck_nu(nu, Tk)))
    out["peak_r"]["K_bb"] = K_bb; out["peak_r"]["M_bbK"] = pk[2][1] - mu - K_bb; out["peak_r"]["K_bb_T"] = Tk
    out["peak_r"]["M_bbK_minus_M"] = (pk[2][1] - mu - K_bb) - out["peak_r"]["M"]
    # decline rates
    dec_ = {}
    for f, n in ((1, "g"), (2, "r")):
        s = (fid == f) & (mjd > pk[f][0])
        tt_ = (mjd[s] - pk[f][0]) / (1 + z)
        for lo, hi in ((0, 60), (60, 200), (200, 600)):
            q = (tt_ >= lo) & (tt_ < hi)
            if q.sum() >= 3:
                b, be, c2, nn, _ = wlsq(tt_[q], m[s][q], e[s][q])
                dec_[f"{n}_{lo}_{hi}"] = {"mag_per_100d": 100 * b, "err": 100 * be, "n": nn, "chi2_red": c2}
    out["decline"] = dec_
    # offset from the host nucleus
    ra = np.array([d["ra"] for d in rows]); de = np.array([d["dec"] for d in rows])
    dra = (ra - host["ra"]) * math.cos(math.radians(host["dec"])) * 3600; dde = (de - host["dec"]) * 3600
    r = np.hypot(dra, dde)

    def offs(mask):
        mx, my = dra[mask].mean(), dde[mask].mean(); sx, sy = dra[mask].std(ddof=1), dde[mask].std(ddof=1); n = int(mask.sum())
        off = math.hypot(mx, my)
        return {"n": n, "dE": float(mx), "dN": float(my), "off": off,
                "err": float(math.hypot(sx * mx, sy * my) / off / math.sqrt(n)),
                "frac_within_0p5": float((r[mask] < 0.5).mean()), "min_sep": float(r[mask].min()), "median_sep": float(np.median(r[mask]))}

    allm = np.ones(len(rows), bool)
    oa, og, orr = offs(allm), offs(fid == 1), offs(fid == 2)
    sys_mag = abs(og["off"] - orr["off"])
    gr_vec = math.hypot(og["dE"] - orr["dE"], og["dN"] - orr["dN"])
    sysr = gr_vec  # round 3: the full vector g-r position difference is the systematic
    tot = math.hypot(oa["err"], sysr, host["pos_err_arcsec"])
    dn = {n: float(np.nanmedian([d["distnr"] for d in rows if d["fid"] == f and d.get("distnr") is not None])) for f, n in ((1, "g"), (2, "r"))}
    snr10 = np.array([d["sigmapsf"] < 0.1086 for d in rows])
    out["offset"] = {"all": oa, "g": og, "r": orr, "snr_gt10": offs(snr10), "sys_full_gr_diff": sys_mag, "gr_vector_diff": gr_vec, "sys_used": sysr,
                     "distnr_median": dn, "host_pos_err": host["pos_err_arcsec"],
                     "err_total": tot, "sigma": oa["off"] / tot, "kpc": oa["off"] * kpc_as, "kpc_err": tot * kpc_as,
                     "off_nuclear": oa["off"] / tot >= OFFSET_SIGMA_MIN,
                     "n_within_0p5": int((r < 0.5).sum()), "host": host,
                     "rule": "mean of per-detection ALeRCE positions minus Legacy DR10 Tractor host centre; "
                             "error = SEM (+) the vector g-r position difference (+) host position error; distnr = ZTF distance to the "
                             "nearest reference-image source"}
    out["detections_table"] = [{"mjd": float(a), "fid": int(b), "mag": float(c), "err": float(d)} for a, b, c, d in zip(mjd, fid, m, e)]
    R["ztf"].update(out)
    return t_peak


def neowise_fetch(ra, dec, name, radius_as, source="irsa_tap_neowise"):
    q = (f"SELECT * FROM neowiser_p1bs_psd WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra:.7f},{dec:.7f},{radius_as / 3600:.7f}))=1")
    return tap_csv(source, name, "https://irsa.ipac.caltech.edu/TAP/sync", q)


def stage_controls(ra, dec, host):
    half = CTRL_RADIUS_DEG
    fmin = 10 ** ((22.5 - (CTRL_W1_VEGA[1] + WISE_AB_MINUS_VEGA[1])) / 2.5)
    fmax = 10 ** ((22.5 - (CTRL_W1_VEGA[0] + WISE_AB_MINUS_VEGA[1])) / 2.5)
    q = (f"SELECT ls_id,ra,dec,type,flux_r,flux_w1,flux_w2,shape_r,fracflux_w1,maskbits FROM ls_dr10.tractor WHERE "
         f"'t'=q3c_radial_query(ra,dec,{ra:.6f},{dec:.6f},{half}) AND flux_w1 BETWEEN {fmin:.3f} AND {fmax:.3f}")
    t = tap_csv("noirlab_datalab", "tractor_ctrl_field.csv", "https://datalab.noirlab.edu/tap/sync", q)
    qa = (f"SELECT designation,ra,dec,w1mpro,w2mpro,nb,cc_flags,ext_flg FROM allwise_p3as_psd WHERE "
          f"CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra:.6f},{dec:.6f},{half}))=1 AND w1mpro BETWEEN {CTRL_W1_VEGA[0]} AND {CTRL_W1_VEGA[1]}")
    a = tap_csv("irsa_tap_allwise", "allwise_ctrl_field.csv", "https://irsa.ipac.caltech.edu/TAP/sync", qa)
    tw = tap_csv("irsa_tap_allwise", "allwise_target.csv", "https://irsa.ipac.caltech.edu/TAP/sync",
                 f"SELECT designation,ra,dec,w1mpro,w2mpro,nb,cc_flags,ext_flg FROM allwise_p3as_psd WHERE "
                 f"CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra:.6f},{dec:.6f},{TARGET_CONE_ARCSEC / 3600}))=1")
    if len(tw) != 1:
        raise ValueError(f"AllWISE target cone: {len(tw)} rows (expected 1)")
    W1_T = float(tw.iloc[0].w1mpro)
    from astropy.coordinates import SkyCoord
    w1v = 22.5 - 2.5 * np.log10(t.flux_w1.clip(lower=1e-3)) - WISE_AB_MINUS_VEGA[1]
    w2v = 22.5 - 2.5 * np.log10(t.flux_w2.clip(lower=1e-3)) - WISE_AB_MINUS_VEGA[2]
    t = t.assign(w1w2_vega=w1v - w2v)
    sel = (t.type != "PSF") & (t.shape_r >= 1.0) & (t.maskbits == 0) & (t.fracflux_w1 < 0.1) & (t.w1w2_vega < 0.65)
    ts = t[sel].reset_index(drop=True)
    ct = SkyCoord(ts.ra.values, ts.dec.values, unit="deg"); ca = SkyCoord(a.ra.values, a.dec.values, unit="deg")
    idx, sep, _ = ct.match_to_catalog_sky(ca)
    ts["aw_sep"] = sep.arcsec
    for c in ("designation", "w1mpro", "nb", "cc_flags"):
        ts["aw_" + c] = a[c].values[idx]
    ts["dist_arcmin"] = SkyCoord(ra, dec, unit="deg").separation(ct).arcmin
    ok = (ts.aw_sep < 2) & (ts.aw_nb == 1) & ts.aw_cc_flags.astype(str).isin(["0", "0000"]) & \
         ((ts.aw_w1mpro - W1_T).abs() <= CTRL_DW1_MAX) & (ts.dist_arcmin > 0.5)
    c = ts[ok].copy()
    c["dw1"] = (c.aw_w1mpro - W1_T).abs()
    c = c.sort_values(["dw1", "ls_id"]).head(CTRL_N).reset_index(drop=True)
    if len(c) < CTRL_MIN:
        raise ValueError(f"only {len(c)} controls (< {CTRL_MIN})")
    log = {"n_tractor": int(len(t)), "n_after_tractor_cuts": int(sel.sum()), "n_after_allwise_match": int(ok.sum()),
           "n_selected": int(len(c)), "W1_target_allwise": W1_T,
           "rule": (f"Legacy DR10 Tractor within {CTRL_RADIUS_DEG} deg with W1(Vega) {CTRL_W1_VEGA[0]}-{CTRL_W1_VEGA[1]}; type != PSF, "
                    f"shape_r >= 1\", maskbits = 0, fracflux_w1 < 0.1, W1-W2(Vega) < 0.65; AllWISE match < 2\" with nb = 1, "
                    f"cc_flags = 0000, |W1 - W1_target| <= {CTRL_DW1_MAX}; > 0.5' from target; keep the {CTRL_N} closest in W1 "
                    f"(ties by ls_id)")}

    def one(row):
        return row.ls_id, neowise_fetch(row.ra, row.dec, f"ctrl_{row.ls_id}.csv", CTRL_CONE_ARCSEC, source="irsa_tap_neowise_controls")

    with ThreadPoolExecutor(6) as ex:
        res = list(ex.map(one, list(c.itertuples())))
    return c, {k: v for k, v in res}, log, tw.iloc[0].to_dict()


def stage_neowise(R, ra, dec, t_peak, host, z, dl):
    d = neowise_fetch(ra, dec, "target_6arcsec.csv", TARGET_CONE_ARCSEC)
    if d.duplicated(["scan_id", "frame_num"]).sum():
        raise ValueError("duplicate NEOWISE frame rows: cone contains more than one source")
    nw = {"n_rows": int(len(d)), "flags": flag_table(d), "cuts": {}}
    for lev in ("session", "strict"):
        dd = apply_cuts(d, lev)
        nw["cuts"][lev] = {"n_exposures": int(len(dd))}
        for band in (1, 2):
            for fl in (False, True):
                vv = visits(dd, band, fl)
                zz_ = zscores(vv, t_peak)
                zz_["loo_pre_max_abs_z_scat"] = loo_null(vv, t_peak)
                nw["cuts"][lev][f"w{band}_{'floored' if fl else 'unfloored'}"] = zz_
    dS = apply_cuts(d, "session")
    # controls
    ctrl, ctrl_lc, clog, aw = stage_controls(ra, dec, host)
    nw["allwise_target"] = {k: (v.item() if hasattr(v, "item") else v) for k, v in aw.items()}
    nw["controls_selection"] = clog
    nw["controls_order"] = [str(x) for x in ctrl.ls_id]
    nw["controls_pos"] = [[str(r_.ls_id), float(r_.ra), float(r_.dec)] for r_ in ctrl.itertuples()]
    data = {}
    for name, dd in [("target", d)] + [(str(k), v) for k, v in ctrl_lc.items()]:
        dd = apply_cuts(dd, "session")
        rec = {}
        for band in (1, 2):
            for fl in (False, True):
                key = f"w{band}_{'floored' if fl else 'unfloored'}"
                z_ = zscores(visits(dd, band, fl), t_peak)
                rec[key] = ctrl_stats(z_)
                rec[key + "_visits"] = [(x["mjd"], x["frac_excess"], x["excess_ujy"]) for x in z_["visits"]]
        rec["vis_w1"] = visits(dd, 1, False)
        data[name] = rec
    rank = {}
    for key in ("w1_floored", "w1_unfloored", "w2_floored", "w2_unfloored"):
        for s in ("S_frac", "S_zscat", "S_zmeas"):
            cv = np.array([data[c][key][s] for c in data if c != "target" and data[c][key][s] is not None])
            tv = data["target"][key][s]
            rank[f"{key}:{s}"] = {"target": tv, "n_ctrl": int(len(cv)), "ctrl_median": float(np.median(cv)),
                                  "ctrl_max": float(np.max(cv)), "n_ctrl_ge_target": int(np.sum(cv >= tv))}
    nw["controls_rank"] = rank
    nw["n_controls"] = len(data) - 1
    cm = []
    for band in (1, 2):
        key = f"w{band}_floored_visits"
        for (t, fr, ex) in data["target"][key]:
            vals = [next(x[1] for x in data[c][key] if abs(x[0] - t) < 10) for c in data
                    if c != "target" and any(abs(x[0] - t) < 10 for x in data[c][key])]
            cm.append({"band": band, "dt": t - t_peak, "target_frac": fr, "n_ctrl": len(vals),
                       "ctrl_median_frac": float(np.median(vals)), "ctrl_p16": float(np.percentile(vals, 16)),
                       "ctrl_p84": float(np.percentile(vals, 84))})
    nw["common_mode"] = cm
    nw["control_visits_frac"] = {c: {"w1": [(x[0] - t_peak, x[1]) for x in data[c]["w1_floored_visits"]],
                                     "w2": [(x[0] - t_peak, x[1]) for x in data[c]["w2_floored_visits"]]} for c in data if c != "target"}
    # catalog light-centroid shift (target minus per-visit median of controls)
    def offsets(vis):
        t = np.array([v["mjd"] for v in vis]); rr = np.array([v["ra_med"] for v in vis]); dd_ = np.array([v["dec_med"] for v in vis])
        pre = t < t_peak - PRE_GAP_DAYS
        r0, d0 = np.median(rr[pre]), np.median(dd_[pre])
        return t, (rr - r0) * 3600 * math.cos(math.radians(d0)), (dd_ - d0) * 3600

    from astropy.coordinates import SkyCoord
    hs, ts_ = SkyCoord(host["ra"], host["dec"], unit="deg"), SkyCoord(ra, dec, unit="deg")
    dra, ddec = hs.spherical_offsets_to(ts_)
    vec = np.array([dra.arcsec, ddec.arcsec]); u = vec / np.linalg.norm(vec)
    tt, tE, tN = offsets(data["target"]["vis_w1"])
    co = {c: offsets(data[c]["vis_w1"]) for c in data if c != "target"}

    def corrected(t, E, N, others):
        cE, cN = [], []
        for i, ti in enumerate(t):
            oe = [o[1][np.argmin(np.abs(o[0] - ti))] for o in others if np.min(np.abs(o[0] - ti)) < 10]
            on = [o[2][np.argmin(np.abs(o[0] - ti))] for o in others if np.min(np.abs(o[0] - ti)) < 10]
            cE.append(E[i] - np.median(oe)); cN.append(N[i] - np.median(on))
        return np.array(cE), np.array(cN)

    cE, cN = corrected(tt, tE, tN, list(co.values()))
    dtt = tt - t_peak
    hi = (dtt >= HI_WINDOW_D[0]) & (dtt <= HI_WINDOW_D[1]); pre = dtt < -PRE_GAP_DAYS
    mE, mN = cE[hi].mean(), cN[hi].mean()
    eE, eN = np.std(cE[pre], ddof=1) / math.sqrt(hi.sum()), np.std(cN[pre], ddof=1) / math.sqrt(hi.sum())
    frac_hi = data["target"]["w1_floored"]["S_frac"]
    null = []
    for c, (t2, e2, n2) in co.items():
        ce_, cn_ = corrected(t2, e2, n2, [v for k, v in co.items() if k != c])
        h = ((t2 - t_peak) >= HI_WINDOW_D[0]) & ((t2 - t_peak) <= HI_WINDOW_D[1])
        null.append(float(math.hypot(ce_[h].mean(), cn_[h].mean())))
    nw["centroid"] = {"expected_vec_EN": vec.tolist(), "shift_EN": [float(mE), float(mN)], "err_EN": [float(eE), float(eN)],
                      "along": float(mE * u[0] + mN * u[1]), "along_err": float(math.hypot(eE * u[0], eN * u[1])),
                      "perp": float(-mE * u[1] + mN * u[0]), "perp_err": float(math.hypot(eE * u[1], eN * u[0])),
                      "predicted_offnuclear": float(frac_hi / (1 + frac_hi) * np.linalg.norm(vec)),
                      "ctrl_abs_shift_median": float(np.median(null)), "ctrl_abs_shift_max": float(np.max(null)),
                      "n_ctrl_ge_target": int(sum(x >= math.hypot(mE, mN) for x in null)), "target_abs": float(math.hypot(mE, mN)),
                      "rule": "per-visit median W1-detection position minus the pre-peak median, minus the median control offset "
                              "at the same visit; mean over +300..+1000 d visits; error from pre-peak visit scatter / sqrt(N_hi). "
                              "Predicted shift = f/(1+f) x |transient - nucleus| with f = mean W1 fractional excess."}
    R["neowise"] = nw
    return dS, data


def stage_dust_fit(R, dS, t_peak, z, dl, bands, nboot, last_nondet_mjd):
    rng = np.random.default_rng(RNG_SEED)
    D = dl * 3.0857e24
    b1, b2 = bands["W1"], bands["W2"]
    v1, v2 = visits(dS, 1, False), visits(dS, 2, False)
    z1 = zscores(v1, t_peak); z2 = zscores(v2, t_peak)
    sig_sys = {}
    for b, zz, vv in ((1, z1, v1), (2, z2, v2)):
        pre_sem = [v["sem_ujy"] for v in vv if v["mjd"] < t_peak - PRE_GAP_DAYS]
        sig_sys[b] = math.sqrt(max(zz["sigma_pre_scatter_ujy"] ** 2 - np.median(pre_sem) ** 2, 0.0))

    def model_flux(T, beta, band):
        # observed band-averaged F_nu for unit (pi R^2 / D^2) normalisation, redshifted source
        return band.avg(lambda nu: (1 + z) * planck_nu(nu * (1 + z), T) * (nu * (1 + z) / 1e14) ** beta)

    Tg = np.logspace(math.log10(300), math.log10(3500), 400)
    ratio = {beta: np.array([model_flux(T, beta, b2) / model_flux(T, beta, b1) for T in Tg]) for beta in (0, 1, 2)}
    for beta in (0, 1, 2):
        if not np.all(np.diff(ratio[beta]) < 0):
            raise ValueError("W2/W1 model ratio not monotonic in T")

    def solve(f1, f2, beta):
        if f1 <= 0 or f2 <= 0:
            return None
        rr = f2 / f1
        rg = ratio[beta]
        if rr <= rg.min() or rr >= rg.max():
            return None
        T = float(np.interp(rr, rg[::-1], Tg[::-1]))
        A = f1 * 1e-29 / model_flux(T, beta, b1)  # f in uJy -> cgs
        # luminosity: L = 4 pi D^2 int F_nu,rest-equivalent; L_nu(rest) = 4 pi D^2 A pi B_nu (nu/1e14)^beta
        nu = np.logspace(11, 15.5, 3000)
        L = 4 * math.pi * D ** 2 * A * np.trapezoid(planck_nu(nu, T) * (nu / 1e14) ** beta, nu)
        Reff = math.sqrt(L / (4 * math.pi * SIGMA_SB * T ** 4))
        return T, L, Reff

    def excess(vis_t, vis_pre_all, f_b, band):
        return vis_t - f_b

    pre1 = [v for v in v1 if v["mjd"] < t_peak - PRE_GAP_DAYS]; pre2 = [v for v in v2 if v["mjd"] < t_peak - PRE_GAP_DAYS]
    B1, B2 = z1["baseline_ujy"], z2["baseline_ujy"]
    # photospheric (optical blackbody) contribution to W1/W2 at each visit, from the ZTF fits
    zt = R["ztf"]; pairs = sorted(zt["colour"]["pairs"], key=lambda p: p["mjd"])
    pm = np.array([p["mjd"] for p in pairs]); pT = np.array([p["T"] for p in pairs]); pR = np.array([p["R_cm"] for p in pairs])
    rdet = sorted([(d["mjd"], d["mag"]) for d in zt["detections_table"] if d["fid"] == 2])
    rm, rmag = np.array([x[0] for x in rdet]), np.array([x[1] for x in rdet])
    Tlate = zt["colour"]["late_median_T"]

    def photosphere(mjd_v):
        if pm.min() <= mjd_v <= pm.max():
            T, Rph, how = float(np.interp(mjd_v, pm, pT)), float(np.interp(mjd_v, pm, pR)), "interpolated ZTF g-r blackbody"
        else:
            if mjd_v <= rm.max():
                mag, how = float(np.interp(mjd_v, rm, rmag)), "late median T, r flux interpolated"
            else:
                mag, how = float(rmag[-1]), "late median T, last r detection (upper bound: source fainter after it)"
            T = Tlate
            fr_obs = 3631e-23 * 10 ** (-0.4 * mag)
            Bbar = bands["r"].avg(lambda nu: planck_nu(nu * (1 + z), T))
            Rph = math.sqrt(fr_obs * D ** 2 / ((1 + z) * math.pi * Bbar))
        geo = math.pi * Rph ** 2 / D ** 2 * 1e29
        return geo * model_flux(T, 0, b1), geo * model_flux(T, 0, b2), T, Rph, how

    rows = []
    t_birth = R["ztf"]["last_deep_nondet_mjd"] or R["ztf"]["mjd_first"]
    age_rule = ("age measured from the last non-detection deep enough to anchor the explosion" if R["ztf"]["last_deep_nondet_mjd"]
                else "no non-detection is deep enough to anchor the explosion, so age is measured from the first detection; "
                     "an earlier explosion would lower the required speeds")
    for va in v1:
        if va["mjd"] <= t_peak:
            continue
        vb = [v for v in v2 if abs(v["mjd"] - va["mjd"]) < 10]
        if not vb:
            continue
        vb = vb[0]
        ph1, ph2, phT, phR, phhow = photosphere(va["mjd"])
        e1r, e2r = va["flux_ujy"] - B1, vb["flux_ujy"] - B2
        e1, e2 = e1r - ph1, e2r - ph2
        t_rest = (va["mjd"] - t_peak) / (1 + z)
        t_rest_max = (va["mjd"] - t_birth) / (1 + z) if t_birth else None
        rec = {"dt_obs": va["mjd"] - t_peak, "t_rest": t_rest, "t_rest_since_age_anchor": t_rest_max,
               "excess_w1_ujy": e1, "excess_w2_ujy": e2, "raw_excess_w1_ujy": e1r, "raw_excess_w2_ujy": e2r,
               "photosphere_w1_ujy": ph1, "photosphere_w2_ujy": ph2, "photosphere_T": phT, "photosphere_rule": phhow,
               "photosphere_frac_w1": ph1 / e1r if e1r > 0 else None,
               "z_scat_w1": e1 / z1["sigma_pre_scatter_ujy"], "z_scat_w2": e2 / z2["sigma_pre_scatter_ujy"],
               "nuLnu_w1_erg_s": 4 * math.pi * D ** 2 * (C_CGS / (b1.pivot_A * 1e-8)) * e1 * 1e-29,
               "nuLnu_w2_erg_s": 4 * math.pi * D ** 2 * (C_CGS / (b2.pivot_A * 1e-8)) * e2 * 1e-29,
               "ct_cm": C_CGS * t_rest * DAY_S}
        x1, x2 = np.array(va["exp_flux_ujy"]), np.array(vb["exp_flux_ujy"])
        for beta, tag in ((0, "bb"), (1, "mbb1"), (2, "mbb2")):
            s0 = solve(e1, e2, beta)
            draws = []
            for _ in range(nboot):
                bb1 = np.median([np.median(rng.choice(p["exp_flux_ujy"], len(p["exp_flux_ujy"]))) for p in rng.choice(pre1, len(pre1))])
                bb2 = np.median([np.median(rng.choice(p["exp_flux_ujy"], len(p["exp_flux_ujy"]))) for p in rng.choice(pre2, len(pre2))])
                f1 = np.median(rng.choice(x1, len(x1))) + rng.normal(0, sig_sys[1]) - bb1 - ph1
                f2 = np.median(rng.choice(x2, len(x2))) + rng.normal(0, sig_sys[2]) - bb2 - ph2
                draws.append(solve(f1, f2, beta))
            ok = [d for d in draws if d is not None]
            q = lambda i: [float(np.percentile([d[i] for d in ok], p)) for p in (16, 50, 84)] if len(ok) > 10 else None
            rec[tag] = {"T": s0[0] if s0 else None, "L": s0[1] if s0 else None, "R": s0[2] if s0 else None,
                        "T_p16_50_84": q(0), "L_p16_50_84": q(1), "R_p16_50_84": q(2), "frac_boot_solved": len(ok) / nboot}
        bb = rec["bb"]
        if bb["R"]:
            rec["R_over_ct"] = bb["R"] / rec["ct_cm"]
            rec["v_needed_kms_since_peak"] = bb["R"] / (t_rest * DAY_S) / 1e5
            rec["v_needed_kms_age_anchor"] = bb["R"] / (t_rest_max * DAY_S) / 1e5 if t_rest_max else None
        rows.append(rec)
    good = [r for r in rows if r["bb"]["T"] is not None and r["z_scat_w1"] >= 3 and r["z_scat_w2"] >= 3]
    if not good:
        raise ValueError("no post-peak visit with both W1 and W2 excess >= 3 sigma_pre and a blackbody solution")
    tt = np.array([r["t_rest"] for r in good]) * DAY_S
    E_bb = float(np.trapezoid([r["bb"]["L"] for r in good], tt)); E_mbb = float(np.trapezoid([r["mbb1"]["L"] for r in good if r["mbb1"]["L"]], tt))
    # bootstrap E from the per-visit medians' percentile spread (approximate, independent visits)
    Lb = np.array([r["bb"]["L_p16_50_84"] for r in good])
    E_lo = float(np.trapezoid(Lb[:, 0], tt)); E_hi = float(np.trapezoid(Lb[:, 2], tt))
    E_p16 = {}
    for tag in ("bb", "mbb1", "mbb2"):
        q_ = [r[tag]["L_p16_50_84"] for r in good]
        E_p16[tag] = float(np.trapezoid([x[0] for x in q_], tt)) if all(x is not None for x in q_) else None
    ipk = int(np.argmax([r["excess_w1_ujy"] for r in rows]))
    peakL = max(good, key=lambda r: r["bb"]["L"])
    # echo plateau: span of visits with W1 excess >= 50% of max
    mx = max(r["excess_w1_ujy"] for r in rows)
    half = [r["t_rest"] for r in rows if r["excess_w1_ujy"] >= 0.5 * mx]
    plateau = max(half) - min(half)
    R["dust"] = {
        "per_visit": rows, "n_visits_fit": len(good), "sigma_sys_ujy": sig_sys, "nboot": nboot,
        "first_fitted_dt_obs": good[0]["dt_obs"],
        "early_visits": [{"dt_obs": r["dt_obs"], "raw_z_scat_w1": r["raw_excess_w1_ujy"] / z1["sigma_pre_scatter_ujy"],
                          "dust_z_scat_w1": r["z_scat_w1"], "photosphere_pct_w1": 100 * r["photosphere_frac_w1"]
                          if r["photosphere_frac_w1"] is not None else None} for r in rows if r["dt_obs"] < good[0]["dt_obs"]],
        "visits_used_rule": "post-peak visits whose photosphere-subtracted W1 and W2 excesses are both >= 3 sigma_pre (z_scat) "
                             "and give a solvable W2/W1 ratio",
        "photosphere_rule": "optical blackbody (T, R from ZTF same-night g-r and r flux) evaluated in W1/W2 and subtracted from "
                            "the excess before the dust fit",
        "E_IR_bb_erg": E_bb, "E_IR_bb_erg_p16_p84": [E_lo, E_hi], "E_IR_mbb1_erg": E_mbb,
        "E_IR_span_rest_d": [float(tt.min() / DAY_S), float(tt.max() / DAY_S)],
        "E_IR_rule": ("trapezoid integral over rest-frame time of the single-temperature blackbody luminosity of the W1/W2 "
                      "excess, between the first and last fitted post-peak visits only; no extrapolation before, between "
                      "gaps beyond linear interpolation, or after; dust cooler than about 300 K is invisible to W1/W2"),
        "peak_w1_visit": rows[ipk], "peak_L_visit": peakL,
        "plateau_rest_d": plateau, "R_echo_min_cm": C_CGS * plateau * DAY_S / 2,
        "plateau_rule": "rest-frame span of visits with W1 excess >= 50% of its maximum; a thin spherical shell echo lasts 2R/c",
        "all_R_lt_ct": all(r["R_over_ct"] < 1 for r in good),
        "max_R_over_ct": max(r["R_over_ct"] for r in good),
        "min_v_needed_kms_age_anchor": min(r["v_needed_kms_age_anchor"] for r in good if r["v_needed_kms_age_anchor"]),
        "max_v_needed_kms_age_anchor": max(r["v_needed_kms_age_anchor"] for r in good if r["v_needed_kms_age_anchor"]),
        "V_REF_KMS": V_REF_KMS, "V_REF_note": "reference fast-ejecta speed, a stated assumption", "age_anchor_rule": age_rule,
        "E_IR_p16_erg": E_p16, "E_IR_min_erg": min(v for v in E_p16.values() if v is not None),
        "E_IR_min_rule": "minimum over the blackbody, beta = 1 and beta = 2 fits, each integrated at its bootstrap p16",
        "last_visit_frac_of_max_w1": rows[-1]["excess_w1_ujy"] / mx, "plateau_is_lower_limit": rows[-1]["excess_w1_ujy"] >= 0.5 * mx,
        "w1_rise_between_dt_obs": [max(r["dt_obs"] for r in rows if r["dt_obs"] < good[0]["dt_obs"]) if any(r["dt_obs"] < good[0]["dt_obs"] for r in rows) else None,
                                   good[0]["dt_obs"]],
        "wise_band_pivots_A": {"W1": b1.pivot_A, "W2": b2.pivot_A},
        "model": "F_nu,obs = (1+z) pi (R/D_L)^2 B_nu(nu(1+z), T) (nu_rest/1e14 Hz)^beta, band-averaged through SVO WISE curves; "
                 "beta = 0 (blackbody) or 1; two bands, two parameters, so each fit is exact (zero dof)",
        "error_model": "bootstrap: resample exposures within the visit and within each pre-peak visit, resample pre-peak visits, "
                       "add N(0, sigma_sys) per band with sigma_sys^2 = sigma_pre^2 - median(pre SEM)^2",
    }
    R["dust"]["argument"] = {
        "R_bb_vs_ct": "all fitted R_bb < c t" if R["dust"]["all_R_lt_ct"] else "some R_bb >= c t",
        "new_dust_speed_test": ("v_needed > V_REF at every fitted visit" if R["dust"]["min_v_needed_kms_age_anchor"] > V_REF_KMS
                                else ("v_needed < V_REF at every fitted visit" if R["dust"]["max_v_needed_kms_age_anchor"] < V_REF_KMS
                                      else "v_needed crosses V_REF")),
    }


def _qmean(T, grain):
    """Planck-mean absorption efficiency. grain = (beta, a_um): beta 0 -> Q = 1 (blackbody grains);
    beta 1 or 2 -> Q = min(1, (2 pi a / lambda)^beta)."""
    beta, a_um = grain
    lam = np.logspace(-5.5, -1.5, 4000)  # cm
    B = 2 * H_CGS * C_CGS ** 2 / lam ** 5 / np.expm1(np.minimum(H_CGS * C_CGS / (lam * K_CGS * T), 700))
    Q = np.ones_like(lam) if beta == 0 else np.minimum(1.0, (2 * np.pi * a_um * 1e-4 / lam) ** beta)
    return float(np.trapezoid(Q * B, lam) / np.trapezoid(B, lam))


def t_equilibrium(L, r_cm, T_src, grain):
    """Grain temperature at distance r from a source of luminosity L and blackbody colour T_src:
    L <Q>_src / (16 pi r^2) = sigma T^4 <Q>_T."""
    lhs = L * _qmean(T_src, grain) / (16 * math.pi * r_cm ** 2)
    lo, hi = 10.0, 6000.0
    for _ in range(70):
        mid = math.sqrt(lo * hi)
        if SIGMA_SB * mid ** 4 * _qmean(mid, grain) < lhs:
            lo = mid
        else:
            hi = mid
    return math.sqrt(lo * hi)


# grain models, each compared with the dust fit of matching emissivity index (beta)
GRAINS = [{"label": "blackbody grains", "grain": (0, None), "fit": "bb"},
          {"label": "beta = 1, 0.1 um", "grain": (1, 0.1), "fit": "mbb1"},
          {"label": "beta = 1, 0.01 um", "grain": (1, 0.01), "fit": "mbb1"},
          {"label": "beta = 2, 0.1 um", "grain": (2, 0.1), "fit": "mbb2"},
          {"label": "beta = 2, 0.01 um", "grain": (2, 0.01), "fit": "mbb2"}]
MISSED_UV_T_K = [15000.0, 20000.0]   # hypothetical hot (UV) source colour temperatures for the missed-peak case
OFFSET_SIGMA_MIN = 3.0               # "off-nuclear" only if the transient-host offset is at least this many sigma
TOP_BAND_RANK = 4                    # "among the most luminous" only if every ranking variant puts us at rank <= this
COMPARABLE_FACTOR = 2.0              # "comparable" only if every dust model is within this factor of the comparison object
LATE_REST_D = 600.0                  # epochs later than this (rest d) are "late" for the energy-budget statement
# SLSN peak luminosity: hydrogen-poor SNe brighter than M_g = -19.8 appear to be SLSNe-I; PTF volume-corrected mean M_g = -21.14 +- 0.75
SLSN_REF = {"cutoff_Mg": -19.8, "ptf_mean_Mg": -21.14, "ptf_sd_Mg": 0.75,
            "source": "Gal-Yam 2019, ARA&A 57, 305 (arXiv:1812.01428), Sec. 4.1.1.1, citing De Cia et al. 2018 and Quimby et al. 2018",
            "source_short": "Gal-Yam 2019, ARA&A 57, 305"}


def optical_lightcurve(R, z, dl, bands):
    """Optical blackbody luminosity at every r detection: T interpolated from the same-night g-r pairs inside their span,
    the first pair's T before it, the late median T after it; R from the r flux (rest-frame days from the r peak)."""
    zt = R["ztf"]; pairs = sorted(zt["colour"]["pairs"], key=lambda p: p["mjd"])
    pm = np.array([p["mjd"] for p in pairs]); pT = np.array([p["T"] for p in pairs])
    D = dl * 3.0857e24
    out = []
    for d in sorted([d for d in zt["detections_table"] if d["fid"] == 2], key=lambda d: d["mjd"]):
        T = float(np.interp(d["mjd"], pm, pT)) if d["mjd"] <= pm.max() else zt["colour"]["late_median_T"]
        fr = 3631e-23 * 10 ** (-0.4 * d["mag"])
        Bbar = bands["r"].avg(lambda nu: planck_nu(nu * (1 + z), T))
        Rph = math.sqrt(fr * D ** 2 / ((1 + z) * math.pi * Bbar))
        out.append(((d["mjd"] - zt["t_peak_mjd_r"]) / (1 + z), 4 * math.pi * Rph ** 2 * SIGMA_SB * T ** 4, T))
    return out


def stage_echo(R, z, dl, bands):
    """Echo tests with emissivity-matched temperatures.
    (a) echo of the optical peak: dust at r >= c t / 2 heated by the peak light;
    (b) echo of the later light: light emitted at t_e = t - tau heats dust at r = c tau / 2, observed at t.
    Plus L_dust / L_opt at each epoch and E_IR / E_opt."""
    d, col = R["dust"], R["ztf"]["colour"]
    olc = optical_lightcurve(R, z, dl, bands)
    ot = np.array([x[0] for x in olc]); oL = np.array([x[1] for x in olc]); oT = np.array([x[2] for x in olc])
    Lpk, Tpk = col["L_opt_max_pair_erg_s"], col["L_opt_max_pair_T"]
    fitted = [r for r in d["per_visit"] if r["bb"]["T"] is not None and r["z_scat_w1"] >= 3 and r["z_scat_w2"] >= 3]
    # hotter source at the SAME observed r flux: R^2 scales as 1/<B_r>(T), so L scales as T^4 / <B_r>(T) (about T^3 here)
    Br = lambda T: bands["r"].avg(lambda nu: planck_nu(nu * (1 + z), T))
    L_hot = {f"{int(Ts)}": Lpk * (Ts / Tpk) ** 4 * Br(Tpk) / Br(Ts) for Ts in MISSED_UV_T_K}
    models = []
    for g in GRAINS:
        rows = []
        for r in fitted:
            fq = r[g["fit"]]["T_p16_50_84"]
            if fq is None:
                continue
            Tp16 = fq[0]; rr = C_CGS * r["t_rest"] * DAY_S / 2
            Te = t_equilibrium(Lpk, rr, Tpk, g["grain"])
            Te_hot = {k: t_equilibrium(Lh, rr, float(k), g["grain"]) for k, Lh in L_hot.items()}
            fac = {}
            for Ts in [Tpk] + MISSED_UV_T_K:
                lo, hi = Lpk * 1e-3, Lpk * 1e5
                for _ in range(50):
                    mid = math.sqrt(lo * hi)
                    if t_equilibrium(mid, rr, Ts, g["grain"]) < Tp16:
                        lo = mid
                    else:
                        hi = mid
                fac[f"{int(Ts)}"] = hi / (Lpk if Ts == Tpk else L_hot[f"{int(Ts)}"])
            # (b) late-light echo: largest delay tau (rest d) for which light emitted at t - tau heats dust at c tau/2 to T p16
            taus = np.linspace(1, r["t_rest"] + (r["t_rest"] - ot.min()), 400)
            ok_t = []
            for tau in taus:
                te = r["t_rest"] - tau
                if te < ot.min():
                    break
                Le = float(np.interp(te, ot, oL)); Tse = float(np.interp(te, ot, oT))
                if t_equilibrium(Le, C_CGS * tau * DAY_S / 2, Tse, g["grain"]) >= Tp16:
                    ok_t.append(float(tau))
            tau_max = max(ok_t) if ok_t else None
            rows.append({"t_rest": r["t_rest"], "T_fit_p16": Tp16, "T_fit": r[g["fit"]]["T"], "r_ct2_cm": rr,
                         "T_eq_peak_at_ct2": Te, "peak_echo_ok": Te >= Tp16, "L_factor_needed": fac, "T_eq_hot_flux_fixed": Te_hot,
                         "peak_echo_ok_hot": {k: v >= Tp16 for k, v in Te_hot.items()},
                         "late_echo_tau_max_rest_d": tau_max, "late_echo_r_max_cm": C_CGS * tau_max * DAY_S / 2 if tau_max else None})
        models.append({"label": g["label"], "fit": g["fit"], "beta": g["grain"][0], "a_um": g["grain"][1], "epochs": rows,
                       "peak_echo_excluded_all_epochs": all(not x["peak_echo_ok"] for x in rows),
                       "peak_echo_allowed_any_epoch": any(x["peak_echo_ok"] for x in rows),
                       "min_L_factor_measured_source": min(x["L_factor_needed"][f"{int(Tpk)}"] for x in rows),
                       "min_L_factor_missed_uv": min(min(x["L_factor_needed"][f"{int(t)}"] for t in MISSED_UV_T_K) for x in rows),
                       "peak_echo_allowed_hot_any_epoch": {k: any(x["peak_echo_ok_hot"][k] for x in rows) for k in L_hot},
                       "peak_echo_allowed_hot_all_epochs": {k: all(x["peak_echo_ok_hot"][k] for x in rows) for k in L_hot},
                       "late_tau_max_range_rest_d": [min(x["late_echo_tau_max_rest_d"] or 0 for x in rows),
                                                     max(x["late_echo_tau_max_rest_d"] or 0 for x in rows)],
                       "late_r_max_range_cm": [min(x["late_echo_r_max_cm"] or 0 for x in rows), max(x["late_echo_r_max_cm"] or 0 for x in rows)]})
    by_beta = {}
    for m_ in models:
        b = by_beta.setdefault(m_["beta"], {"excluded": True, "allowed": False, "allowed_hot_any": False, "excluded_hot_all": True})
        b["excluded"] &= m_["peak_echo_excluded_all_epochs"]; b["allowed"] |= m_["peak_echo_allowed_any_epoch"]
        b["allowed_hot_any"] |= any(m_["peak_echo_allowed_hot_any_epoch"].values())
        b["excluded_hot_all"] &= not any(m_["peak_echo_allowed_hot_any_epoch"].values())
    # energy budget
    ratios = []
    fade = R["ztf"]["decline"]["r_200_600"]["mag_per_100d"]
    for r in fitted:
        if ot.min() <= r["t_rest"] <= ot.max():
            Lo = float(np.interp(r["t_rest"], ot, oL)); how = "interpolated"; Lf = Lo
        else:
            Lo = float(oL[-1]); how = "last detection (upper bound on L_opt; no optical data this late)"
            Lf = Lo * 10 ** (-0.4 * fade * (r["t_rest"] - float(ot.max())) / 100)
        rec = {"t_rest": r["t_rest"], "L_dust_bb": r["bb"]["L"], "L_dust_mbb1": r["mbb1"]["L"], "L_dust_mbb2": r["mbb2"]["L"],
               "L_opt": Lo, "L_opt_rule": how, "L_opt_fade": Lf}
        for tag in ("bb", "mbb1", "mbb2"):
            rec[f"ratio_{tag}"] = r[tag]["L"] / Lo; rec[f"ratio_{tag}_fade"] = r[tag]["L"] / Lf
            q_ = r[tag]["L_p16_50_84"]
            rec[f"ratio_{tag}_p16"] = q_[0] / Lo if q_ else None; rec[f"ratio_{tag}_fade_p16"] = q_[0] / Lf if q_ else None
        ratios.append(rec)
    late = [x for x in ratios if x["t_rest"] > LATE_REST_D]
    o = np.argsort(ot)
    E_opt_full = float(np.trapezoid(oL[o], ot[o] * DAY_S))
    R["echo"] = {"L_peak_source_erg_s": Lpk, "T_peak_source_K": Tpk, "missed_uv_T_K": MISSED_UV_T_K, "models": models,
                 "peak_echo_by_beta": {str(k): v for k, v in by_beta.items()},
                 "energy": {"per_epoch": ratios, "E_opt_full_erg": E_opt_full, "E_opt_span_rest_d": [float(ot.min()), float(ot.max())],
                            "E_IR_min_over_E_opt": d["E_IR_min_erg"] / E_opt_full, "E_IR_bb_over_E_opt": d["E_IR_bb_erg"] / E_opt_full,
                            "last_optical_rest_d": float(ot.max()),
                            "max_ratio_bb": max(x["ratio_bb"] for x in ratios), "min_ratio_mbb1": min(x["ratio_mbb1"] for x in ratios),
                            "fade_mag_per_100d": fade, "late_rest_d": LATE_REST_D,
                            "late_fade_ratio_range": [min(min(x[f"ratio_{t}_fade"] for t in ("bb", "mbb1", "mbb2")) for x in late),
                                                      max(max(x[f"ratio_{t}_fade"] for t in ("bb", "mbb1", "mbb2")) for x in late)],
                            "late_fade_ratio_min_p16": min(min(x[f"ratio_{t}_fade_p16"] for t in ("bb", "mbb1", "mbb2")) for x in late),
                            "clamped_ratio_range": [min(min(x[f"ratio_{t}"] for t in ("bb", "mbb1", "mbb2")) for x in ratios),
                                                    max(max(x[f"ratio_{t}"] for t in ("bb", "mbb1", "mbb2")) for x in ratios)],
                            "range_rule": "minimum and maximum over the blackbody, beta = 1 and beta = 2 fits (central values); p16 given separately",
                            "fade_rule": "after the last optical detection, the r-band fade of the 200-600 d window is continued at fixed late T"},
                 "L_hot_flux_fixed": L_hot,
                 "rule": "echo dust at r >= c tau / 2 for delay tau (paraboloid apex); peak case tau = t; late-light case scans tau with "
                         "L(t - tau) from the ZTF blackbody light curve; T compared with the p16 of the dust fit of matching beta; "
                         "Q(lambda) = min(1, (2 pi a / lambda)^beta)"}


ZTFDR_CONE_ARCSEC = 2.0
ZTFDR_BASELINE_END_MJD = 59490.0   # pre-explosion baseline: ZTF data-release epochs before this MJD
ZTFDR_BIN_D = 30.0                 # observed-frame bin width
ZTFDR_N_CTRL = 6                   # same-field control galaxies run through the identical pipeline
ZTFDR_CHECK_RATIO = (0.7, 1.3)     # method check: median DR/ALeRCE flux ratio over +0..last-alert bins must lie in this range
ZTFDR_MAX_RMS_PULL = 2.0           # method check also fails if the rms pull of DR vs ALeRCE exceeds this


def stage_ztf_dr(R, z, dl, bands):
    """Late optical light from the public ZTF data-release light curves (IRSA nph_light_curves; host + SN blended PSF photometry).
    SN flux = epoch flux minus the pre-explosion median; 30-d bins; checked against ALeRCE difference-image fluxes while alerts
    exist; same-field control galaxies give the systematic floor at late epochs; non-detections become 3-sigma upper limits."""
    zt = R["ztf"]; tp = zt["t_peak_mjd_r"]; A = {"zg": zt["dust"]["A_g"], "zr": zt["dust"]["A_r"]}
    D = dl * 3.0857e24
    last_alert = zt["mjd_last"]
    url = "https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves"

    def lc(name, ra_, dec_):
        b = fetch("irsa_ztf_dr", f"{name}.csv", url, params={"POS": f"CIRCLE {ra_:.6f} {dec_:.6f} {ZTFDR_CONE_ARCSEC / 3600:.7f}",
                                                             "BANDNAME": "g,r", "FORMAT": "csv"},
                  validate=lambda b: None if b.startswith(b"oid") else (_ for _ in ()).throw(FetchError("ZTF DR: unexpected reply")))
        d_ = pd.read_csv(io.BytesIO(b))
        if len(d_) == 0:
            raise FetchError(f"ZTF DR: zero rows for {name}")
        n_oid = d_.groupby("filtercode").oid.nunique().to_dict()
        d_ = d_[d_.catflags == 0]
        out = {"n_rows": int(len(d_)), "n_oids_per_filter": {k: int(v) for k, v in n_oid.items()}, "bands": {}}
        for fc, g in d_.groupby("filtercode"):
            oid = g.groupby("oid").size().idxmax()   # the object (field/CCD) with the most epochs
            g = g[g.oid == oid].sort_values("mjd")
            fl = 3631e6 * 10 ** (-0.4 * (g.mag.values - A[fc])); fe = fl * 0.4 * math.log(10) * g.magerr.values
            t = g.mjd.values
            pre = t < ZTFDR_BASELINE_END_MJD
            if pre.sum() < 20:
                raise ValueError(f"ZTF DR {name} {fc}: only {pre.sum()} baseline epochs")
            base = float(np.median(fl[pre])); sb = rmad(fl[pre]); eb = 1.2533 * sb / math.sqrt(pre.sum())
            bins = []
            edges = np.arange(ZTFDR_BASELINE_END_MJD, t.max() + ZTFDR_BIN_D, ZTFDR_BIN_D)
            for lo in edges[:-1]:
                m_ = (t >= lo) & (t < lo + ZTFDR_BIN_D)
                if m_.sum() < 3:
                    continue
                v = fl[m_] - base
                err = max(float(np.sqrt(np.sum(fe[m_] ** 2)) / m_.sum()), rmad(v) / math.sqrt(m_.sum()))
                bins.append({"mjd": float(np.median(t[m_])), "dt_rest": float((np.median(t[m_]) - tp) / (1 + z)), "n": int(m_.sum()),
                             "flux_ujy": float(np.mean(v)), "err_ujy": float(math.hypot(err, eb))})
            # the same 30-d binning on the pre-explosion epochs (null bins)
            prebins = []
            for lo in np.arange(t[pre].min(), ZTFDR_BASELINE_END_MJD, ZTFDR_BIN_D):
                m_ = pre & (t >= lo) & (t < lo + ZTFDR_BIN_D)
                if m_.sum() < 3:
                    continue
                v = fl[m_] - base
                err = max(float(np.sqrt(np.sum(fe[m_] ** 2)) / m_.sum()), rmad(v) / math.sqrt(m_.sum()))
                prebins.append({"mjd": float(np.median(t[m_])), "flux_ujy": float(np.mean(v)), "err_ujy": float(math.hypot(err, eb))})
            from astropy.coordinates import SkyCoord
            cpos = SkyCoord(float(np.median(g.ra.values)), float(np.median(g.dec.values)), unit="deg")
            hpos = R["ztf"]["offset"]["host"]
            out["bands"][fc] = {"oid": str(oid), "n_baseline": int(pre.sum()), "baseline_ujy": base, "baseline_scatter_ujy": sb,
                                "limitmag_median": float(np.median(g.limitmag.values)), "bins": bins, "pre_bins": prebins,
                                "pre_bins_robust_sd_ujy": rmad([b_["flux_ujy"] for b_ in prebins]) if len(prebins) > 5 else None,
                                "source_ra": float(cpos.ra.deg), "source_dec": float(cpos.dec.deg),
                                "source_sep_from_nucleus_arcsec": float(cpos.separation(SkyCoord(hpos["ra"], hpos["dec"], unit="deg")).arcsec),
                                "source_sep_from_sn_arcsec": float(cpos.separation(SkyCoord(R["target"]["ra"], R["target"]["dec"], unit="deg")).arcsec)}
        return out

    tgt = lc("target", R["target"]["ra"], R["target"]["dec"])
    # method check against ALeRCE difference-image fluxes (same MW correction) while alerts exist
    chk = {}
    for fc, fid in (("zg", 1), ("zr", 2)):
        al = [(d_["mjd"], 3631e6 * 10 ** (-0.4 * d_["mag"])) for d_ in zt["detections_table"] if d_["fid"] == fid]
        rat, pulls = [], []
        for b_ in tgt["bands"].get(fc, {}).get("bins", []):
            if b_["mjd"] > last_alert:
                continue
            a_ = [f_ for t_, f_ in al if abs(t_ - b_["mjd"]) <= ZTFDR_BIN_D / 2]
            if len(a_) >= 2 and b_["flux_ujy"] > 0:
                rat.append(b_["flux_ujy"] / float(np.mean(a_)))
                pulls.append((b_["flux_ujy"] - float(np.mean(a_))) / b_["err_ujy"])
        rp = float(np.sqrt(np.mean(np.square(pulls)))) if pulls else None
        chk[fc] = {"n_bins": len(rat), "median_ratio_dr_over_alerce": float(np.median(rat)) if rat else None, "rms_pull": rp,
                   "ratio_ok": bool(rat) and ZTFDR_CHECK_RATIO[0] <= float(np.median(rat)) <= ZTFDR_CHECK_RATIO[1],
                   "pull_ok": rp is not None and rp <= ZTFDR_MAX_RMS_PULL}
        chk[fc]["pass"] = chk[fc]["ratio_ok"] and chk[fc]["pull_ok"]
    ctrls = []
    for cid, cra, cdec in R["neowise"]["controls_pos"][:ZTFDR_N_CTRL]:
        try:
            ctrls.append({"ls_id": cid, **lc(f"ctrl_{cid}", cra, cdec)})
        except (FetchError, ValueError) as e:
            ctrls.append({"ls_id": cid, "error": str(e)[:200]})
    floor = {}
    for fc in ("zg", "zr"):
        late_vals = [b_["flux_ujy"] for c_ in ctrls if "bands" in c_ and fc in c_["bands"] for b_ in c_["bands"][fc]["bins"]
                     if b_["mjd"] > last_alert]
        floor[fc] = {"n_bins": len(late_vals), "robust_sd_ujy": rmad(late_vals) if len(late_vals) > 5 else None,
                     "max_abs_ujy": float(max(abs(x) for x in late_vals)) if late_vals else None}
    # late target bins: detection or 3-sigma limit, with the control floor added in quadrature
    late = {}
    Tl = zt["colour"]["late_median_T"]
    Bbar = bands["r"].avg(lambda nu: planck_nu(nu * (1 + z), Tl))
    to_L = lambda f_ujy: 4 * math.pi * (f_ujy * 1e-29 * D ** 2 / ((1 + z) * math.pi * Bbar)) * SIGMA_SB * Tl ** 4
    falsedet = {}
    for fc in ("zg", "zr"):
        tb = tgt["bands"].get(fc, {})
        floor[fc]["target_pre_robust_sd_ujy"] = tb.get("pre_bins_robust_sd_ujy")
        floor[fc]["floor_used_ujy"] = max(x for x in (floor[fc]["robust_sd_ujy"], tb.get("pre_bins_robust_sd_ujy")) if x is not None)
        # the identical detection rule on the target's own pre-explosion bins
        pb = tb.get("pre_bins", [])
        fd = [b_ for b_ in pb if b_["flux_ujy"] > 3 * math.hypot(b_["err_ujy"], floor[fc]["floor_used_ujy"])]
        falsedet[fc] = {"n_pre_bins": len(pb), "n_false_detections": len(fd),
                        "max_pre_bin_ujy": max(b_["flux_ujy"] for b_ in pb) if pb else None}
    for fc in ("zg", "zr"):
        rows = []
        fl_ = floor[fc]["floor_used_ujy"]
        for b_ in tgt["bands"].get(fc, {}).get("bins", []):
            if b_["mjd"] <= last_alert:
                continue
            sig = math.hypot(b_["err_ujy"], fl_)
            pmax = falsedet[fc]["max_pre_bin_ujy"]
            det = b_["flux_ujy"] > 3 * sig and (pmax is None or b_["flux_ujy"] > pmax)
            rows.append({**b_, "sigma_tot_ujy": sig, "detected": det, "above_pre_max": pmax is None or b_["flux_ujy"] > pmax, "value_or_limit_ujy": b_["flux_ujy"] if det else max(b_["flux_ujy"], 0) + 3 * sig})
        late[fc] = rows
    # L_opt at the WISE epochs from the r band (value, or upper limit)
    rr_ = []
    for x in R["echo"]["energy"]["per_epoch"]:
        cand = [b_ for b_ in late["zr"] if abs(b_["dt_rest"] - x["t_rest"]) <= ZTFDR_BIN_D]
        if not cand:
            rr_.append({"t_rest": x["t_rest"], "status": "no ZTF DR bin within one bin width"}); continue
        b_ = min(cand, key=lambda b: abs(b["dt_rest"] - x["t_rest"]))
        Lo = to_L(b_["value_or_limit_ujy"])
        rr_.append({"t_rest": x["t_rest"], "bin_dt_rest": b_["dt_rest"], "detected": b_["detected"], "L_opt_erg_s": Lo,
                    "L_opt_is_upper_limit": not b_["detected"], "ratio_bb": x["L_dust_bb"] / Lo, "ratio_mbb1": x["L_dust_mbb1"] / Lo,
                    "ratio_mbb2": x["L_dust_mbb2"] / Lo, "ratio_min_p16": min(v for v in (x["ratio_bb_p16"], x["ratio_mbb1_p16"], x["ratio_mbb2_p16"])
                                                                            if v is not None) * x["L_opt"] / Lo,
                    "ratio_is_lower_limit": not b_["detected"]})
    ok_rows = [r_ for r_ in rr_ if "ratio_bb" in r_]
    gaia = {"source": "Gaia Science Alerts light curve, Gaia21evo (G band, host-blended)"}
    try:
        gb = fetch("gaia_alerts", "Gaia21evo_lightcurve.csv", "https://gsaweb.ast.cam.ac.uk/alerts/alert/Gaia21evo/lightcurve.csv",
                   validate=lambda b: None if b"averagemag" in b.lower() or b"#" in b[:5] else (_ for _ in ()).throw(FetchError("unexpected reply")),
                   timeout_s=60, retries=2)
        gt = [l for l in gb.decode("utf-8", "replace").splitlines() if l and not l.startswith("#")]
        gaia.update({"status": "ok", "n_rows": max(len(gt) - 1, 0)})
    except FetchError as e:
        gaia.update({"status": "could not check", "error": str(e)[:200]})
    sep_sn = [b_["source_sep_from_sn_arcsec"] for b_ in tgt["bands"].values()]
    sep_nuc = [b_["source_sep_from_nucleus_arcsec"] for b_ in tgt["bands"].values()]
    R["ztf_dr"] = {"gaia_alerts": gaia, "target": tgt, "method_check": chk, "method_ok": all(c_["pass"] for c_ in chk.values() if c_["n_bins"]),
                   "false_detections_pre": falsedet, "source_sep_from_sn_range_arcsec": [min(sep_sn), max(sep_sn)],
                   "source_sep_from_nucleus_range_arcsec": [min(sep_nuc), max(sep_nuc)],
                   "source_is_nucleus": max(sep_nuc) < min(sep_sn),
                   "controls": ctrls, "control_floor": floor, "late": late, "late_T_K": Tl, "per_wise_epoch": rr_,
                   "late_ratio_range": [min(min(r_["ratio_bb"], r_["ratio_mbb1"], r_["ratio_mbb2"]) for r_ in ok_rows),
                                        max(max(r_["ratio_bb"], r_["ratio_mbb1"], r_["ratio_mbb2"]) for r_ in ok_rows)] if ok_rows else None,
                   "late_ratio_min_p16": min(r_["ratio_min_p16"] for r_ in ok_rows) if ok_rows else None,
                   "any_late_detection": any(b_["detected"] for b_ in late["zr"]),
                   "rule": ("blended host+SN PSF photometry minus the pre-explosion median; 30-d bins; method check = median DR/ALeRCE "
                            "flux ratio in the alert era within 0.7-1.3; late sigma = bin error (+) floor; detected = above 3 sigma AND above the "
                            "largest pre-explosion bin of that band; non-detection -> 3 sigma upper limit; L_opt from the r band at the late colour temperature"),
                   "note": "ZTF forced photometry (needs an account) would be cleaner than blended data-release photometry"}



def loo_null(vis, t_peak):
    """Leave-one-out pre-peak null: each pre-peak visit against the median and 1.4826 MAD of the other pre-peak visits."""
    pre = [v for v in vis if v["mjd"] < t_peak - PRE_GAP_DAYS]
    f = np.array([v["flux_ujy"] for v in pre])
    zs = []
    for i in range(len(f)):
        o = np.delete(f, i)
        zs.append(abs(f[i] - np.median(o)) / rmad(o))
    return float(max(zs))


def stage_early_w2(R):
    """The first post-peak visit: photosphere-subtracted W2 excess against the pre-peak null and same-visit controls."""
    d, nw = R["dust"], R["neowise"]
    first = d["per_visit"][0]
    zz = nw["cuts"]["session"]["w2_floored"]
    B2 = zz["baseline_ujy"]
    tf = first["excess_w2_ujy"] / B2
    ctrl = []
    for c, v in nw["control_visits_frac"].items():
        m_ = [f_ for t_, f_ in v["w2"] if abs(t_ - first["dt_obs"]) < 10]
        if m_:
            ctrl.append(m_[0])
    vis = [x for x in zz["visits"] if abs(x["dt_days"] - first["dt_obs"]) < 10][0]
    R["early_w2"] = {"dt_obs": first["dt_obs"], "n_exposures": vis["n"], "dust_z_scat_w2": first["z_scat_w2"],
                     "null_pre_max_abs_z_scat_w2": zz["pre_max_abs_z_scat"], "dust_frac_w2": tf,
                     "n_ctrl": len(ctrl), "n_ctrl_ge_target": int(sum(x >= tf for x in ctrl)), "ctrl_max_frac": max(ctrl),
                     "bb_T": first["bb"]["T"], "bb_L": first["bb"]["L"], "dust_z_scat_w1": first["z_scat_w1"],
                     "verdict": "marginal" if first["z_scat_w2"] >= 3 else "not significant"}


def stage_xray_radio(R, ra, dec, D_cm):
    """Archival X-ray (eROSITA upper-limit service) and radio (FIRST, VLASS epoch 1 QL, NVSS via VizieR mirrors) at the host."""
    out = {"position": [ra, dec]}
    for dr in ("DR1_eRASS1", "DR2_eRASSc3"):
        try:
            b = fetch("erosita_ul", f"ul_{dr}_024.html", "https://erosita.mpe.mpg.de/erodat/upperlimit/single/",
                      params={"DR_Survey": dr, "Band": "024", "CoordSys": "icrs", "Longitude": f"{ra:.6f}", "Latitude": f"{dec:.6f}"},
                      validate=lambda b: None if b"var ul_table_data" in b else (_ for _ in ()).throw(FetchError("no UL table")))
            mm = re.search(r"var ul_table_data = (\[.*?\]);", b.decode("utf-8", "replace"))
            tab = {e["key"]: e["value"] for e in json.loads(mm.group(1))}
            out[dr] = {"status": "ok", "UL_B_cgs_0p2_2p3keV": tab["UL_B"], "exposure_s": tab["Exposure"], "de_sky": tab["de_sky"],
                       "L_X_upper_erg_s": tab["UL_B"] * 4 * math.pi * D_cm ** 2}
        except FetchError as e:
            out[dr] = {"status": "could not check", "error": str(e)[:200]}
    nu_ghz = {"FIRST": 1.4, "VLASS": 3.0, "NVSS": 1.4}
    for name, src, rmscol in (("FIRST", "VIII/92/first14", "Rms"), ("VLASS", "J/ApJS/255/30/comp", "Islrms"), ("NVSS", "VIII/65/nvss", None)):
        rec = {}
        for rad, tag in ((30, "cone"), (900, "field")):
            last = None
            for base in ("https://vizier.cfa.harvard.edu", "https://vizier.idia.ac.za"):
                try:
                    b = fetch("vizier_radio", f"{name}_{rad}.tsv", base + "/viz-bin/asu-tsv",
                              params={"-c": f"{ra:.6f} {dec:.6f}", "-c.rs": str(rad), "-out.max": "5000", "-source": src, "-out.all": ""},
                              validate=lambda b: None if b.startswith(b"#") and b"#RESOURCE" in b and b"Error" not in b[:3000]
                              else (_ for _ in ()).throw(FetchError("VizieR error/empty")))
                    lines = [l for l in b.decode("utf-8", "replace").splitlines() if l and not l.startswith("#")]
                    hdr = lines[0].split("\t") if lines else []
                    data = [l.split("\t") for l in lines[3:]] if len(lines) > 3 else []
                    rec[tag] = {"n_rows": len(data), "mirror": base}
                    if rmscol and rmscol in hdr and data:
                        vals = [float(x[hdr.index(rmscol)]) for x in data if x[hdr.index(rmscol)].strip()]
                        rec[tag]["median_rms_mJy"] = float(np.median(vals))
                    last = None
                    break
                except (FetchError, ValueError, IndexError) as e:
                    last = str(e)[:200]
            if last:
                rec[tag] = {"status": "could not check", "error": last}
        rec["status"] = "ok" if all("n_rows" in rec.get(t, {}) for t in ("cone", "field")) else "could not check"
        rec["control_ok"] = rec.get("field", {}).get("n_rows", 0) > 0
        if rec["status"] == "ok" and rec["cone"]["n_rows"] == 0 and "median_rms_mJy" in rec["field"]:
            rec["flux_5sigma_mJy"] = 5 * rec["field"]["median_rms_mJy"]
            rec["L_nu_upper_W_Hz"] = rec["flux_5sigma_mJy"] * 1e-29 * 4 * math.pi * D_cm ** 2 * 1e-7
            rec["nu_GHz"] = nu_ghz[name]
        out[name] = rec
    # Toba et al. 2014 (ApJ 788, 45; VizieR J/ApJ/788/45), the AGN covering-factor paper SIMBAD cites for the host:
    # read the host's own row and its class.
    tob = {"catalog": "J/ApJ/788/45", "source": "Toba et al. 2014, ApJ 788, 45"}
    for base in ("https://vizier.cfa.harvard.edu", "https://vizier.idia.ac.za"):
        try:
            b = fetch("vizier_toba2014", "host_5arcsec.tsv", base + "/viz-bin/asu-tsv",
                      params={"-c": f"{ra:.6f} {dec:.6f}", "-c.rs": "5", "-out.max": "10", "-source": "J/ApJ/788/45", "-out.all": ""},
                      validate=lambda b: None if b.startswith(b"#") else (_ for _ in ()).throw(FetchError("VizieR error")))
            lines = [l for l in b.decode("utf-8", "replace").splitlines() if l and not l.startswith("#")]
            hdr = lines[0].split("\t"); data = [l.split("\t") for l in lines[3:]]
            if len(data) != 1:
                raise FetchError(f"{len(data)} rows at the host")
            tob.update({"status": "ok", "host_type": data[0][hdr.index("Type")].strip(), "name": data[0][hdr.index("Name")].strip(),
                        "mirror": base})
            break
        except (FetchError, ValueError, IndexError) as e:
            tob.update({"status": "could not check", "error": str(e)[:200]})
    out["toba2014"] = tob
    a = R["neowise"]["allwise_target"]
    out["allwise_host_w1w2_vega"] = a["w1mpro"] - a["w2mpro"]
    h = R["host"]
    out["whan_margin_sigma"] = abs(h["log_nii_ha"] + 0.4) / h["log_nii_ha_err"]
    out["whan_marginal"] = out["whan_margin_sigma"] < 2
    out["rule"] = ("radio limit = 5 x median catalog rms of field sources within 15'; cone = 30\"; field rows are the positive control; "
                   "X-ray = eROSITA-DE background-map upper limit, 0.2-2.3 keV")
    R["xray_radio"] = out


def stage_validate(R):
    """Pre-registered known-positive test: same NEOWISE cuts, visits and z-scores on published NEOWISE-detected SNe Ia-CSM.
    Plus one impostor: the first control galaxy run through the same rule with AT2021abae's peak date."""
    def run_one(rec, d_, tpk):
        dd = apply_cuts(d_, "session")
        rec.update({"t_peak_mjd_r": tpk, "n_exposures": int(len(dd))})
        for b in (1, 2):
            vv = visits(dd, b, True)
            zz = zscores(vv, tpk)
            post = [v for v in zz["visits"] if 0 < v["dt_days"] <= HI_WINDOW_D[1]]
            rec[f"w{b}"] = {"peak_post_z_scat": max(v["z_scat"] for v in post) if post else None,
                            "peak_frac_excess": max(v["frac_excess"] for v in post) if post else None,
                            "n_pre": zz["n_pre"], "pre_max_abs_z_scat": zz["pre_max_abs_z_scat"], "loo_null": loo_null(vv, tpk)}
        best = max(x for x in (rec["w1"]["peak_post_z_scat"], rec["w2"]["peak_post_z_scat"]) if x is not None)
        rec["max_post_z_scat"] = best
        rec["result"] = "PASS" if best >= 3 else "FAIL"
        return rec
    res = []
    for kp in KNOWN_POSITIVES:
        rec = {"name": kp["name"], "ztf": kp["ztf"], "z": kp["z"]}
        try:
            obj = jload(fetch("alerce_validation", f"{kp['ztf']}_object.json", f"https://api.alerce.online/ztf/v1/objects/{kp['ztf']}", validate=nonempty_json))
            det = jload(fetch("alerce_validation", f"{kp['ztf']}_det.json", f"https://api.alerce.online/ztf/v1/objects/{kp['ztf']}/detections", validate=nonempty_json))
            r_ = [x for x in det if x["fid"] == 2 and x["magpsf"] is not None and x.get("isdiffpos") in (1, "1", "t", True)]
            tpk = min(r_, key=lambda x: x["magpsf"])["mjd"]
            d_ = neowise_fetch(obj["meanra"], obj["meandec"], f"{kp['ztf']}_6arcsec.csv", TARGET_CONE_ARCSEC, source="irsa_tap_neowise_validation")
            rec.update({"ra": obj["meanra"], "dec": obj["meandec"]})
            run_one(rec, d_, tpk)
        except (FetchError, ValueError, KeyError) as e:
            rec["result"] = "COULD NOT RUN"; rec["error"] = str(e)[:300]
            rec["sensitivity_note"] = ("the NEOWISE single-exposure catalog has no usable pre-peak visits at this position, "
                                       "so the pipeline cannot measure a change here: a sensitivity limit of the catalog method")
        res.append(rec)
    battery = []
    for cid in R["neowise"]["controls_order"]:
        rec = {"ls_id": cid}
        try:
            d_ = pd.read_csv(io.BytesIO((CACHE / "irsa_tap_neowise_controls" / f"ctrl_{cid}.csv").read_bytes()))
            run_one(rec, d_, R["ztf"]["t_peak_mjd_r"])
        except (FileNotFoundError, ValueError, KeyError) as e:
            rec["result"] = "COULD NOT RUN"; rec["error"] = str(e)[:300]
        battery.append(rec)
    ran = [b for b in battery if b["result"] in ("PASS", "FAIL")]
    fp = [b for b in ran if b["result"] == "PASS"]
    imp = {"n_controls": len(battery), "n_ran": len(ran), "n_false_pass": len(fp), "false_pass_frac": len(fp) / len(ran),
           "false_pass_z": sorted([b["max_post_z_scat"] for b in fp], reverse=True), "controls": battery,
           "rule": "every control galaxy run through the same frozen rule with AT2021abae's peak date"}
    tgt = R["neowise"]["cuts"]["strict"]["w1_floored"]["loo_pre_max_abs_z_scat"]
    R["validation"] = {"rule": KNOWN_POSITIVE_RULE, "source": SHARMA2023, "objects": res, "impostor_battery": imp,
                       "discriminating": imp["false_pass_frac"] == 0,
                       "n_pass": sum(r["result"] == "PASS" for r in res), "n": len(res),
                       "rule_threshold": 3, "target_strict_loo_null_w1": tgt, "rule_below_target_null": 3 < tgt,
                       "freeze_note": "FREEZE.txt was written after earlier runs of this stage (post hoc), not before the first look",
                       "injection_recovery": "NOT TESTED"}


def stage_literature(R):
    rows = []
    for t, T, R16 in SN2010JL_TABLE5:
        Rc = R16 * 1e16
        rows.append({"day": t, "T_dust_K": T, "R_dust_cm": Rc, "L_dust_erg_s": 4 * math.pi * Rc ** 2 * SIGMA_SB * T ** 4})
    R["literature"] = {"SN2010jl_dust": {"source": SN2010JL_SOURCE, "rows": rows,
                                         "L_max_erg_s": max(r["L_dust_erg_s"] for r in rows),
                                         "L_max_day": max(rows, key=lambda r: r["L_dust_erg_s"])["day"],
                                         "R_max_cm": max(r["R_dust_cm"] for r in rows),
                                         "T_range_K": [min(r["T_dust_K"] for r in rows), max(r["T_dust_K"] for r in rows)]}}
    d = R["dust"]
    L = d["peak_L_visit"]["bb"]["L"]
    R["literature"]["ratio_peak_L_to_SN2010jl_max"] = L / R["literature"]["SN2010jl_dust"]["L_max_erg_s"]
    # like-for-like ranking against the cited compilation (one row per published value; see paper/table columns)
    import csv, hashlib
    cp = SCRIPT_DIR / LIT_TABLE
    if not cp.exists():
        raise FileNotFoundError(f"{LIT_TABLE} must sit next to this script")
    rows = list(csv.DictReader(io.StringIO(cp.read_text())))
    num = lambda x: float(x) if x not in ("", None) else None

    def per_obj_max(rr):
        best = {}
        for r in rr:
            v = num(r["L_erg_s"])
            if v is not None and (r["object"] not in best or v > num(best[r["object"]]["L_erg_s"])):
                best[r["object"]] = r
        return sorted(best.values(), key=lambda r: -num(r["L_erg_s"]))

    A_rows = [r for r in rows if r["quantity"] == "Ldust_bol" and r["limit_flag"] in ("detection", "derived_from_T_R")]
    A = per_obj_max(A_rows); Amir = per_obj_max([r for r in A_rows if r["fit_bands"].startswith("MIR")])
    ups = per_obj_max([r for r in rows if r["quantity"] == "Ldust_bol" and r["limit_flag"] == "upper"
                       and r["object"] not in {x["object"] for x in A}])
    brief = lambda r: {"object": r["object"], "class": r["class"], "L_erg_s": num(r["L_erg_s"]), "T_K": num(r["T_dust_K"]),
                       "day": r["epoch_days"], "paper": r["paper"], "table": r["table_or_figure"].split(";")[0], "fit_bands": r["fit_bands"],
                       "limit_flag": r["limit_flag"]}
    rank = lambda v, rr: 1 + sum(num(r["L_erg_s"]) > v for r in rr)
    Lq = d["peak_L_visit"]["bb"]["L_p16_50_84"]
    from astropy.cosmology import Planck18
    H0T = float(Planck18.H0.value)

    def resc(r):
        h = num(r["H0_used"])
        return num(r["L_erg_s"]) * (h / H0T) ** 2 if h else num(r["L_erg_s"])

    # entries the ranking excludes (inconsistent, model-based, or a range shared by several objects), added back for a stress test
    excl_all = []
    for r in rows:
        if r["quantity"].startswith("Ldust_bol") and r["limit_flag"] in ("inconsistent", "model", "range_shared"):
            Lr = num(r["L_erg_s"])
            if Lr is None:
                mm = re.findall(r"10\^([0-9.]+)", r["L_printed"])
                Lr = 10 ** float(mm[-1]) * 3.828e33 if mm else None
            if Lr is not None:
                excl_all.append((Lr, r["object"]))
    margins = {}
    Lm = d["peak_L_visit"]["mbb1"]["L"]; Lm2_ = d["peak_L_visit"]["mbb2"]["L"]
    for tag, rr in (("A", A), ("Amir", Amir)):
        for scale in ("as_printed", "planck18"):
            vals = sorted([(resc(r) if scale == "planck18" else num(r["L_erg_s"]), r["object"]) for r in rr], reverse=True)
            for mtag, Lx in (("bb", L), ("mbb1", Lm), ("mbb2", Lm2_)):
                above = [v for v in vals if v[0] > Lx]
                below = [v for v in vals if v[0] <= Lx]
                ex_above = [v for v in excl_all if v[0] > Lx]
                margins[f"{tag}_{scale}_{mtag}"] = {
                    "rank": 1 + len(above), "n_ranked": len(vals) + 1,
                    "rank_with_excluded": 1 + len(above) + len(ex_above), "n_ranked_with_excluded": len(vals) + len(excl_all) + 1,
                    "next_above": {"object": above[-1][1], "L": above[-1][0], "ratio_it_to_us": above[-1][0] / Lx} if above else None,
                    "next_below": {"object": below[0][1], "L": below[0][0], "ratio_us_to_it": Lx / below[0][0]} if below else None}
    # epoch- and temperature-matched comparison
    lo_d, hi_d = EPOCH_WINDOW_D
    ours = [r for r in d["per_visit"] if r["bb"]["T"] is not None and r["z_scat_w1"] >= 3 and r["z_scat_w2"] >= 3
            and lo_d <= r["t_rest"] <= hi_d]
    obb = max(ours, key=lambda r: r["bb"]["L"]); om1 = max(ours, key=lambda r: r["mbb1"]["L"]); om2 = max(ours, key=lambda r: r["mbb2"]["L"])
    Tmin = d["peak_L_visit"]["mbb1"]["T"]
    cand = []
    for r in A_rows:
        ep = num(r["epoch_days"]) if re.match(r"^[0-9.]+$", r["epoch_days"] or "") else None
        if ep is not None and lo_d <= ep <= hi_d:
            cand.append({"object": r["object"], "class": r["class"], "L_erg_s": num(r["L_erg_s"]), "L_planck18": resc(r), "T_K": num(r["T_dust_K"]),
                         "epoch_d": ep, "zero_point": r["epoch_reference"], "paper": r["paper"], "fit_bands": r["fit_bands"]})
    for t_, T_, R16 in SN2010JL_TABLE5:
        if lo_d <= t_ <= hi_d:
            Lj = 4 * math.pi * (R16 * 1e16) ** 2 * SIGMA_SB * T_ ** 4
            cand.append({"object": "SN 2010jl", "class": "IIn", "L_erg_s": Lj, "L_planck18": Lj,
                         "T_K": float(T_), "epoch_d": float(t_), "zero_point": "days after first detection",
                         "paper": SN2010JL_SOURCE, "fit_bands": "optical+NIR (+interpolated IRAC) (two-BB)"})
    best = {}
    for c_ in cand:
        if c_["object"] not in best or c_["L_erg_s"] > best[c_["object"]]["L_erg_s"]:
            best[c_["object"]] = c_
    em = sorted(best.values(), key=lambda c_: -c_["L_erg_s"])
    hot = [c_ for c_ in em if c_["T_K"] is not None and c_["T_K"] >= Tmin]
    rk_ = lambda v, rr: 1 + sum(c_["L_erg_s"] > v for c_ in rr)
    epoch_matched = {"window_d": [lo_d, hi_d], "window_rule": "literature epochs as printed, whatever the zero point (stated per row); "
                     "ours in rest-frame days from the ZTF r peak", "ours_bb": {"t_rest": obb["t_rest"], "L": obb["bb"]["L"], "T": obb["bb"]["T"]},
                     "ours_mbb1": {"t_rest": om1["t_rest"], "L": om1["mbb1"]["L"], "T": om1["mbb1"]["T"]},
                     "ours_mbb2": {"t_rest": om2["t_rest"], "L": om2["mbb2"]["L"], "T": om2["mbb2"]["T"]},
                     "n_objects": len(em), "n_ranked": len(em) + 1, "objects": em,
                     "rank_bb": rk_(obb["bb"]["L"], em), "rank_mbb1": rk_(om1["mbb1"]["L"], em),
                     "T_match_min_K": Tmin, "hot_n_objects": len(hot), "hot_n_ranked": len(hot) + 1, "hot_objects": hot,
                     "hot_rank_bb": rk_(obb["bb"]["L"], hot), "hot_rank_mbb1": rk_(om1["mbb1"]["L"], hot)}
    rk2 = lambda v, rr: 1 + sum(c_["L_planck18"] > v for c_ in rr)
    em_p = sorted(em, key=lambda c_: -c_["L_planck18"])
    epoch_matched.update({"rank_bb_planck18": rk2(obb["bb"]["L"], em), "rank_mbb1_planck18": rk2(om1["mbb1"]["L"], em),
                          "objects_planck18_order": [c_["object"] for c_ in em_p]})
    rr_ = [epoch_matched[k] for k in ("rank_bb", "rank_mbb1", "rank_bb_planck18", "rank_mbb1_planck18")]
    epoch_matched["rank_min"], epoch_matched["rank_max"] = min(rr_), max(rr_)
    top = em[0]
    epoch_matched["leader"] = {"object": top["object"], "L": top["L_erg_s"], "T": top["T_K"], "epoch_d": top["epoch_d"],
                               "zero_point": top["zero_point"], "fit_bands": top["fit_bands"],
                               "ratio_ours_bb": obb["bb"]["L"] / top["L_erg_s"], "ratio_ours_mbb1": om1["mbb1"]["L"] / top["L_erg_s"],
                               "ratio_ours_mbb2": om2["mbb2"]["L"] / top["L_erg_s"]}
    lr_ = [epoch_matched["leader"][k] for k in ("ratio_ours_bb", "ratio_ours_mbb1", "ratio_ours_mbb2")]
    epoch_matched["leader"]["comparable"] = all(1 / COMPARABLE_FACTOR <= x <= COMPARABLE_FACTOR for x in lr_)
    epoch_matched["leader"]["comparable_rule"] = "every model's ratio to the leader lies within a factor COMPARABLE_FACTOR"
    nxt = [c_ for c_ in em if c_["object"] != top["object"]][0]
    epoch_matched["runner"] = {"object": nxt["object"], "L": nxt["L_erg_s"], "L_planck18": nxt["L_planck18"], "T": nxt["T_K"],
                               "epoch_d": nxt["epoch_d"], "zero_point": nxt["zero_point"],
                               "ratio_ours_bb": obb["bb"]["L"] / nxt["L_erg_s"], "ratio_ours_mbb1": om1["mbb1"]["L"] / nxt["L_erg_s"],
                               "ratio_ours_mbb1_planck18": om1["mbb1"]["L"] / nxt["L_planck18"]}
    fox = [r for r in A_rows if "Fox" in r["paper"] and "graphite" in (r["table_or_figure"] + r["fit_bands"] + r["notes"]).lower()]
    foxb = per_obj_max(fox)
    Lm2 = d["peak_L_visit"]["mbb2"]["L"]
    fox_cmp = {"L_mbb2": Lm2, "n_objects": len(foxb), "rank_mbb2": 1 + sum(num(r["L_erg_s"]) > Lm2 for r in foxb),
               "n_ranked": len(foxb) + 1, "top": [brief(r) for r in foxb[:3]],
               "ratio_to_top": Lm2 / num(foxb[0]["L_erg_s"]) if foxb else None,
               "rule": "Fox et al. rows whose table says graphite grains (a = 0.1 um), per-object maximum, values as printed"}
    excluded_higher = []
    for r in rows:
        if r["quantity"].startswith("Ldust_bol") and r["limit_flag"] in ("inconsistent", "model", "range_shared"):
            Lr = num(r["L_erg_s"])
            if Lr is None:
                mm = re.findall(r"10\^([0-9.]+)", r["L_printed"])
                Lr = 10 ** float(mm[-1]) * 3.828e33 if mm else None
            if Lr is not None and Lr > Lm:
                excluded_higher.append({"object": r["object"], "L_erg_s": Lr, "flag": r["limit_flag"], "paper": r["paper"],
                                        "reason": r["notes"]})
    R["literature"]["compilation"] = {
        "file": LIT_TABLE, "sha256": hashlib.sha256(cp.read_bytes()).hexdigest(), "n_rows": len(rows),
        "n_objects": len({r["object"] for r in rows}), "n_papers": len({r["paper"] for r in rows}),
        "A_n_objects": len(A), "Amir_n_objects": len(Amir), "A_n_ranked": len(A) + 1, "Amir_n_ranked": len(Amir) + 1,
        "rank_A": rank(L, A), "rank_Amir": rank(L, Amir), "rank_Amir_p16": rank(Lq[0], Amir), "rank_Amir_p84": rank(Lq[2], Amir),
        "rank_A_p16": rank(Lq[0], A), "rank_A_p84": rank(Lq[2], A),
        "L_mbb1": d["peak_L_visit"]["mbb1"]["L"], "rank_A_mbb1": rank(d["peak_L_visit"]["mbb1"]["L"], A),
        "rank_Amir_mbb1": rank(d["peak_L_visit"]["mbb1"]["L"], Amir),
        "top_A": [brief(r) for r in A[:5]], "top_Amir": [brief(r) for r in Amir[:5]],
        "upper_limits_above": [brief(r) for r in ups if num(r["L_erg_s"]) > L],
        "SN2010jl_rows": [brief(r) | {"ratio_AT2021abae_to_it": L / num(r["L_erg_s"])} for r in A_rows if r["object"] == "SN 2010jl"],
        "margins": margins, "excluded_higher": excluded_higher, "H0_target": H0T, "epoch_matched": epoch_matched, "fox_graphite": fox_cmp,
        "top_band_ranks": (top_ranks := {**{f"margins/{k}/rank": v["rank"] for k, v in margins.items()},
                                         **{f"margins/{k}/rank_with_excluded": v["rank_with_excluded"] for k, v in margins.items()},
                                         "epoch_matched/rank_max": epoch_matched["rank_max"], "fox_graphite/rank_mbb2": fox_cmp["rank_mbb2"]}),
        "top_band_rank": TOP_BAND_RANK,
        "excluded_all": [{"object": o_, "L_erg_s": l_} for l_, o_ in excl_all],
        "excluded_rule": "rank_with_excluded adds back every inconsistent / model / range_shared entry; a shared range counts at its upper end for each object",
        "top_band_all_variants": all(v <= TOP_BAND_RANK for v in top_ranks.values()),
        "top_band_rule": "true only if every rank (each margin variant, with and without the excluded entries added back, the "
                         "epoch-matched maximum rank and the Fox graphite rank) is <= TOP_BAND_RANK",
        "margins_max_ratio": max(x for v in margins.values() for x in
                                 ([v["next_above"]["ratio_it_to_us"]] if v["next_above"] else []) + ([v["next_below"]["ratio_us_to_it"]] if v["next_below"] else [])),
        "subsets": "A = bolometric dust L from (modified) blackbody fits, detections; A-MIR = the part of A fitted to mid-IR "
                   "photometry only; per-object maximum; values as printed (no H0 rescaling; papers use H0 = 70-73)",
        "caveat": "sparse cadence: most literature peaks and this one are sampled values; rank differences under a factor of 2 are not meaningful",
    }


# ----------------------------------------------------------------------------------------------
# Optional image stage: NEOWISE-R L1b difference image (W1, W2)
# ----------------------------------------------------------------------------------------------
def stage_images(R, ra, dec, host, t_peak, nboot_img):
    from astropy.io import fits
    from astropy.wcs import WCS, FITSFixedWarning
    from astropy.stats import sigma_clipped_stats
    from scipy.ndimage import map_coordinates, generic_filter
    from scipy.optimize import least_squares
    import warnings
    warnings.simplefilter("ignore", FITSFixedWarning); warnings.simplefilter("ignore", RuntimeWarning)
    meta_b = fetch("irsa_ibe_meta", "p1bm_frm.csv", "https://irsa.ipac.caltech.edu/ibe/search/wise/neowiser/p1bm_frm",
                   params={"POS": f"{ra:.6f},{dec:.6f}", "ct": "csv"},
                   validate=lambda b: None if b.startswith(b"in_row_id") else (_ for _ in ()).throw(FetchError("IBE meta error")))
    meta = pd.read_csv(io.BytesIO(meta_b))
    if len(meta) == 0:
        raise FetchError("IBE: zero frames")
    half = 0.034
    fq = (f"SELECT ls_id,ra,dec,type,flux_r,flux_w1,flux_w2,shape_r,maskbits FROM ls_dr10.tractor WHERE "
          f"ra BETWEEN {ra - half / math.cos(math.radians(dec)):.6f} AND {ra + half / math.cos(math.radians(dec)):.6f} AND "
          f"dec BETWEEN {dec - half:.6f} AND {dec + half:.6f}")
    field = tap_csv("noirlab_datalab", "tractor_field_box.csv", "https://datalab.noirlab.edu/tap/sync", fq)
    base = "https://irsa.ipac.caltech.edu/ibe/data/wise/neowiser/p1bm_frm"
    fdir = CACHE / "irsa_ibe_frames"; fdir.mkdir(parents=True, exist_ok=True)
    sel_all = meta[(meta.qual_frame > 0) & (meta.saa_sep >= 5)]
    jobs = []
    for row in sel_all.itertuples():
        stem = f"{row.scan_id}{int(row.frame_num):03d}-w{row.band}"
        for kind, ext in (("int", "fits"), ("unc", "fits.gz"), ("msk", "fits.gz")):
            url = f"{base}/{row.scangrp}/{row.scan_id}/{int(row.frame_num):03d}/{stem}-{kind}-1b.{ext}?center={ra},{dec}&size=240arcsec"
            jobs.append((url, f"{stem}-{kind}.fits.gz"))

    def fits_ok(b):
        if not (b[:2] == b"\x1f\x8b" or b.startswith(b"SIMPLE")):
            raise FetchError("not FITS: " + b[:200].decode(errors="replace"))

    def dl_one(j):
        try:
            fetch("irsa_ibe_frames", j[1], j[0], validate=fits_ok, timeout_s=120, retries=8)
            return None
        except FetchError as e:
            return (j[1], str(e)[:200])

    with ThreadPoolExecutor(6) as ex:
        fails = [x for x in ex.map(dl_one, jobs) if x]
    fails = sorted(fails)
    out_all = {"n_meta_rows": int(len(meta)), "n_frames_qual_saa": int(len(sel_all)), "n_files": len(jobs), "n_failed": len(fails),
               "failed_files": [x[0] for x in fails], "failed_examples": fails[:5]}
    if len(fails) > 0.05 * len(jobs):
        raise FetchError(f"{len(fails)} of {len(jobs)} frame files failed")

    NPIX, SC = 161, 1.0 / 3600; C = (NPIX - 1) / 2
    ow = WCS(naxis=2); ow.wcs.ctype = ["RA---TAN", "DEC--TAN"]; ow.wcs.crval = [ra, dec]; ow.wcs.crpix = [C + 1, C + 1]; ow.wcs.cdelt = [-SC, SC]
    yy, xx = np.mgrid[0:NPIX, 0:NPIX]; rr = np.hypot(xx - C, yy - C)
    s2p = lambda a, d: tuple(float(v) for v in ow.all_world2pix(a, d, 0))
    XT, YT = s2p(ra, dec); XH, YH = s2p(host["ra"], host["dec"])
    BAD = (1 << 2) | (1 << 7) | (1 << 9) | sum(1 << b for b in range(10, 19)) | (1 << 19) | (1 << 21) | (1 << 26) | (1 << 27) | (1 << 28)
    from astropy.coordinates import SkyCoord
    exp_vec = np.array([v.arcsec for v in SkyCoord(host["ra"], host["dec"], unit="deg").spherical_offsets_to(SkyCoord(ra, dec, unit="deg"))])
    rng = np.random.default_rng(RNG_SEED)

    def gauss(x0, y0, fwhm):
        s = fwhm / 2.3548
        g = np.exp(-((xx - x0) ** 2 + (yy - y0) ** 2) / (2 * s * s))
        return g / (2 * np.pi * s * s)

    def clip_mean(cube):
        med = np.nanmedian(cube, axis=0); mad = 1.4826 * np.nanmedian(np.abs(cube - med), axis=0)
        c = np.where((np.abs(cube - med) > 4 * np.maximum(mad, 1e-9)) | ~np.isfinite(cube), np.nan, cube)
        return np.nanmean(c, axis=0)

    def run(band, regmode):
        F0u = WISE_F0_JY[band] * 1e6 * 1e-9
        sel = sel_all[sel_all.band == band]

        def load(row, dxy=(0.0, 0.0)):
            stem = f"{row.scan_id}{int(row.frame_num):03d}-w{band}"
            fi, fu, fm = (fdir / f"{stem}-{k}.fits.gz" for k in ("int", "unc", "msk"))
            if not (fi.exists() and fu.exists() and fm.exists()):
                return None, "missing"
            hdr = fits.getheader(fi); im = fits.getdata(fi).astype(float)
            unc = fits.getdata(fu).astype(float); msk = fits.getdata(fm).astype(np.int64)
            if im.shape != unc.shape or im.shape != msk.shape:
                return None, "shape"
            w = WCS(hdr)
            bad = ~np.isfinite(im) | ~np.isfinite(unc) | (unc <= 0) | ((msk & BAD) != 0)
            s = 10 ** (-0.4 * (float(hdr["MAGZP"]) - 22.5))
            good = im[~bad]
            if good.size < 0.5 * im.size:
                return None, "mostly_masked"
            _, med, _ = sigma_clipped_stats(good, sigma=3, maxiters=5)
            im = (im - med) * s
            pa = abs(np.linalg.det(w.pixel_scale_matrix)) * 3600 ** 2
            rx, ry = ow.all_pix2world(xx + dxy[0], yy + dxy[1], 0); ix, iy = w.all_world2pix(rx, ry, 0)
            inside = (ix >= 1) & (ix <= im.shape[1] - 2) & (iy >= 1) & (iy <= im.shape[0] - 2)
            imf = np.where(bad, np.nan, im)
            for _ in range(3):
                if not np.isnan(imf).any():
                    break
                imf = np.where(np.isnan(imf), generic_filter(imf, np.nanmedian, size=3, mode="nearest"), imf)
            imf = np.nan_to_num(imf)
            out = map_coordinates(imf, [iy, ix], order=3, mode="constant", cval=0.0) / pa
            badf = map_coordinates(bad.astype(float), [iy, ix], order=0, mode="constant", cval=1.0) > 0.5
            ok = inside & ~badf
            if not inside[rr <= 30].all():
                return None, "off_edge"
            if ok[rr <= 12].mean() < 0.75:
                return None, "target_masked"
            out[~ok] = np.nan
            return (out, float(row.mjd_obs)), "ok"

        def shift_fit(img, ref):
            m = (rr > 12) & (rr < 80) & np.isfinite(img) & np.isfinite(ref)
            def res_(p):
                sh = map_coordinates(np.nan_to_num(ref), [yy - p[1], xx - p[0]], order=3, mode="nearest")
                return (img - (p[2] * sh + p[3]))[m]
            return least_squares(res_, [0, 0, 1, 0], x_scale=[0.3, 0.3, 0.1, 0.01], max_nfev=200).x

        reasons, frames = {}, []
        for row in sel.itertuples():
            fr, why = load(row); reasons[why] = reasons.get(why, 0) + 1
            if fr is not None:
                frames.append([row, fr])
        if len(frames) < 50:
            raise ValueError(f"W{band}: only {len(frames)} usable frames {reasons}")
        shifts = np.zeros((len(frames), 2))
        for _ in range(2 if regmode == "reg" else 0):
            ref = np.nanmedian(np.array([f[1][0] for f in frames]), axis=0)
            new = []
            for k, (row, fr) in enumerate(frames):
                shifts[k] += shift_fit(fr[0], ref)[:2]
                fr2, _w = load(row, tuple(shifts[k])); new.append([row, fr2 if fr2 is not None else fr])
            frames = new
        cube = np.array([f[1][0] for f in frames]); mjd = np.array([f[1][1] for f in frames]); dt = mjd - t_peak
        order = np.argsort(mjd); brk = np.where(np.diff(mjd[order]) > GAP_DAYS)[0] + 1
        vid = np.empty(len(mjd), int)
        for v, idx in enumerate(np.split(order, brk)):
            vid[idx] = v
        pre = dt < -PRE_GAP_DAYS; post = (dt >= HI_WINDOW_D[0]) & (dt <= HI_WINDOW_D[1])
        PRE, POST = clip_mean(cube[pre]), clip_mean(cube[post])
        st = field[field.type.isin(["PSF", "REX"]) & (field.shape_r < 0.6) & (field.flux_w1 > 10)]
        fw = []
        for s in st.itertuples():
            x0, y0 = s2p(s.ra, s.dec)
            if not (12 < x0 < NPIX - 12 and 12 < y0 < NPIX - 12) or math.hypot(x0 - XT, y0 - YT) < 25:
                continue
            m = (np.hypot(xx - x0, yy - y0) < 10) & np.isfinite(PRE)
            r = least_squares(lambda p: (PRE - (p[0] * gauss(p[1], p[2], p[3]) + p[4]))[m], [PRE[m].sum(), x0, y0, 6.5, 0])
            if r.success and 4 < r.x[3] < 10 and r.x[0] > 0:
                fw.append((float(r.x[3]), float(r.x[0])))
        if len(fw) < 2:
            raise ValueError(f"W{band}: {len(fw)} PSF stars")
        FWHM = float(np.average([f[0] for f in fw], weights=[f[1] for f in fw]))

        def forced(img, pos, cen=None):
            cx, cy = cen if cen else (XT, YT)
            m = (np.hypot(xx - cx, yy - cy) < 9) & np.isfinite(img)
            A = np.stack([gauss(px, py, FWHM)[m] for px, py in pos] + [np.ones(m.sum())], 1)
            return np.linalg.lstsq(A, img[m], rcond=None)[0][:-1] * F0u

        def free(img, cx=None, cy=None):
            cx = XT if cx is None else cx; cy = YT if cy is None else cy
            m = (np.hypot(xx - cx, yy - cy) < 9) & np.isfinite(img)
            r = least_squares(lambda p: (img - (p[0] * gauss(p[1], p[2], FWHM) + p[3]))[m],
                              [max(np.nansum(np.where(m, img, 0)), 1.0), cx, cy, 0])
            return r.x[0] * F0u, -(r.x[1] - XH), r.x[2] - YH

        def measure(img):
            ff = free(img, (XT + XH) / 2, (YT + YH) / 2)
            jt, jh = forced(img, [(XT, YT), (XH, YH)])
            return {"f_T": forced(img, [(XT, YT)])[0], "f_H": forced(img, [(XH, YH)])[0], "joint_T": jt, "joint_H": jh,
                    "free_flux": ff[0], "dE": ff[1], "dN": ff[2]}

        hcs = np.array([free(np.where(np.isfinite(c), c, 0.0), XH, YH)[1:] for c in cube[pre]])
        okh = np.all(np.abs(hcs) < 5, axis=1)
        Dimg = POST - PRE
        res = measure(Dimg)
        ipre, ipost = np.where(pre)[0], np.where(post)[0]
        boot = []
        for _ in range(nboot_img):
            boot.append(measure(clip_mean(cube[rng.choice(ipost, ipost.size)]) - clip_mean(cube[rng.choice(ipre, ipre.size)])))
        bs = {k: float(np.std([b[k] for b in boot], ddof=1)) for k in boot[0]}
        cov = np.cov([b["dE"] for b in boot], [b["dN"] for b in boot])
        cen = np.array([res["dE"], res["dN"]])
        icov = np.linalg.inv(cov)
        chi_n = float(cen @ icov @ cen); dvt = cen - exp_vec; chi_t = float(dvt @ icov @ dvt)
        u = exp_vec / np.linalg.norm(exp_vec)
        along = float(cen @ u); perp = float(-cen[0] * u[1] + cen[1] * u[0])
        odd = pre & (vid % 2 == 1); even = pre & (vid % 2 == 0)
        null = measure(clip_mean(cube[odd]) - clip_mean(cube[even]))
        # empty-sky noise in D
        bright = field.flux_w1.values > 5
        sx = np.array([s2p(a, d)[0] for a, d in zip(field.ra, field.dec)]); sy = np.array([s2p(a, d)[1] for a, d in zip(field.ra, field.dec)])
        rnd, tries = [], 0
        while len(rnd) < 40 and tries < 5000:
            tries += 1
            r_, th = rng.uniform(30, 70), rng.uniform(0, 2 * np.pi)
            px, py = C + r_ * np.cos(th), C + r_ * np.sin(th)
            if np.min(np.hypot(sx[bright] - px, sy[bright] - py)) < 12:
                continue
            rnd.append(forced(Dimg, [(px, py)], cen=(px, py))[0])
        if len(rnd) < 40:
            raise ValueError("fewer than 40 empty positions")
        pv = []
        for v in np.unique(vid):
            s = vid == v
            if s.sum() >= 3:
                pv.append({"dt": float(np.median(dt[s])), "n": int(s.sum()), "f_T": float(forced(clip_mean(cube[s]) - PRE, [(XT, YT)])[0])})
        pre_sig = rmad([p["f_T"] for p in pv if p["dt"] < -PRE_GAP_DAYS])
        host_pre = free(PRE, XH, YH)
        return {"band": band, "regmode": regmode, "n_frames": int(len(cube)), "n_pre": int(pre.sum()), "n_post": int(post.sum()),
                "load_reasons": reasons, "psf_fwhm_arcsec": FWHM, "n_psf_stars": len(fw),
                "host_centroid_scatter_EN": [rmad(hcs[okh, 0]), rmad(hcs[okh, 1])],
                "D": res, "boot_std": bs, "snr_boot_T": res["f_T"] / bs["f_T"], "empty_std": float(np.std(rnd, ddof=1)),
                "snr_empty_T": res["f_T"] / float(np.std(rnd, ddof=1)),
                "centroid_EN": cen.tolist(), "centroid_err_EN": [float(math.sqrt(cov[0, 0])), float(math.sqrt(cov[1, 1]))],
                "chi2_vs_nucleus": chi_n, "chi2_vs_transient": chi_t, "along": along, "perp": perp,
                "expected_vec_EN": exp_vec.tolist(), "null_odd_even": null, "per_visit": pv, "per_visit_sigma_pre": pre_sig,
                "D_over_host_flux": res["f_T"] / host_pre[0], "nboot": nboot_img,
                "_stacks": (PRE, POST, Dimg, XT, YT, XH, YH)}

    runs = {}
    for band in (1, 2):
        for mode in ("reg", "noreg"):
            runs[f"w{band}_{mode}"] = run(band, mode)
    for band in (1, 2):
        a, b = runs[f"w{band}_reg"], runs[f"w{band}_noreg"]
        sa, sb = math.hypot(*a["host_centroid_scatter_EN"]), math.hypot(*b["host_centroid_scatter_EN"])
        out_all[f"w{band}_primary"] = "reg" if sa <= sb else "noreg"
    stacks = {k: v.pop("_stacks") for k, v in runs.items()}
    out_all["runs"] = runs
    out_all["rule"] = ("PRE = frames with dt < -45 d, POST = +300..+1000 d; 4-sigma-clipped means on a 1\"/pix grid; circular Gaussian "
                       "PSF from field point sources; errors by bootstrapping frames; primary alignment mode = smaller robust "
                       "frame-to-frame scatter of the host centroid in PRE frames")
    R["images"] = out_all
    return stacks


# ----------------------------------------------------------------------------------------------
# Figures
# ----------------------------------------------------------------------------------------------
def save_webp(fig, path, quality=82):
    from PIL import Image
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=fig.dpi)
    im = Image.open(buf).convert("RGB")
    im.save(path, "WEBP", quality=quality, method=6)
    if path.stat().st_size > 150 * 1024:
        im.save(path, "WEBP", quality=60, method=6)
    if path.stat().st_size > 150 * 1024:
        raise ValueError(f"{path.name} > 150 KB")


def compass(ax, x, y, L, color="w"):
    """Axes use x = East offset (positive East) with the x axis inverted, so +x is drawn to the left."""
    ax.annotate("", xy=(x, y + L), xytext=(x, y), arrowprops=dict(arrowstyle="->", color=color, lw=1.5))
    ax.annotate("", xy=(x + L, y), xytext=(x, y), arrowprops=dict(arrowstyle="->", color=color, lw=1.5))
    ax.text(x, y + L * 1.15, "N", color=color, ha="center", va="bottom", fontsize=10, weight="bold")
    ax.text(x + L * 1.2, y, "E", color=color, ha="center", va="center", fontsize=10, weight="bold")


def make_figures(R, assets, ra, dec, host, stacks, z, kpc_as):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from PIL import Image
    assets.mkdir(parents=True, exist_ok=True)
    made = {}
    # 1. Legacy DR10 grz cutout: 256 px at 0.1"/px
    pix, size = 0.1, 256
    b = fetch("legacy_viewer", "dr10_grz_256_0p1.fits", "https://www.legacysurvey.org/viewer/fits-cutout",
              params={"ra": f"{ra:.6f}", "dec": f"{dec:.6f}", "layer": "ls-dr10", "pixscale": pix, "size": size, "bands": "grz"},
              validate=lambda b: None if b.startswith(b"SIMPLE") else (_ for _ in ()).throw(FetchError("not FITS")))
    from astropy.io import fits as _fits
    from astropy.visualization import make_lupton_rgb
    cube = _fits.getdata(io.BytesIO(b)).astype(float)
    if cube.shape != (3, size, size):
        raise ValueError(f"unexpected cutout shape {cube.shape}")
    g_, r_, z_ = cube
    sky = rmad(r_)
    img = make_lupton_rgb(z_ * 0.8, r_ * 1.0, g_ * 1.6, Q=8, stretch=10 * sky, minimum=-0.5 * sky)  # asinh stretch
    fov = size * pix
    fig = plt.figure(figsize=(5.12, 5.12), dpi=100); ax = fig.add_axes([0, 0, 1, 1])
    ext = [fov / 2, -fov / 2, -fov / 2, fov / 2]  # x = East offset (East left), y = North
    ax.imshow(img, extent=ext, origin="lower")  # FITS row 0 is south, column 0 is east
    ax.set_xlim(fov / 2, -fov / 2); ax.set_ylim(-fov / 2, fov / 2); ax.axis("off")
    from astropy.coordinates import SkyCoord
    c0 = SkyCoord(ra, dec, unit="deg")
    hE, hN = [v.arcsec for v in c0.spherical_offsets_to(SkyCoord(host["ra"], host["dec"], unit="deg"))]
    for (x, y, col, lab, lx, ly, ha) in ((0, 0, "#ff4040", "AT2021abae (ZTF mean position)", -1.0, -4.5, "center"),
                                         (hE, hN, "#40e0ff", "host nucleus (Legacy DR10)", hE + 1.0, hN + 3.8, "center")):
        for sx_, sy_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ax.plot([x + 0.35 * sx_, x + 0.8 * sx_], [y + 0.35 * sy_, y + 0.8 * sy_], color=col, lw=2)
        ax.annotate(lab, xy=(x, y), xytext=(lx, ly), color=col, ha=ha, fontsize=9, weight="bold",
                    arrowprops=dict(arrowstyle="-", color=col, lw=1, shrinkA=2, shrinkB=10))
    compass(ax, -fov / 2 + 4.0, -fov / 2 + 2.0, 3.0)
    sb = 5.0
    ax.plot([fov / 2 - 2, fov / 2 - 2 - sb], [-fov / 2 + 1.6] * 2, color="w", lw=3)
    ax.text(fov / 2 - 2 - sb / 2, -fov / 2 + 2.1, f'5" = {5 * kpc_as:.1f} kpc', color="w", ha="center", fontsize=9)
    ax.text(fov / 2 - 0.8, fov / 2 - 1.2, "Legacy Surveys DR10 grz (asinh stretch)", color="w", fontsize=10, weight="bold", ha="left", va="top")
    ax.text(fov / 2 - 0.8, fov / 2 - 2.6, f'{fov:.1f}" field, N up, E left', color="w", fontsize=8, ha="left", va="top")
    p = assets / "cutout.webp"; save_webp(fig, p); plt.close(fig); made["cutout"] = p.name; made["cutout_fov_arcsec"] = fov
    # 2. NEOWISE W1 PRE/POST/DIFF
    if stacks:
        k = f"w1_{R['images']['w1_primary']}"
        PRE, POST, Dimg, XT, YT, XH, YH = stacks[k]
        h = 40
        sl = (slice(int(80 - h), int(80 + h + 1)), slice(int(80 - h), int(80 + h + 1)))
        fig, axs = plt.subplots(1, 3, figsize=(12.6, 4.4), dpi=100)
        u = WISE_F0_JY[1] * 1e-3  # stack unit -> uJy per 1" pixel
        P, Q, Dd = PRE[sl] * u, POST[sl] * u, Dimg[sl] * u
        vmax = np.nanpercentile(P, 99.7)
        run = R["images"]["runs"][k]
        titles = [f"Before: more than 45 d before peak ({run['n_pre']} frames)", f"After: +300 to +1000 d ({run['n_post']} frames)",
                  f"After minus before; forced photometry at the\ntransient position: S/N {run['snr_boot_T']:.1f}"]
        dm = np.nanmax(np.abs(Dd))
        for ax_, im_, tt, isd in zip(axs, (P, Q, Dd), titles, (False, False, True)):
            imh = ax_.imshow(im_, origin="lower", cmap="RdBu_r" if isd else "gray_r", vmin=-dm if isd else -0.05 * vmax,
                             vmax=dm if isd else vmax, extent=[h + 0.5, -h - 0.5, -h - 0.5, h + 0.5])
            ax_.set_xlim(h, -h); ax_.set_ylim(-h, h)
            ax_.set_title(tt, fontsize=9.5)
            ax_.plot(-(XH - 80), YH - 80, "+", color="#00a0ff", ms=12, mew=2)
            ax_.plot(-(XT - 80), YT - 80, "x", color="#ff3030", ms=9, mew=2)
            ax_.set_xticks([]); ax_.set_yticks([])
            compass(ax_, -h + 6, -h + 5, 8, color="k")
            ax_.plot([h - 5, h - 25], [-h + 4] * 2, "k-", lw=3); ax_.text(h - 15, -h + 6, '20"', ha="center", fontsize=9)
            if isd:
                cb = fig.colorbar(imh, ax=ax_, fraction=0.046, pad=0.02); cb.set_label("µJy per 1\" pixel", fontsize=9)
        fig.suptitle(f"NEOWISE W1 single-exposure stacks (PSF FWHM {run['psf_fwhm_arcsec']:.1f}\")    + host nucleus    x transient    N up, E left",
                     fontsize=11, y=0.99)
        fig.tight_layout(rect=[0, 0, 1, 0.92])
        p = assets / "neowise_w1_diff.webp"; save_webp(fig, p); plt.close(fig); made["neowise"] = p.name
    # 3. W1/W2 excess vs controls
    nw = R["neowise"]
    fig, axs = plt.subplots(2, 1, figsize=(8, 6.4), dpi=100, sharex=True)
    for ax_, band in zip(axs, (1, 2)):
        for c, v in nw["control_visits_frac"].items():
            x = [a for a, b_ in v[f"w{band}"]]; y = [100 * b_ for a, b_ in v[f"w{band}"]]
            ax_.plot(x, y, "-", color="0.75", lw=0.7, zorder=1)
        tv = nw["cuts"]["session"][f"w{band}_floored"]["visits"]
        ax_.errorbar([x["dt_days"] for x in tv], [100 * x["frac_excess"] for x in tv],
                     [100 * x["err_ujy"] / nw["cuts"]["session"][f"w{band}_floored"]["baseline_ujy"] for x in tv],
                     fmt="o", color="#c0392b" if band == 1 else "#7d3c98", ms=5, zorder=3, label=f"AT2021abae host+transient W{band}")
        ax_.plot([], [], "-", color="0.75", label=f"{nw['n_controls']} control galaxies")
        ax_.axvline(0, color="k", ls=":", lw=1); ax_.axhline(0, color="k", lw=0.5)
        ax_.set_ylabel(f"W{band} change vs pre-peak (%)"); ax_.legend(loc="upper left", fontsize=8)
    axs[1].set_xlabel("observed days from ZTF r-band peak (MJD %.1f)" % R["ztf"]["t_peak_mjd_r"])
    axs[0].set_title("NEOWISE W1 and W2 per-visit medians after quality cuts, against control galaxies", fontsize=10)
    fig.tight_layout()
    p = assets / "wise_lightcurve.webp"; save_webp(fig, p); plt.close(fig); made["wise_lc"] = p.name
    # 4. ZTF colour and temperature
    zt = R["ztf"]; col = zt["colour"]
    fig, axs = plt.subplots(3, 1, figsize=(8, 8.4), dpi=100, sharex=True)
    det = zt["detections_table"]; t0 = zt["t_peak_mjd_r"]
    for f, cc, n in ((1, "#1e8449", "g"), (2, "#c0392b", "r")):
        x = [(d["mjd"] - t0) / (1 + z) for d in det if d["fid"] == f]; y = [d["mag"] - zt["mu"] - zt["K_corr_mag"] for d in det if d["fid"] == f]
        e = [d["err"] for d in det if d["fid"] == f]
        axs[0].errorbar(x, y, e, fmt="o", ms=3, color=cc, label=f"ZTF {n} (difference image, MW-corrected)")
    axs[0].invert_yaxis(); axs[0].set_ylabel("absolute mag"); axs[0].legend(fontsize=8)
    pr = col["pairs"]
    x = np.array([q["t_rest"] for q in pr]); y = np.array([q["gr"] for q in pr]); e = np.array([q["egr"] for q in pr])
    axs[1].errorbar(x, y, e, fmt="ko", ms=3)
    xx_ = np.linspace(0, x.max(), 10)
    sel = x >= 0
    w = 1 / e[sel] ** 2; A = np.vstack([x[sel], np.ones(sel.sum())]).T; beta = np.linalg.solve(A.T @ (A * w[:, None]), A.T @ (w * y[sel]))
    axs[1].plot(xx_, beta[0] * xx_ + beta[1], "b-", lw=1, label=f"slope {col['slope_mag_per_100d']:+.2f} ± {col['slope_err_mag_per_100d']:.2f} mag/100 d")
    axs[1].set_ylabel("g - r (same night)"); axs[1].legend(fontsize=8)
    T = np.array([q["T"] if np.isfinite(q["T"]) else np.nan for q in pr])
    lo = np.array([q["T_lo"] for q in pr]); hi = np.array([q["T_hi"] if np.isfinite(q["T_hi"]) else 3e4 for q in pr])
    axs[2].errorbar(x, T, [np.clip(T - lo, 0, None), np.clip(hi - T, 0, None)], fmt="ko", ms=3)
    axs[2].set_yscale("log"); axs[2].set_ylim(3000, 30000); axs[2].set_ylabel("blackbody T from g - r (K)")
    axs[2].set_xlabel("rest-frame days from ZTF r-band peak")
    axs[0].set_title(f"AT2021abae ZTF alert photometry (z = {z:.5f}, Planck18)", fontsize=10)
    fig.tight_layout()
    p = assets / "ztf_colour.webp"; save_webp(fig, p); plt.close(fig); made["ztf"] = p.name
    return made


# ----------------------------------------------------------------------------------------------
def main():
    global CACHE
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default=str(pathlib.Path.home() / ".cache" / "at2021abae-reproduce"))
    ap.add_argument("--images", action="store_true", help="also rebuild the NEOWISE L1b difference image (~70 MB download)")
    ap.add_argument("--assets", default=None, help="directory to write the WebP figures")
    ap.add_argument("--validate", action="store_true", help="run the pre-registered known-positive test (SN 2018crl, SN 2019ibk)")
    ap.add_argument("--nboot", type=int, default=1000, help="bootstrap draws for the dust fits")
    ap.add_argument("--nboot-img", type=int, default=200, help="bootstrap draws for the image photometry")
    a = ap.parse_args()
    CACHE = pathlib.Path(a.cache).expanduser()
    CACHE.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    from astropy.cosmology import Planck18 as cosmo
    R = {"target": {"tns": TNS_NAME, "aliases": ALIASES, "host_sdss": HOST_NAME_SDSS, "host_wise": HOST_NAME_WISE},
         "constants": {"WISE_F0_JY": WISE_F0_JY, "WISE_F0_SOURCE": WISE_F0_SOURCE, "SF11": SF11_SOURCE,
                       "SN2010jl": SN2010JL_SOURCE, "superphot": SUPERPHOT_CITATION, "V_REF_KMS": V_REF_KMS,
                       "GAP_DAYS": GAP_DAYS, "PRE_GAP_DAYS": PRE_GAP_DAYS, "FLOOR": FLOOR, "HI_WINDOW_D": HI_WINDOW_D,
                       "TARGET_CONE_ARCSEC": TARGET_CONE_ARCSEC, "CTRL_CONE_ARCSEC": CTRL_CONE_ARCSEC,
                       "ZTFDR_MAX_RMS_PULL": ZTFDR_MAX_RMS_PULL, "ZTFDR_CHECK_RATIO": list(ZTFDR_CHECK_RATIO),
                       "TOP_BAND_RANK": TOP_BAND_RANK, "COMPARABLE_FACTOR": COMPARABLE_FACTOR, "OFFSET_SIGMA_MIN": OFFSET_SIGMA_MIN}}
    det, nd, obj = stage_ztf(R, cosmo)
    ra, dec = float(obj["meanra"]), float(obj["meandec"])
    R["target"]["ra"], R["target"]["dec"] = ra, dec
    z, dl, kpc_as, sra, sdec = stage_sdss(R, cosmo)
    host = stage_legacy_host(ra, dec, sra, sdec)
    dust = stage_dust(ra, dec)
    bands = {"g": svo_band("Palomar/ZTF.g"), "r": svo_band("Palomar/ZTF.r"), "W1": svo_band("WISE/WISE.W1"), "W2": svo_band("WISE/WISE.W2")}
    stage_superphot(R)
    t_peak = stage_ztf_analysis(R, det, nd, dust, z, dl, kpc_as, host, bands)
    dS, _data = stage_neowise(R, ra, dec, t_peak, host, z, dl)
    stage_dust_fit(R, dS, t_peak, z, dl, bands, a.nboot, R["ztf"]["last_nondet_before_first_det_mjd"])
    stage_literature(R)
    stage_echo(R, z, dl, bands)
    Mg = R["ztf"]["peak_g"]["M"]
    R["slsn_check"] = {**SLSN_REF, "ours_M_g": Mg, "fainter_than_cutoff": Mg > SLSN_REF["cutoff_Mg"], "mag_fainter_than_cutoff": Mg - SLSN_REF["cutoff_Mg"],
                       "mag_fainter_than_ptf_mean": Mg - SLSN_REF["ptf_mean_Mg"]}
    stage_ztf_dr(R, z, dl, bands)
    stage_early_w2(R)
    stage_xray_radio(R, R["ztf"]["offset"]["host"]["ra"], R["ztf"]["offset"]["host"]["dec"], dl * 3.0857e24)
    if a.validate:
        stage_validate(R)
    else:
        R["validation"] = {"status": "NOT RUN (use --validate)", "injection_recovery": "NOT TESTED"}
    stacks = stage_images(R, ra, dec, host, t_peak, a.nboot_img) if a.images else None
    # rounded series for the Skydex data-plot viewer (observed days from the ZTF r peak; flux density in uJy)
    zt = R["ztf"]; nw = R["neowise"]["cuts"]["session"]
    vs = {}
    for f, n in ((1, "ztf_g"), (2, "ztf_r")):
        pts = []
        for d in zt["detections_table"]:
            if d["fid"] == f:
                fl = 3631e6 * 10 ** (-0.4 * d["mag"])
                pts.append([round(d["mjd"] - t_peak, 1), round(fl, 1), round(fl * 0.4 * math.log(10) * d["err"], 1)])
        vs[n] = pts
    for b in (1, 2):
        zz = nw[f"w{b}_floored"]
        vs[f"w{b}_excess"] = [[round(v["dt_days"], 1), round(v["excess_ujy"], 1), round(math.hypot(v["err_ujy"], zz["err_baseline_ujy"]), 1)]
                              for v in zz["visits"]]
    R["viewer_series"] = vs
    R["constants"].update({"Z_THRESH": 3, "PLATEAU_FRAC": 0.5, "CTRL_N": CTRL_N, "CTRL_RADIUS_DEG": CTRL_RADIUS_DEG,
                           "SAME_NIGHT_D": 1.0, "NUCLEUS_RADIUS_ARCSEC": 0.5, "BETA_MBB": 1, "PRE_PEAK_DAYS": PRE_GAP_DAYS,
                           "SUPERPHOT_IIN_PERF": SUPERPHOT_IIN_PERF, "SHARMA2023": SHARMA2023, "NONDET_MARGIN_MAG": ZTF_NONDET_DEPTH_MARGIN_MAG,
                           "CTRL_FIELD_ARCSEC": 900, "RADIO_CONE_ARCSEC": 30, "RADIO_SIGMA": 5, "DECLINE_WINDOWS_D": [[0, 60], [60, 200], [200, 600]]})
    if a.assets:
        R["assets"] = make_figures(R, pathlib.Path(a.assets), ra, dec, host, stacks, z, kpc_as)
    R["run"] = {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "elapsed_s": round(time.time() - t0, 1),
                "images_stage": bool(a.images), "n_downloads": sum(1 for x in FETCH_LOG if not x["cached"] and not x.get("busy_retry")), "n_tap_busy_retries": sum(1 for x in FETCH_LOG if x.get("busy_retry")),
                "n_cached": sum(1 for x in FETCH_LOG if x["cached"]), "python": sys.version.split()[0],
                "numpy": np.__version__, "pandas": pd.__version__,
                "fetch_log": [x for x in FETCH_LOG if x["source"] not in ("irsa_ibe_frames",)]}

    def clean(o):
        if isinstance(o, dict):
            return {str(k): clean(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [clean(v) for v in o]
        if isinstance(o, (np.floating, float)):
            return None if not np.isfinite(o) else float(o)
        if isinstance(o, np.integer):
            return int(o)
        if isinstance(o, np.bool_):
            return bool(o)
        return o

    OUT_JSON.write_text(json.dumps(clean(R), indent=1))
    print(f"wrote {OUT_JSON.name} in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
