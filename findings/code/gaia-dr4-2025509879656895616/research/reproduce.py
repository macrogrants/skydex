#!/usr/bin/env python3
"""Re-derive every number for the neutron-star-lane candidate Gaia DR4 2025509879656895616.

Usage (isolated interpreter; downloads are untrusted data and stay in the cache, outside Git):

    python3 -I reproduce.py --cache <dir> [--out DIR] [--nboot 200] [--nmc 200000] [--xp] [--skip-sed]

Public inputs, all fetched anonymously and cached:
  * Gaia TAP https://gea.esac.esa.int/tap-server/tap/sync (gaiadr4.*, gaiadr3.*)
  * Gaia data server https://gea.esac.esa.int/data-server/data (EPOCH_ASTROMETRY,
    EPOCH_PARAMETERS_RVS_SINGLE, EPOCH_PHOTOMETRY). If a product cannot be downloaded the
    section that needs it is reported as "not available", never filled in.
  * MIST v1.2 isochrones (mist.science, basic isochrones, vvcrit 0.4)
  * VizieR CfA mirror: AllWISE (II/328), Gaia DR3 XP sampled spectra (I/355/xpsample)
  * IRSA ZTF DR light curves; MAST CAOM cone (UV and TESS coverage)
  * CK04 model atmospheres (STScI) and filter curves (SVO Filter Profile Service)

The epoch-astrometry fitter is the sprint's blind-rebuild code eafit.py (validated on Gaia BH1-3),
imported unchanged from ./eafit.py if present, else from ../../../rebuild/code/.
Writes key-numbers.json, plot-epoch-astrometry.csv, plot-epoch-rv.csv, plot-model-rv.csv to --out.
"""
import argparse
import csv
import io
import json
import math
import re
import sys
import tarfile
import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

import numpy as np

SID = 2025509879656895616
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
DATASERVER = "https://gea.esac.esa.int/data-server/data"
VIZ = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?"
MIST_URL = "https://mist.science/data/tarballs_v1.2/MIST_v1.2_vvcrit0.4_basic_isos.txz"
CK04 = "https://archive.stsci.edu/hlsps/reference-atlases/cdbs/grid/ck04models/ckp00/ckp00_{t}.fits"
SVO = "https://svo2.cab.inta-csic.es/theory/fps/fps.php?ID={fid}"
ZTF = ("https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?POS=CIRCLE%20{ra}%20{dec}%200.000417"
       "&BANDNAME={band}&FORMAT=csv")
HERE = Path(__file__).resolve().parent

AU_PER_YR_KMS = 4.740470446
DAY_J2017p5_FROM_2010 = 2739.375   # J2017.5 (JD 2457936.875) minus J2010.0 (JD 2455197.5)
JD_J2017p5 = 2457936.875
PLX_EXTRA = 0.007                  # mas added in quadrature to the parallax error (as in Gaia's DR4 BH paper)
MSUN_BOL = 4.74
RSUN_PC = 2.25461e-8
HC = 6.62607e-27 * 2.99792458e18
SIGMA_SB = 5.670374e-5
RSUN_CM = 6.957e10
PC_CM = 3.0857e18
WD_MCH = 1.454


# ----------------------------------------------------------------------------- download helpers
def http(url, data=None, tries=6, pause=8, timeout=150, check=None):
    last = None
    for _ in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers={"User-Agent": "research-script"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                body = r.read()
            if body and (check is None or check(body)):
                return body
            last = "empty or invalid body"
        except Exception as exc:  # noqa: BLE001 - network errors are retried
            last = repr(exc)
        time.sleep(pause)
    raise RuntimeError(f"giving up on {url[:120]}: {last}")


def tap(query, cache, name):
    path = cache / "tap" / f"{name}.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    ok = lambda b: not b.lstrip().startswith(b"<")  # noqa: E731  (VOTable error page)
    if not path.exists():
        data = urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": query}).encode()
        path.write_bytes(http(TAP, data=data, check=ok))
    return list(csv.DictReader(io.StringIO(path.read_text())))


def epoch_product(rtype, cache, tries=3):
    """Return the cached zip for a data-server product, downloading it if needed; None if unavailable."""
    for p in (cache / f"{rtype}_{SID}.zip", cache / "ds" / f"{rtype}_{SID}.zip"):
        if p.exists():
            return p
    path = cache / f"{rtype}_{SID}.zip"
    data = urllib.parse.urlencode({"RETRIEVAL_TYPE": rtype, "ID": str(SID), "RELEASE": "Gaia DR4",
                                   "DATA_STRUCTURE": "DATAMODEL_GAIA", "FORMAT": "csv",
                                   "USE_ZIP_ALWAYS": "true", "VALID_DATA": "false"}).encode()

    def ok(b):
        try:
            return zipfile.ZipFile(io.BytesIO(b)).testzip() is None
        except zipfile.BadZipFile:
            return False
    try:
        path.write_bytes(http(DATASERVER, data=data, tries=tries, pause=20, check=ok))
        return path
    except RuntimeError:
        return None


def zip_csv_rows(path):
    with zipfile.ZipFile(path) as z:
        name = [n for n in z.namelist() if n.lower().endswith(".csv")][0]
        return list(csv.DictReader(io.StringIO(z.read(name).decode())))


def sha256(path):
    import hashlib
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def f(row, key):
    v = row.get(key, "") if row else ""
    try:
        return float(v) if v not in ("", None, "null") else float("nan")
    except ValueError:
        return float("nan")


def viz_rows(params, cache, name):
    path = cache / "viz" / f"{name}.tsv"
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_bytes(http(VIZ + urllib.parse.urlencode(params), check=lambda b: b"#" in b[:200]))
    lines = [l for l in path.read_text().splitlines() if l and not l.startswith("#")]
    if len(lines) < 3:
        return []
    head = [h.strip() for h in lines[0].split("\t")]
    return [dict(zip(head, [x.strip() for x in l.split("\t")])) for l in lines[3:]]


# ----------------------------------------------------------------------------- orbit helpers
def kepler_E(M, e):
    E = np.array(M, dtype=float, copy=True)
    for _ in range(60):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return E


def rv_model(t_rel, P, e, omega_deg, Tp, K, gamma):
    M = np.mod(2 * np.pi * (np.asarray(t_rel) - Tp) / P, 2 * np.pi)
    E = kepler_E(M, e)
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    w = np.radians(omega_deg)
    return gamma + K * (np.cos(nu + w) + e * np.cos(w))


def thiele_innes(a0, inc, omega, Omega):
    i, w, O = np.radians([inc, omega, Omega])
    A = a0 * (np.cos(w) * np.cos(O) - np.sin(w) * np.sin(O) * np.cos(i))
    B = a0 * (np.cos(w) * np.sin(O) + np.sin(w) * np.cos(O) * np.cos(i))
    F = -a0 * (np.sin(w) * np.cos(O) + np.cos(w) * np.sin(O) * np.cos(i))
    G = -a0 * (np.sin(w) * np.sin(O) - np.cos(w) * np.cos(O) * np.cos(i))
    return A, B, F, G


def solve_m2(fm, m1):
    """Solve M2^3 = fm (M1+M2)^2 for M2 (vectorised Newton)."""
    fm, m1 = np.broadcast_arrays(np.asarray(fm, float), np.asarray(m1, float))
    m2 = np.maximum(fm, 0.0) + m1 + 1.0
    for _ in range(80):
        g = m2 ** 3 - fm * (m1 + m2) ** 2
        dg = 3 * m2 ** 2 - 2 * fm * (m1 + m2)
        m2 = np.maximum(m2 - g / dg, 1e-6)
    return m2


def pct(x, q):
    return float(np.nanpercentile(x, q))


def summ(x):
    x = np.asarray(x, float)
    return {"median": pct(x, 50), "p05": pct(x, 5), "p16": pct(x, 16), "p84": pct(x, 84), "p95": pct(x, 95),
            "p0.135": pct(x, 0.135), "p99.865": pct(x, 99.865)}


def jd_to_date(jd):
    from datetime import datetime, timedelta
    return (datetime(2000, 1, 1, 12) + timedelta(days=float(jd) - 2451545.0)).strftime("%Y-%m-%d")


def date_to_jd(s):
    from datetime import datetime
    d = datetime.strptime(s, "%Y-%m-%d")
    return 2451545.0 + (d - datetime(2000, 1, 1, 12)).total_seconds() / 86400


# ----------------------------------------------------------------------------- stars
def bc_g(teff):
    """Gaia G bolometric correction, Andrae et al. 2018 (A&A 616, A8) polynomial, 3300-8000 K."""
    x = teff - 5772.0
    if teff >= 4000:
        a = (6.000e-02, 6.731e-05, -6.647e-08, 2.859e-11, -7.197e-15)
    else:
        a = (1.749e+00, 1.977e-03, 3.737e-07, -8.966e-11, -4.183e-14)
    return sum(c * x ** k for k, c in enumerate(a))


def ms_star(m):
    """Middle-aged main-sequence star of mass m: (L, Teff, R, M_G). L from Eker et al. 2018 (A&A? MNRAS 479,
    5491) piecewise mass-luminosity; R = m^0.9 below 1 Msun, else Eker 2015 Teff for m >= 1.5 with a
    log-linear bridge. Treat the G-band light as a ~30% estimate."""
    lm = math.log10(m)
    if m <= 0.45:
        lL = 2.028 * lm - 0.976
    elif m <= 0.72:
        lL = 4.572 * lm - 0.102
    elif m <= 1.05:
        lL = 5.743 * lm - 0.007
    elif m <= 2.4:
        lL = 4.329 * lm + 0.010
    else:
        lL = 3.967 * lm + 0.093
    L = 10 ** lL
    if m <= 1.0:
        R = m ** 0.9
        T = 5772.0 * (L / R ** 2) ** 0.25
    else:
        lT15 = -0.170 * math.log10(1.5) ** 2 + 0.888 * math.log10(1.5) + 3.671
        lT = (-0.170 * lm ** 2 + 0.888 * lm + 3.671) if m >= 1.5 else 3.7613 + (lT15 - 3.7613) * lm / math.log10(1.5)
        T = 10 ** lT
        R = math.sqrt(L) / (T / 5772.0) ** 2
    MG = MSUN_BOL - 2.5 * math.log10(L) - bc_g(min(max(T, 3300), 8000))
    return L, T, R, MG


def wd_radius(m):
    """Nauenberg (1972) zero-temperature mass-radius relation, Rsun."""
    x = m / WD_MCH
    return 0.0112 * math.sqrt(max(x ** (-2 / 3) - x ** (2 / 3), 1e-6))


# ----------------------------------------------------------------------------- MIST isochrones
def mist_points(cache, fehs=("m0.25", "p0.00", "p0.25", "p0.50")):
    d = cache / "mist"
    d.mkdir(parents=True, exist_ok=True)
    tarp = d / "MIST_v1.2_vvcrit0.4_basic_isos.txz"
    out = {}
    need = [fe for fe in fehs if not (d / f"feh_{fe}.npy").exists()]
    if need:
        if not tarp.exists():
            tarp.write_bytes(http(MIST_URL, tries=3, timeout=1500))
        with tarfile.open(tarp) as tf:
            for m in tf.getmembers():
                for fe in need:
                    if m.name.endswith(f"MIST_v1.2_feh_{fe}_afe_p0.0_vvcrit0.4_basic.iso"):
                        txt = tf.extractfile(m).read().decode().splitlines()
                        cols = None
                        rows = []
                        for line in txt:
                            if line.startswith("# EEP"):
                                cols = line[1:].split()
                            elif line.strip() and not line.startswith("#"):
                                rows.append([float(x) for x in line.split()])
                        a = np.array(rows)
                        keep = [cols.index(c) for c in ("log10_isochrone_age_yr", "initial_mass", "star_mass",
                                                         "log_L", "log_Teff", "log_g", "phase")]
                        np.save(d / f"feh_{fe}.npy", a[:, keep])
    for fe in fehs:
        out[fe] = np.load(d / f"feh_{fe}.npy")
    return out


def isochrone_mass(iso, teff, steff, lum, slum, logg, slogg, rng, nsamp=40000):
    """Posterior of current mass over MIST points: Gaussian likelihood in Teff, L, log g; Salpeter
    weighting in initial mass along each isochrone, uniform in age (ages 0.1-13 Gyr, phases MS..RGB)."""
    age, mi, m, lL, lT, lg, ph = iso.T
    sel = (ph >= 0) & (ph <= 2) & (age >= 8.0) & (age <= 10.13)
    age, mi, m, lL, lT, lg = age[sel], mi[sel], m[sel], lL[sel], lT[sel], lg[sel]
    w = np.zeros(len(m))
    for a in np.unique(age):
        k = np.where(age == a)[0]
        dm = np.gradient(mi[k]) if len(k) > 1 else np.ones(len(k))
        w[k] = np.abs(dm) * mi[k] ** -2.35 * 10 ** a  # uniform in linear age
    chi2 = ((10 ** lT - teff) / steff) ** 2 + ((10 ** lL - lum) / slum) ** 2 + ((lg - logg) / slogg) ** 2
    post = w * np.exp(-0.5 * (chi2 - chi2.min()))
    post /= post.sum()
    idx = rng.choice(len(m), size=nsamp, p=post)
    return m[idx], 10 ** (age[idx] - 9), {"min_chi2": float(chi2.min()), "n_points": int(len(m))}


# ----------------------------------------------------------------------------- SED (CK04 + blackbody WDs)
class SED:
    def __init__(self, cache, bands):
        from astropy.io import fits
        self.cache = cache / "sed"
        self.cache.mkdir(parents=True, exist_ok=True)
        self.temps = list(range(3500, 13001, 250))
        self.models = {}
        for t in self.temps:
            p = self.cache / f"ckp00_{t}.fits"
            if not p.exists():
                p.write_bytes(http(CK04.format(t=t), tries=4, pause=5))
            with fits.open(p) as h:
                dd = h[1].data
                self.wave = np.array(dd["WAVELENGTH"], float)
                self.models[t] = {g: np.array(dd[g], float) for g in ("g35", "g40", "g45")}
        self.curves = {}
        for name, fid in bands.items():
            p = self.cache / (fid.replace("/", "_") + ".xml")
            if not p.exists():
                p.write_bytes(http(SVO.format(fid=fid), tries=4, pause=5))
            s = p.read_text()
            arr = np.array(re.findall(r"<TD>([^<]+)</TD>\s*<TD>([^<]+)</TD>", s), float)
            zp = re.search(r'name="ZeroPoint"[^>]*value="([^"]+)"', s)
            piv = re.search(r'name="WavelengthPivot"[^>]*value="([^"]+)"', s)
            self.curves[name] = (arr[:, 0], arr[:, 1], float(zp.group(1)) if zp else np.nan,
                                 float(piv.group(1)) if piv else np.nan)

    def spectrum(self, teff, grav="g35"):
        ts = np.array(self.temps)
        t0, t1 = ts[ts <= teff].max(), ts[ts >= teff].min()
        f0, f1 = self.models[t0][grav], self.models[t1][grav]
        if t0 == t1:
            return f0.copy()
        w = (teff - t0) / (t1 - t0)
        lf = (1 - w) * np.log10(np.maximum(f0, 1e-40)) + w * np.log10(np.maximum(f1, 1e-40))
        return 10 ** lf

    def blackbody(self, teff):
        lam = self.wave * 1e-8
        h, c, k = 6.62607e-27, 2.99792458e10, 1.380649e-16
        with np.errstate(over="ignore"):
            B = 2 * h * c ** 2 / lam ** 5 / np.expm1(np.minimum(h * c / (lam * k * teff), 700))
        return np.pi * B * 1e-8  # surface flux per Angstrom

    @staticmethod
    def ext(wave_A, Av, Rv=3.1):
        """CCM 1989 extinction (mag) at wave_A."""
        x = 1e4 / np.asarray(wave_A, float)
        a = np.zeros_like(x)
        b = np.zeros_like(x)
        ir = (x >= 0.3) & (x < 1.1)
        a[ir], b[ir] = 0.574 * x[ir] ** 1.61, -0.527 * x[ir] ** 1.61
        op = (x >= 1.1) & (x < 3.3)
        y = x[op] - 1.82
        a[op] = 1 + 0.17699 * y - 0.50447 * y ** 2 - 0.02427 * y ** 3 + 0.72085 * y ** 4 + 0.01979 * y ** 5 - 0.77530 * y ** 6 + 0.32999 * y ** 7
        b[op] = 1.41338 * y + 2.28305 * y ** 2 + 1.07233 * y ** 3 - 5.38434 * y ** 4 - 0.62251 * y ** 5 + 5.30260 * y ** 6 - 2.09002 * y ** 7
        uv = (x >= 3.3) & (x <= 10.0)
        xu = x[uv]
        fa = np.where(xu >= 5.9, -0.04473 * (xu - 5.9) ** 2 - 0.009779 * (xu - 5.9) ** 3, 0.0)
        fb = np.where(xu >= 5.9, 0.2130 * (xu - 5.9) ** 2 + 0.1207 * (xu - 5.9) ** 3, 0.0)
        a[uv] = 1.752 - 0.316 * xu - 0.104 / ((xu - 4.67) ** 2 + 0.341) + fa
        b[uv] = -3.090 + 1.825 * xu + 1.206 / ((xu - 4.62) ** 2 + 0.263) + fb
        return Av * (a + b / Rv)

    def observed(self, surf, R_rsun, d_pc, Av):
        return surf * (R_rsun * RSUN_PC / d_pc) ** 2 * 10 ** (-0.4 * self.ext(self.wave, Av))

    def band(self, flam, band):
        lam, T, zp_jy, piv = self.curves[band]
        fl = np.interp(lam, self.wave, flam)
        mean = np.trapezoid(fl * T * lam, lam) / np.trapezoid(T * lam, lam)
        return mean, zp_jy * 1e-23 * 2.99792458e18 / piv ** 2

    def mag(self, flam, band):
        mean, zp = self.band(flam, band)
        return -2.5 * np.log10(mean / zp)

    def uvot(self, flam, band, zp_ab):
        lam, A, _, _ = self.curves[band]
        rate = np.trapezoid(np.interp(lam, self.wave, flam) * A * lam / HC, lam)
        return float(rate), float(zp_ab - 2.5 * np.log10(rate))

    def ab(self, flam, band):
        lam, T, _, _ = self.curves[band]
        fl = np.interp(lam, self.wave, flam)
        fnu = np.trapezoid(fl * T * lam, lam) / np.trapezoid(T * 2.99792458e18 / lam, lam)
        return float(-2.5 * np.log10(fnu) - 48.6)


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True, help="download cache, keep outside Git")
    ap.add_argument("--out", default=str(HERE))
    ap.add_argument("--nboot", type=int, default=200)
    ap.add_argument("--nmc", type=int, default=200000)
    ap.add_argument("--xp", action="store_true", help="also run the Gaia DR3 XP blue-index test (off by default: "
                    "a massive WD adds <= 0.7%% of the 330-400 nm flux even at 50 kK, see sed.wd_companion_predictions)")
    ap.add_argument("--skip-sed", action="store_true")
    args = ap.parse_args()
    cache = Path(args.cache).resolve()
    cache.mkdir(parents=True, exist_ok=True)
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(20261209)
    N = args.nmc
    K = {"source_id": SID, "constants": {"J2017.5_minus_J2010.0_days": DAY_J2017p5_FROM_2010,
                                         "parallax_extra_error_mas": PLX_EXTRA, "n_mc": N, "seed": 20261209}}

    # ================================================================ 1. catalogue rows
    w = f"WHERE source_id = {SID}"
    gs = tap(f"SELECT * FROM gaiadr4.gaia_source {w}", cache, "gaia_source")[0]
    nss = tap(f"SELECT * FROM gaiadr4.nss_two_body_orbit {w}", cache, "nss_two_body_orbit")
    assert len(nss) == 1, "expected exactly one nss_two_body_orbit row"
    o = nss[0]
    mas = tap(f"SELECT * FROM gaiadr4.nss_masses {w}", cache, "nss_masses")
    apx = tap(f"SELECT * FROM gaiadr4.ap_xp {w}", cache, "ap_xp")[0]
    apxs = tap(f"SELECT * FROM gaiadr4.ap_xp_supp {w}", cache, "ap_xp_supp")
    apr = tap(f"SELECT * FROM gaiadr4.ap_rvs {w}", cache, "ap_rvs")[0]
    ape = tap(f"SELECT * FROM gaiadr4.ap_emission {w}", cache, "ap_emission")
    apc = tap(f"SELECT * FROM gaiadr4.ap_class {w}", cache, "ap_class")
    asr = tap(f"SELECT * FROM gaiadr4.all_source_rvs {w}", cache, "all_source_rvs")[0]
    asf = tap(f"SELECT * FROM gaiadr4.all_source_flags {w}", cache, "all_source_flags")[0]
    spu = tap(f"SELECT * FROM gaiadr4.spurious_signal {w}", cache, "spurious_signal")[0]
    lia = tap(f"SELECT * FROM gaiadr4.rvs_two_body_orbit {w}", cache, "rvs_two_body_orbit")
    xps = tap(f"SELECT * FROM gaiadr4.xp_summary {w}", cache, "xp_summary")
    rtd = tap(f"SELECT transit_id, is_ccd_valid, ccd_used_in_combine FROM gaiadr4.rvs_transit_description {w}",
              cache, "rvs_transit_description")
    empty_tables = {}
    for t in ("bh_two_body_orbit", "nss_multiple_orbits", "nss_acceleration_astro", "nss_non_linear_spectro",
              "vari_classifier_result", "vari_eclipsing_binary", "vari_short_timescale", "vari_rotation_modulation",
              "vari_compact_companion", "vari_long_period_variable", "ap_hot", "nss_resolved_pair",
              "nss_orbital_alternative_validation_criteria_k1_a0", "nss_orbital_alternative_validation_criteria_k2_a0",
              "nss_orbital_alternative_validation_criteria_k1_a23", "rv_combined_orbital_solutions",
              "rv_constrained_single_systems", "rv_constrained_multiple_systems"):
        empty_tables[t] = len(tap(f"SELECT source_id FROM gaiadr4.{t} {w}", cache, f"n_{t}"))
    dr3 = tap(f"SELECT source_id, ra, dec, parallax, parallax_error, ruwe, radial_velocity, radial_velocity_error, "
              f"rv_nb_transits, phot_g_mean_mag, non_single_star FROM gaiadr3.gaia_source {w}", cache, "dr3_gaia_source")
    dr3nss = tap(f"SELECT source_id, nss_solution_type FROM gaiadr3.nss_two_body_orbit {w}", cache, "dr3_nss")
    nb3 = tap(f"SELECT * FROM gaiadr4.dr3_neighbourhood {w}", cache, "dr3_neighbourhood")
    nb2 = tap(f"SELECT dr2_source_id, angular_distance FROM gaiadr3.dr2_neighbourhood WHERE dr3_source_id = {SID}",
              cache, "dr2_neighbourhood")
    tm = tap(f"SELECT original_ext_source_id, angular_distance FROM gaiadr3.tmass_psc_xsc_best_neighbour {w}", cache, "xm_tmass")
    wi = tap(f"SELECT original_ext_source_id, angular_distance FROM gaiadr3.allwise_best_neighbour {w}", cache, "xm_allwise")
    ps = tap(f"SELECT original_ext_source_id, angular_distance FROM gaiadr3.panstarrs1_best_neighbour {w}", cache, "xm_ps1")
    ra0, de0 = f(gs, "ra"), f(gs, "dec")
    cone = tap("SELECT source_id, phot_g_mean_mag, parallax, DISTANCE(POINT(ra, dec), POINT(%.7f, %.7f))*3600 AS sep "
               "FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT(ra, dec), CIRCLE(%.7f, %.7f, 30./3600)) ORDER BY sep"
               % (ra0, de0, ra0, de0), cache, "cone30")
    G = f(gs, "phot_g_mean_mag")
    valid_rvs_transits = sum("true" in r["is_ccd_valid"] for r in rtd)
    K["identity"] = {
        "designation": gs["designation"], "ra_deg": ra0, "dec_deg": de0, "ref_epoch": f(gs, "ref_epoch"),
        "l_deg": f(gs, "l"), "b_deg": f(gs, "b"), "pmra": f(gs, "pmra"), "pmdec": f(gs, "pmdec"),
        "G": G, "BP": f(gs, "phot_bp_mean_mag"), "RP": f(gs, "phot_rp_mean_mag"), "bp_rp": f(gs, "bp_rp"),
        "grvs": f(asr, "grvs_mag"), "astrometry_origin": gs["astrometry_origin"],
        "phot_variable_flag": gs["phot_variable_flag"], "ipd_frac_multi_peak": f(gs, "ipd_frac_multi_peak"),
        "non_single_star": asf.get("non_single_star"),
        "dr3_source_id_probable_match": nb3[0]["dr3_source_id"] if nb3 else None,
        "dr3_angular_distance_mas": f(nb3[0], "angular_distance") if nb3 else None,
        "dr2_source_id": nb2[0]["dr2_source_id"] if nb2 else None,
        "twomass": tm[0]["original_ext_source_id"] if tm else None,
        "allwise": wi[0]["original_ext_source_id"] if wi else None,
        "ps1_objid": ps[0]["original_ext_source_id"] if ps else None,
        "dr3": dr3[0] if dr3 else None, "dr3_nss_rows": len(dr3nss),
        "gaiadr4_tables_with_no_row": empty_tables,
        "neighbours_30arcsec": [(r["source_id"], round(f(r, "phot_g_mean_mag"), 2), round(f(r, "sep"), 2),
                                 round(f(r, "parallax"), 3)) for r in cone if int(r["source_id"]) != SID],
        "rvs_transits_total": len(rtd), "rvs_transits_with_valid_ccd": valid_rvs_transits,
        "xp_summary": {k: xps[0].get(k) for k in ("bp_n_transits", "rp_n_transits", "bp_n_contaminated_transits",
                                                  "bp_n_blended_transits", "rp_n_blended_transits")} if xps else None,
    }
    K["atmosphere"] = {
        "gspphot": {k: f(apx, k) for k in ("teff_gspphot", "logg_gspphot", "mh_gspphot", "ag_gspphot", "azero_gspphot",
                                          "ebpminrp_gspphot", "distance_gspphot", "radius_gspphot", "mass_gspphot",
                                          "mass_gspphot_lower", "mass_gspphot_upper", "age_gspphot")},
        "gspspec_calibrated": {k: f(apr, k) for k in ("teff_gspspec_calib", "logg_gspspec_calib", "mh_gspspec_calib",
                                                     "alphafe_gspspec_calib")},
        "gspspec_ann": {k: f(apr, k) for k in ("teff_gspspec_ann", "logg_gspspec_ann", "mh_gspspec_ann")},
        "espcs": {k: f(ape[0], k) for k in ("teff_espcs", "logg_espcs", "feh_espcs", "activityindex")} if ape else None,
        "espels_spectral_type": apx.get("spectraltype_espels"), "halpha_ew_nm": f(apx, "ew_espels_halpha"),
        "uca_label": apc[0].get("classlabel_uca") if apc else None,
        "vbroad_invalid_reason": asr.get("vbroad_invalid_reason"),
    }

    # ================================================================ 2. Gaia orbit
    keys = ["solution_type", "period", "period_error", "t_periastron", "t_periastron_error", "eccentricity",
            "eccentricity_error", "inclination", "inclination_error", "arg_periastron", "arg_periastron_error",
            "pos_ascending_node", "pos_ascending_node_error", "semi_major_axis", "semi_major_axis_error", "parallax",
            "parallax_error", "pmra", "pmdec", "significance", "gof", "obj_func_value", "efficiency", "bic", "flags",
            "astrometric_n_obs_al", "astrometric_n_good_obs_al", "astrometric_jitter", "bit_index", "solution_id", "rv_used"]
    K["gaia_orbit"] = {k: (o[k] if k == "solution_type" else f(o, k)) for k in keys}
    K["nss_masses"] = ({k: mas[0][k] if k in ("combination_method", "m1_ref", "flag") else f(mas[0], k)
                        for k in ("m1", "m1_lower", "m1_upper", "m2", "m2_lower", "m2_upper", "fluxratio",
                                  "fluxratio_lower", "fluxratio_upper", "combination_method", "m1_ref", "flag")}
                       if mas else None)
    K["spurious_signal"] = {k: f(spu, k) for k in ("astro_scanangle_ampl35_over_error", "astro_scanangle_sig35",
                                                    "astro_circ_freq", "astro_circ_freq_fap", "phot_g_freq",
                                                    "phot_g_scanangle_sig24", "phot_g_scanangle_ampl24_over_error")}
    K["spurious_signal"]["astro_circ_period_days"] = 1 / K["spurious_signal"]["astro_circ_freq"]
    K["rv_summary"] = {k: f(asr, k) for k in ("rv_nb_transits", "rv_nb_deblended_transits", "rv_amplitude_robust",
                                              "rv_std_dev_robust", "rv_mean_of_errors", "rv_time_duration",
                                              "rv_chisq_pvalue", "scan_angle_signal_significance", "rv_uwe",
                                              "fraction_double_lined", "radial_velocity_sys", "radial_velocity_sys_error")}
    P, sP = f(o, "period"), f(o, "period_error")
    e, se = f(o, "eccentricity"), f(o, "eccentricity_error")
    inc, sinc = f(o, "inclination"), f(o, "inclination_error")
    a0, sa0 = f(o, "semi_major_axis"), f(o, "semi_major_axis_error")
    plx, splx = f(o, "parallax"), f(o, "parallax_error")
    om, Om, Tp = f(o, "arg_periastron"), f(o, "pos_ascending_node"), f(o, "t_periastron")
    bias = f(gs, "tentative_parallax_bias")
    L0 = lia[0] if lia else None
    if L0:
        K["rvs_only_orbit"] = {k: f(L0, k) for k in ("period", "period_error", "eccentricity", "eccentricity_error",
                                                     "semi_amplitude_primary", "semi_amplitude_primary_error",
                                                     "arg_periastron", "arg_periastron_error", "t_periastron",
                                                     "t_periastron_error", "center_of_mass_velocity",
                                                     "center_of_mass_velocity_error", "inclination", "inclination_error",
                                                     "rv_nb_combined_transits", "rv_nb_deblended_transits")}
        K["rvs_only_orbit"]["note"] = ("reports an inclination, so per the DR4 known issue it was seeded by a "
                                       "preliminary astrometric orbit; not a fully independent period")
        g = K["rvs_only_orbit"]
        K["rvs_only_orbit"]["agreement_sigma"] = {
            "P": (g["period"] - P) / math.hypot(g["period_error"], sP),
            "e": (g["eccentricity"] - e) / math.hypot(g["eccentricity_error"], se),
            "omega": (g["arg_periastron"] - om) / math.hypot(g["arg_periastron_error"], f(o, "arg_periastron_error")),
            "t_periastron": (g["t_periastron"] - Tp) / math.hypot(g["t_periastron_error"], f(o, "t_periastron_error"))}

    # ================================================================ 3. distance, fMa, K1 prediction
    plxc = plx - bias
    splx_eff = math.hypot(splx, PLX_EXTRA)
    d = 1000 / plxc
    AG = f(apx, "ag_gspphot")
    MG0 = G - 5 * math.log10(d / 10) - AG
    a1 = a0 / plxc
    Pyr = P / 365.25
    fma = a1 ** 3 / Pyr ** 2
    a0_s = rng.normal(a0, sa0, N)
    plx_s = rng.normal(plxc, splx_eff, N)
    P_s = rng.normal(P, sP, N)
    e_s = np.clip(rng.normal(e, se, N), 0, 0.99)
    i_s = rng.normal(inc, sinc, N)
    fma_s = (a0_s / plx_s) ** 3 / (P_s / 365.25) ** 2
    Kdark = 2 * np.pi * AU_PER_YR_KMS * a1 * math.sin(math.radians(inc)) / (Pyr * math.sqrt(1 - e * e))
    Kdark_s = 2 * np.pi * AU_PER_YR_KMS * (a0_s / plx_s) * np.sin(np.radians(i_s)) / ((P_s / 365.25) * np.sqrt(1 - e_s ** 2))
    fma_uncorr = (a0 / plx) ** 3 / Pyr ** 2
    K["distance"] = {"parallax_orbit": plx, "parallax_error": splx, "tentative_parallax_bias": bias,
                     "parallax_corrected": plxc, "parallax_error_used": splx_eff, "distance_pc": d,
                     "distance_pc_1sig": [1000 / (plxc + splx_eff), 1000 / (plxc - splx_eff)],
                     "A_G_gspphot": AG, "M_G0": MG0, "distance_gspphot": f(apx, "distance_gspphot")}
    K["mass_function"] = {"a1_AU": a1, "P_yr": Pyr, "fMa": fma, "fMa_without_bias_correction": fma_uncorr,
                          "fMa_mc": summ(fma_s), "K1_pred_dark": Kdark, "K1_pred_dark_mc": summ(Kdark_s)}
    if L0:
        Klia, sKlia = f(L0, "semi_amplitude_primary"), f(L0, "semi_amplitude_primary_error")
        K_s = rng.normal(Klia, sKlia, N)
        K["mass_function"]["K1_rvs_orbit_over_dark"] = summ(K_s / Kdark_s)
        fm_sb_s = 1.036149e-7 * (1 - e_s ** 2) ** 1.5 * K_s ** 3 * P_s
        K["mass_function"]["f_M_spectroscopic_rvs_orbit"] = summ(fm_sb_s)
        fm_rv_s = np.where(K_s > 0, fm_sb_s / np.sin(np.radians(i_s)) ** 3, np.nan)

    # ================================================================ 4. primary mass: several estimators
    L_bc = 10 ** (-0.4 * (MG0 + f(apx, "bc_flame") - MSUN_BOL)) if np.isfinite(f(apx, "bc_flame")) else np.nan
    AG_s = rng.normal(AG, 0.10, N)  # 0.1 mag systematic on A_G
    L_s = 10 ** (-0.4 * (G - 5 * np.log10(1000 / plx_s / 10) - AG_s + bc_g(6000.0) - MSUN_BOL))
    lum = {"L_from_MG0_and_BCG": float(10 ** (-0.4 * (MG0 + bc_g(6000.0) - MSUN_BOL))),
           "L_mc_with_AG_sigma_0.1": summ(L_s), "L_flame_bc": L_bc, "L_flame_xp": f(apx, "lum_flame"),
           "L_flame_rvs": f(apr, "lum_flame_spec")}
    teff_obs, steff = 6000.0, 150.0
    logg_obs, slogg = 3.70, 0.15
    Lc, sL = float(np.median(L_s)), float(np.std(L_s))
    iso = mist_points(cache)
    iso_res = {}
    iso_samples = []
    for fe, pts in iso.items():
        ms, ages, info = isochrone_mass(pts, teff_obs, steff, Lc, sL, logg_obs, slogg, rng)
        iso_res[fe] = {"mass": summ(ms), "age_gyr": summ(ages), **info}
        iso_samples.append(ms)
    iso_all = np.concatenate(iso_samples)
    iso_res["combined_equal_weight"] = {"mass": summ(iso_all)}
    iso_res["inputs"] = {"teff": [teff_obs, steff], "L_lsun": [Lc, sL], "logg": [logg_obs, slogg],
                         "feh_grid": list(iso.keys()),
                         "note": "Teff 6000 +- 150 K spans GSP-Phot 6037, GSP-Spec calibrated 5763, ANN 6132, ESP-CS 6092; "
                                 "[Fe/H] grid spans GSP-Spec calibrated -0.25 to GSP-Phot +0.34; L from M_G0 with BC_G "
                                 "(Andrae+2018) and a 0.1 mag A_G systematic"}
    K["luminosity"] = lum
    K["isochrone_mist"] = iso_res

    def asym(m, lo, hi, n):
        return np.where(rng.random(n) < 0.5, m - np.abs(rng.normal(0, m - lo, n)), m + np.abs(rng.normal(0, hi - m, n)))
    est = {}
    if mas:
        est["nss_masses (IsocLum)"] = (f(mas[0], "m1"), f(mas[0], "m1_lower"), f(mas[0], "m1_upper"))
    est["FLAME XP"] = (f(apx, "mass_flame"), f(apx, "mass_flame_lower"), f(apx, "mass_flame_upper"))
    est["FLAME RVS"] = (f(apr, "mass_flame_spec"), f(apr, "mass_flame_spec_lower"), f(apr, "mass_flame_spec_upper"))
    est["GSP-Phot (MARCS)"] = (f(apx, "mass_gspphot"), f(apx, "mass_gspphot_lower"), f(apx, "mass_gspphot_upper"))
    m1_draws = {k: asym(*v, N) for k, v in est.items()}
    m1_draws["MIST isochrone ([Fe/H] -0.25..+0.5)"] = rng.choice(iso_all, N)
    names = list(m1_draws)
    pick = rng.integers(0, len(names), N)
    m1_mix = np.choose(pick, [m1_draws[k] for k in names])
    m1_draws["equal mixture of all five"] = m1_mix
    sumf = {}
    for k, v in m1_draws.items():
        m2 = solve_m2(fma_s, v)
        sumf[k] = {"m1": summ(v), "m2_dark": summ(m2), "P_m2_gt_1.2": float(np.mean(m2 > 1.2)),
                   "P_m2_gt_1.4": float(np.mean(m2 > 1.4)), "P_m2_gt_1.5": float(np.mean(m2 > 1.5)),
                   "P_m2_gt_m1": float(np.mean(m2 > v))}
        if L0:
            sumf[k]["m2_rv_plus_inclination"] = summ(solve_m2(fm_rv_s, v))
    K["m1_estimators"] = {k: list(v) for k, v in est.items()}
    K["m2"] = sumf
    m2_mix = solve_m2(fma_s, m1_mix)
    grid = {}
    for m1 in np.round(np.arange(1.0, 2.01, 0.1), 2):
        m2 = solve_m2(fma_s, m1)
        grid[f"{m1:.1f}"] = {"median": pct(m2, 50), "p05": pct(m2, 5), "p0.135": pct(m2, 0.135)}
    K["m2_vs_m1"] = grid
    K["asteroseismology"] = asteroseismology(apx, f(apx, "radius_flame"), MG0, G)

    # ================================================================ 5. impostors (photocentre tests)
    lG1 = 10 ** (-0.4 * MG0)
    a0obs_au = a0 / plxc

    def photocentre(m1, mlum, mdark, lum_g):
        """Photocentre semi-major axis (mas) of the primary orbit when the companion side holds luminous
        mass mlum (G-band lum lum_g) and dark mass mdark."""
        m2 = mlum + mdark
        arel = ((m1 + m2) * Pyr ** 2) ** (1 / 3)
        B = m2 / (m1 + m2)
        beta = lum_g / (lG1 + lum_g)
        return arel * (B - beta) * plxc, beta

    def zgap(pred):
        return (a0 - pred) / math.sqrt(sa0 ** 2 + (pred * splx_eff / plxc) ** 2)
    m1_pts = {"p05": pct(m1_mix, 5), "p50": pct(m1_mix, 50), "p95": pct(m1_mix, 95),
              "min estimator (nss_masses)": est["nss_masses (IsocLum)"][0] if mas else 1.42}
    imp = {"AMRF": {}, "inner_ms_twin_pair": {}, "wd_plus_dwarf": {}, "single_ms_companion": {}}
    mgrid = np.arange(0.08, 2.5, 0.01)
    lum_ms = {round(m, 2): 10 ** (-0.4 * ms_star(m)[3]) for m in mgrid}
    for lab, m1 in m1_pts.items():
        imp["AMRF"][lab] = {"AMRF": a0obs_au / (m1 ** (1 / 3) * Pyr ** (2 / 3))}
        best = (-1, None)
        for m in mgrid[mgrid <= m1 + 1e-9]:
            pred, beta = photocentre(m1, 2 * m, 0, 2 * lum_ms[round(m, 2)])
            if pred > best[0]:
                best = (pred, (m, beta))
        imp["inner_ms_twin_pair"][lab] = {"m1": m1, "max_a0_mas": best[0], "at_component_mass": best[1][0],
                                          "beta_G": best[1][1], "z_excluded": zgap(best[0])}
        m2d = float(solve_m2(fma, m1))
        Ls, Ts, Rs, MGs = ms_star(m2d)
        pred, beta = photocentre(m1, m2d, 0, 10 ** (-0.4 * MGs))
        imp["single_ms_companion"][lab] = {"m2": m2d, "flux_ratio_G": 10 ** (-0.4 * (MGs - MG0)), "a0_pred_mas": pred,
                                           "z_excluded": zgap(pred)}
        wdtab = {}
        for mwd in (1.0, 1.1, 1.2, 1.3, 1.38):
            bestw = (-1, None)
            for m in mgrid[mgrid <= 1.2]:
                pred, beta = photocentre(m1, m, mwd, lum_ms[round(m, 2)])
                if pred > bestw[0]:
                    bestw = (pred, (m, beta))
            wdtab[f"{mwd:.2f}"] = {"max_a0_mas": bestw[0], "at_dwarf_mass": bestw[1][0], "beta_G": bestw[1][1],
                                   "z": zgap(bestw[0])}
        # smallest WD mass allowed at 3 sigma
        mmin = None
        for mwd in np.arange(0.6, 1.4001, 0.005):
            if max(photocentre(m1, m, mwd, lum_ms[round(m, 2)])[0] for m in mgrid[mgrid <= 1.2]) >= a0 - 3 * math.sqrt(
                    sa0 ** 2 + (a0 * splx_eff / plxc) ** 2):
                mmin = float(mwd)
                break
        imp["wd_plus_dwarf"][lab] = {"m1": m1, "by_wd_mass": wdtab, "min_wd_mass_allowed_3sigma": mmin}
    m2_med = float(np.median(m2_mix))
    aout = ((pct(m1_mix, 50) + m2_med) * Pyr ** 2) ** (1 / 3)
    qout = pct(m1_mix, 50) / m2_med
    ratio = 2.8 * (1 + qout) ** 0.4 * (1 + e) ** 0.4 * (1 - e) ** -1.2
    ain_max = aout / ratio
    imp["triple_stability"] = {"a_out_AU": aout, "periastron_out_AU": aout * (1 - e),
                               "mardling_aarseth_ratio": ratio, "a_in_max_AU": ain_max,
                               "P_in_max_days": 365.25 * math.sqrt(ain_max ** 3 / m2_med)}
    imp["single_wd"] = {"P_m2_le_1.4_mixture": float(np.mean(m2_mix <= 1.4)),
                        "m2_p0.135_mixture": pct(m2_mix, 0.135),
                        "m2_at_m1_1.0_p0.135": pct(solve_m2(fma_s, 1.0), 0.135)}
    imp["double_wd"] = {"m2_mixture": summ(m2_mix), "max_dwd_mass": 2 * 1.38,
                        "allowed": bool(pct(m2_mix, 99.865) < 2.76)}
    if L0:
        budget = {}
        for lab, m1 in m1_pts.items():
            m2 = solve_m2(fm_rv_s, m1)
            arel = ((m1 + m2) * (P_s / 365.25) ** 2) ** (1 / 3)
            beta = m2 / (m1 + m2) - (a0_s / plx_s) / arel
            budget[lab] = {"m2_rv_plus_i": summ(m2), "beta_G": summ(beta)}
        imp["light_budget_from_rvs_orbit_K1"] = budget
    K["impostors"] = imp

    # ================================================================ 6. epoch astrometry (blind refit)
    sys.path.insert(0, str(HERE))
    sys.path.insert(1, str(HERE.parents[2] / "rebuild" / "code"))
    import eafit  # noqa: E402
    K["code"] = {"eafit_path_used": Path(eafit.__file__).name, "eafit_sha256": sha256(eafit.__file__)}
    ea_zip = epoch_product("EPOCH_ASTROMETRY", cache)
    if ea_zip is None:
        K["epoch_astrometry"] = {"status": "not available: data server did not return EPOCH_ASTROMETRY"}
    else:
        memo = cache / f"epoch_astrometry_{sha256(ea_zip)[:12]}_{sha256(eafit.__file__)[:12]}_nboot{args.nboot}.json"
        if memo.exists() and (out / "plot-epoch-astrometry.csv").exists():
            K["epoch_astrometry"] = json.loads(memo.read_text())  # same input file, same code, same nboot
        else:
            K["epoch_astrometry"] = epoch_astrometry(eafit, ea_zip, K, o, bias, args.nboot, out)
            memo.write_text(json.dumps(K["epoch_astrometry"], default=lambda x: x.item() if hasattr(x, "item") else str(x)))

    # ================================================================ 7. epoch RVs
    rv_zip = epoch_product("EPOCH_PARAMETERS_RVS_SINGLE", cache)
    if rv_zip is None:
        K["epoch_rv"] = {"status": "not available: data server did not return EPOCH_PARAMETERS_RVS_SINGLE"}
    else:
        K["epoch_rv"] = epoch_rvs(rv_zip, K, o, L0, Kdark, Kdark_s, out, rng)
    write_model_rv(out, K, o, L0, Kdark)

    # ================================================================ 8. photometry
    ph_zip = epoch_product("EPOCH_PHOTOMETRY", cache)
    K["epoch_photometry"] = (epoch_photometry(ph_zip, P, Tp, sha256(ph_zip)) if ph_zip
                             else {"status": "not available: data server did not return EPOCH_PHOTOMETRY"})
    K["ztf"] = ztf(cache, ra0, de0)
    K["coverage"] = coverage(cache, ra0, de0)

    # ================================================================ 9. SED, UV predictions, XP blue test
    for key, skip, fn in (("sed", args.skip_sed, lambda: sed_tests(cache, K, d, wi)),
                          ("xp_blue_test", not args.xp, lambda: xp_blue_test(cache, K, ra0, de0))):
        if not skip:
            try:
                K[key] = fn()
            except Exception as exc:  # noqa: BLE001 - record the failure, never fill in
                K[key] = {"status": f"failed: {exc!r}"}

    # ================================================================ 10. ephemeris for follow-up
    K["ephemeris"] = ephemeris(o, L0, Kdark)

    with open(out / "key-numbers.json", "w") as fh:
        json.dump(K, fh, indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))
    print_summary(K)


# ----------------------------------------------------------------------------- section helpers
def asteroseismology(apx, R, MG0, G):
    """Expected solar-like oscillations (scaling relations) and TESS detectability."""
    T = f(apx, "teff_gspphot")
    out = {}
    for m in (1.4, 1.55, 1.75):
        numax = 3090 * m / R ** 2 / math.sqrt(T / 5777)
        dnu = 135.1 * math.sqrt(m / R ** 3)
        L = R ** 2 * (T / 5777) ** 4
        amp = 2.5 * (L / m) * (T / 5777) ** -2 * 0.85  # bolometric ppm (Kjeldsen & Bedding 1995 style), TESS ~0.85
        out[f"M1={m}"] = {"numax_uHz": numax, "dnu_uHz": dnu, "amp_ppm_tess_approx": amp}
    out["note"] = ("numax ~ 600 uHz needs <= 10-min cadence; amplitude ~10-20 ppm vs. a per-200-s noise of ~1500-2500 ppm "
                   "for Tmag 12.6 (TIC 110209002): a detection would need >> 1e3 hours, so asteroseismology is not feasible")
    out["R_flame"] = R
    return out


def epoch_astrometry(eafit, ea_zip, K, o, bias, nboot, out):
    P, e, Tp = f(o, "period"), f(o, "eccentricity"), f(o, "t_periastron")
    a0, inc, om, Om = f(o, "semi_major_axis"), f(o, "inclination"), f(o, "arg_periastron"), f(o, "pos_ascending_node")
    rows = eafit.read_rows(str(ea_zip), SID)
    dd = eafit.transits(rows)
    R = {"file_sha256": sha256(ea_zip), "n_rows": len(rows), "N_transits": int(len(dd["t"])),
         "N_ccd_used": int(dd["nccd"].sum()), "baseline_days": float(np.ptp(dd["t"]) * 365.25)}
    # (a) the validated blind procedure, all transits
    blind = eafit.fit_source(dd, verbose=False)
    pg = blind.pop("periodogram")
    R["blind_all_transits"] = {k: (float(v) if isinstance(v, (float, np.floating, int)) else v) for k, v in blind.items()}
    # (b) outlier transits: |resid| > 5 robust sigma from the blind orbit fit
    Lb = eafit.lin_basis(dd)
    Mx = np.column_stack([Lb, eafit.orbit_basis(dd, blind["P"], blind["e"], blind["T0_rel_J2017p5"])])
    p_, r_, _ = eafit.wls(Mx, dd["w"], dd["sig"] ** 2 + blind["jitter_orb"] ** 2)
    rs = 1.4826 * np.median(np.abs(r_ - np.median(r_)))
    bad = np.abs(r_) > 5 * max(rs, np.median(dd["sig"]))
    R["outliers"] = {"robust_sigma_mas": float(rs), "n_clipped": int(bad.sum()),
                     "clipped_transit_ids": [int(x) for x in dd["tid"][bad]],
                     "clipped_residuals_mas": [float(x) for x in r_[bad]],
                     "clipped_ccd_scatter_mas": [float(x) for x in dd["scat"][bad]]}
    dc = {k: (v[~bad] if k != "meta" else v) for k, v in dd.items()}
    blc = eafit.fit_source(dc, verbose=False)
    pgc = blc.pop("periodogram")
    R["blind_clipped"] = {k: (float(v) if isinstance(v, (float, np.floating, int)) else v) for k, v in blc.items()}
    # bootstrap on the clipped set
    boot = eafit.bootstrap(dc, blc, nboot=nboot, seed=1)
    near = np.abs(boot[:, 0] / blc["P"] - 1) < 0.05
    bsd = boot[near]
    R["bootstrap_clipped"] = {"n": int(len(boot)), "frac_P_within_5pct": float(near.mean()),
                              "P_sd": float(bsd[:, 0].std()), "a0_sd": float(bsd[:, 1].std()),
                              "e_sd": float(bsd[:, 2].std()), "inc_sd": float(bsd[:, 3].std()),
                              "plx_sd": float(bsd[:, 4].std()),
                              "P_p16_p84": [pct(boot[:, 0], 16), pct(boot[:, 0], 84)]}
    gaia = {"P": (P, f(o, "period_error")), "a0": (a0, f(o, "semi_major_axis_error")),
            "e": (e, f(o, "eccentricity_error")), "inc": (inc, f(o, "inclination_error")),
            "plx": (f(o, "parallax"), f(o, "parallax_error"))}
    ours = {"P": (blc["P"], R["bootstrap_clipped"]["P_sd"]), "a0": (blc["a0"], R["bootstrap_clipped"]["a0_sd"]),
            "e": (blc["e"], R["bootstrap_clipped"]["e_sd"]), "inc": (blc["inc"], R["bootstrap_clipped"]["inc_sd"]),
            "plx": (blc["plx_orb"], R["bootstrap_clipped"]["plx_sd"])}
    R["vs_gaia_sigma"] = {k: (ours[k][0] - gaia[k][0]) / math.hypot(ours[k][1], gaia[k][1]) for k in gaia}
    # our dark-companion mass from the blind fit
    rng = np.random.default_rng(7)
    plxc_s = bsd[:, 4] - bias
    fma_b = (bsd[:, 1] / plxc_s) ** 3 / (bsd[:, 0] / 365.25) ** 2
    R["fMa_blind_bootstrap"] = summ(fma_b)
    m1n = K["m1_estimators"]
    R["m2_blind_at_m1"] = {k: float(solve_m2((blc["a0"] / (blc["plx_orb"] - bias)) ** 3 / (blc["P"] / 365.25) ** 2, v[0]))
                           for k, v in m1n.items()}
    R["m2_blind_bootstrap_at_m1_1.42"] = summ(solve_m2(fma_b, 1.42 + 0 * fma_b))
    # (c) Gaia's orbit held fixed on our transits, omega and omega+180
    Lc = eafit.lin_basis(dc)
    _, _, s_ss, m2l_ss, _ = eafit.fit_with_jitter(Lc, dc["w"], dc["sig"])
    best_m2l = eafit.full_orbit_fit(dc, blc["P"], blc["e"], blc["T0_rel_J2017p5"])[3]
    gfix = {}
    for sh in (0.0, 180.0):
        A, B, F, Gt = thiele_innes(a0, inc, om + sh, Om)
        orb = eafit.orbit_basis(dc, P, e, Tp) @ np.array([A, B, F, Gt])
        _, _, sg, m2lg, _ = eafit.fit_with_jitter(Lc, dc["w"] - orb, dc["sig"])
        gfix[f"omega+{int(sh)}"] = {"d2lnL_vs_our_best": float(m2lg - best_m2l), "d2lnL_vs_no_orbit": float(m2l_ss - m2lg),
                                    "jitter": float(sg)}
    R["gaia_orbit_fixed"] = gfix
    # (d) spurious-signal checks: scan-angle harmonics instead of an orbit
    th = np.arctan2(dc["sin"], dc["cos"])
    H = np.column_stack([np.cos(k * th) for k in (1, 2, 3, 4, 5)] + [np.sin(k * th) for k in (1, 2, 3, 4, 5)])
    _, _, sH, m2lH, _ = eafit.fit_with_jitter(np.column_stack([Lc, H]), dc["w"], dc["sig"])
    pp, rr, sj, m2l, _ = eafit.full_orbit_fit(dc, blc["P"], blc["e"], blc["T0_rel_J2017p5"])
    _, _, sOH, m2lOH, _ = eafit.fit_with_jitter(np.column_stack([Lc, eafit.orbit_basis(dc, blc["P"], blc["e"],
                                                                                          blc["T0_rel_J2017p5"]), H]),
                                                 dc["w"], dc["sig"])
    R["scan_angle_test"] = {"d2lnL_orbit_vs_harmonics_only": float(m2lH - m2l),
                            "d2lnL_harmonics_added_to_orbit": float(m2l - m2lOH),
                            "n_harmonic_params": 10, "jitter_harmonics_only": float(sH),
                            "jitter_orbit": float(sj), "jitter_orbit_plus_harmonics": float(sOH)}
    # (e) split halves: first/second half in time, odd/even transits, at the blind P, e, T0
    halves = {}
    n = len(dc["t"])
    masks = {"first_half": np.arange(n) < n // 2, "second_half": np.arange(n) >= n // 2,
             "odd": np.arange(n) % 2 == 1, "even": np.arange(n) % 2 == 0}
    for k, m in masks.items():
        sub = {kk: (v[m] if kk != "meta" else v) for kk, v in dc.items()}
        p2, _, _, _, _ = eafit.full_orbit_fit(sub, blc["P"], blc["e"], blc["T0_rel_J2017p5"])
        a0h, ih, omh, Omh = eafit.campbell(*p2[5:9])
        halves[k] = {"n": int(m.sum()), "a0": float(a0h), "inc": float(ih), "omega": float(omh), "Omega": float(Omh),
                     "plx": float(p2[2])}
    R["split_tests"] = halves
    # periodogram peaks and alias flags
    R["periodogram_top_peaks_clipped"] = [(float(p), float(dl)) for p, dl in blc["peaks"]]
    R["alias_flags"] = {"P_blind": eafit.alias_flags(blc["P"]), "P_gaia": eafit.alias_flags(P),
                        "P_over_62.97": P / 62.97, "P_over_365.25": P / 365.25}
    # plot table
    Mxc = np.column_stack([Lc, eafit.orbit_basis(dc, blc["P"], blc["e"], blc["T0_rel_J2017p5"])])
    lin = Lc @ pp[:5]
    orbm = Mxc[:, 5:] @ pp[5:9]
    A, B, F, Gt = thiele_innes(a0, inc, om, Om)
    orbg = eafit.orbit_basis(dc, P, e, Tp) @ np.array([A, B, F, Gt])
    tday = dc["t"] * 365.25
    with open(out / "plot-epoch-astrometry.csv", "w", newline="") as fh:
        wtr = csv.writer(fh)
        wtr.writerow(["transit_id", "t_days_from_J2017.5", "phase_gaia_orbit", "scan_angle_deg", "parallax_factor_al",
                      "along_scan_minus_5param_mas", "sigma_mas", "our_orbit_model_mas", "gaia_orbit_model_mas",
                      "residual_mas"])
        for k in range(len(tday)):
            wtr.writerow([int(dc["tid"][k]), f"{tday[k]:.4f}", f"{np.mod((tday[k] - Tp) / P, 1):.4f}",
                          f"{np.degrees(th[k]):.3f}", f"{dc['pf'][k]:.4f}", f"{dc['w'][k] - lin[k]:.4f}",
                          f"{dc['sig'][k]:.4f}", f"{orbm[k]:.4f}", f"{orbg[k]:.4f}", f"{dc['w'][k] - lin[k] - orbm[k]:.4f}"])
    R["residual_rms_mas"] = float(np.std(dc["w"] - lin - orbm))
    R["median_sigma_mas"] = float(np.median(dc["sig"]))
    return R


def epoch_rvs(rv_zip, K, o, L0, Kdark, Kdark_s, out, rng):
    from scipy.optimize import least_squares
    rows = zip_csv_rows(rv_zip)
    valid = np.array([r.get("rv_validity_flag", "").strip().lower() == "true" for r in rows])
    t = np.array([f(r, "obs_time_rv") for r in rows]) - DAY_J2017p5_FROM_2010
    v = np.array([f(r, "radial_velocity") for r in rows])
    s = np.array([f(r, "radial_velocity_error") for r in rows])
    fin = np.isfinite(t) & np.isfinite(v) & np.isfinite(s) & (s > 0)
    R = {"file_sha256": sha256(rv_zip), "n_rows": len(rows), "n_valid": int((valid & fin).sum()),
         "n_invalid_dropped": int((~valid | ~fin).sum()),
         "invalid_reasons": sorted({r.get("rv_invalid_reason") for r, ok in zip(rows, valid) if not ok})}
    m = valid & fin
    tv, vv, sv = t[m], v[m], s[m]
    P, e, om, Tp = f(o, "period"), f(o, "eccentricity"), f(o, "arg_periastron"), f(o, "t_periastron")
    gam0 = f(L0, "center_of_mass_velocity") if L0 else float(np.median(vv))

    def fit_fixed(tt, yy, ss, omega):
        r = least_squares(lambda p: (yy - rv_model(tt, P, e, omega, Tp, p[0], p[1])) / ss, [Kdark, gam0])
        cov = np.linalg.inv(r.jac.T @ r.jac)
        chi2 = 2 * r.cost
        scale = max(1.0, chi2 / max(len(tt) - 2, 1))
        return r.x, np.sqrt(np.diag(cov) * scale), chi2
    fixed = {}
    for sh in (0.0, 180.0):
        x, sx, c2 = fit_fixed(tv, vv, sv, om + sh)
        fixed[f"omega+{int(sh)}"] = {"K1": float(x[0]), "K1_err": float(sx[0]), "gamma": float(x[1]),
                                     "gamma_err": float(sx[1]), "chi2": float(c2), "dof": int(len(tv) - 2)}
    best = min(fixed, key=lambda k: fixed[k]["chi2"] if fixed[k]["K1"] > 0 else 1e99)
    R["astrometric_shape_fixed"] = fixed
    R["astrometric_shape_fixed_best"] = best
    Kfit, sKfit = fixed[best]["K1"], fixed[best]["K1_err"]
    ratio = rng.normal(Kfit, sKfit, len(Kdark_s)) / Kdark_s
    R["K1_over_dark_prediction"] = summ(ratio)
    loo = []
    for k in range(len(tv)):
        mm = np.arange(len(tv)) != k
        loo.append(fit_fixed(tv[mm], vv[mm], sv[mm], om + (180 if best.endswith("180") else 0))[0][0])
    R["K1_leave_one_out_range"] = [float(min(loo)), float(max(loo))]
    # free Keplerian from RVs alone (valid epochs)
    p0 = [P, e, om, Tp, Kfit, fixed[best]["gamma"]]
    try:
        r = least_squares(lambda p: (vv - rv_model(tv, p[0], min(max(p[1], 0), 0.95), p[2], p[3], p[4], p[5])) / sv, p0)
        cov = np.linalg.inv(r.jac.T @ r.jac) * max(1.0, 2 * r.cost / max(len(tv) - 6, 1))
        R["free_fit"] = dict(zip(["P", "e", "omega", "Tp_rel_J2017.5", "K1", "gamma"], map(float, r.x)))
        R["free_fit_err"] = dict(zip(["P", "e", "omega", "Tp_rel_J2017.5", "K1", "gamma"], map(float, np.sqrt(np.diag(cov)))))
        R["free_fit_chi2"] = float(2 * r.cost)
    except Exception as exc:  # noqa: BLE001
        R["free_fit"] = f"failed: {exc!r}"
    # blind RV-only period search (sinusoid + eccentric grid) as an independent period check
    pers = np.exp(np.linspace(np.log(50), np.log(4000), 4000))
    best_c2 = []
    for Pp in pers:
        X = np.column_stack([np.ones_like(tv), np.cos(2 * np.pi * tv / Pp), np.sin(2 * np.pi * tv / Pp)])
        wv = 1 / sv ** 2
        beta = np.linalg.lstsq(X * np.sqrt(wv)[:, None], vv * np.sqrt(wv), rcond=None)[0]
        best_c2.append(np.sum(wv * (vv - X @ beta) ** 2))
    best_c2 = np.array(best_c2)
    order = np.argsort(best_c2)
    R["rv_only_sinusoid_period_search"] = {"best_period": float(pers[order[0]]), "chi2_best": float(best_c2[order[0]]),
                                           "chi2_constant": float(np.sum((vv - np.average(vv, weights=1 / sv ** 2)) ** 2 / sv ** 2))}
    res_gaia = vv - rv_model(tv, P, e, om + (180 if best.endswith("180") else 0), Tp, Kfit, fixed[best]["gamma"])
    R["rms_kms"] = float(np.sqrt(np.mean(res_gaia ** 2)))
    R["median_error_kms"] = float(np.median(sv))
    R["span_days"] = float(np.ptp(tv))
    if L0:
        lp = [f(L0, k) for k in ("period", "eccentricity", "arg_periastron", "t_periastron", "semi_amplitude_primary",
                                 "center_of_mass_velocity")]
        rl = vv - rv_model(tv, *lp)
        R["rvs_only_orbit_chi2_on_valid_epochs"] = float(np.sum((rl / sv) ** 2))
        R["rvs_only_orbit_rms_kms"] = float(np.sqrt(np.mean(rl ** 2)))
    with open(out / "plot-epoch-rv.csv", "w", newline="") as fh:
        wtr = csv.writer(fh)
        wtr.writerow(["transit_id", "obs_time_rv_days_from_J2010", "t_days_from_J2017.5", "phase_gaia_orbit",
                      "radial_velocity_kms", "radial_velocity_error_kms", "rv_validity_flag",
                      "model_astrometric_shape_K1fit_kms", "residual_kms"])
        for r, tt, vvv, ss, ok in zip(rows, t, v, s, valid):
            mdl = rv_model(np.array([tt]), P, e, om + (180 if best.endswith("180") else 0), Tp, Kfit, fixed[best]["gamma"])[0]
            wtr.writerow([r["transit_id"], r["obs_time_rv"], f"{tt:.4f}", f"{np.mod((tt - Tp) / P, 1):.4f}",
                          f"{vvv:.4f}", f"{ss:.4f}", str(bool(ok)).lower(), f"{mdl:.4f}", f"{vvv - mdl:.4f}"])
    return R


def write_model_rv(out, K, o, L0, Kdark):
    P, e, om, Tp = f(o, "period"), f(o, "eccentricity"), f(o, "arg_periastron"), f(o, "t_periastron")
    gam = f(L0, "center_of_mass_velocity") if L0 else 0.0
    ph = np.linspace(0, 1, 201)
    t = Tp + ph * P
    er = K.get("epoch_rv", {})
    fixed = er.get("astrometric_shape_fixed", {}).get(er.get("astrometric_shape_fixed_best", ""), None)
    with open(out / "plot-model-rv.csv", "w", newline="") as fh:
        wtr = csv.writer(fh)
        cols = ["phase_from_periastron", "dark_prediction_astrometric_orbit_kms", "rvs_only_orbit_kms"]
        if fixed:
            cols.append("astrometric_shape_K1_fit_to_valid_epochs_kms")
        wtr.writerow(cols)
        for p_, tt in zip(ph, t):
            row = [f"{p_:.3f}", f"{rv_model(np.array([tt]), P, e, om, Tp, Kdark, gam)[0]:.3f}"]
            if L0:
                lp = [f(L0, k) for k in ("period", "eccentricity", "arg_periastron", "t_periastron",
                                         "semi_amplitude_primary", "center_of_mass_velocity")]
                row.append(f"{rv_model(np.array([tt]), *lp)[0]:.3f}")
            else:
                row.append("")
            if fixed:
                sh = 180 if er["astrometric_shape_fixed_best"].endswith("180") else 0
                row.append(f"{rv_model(np.array([tt]), P, e, om + sh, Tp, fixed['K1'], fixed['gamma'])[0]:.3f}")
            wtr.writerow(row)


def epoch_photometry(ph_zip, P, Tp, digest):
    ph = zip_csv_rows(ph_zip)
    tg = np.array([f(r, "g_obs_time") for r in ph]) - DAY_J2017p5_FROM_2010
    fg = np.array([f(r, "g_flux") for r in ph])
    sg = np.array([f(r, "g_flux_error") for r in ph])
    ok = np.isfinite(tg) & np.isfinite(fg) & np.isfinite(sg) & (sg > 0)
    tg, fg, sg = tg[ok], fg[ok], sg[ok]
    rel = fg / np.median(fg) - 1
    from astropy.timeseries import LombScargle
    fr = np.linspace(1 / 30, 1 / 0.1, 200000)
    pw = LombScargle(tg, rel, sg / np.median(fg)).power(fr)
    k = int(np.argmax(pw))
    return {"file_sha256": digest, "n_G": int(len(tg)), "rms_mmag": float(1085.7 * np.std(rel)),
            "median_err_mmag": float(1085.7 * np.median(sg / fg)),
            "ls_best_period_days_0.1_30": float(1 / fr[k]), "ls_best_power": float(pw[k]),
            "ls_fap": float(LombScargle(tg, rel, sg / np.median(fg)).false_alarm_probability(pw[k], minimum_frequency=fr[0],
                                                                                           maximum_frequency=fr[-1]))}


def ztf(cache, ra, dec):
    from astropy.timeseries import LombScargle
    res = {}
    for band in ("g", "r"):
        p = cache / "ztf" / f"ztf_{band}.csv"
        p.parent.mkdir(parents=True, exist_ok=True)
        try:
            if not p.exists():
                p.write_bytes(http(ZTF.format(ra=ra, dec=dec, band=band), tries=3))
        except RuntimeError as exc:
            res[band] = f"not available: {exc}"
            continue
        rows = [r for r in csv.DictReader(io.StringIO(p.read_text())) if r.get("catflags") == "0"]
        if len(rows) < 20:
            res[band] = {"n": len(rows)}
            continue
        t = np.array([float(r["mjd"]) for r in rows])
        m = np.array([float(r["mag"]) for r in rows])
        s = np.array([float(r["magerr"]) for r in rows])
        fr = np.linspace(1 / 30, 10, 300000)
        mask = np.ones_like(fr, bool)
        for n in range(1, 11):
            mask &= np.abs(fr - n) > 0.045
        mask &= ~((fr > 1 / 32) & (fr < 1 / 27))
        ls = LombScargle(t, m, s)
        pw = ls.power(fr)
        pw[~mask] = 0
        k = int(np.argmax(pw))
        amp = math.hypot(*ls.model_parameters(fr[k])[1:3])
        res[band] = {"n": int(len(t)), "rms_mmag": float(1000 * np.std(m)),
                     "robust_rms_mmag": float(1000 * 1.4826 * np.median(np.abs(m - np.median(m)))), "median_err_mmag": float(1000 * np.median(s)),
                     "ls_best_period_days": float(1 / fr[k]), "ls_semi_amp_mmag": float(1000 * amp),
                     "ls_fap": float(ls.false_alarm_probability(pw[k], minimum_frequency=fr[0], maximum_frequency=fr[-1])),
                     "n_faint_5mad": int(np.sum(m - np.median(m) > 5 * 1.4826 * np.median(np.abs(m - np.median(m))))),
                     "mjd_range": [float(t.min()), float(t.max())]}
    return res


def coverage(cache, ra, dec):
    """MAST CAOM cone: which missions observed within 15 arcmin (UV/X-ray/TESS coverage)."""
    p = cache / "mast" / "caom_cone_0p25deg.csv"
    p.parent.mkdir(parents=True, exist_ok=True)
    out = {}
    try:
        if not p.exists():
            from astroquery.mast import Observations
            t = Observations.query_region(f"{ra} {dec}", radius="0.25 deg")
            t = t[["obs_collection", "instrument_name", "filters", "target_name", "s_ra", "s_dec", "t_min", "t_exptime",
                   "dataproduct_type", "sequence_number", "provenance_name"]]
            t.write(p, format="csv", overwrite=True)
        rows = list(csv.DictReader(open(p)))
        c = math.cos(math.radians(dec))
        near = []
        for r in rows:
            try:
                sep = 60 * math.hypot((float(r["s_ra"]) - ra) * c, float(r["s_dec"]) - dec)
            except ValueError:
                continue
            near.append((r, sep))
        coll = {}
        for r, sep in near:
            if sep <= 15:
                coll.setdefault(r["obs_collection"], 0)
                coll[r["obs_collection"]] += 1
        out["collections_within_15arcmin"] = coll
        uv = [r["obs_collection"] + "/" + r["instrument_name"] for r, sep in near if sep <= 15 and
              r["obs_collection"] in ("GALEX", "SWIFT", "HST", "IUE", "XMM-OM", "UVIT", "FUSE", "XMM", "CHANDRA", "EUVE")]
        out["uv_xray_pointings_within_15arcmin"] = uv
        tess = sorted({int(float(r["sequence_number"])) for r, sep in near if r["obs_collection"] == "TESS" and
                       r["target_name"] == "TESS FFI" and r["sequence_number"]})
        out["tess_ffi_sectors_in_cone"] = tess
        out["tess_hlsp_for_target"] = sorted({r["provenance_name"] for r, sep in near if r["target_name"] == "110209002"})
        out["n_rows"] = len(rows)
    except Exception as exc:  # noqa: BLE001
        out["error"] = repr(exc)
    return out


def sed_tests(cache, K, d, wi):
    bands = {"Gaia G": "GAIA/GAIA3.G", "Gaia BP": "GAIA/GAIA3.Gbp", "Gaia RP": "GAIA/GAIA3.Grp",
             "2MASS J": "2MASS/2MASS.J", "2MASS H": "2MASS/2MASS.H", "2MASS Ks": "2MASS/2MASS.Ks",
             "WISE W1": "WISE/WISE.W1", "WISE W2": "WISE/WISE.W2", "WISE W3": "WISE/WISE.W3",
             "GALEX FUV": "GALEX/GALEX.FUV", "GALEX NUV": "GALEX/GALEX.NUV", "UVW2": "Swift/UVOT.UVW2",
             "UVM2": "Swift/UVOT.UVM2", "UVW1": "Swift/UVOT.UVW1", "SDSS u": "SLOAN/SDSS.u"}
    sed = SED(cache, bands)
    idt = K["identity"]
    aw = viz_rows({"-source": "II/328/allwise", "-c": f"{idt['ra_deg']} {idt['dec_deg']}", "-c.rs": 3,
                   "-out": "AllWISE,W1mag,e_W1mag,W2mag,e_W2mag,W3mag,e_W3mag,Jmag,e_Jmag,Hmag,e_Hmag,Kmag,e_Kmag,qph"},
                  cache, "allwise")[0]
    obs = {"Gaia G": (idt["G"], 0.003), "Gaia BP": (idt["BP"], 0.003), "Gaia RP": (idt["RP"], 0.004),
           "2MASS J": (float(aw["Jmag"]), float(aw["e_Jmag"])), "2MASS H": (float(aw["Hmag"]), float(aw["e_Hmag"])),
           "2MASS Ks": (float(aw["Kmag"]), float(aw["e_Kmag"])), "WISE W1": (float(aw["W1mag"]), float(aw["e_W1mag"])),
           "WISE W2": (float(aw["W2mag"]), float(aw["e_W2mag"])), "WISE W3": (float(aw["W3mag"]), float(aw["e_W3mag"]))}
    names = list(obs)
    y = np.array([obs[n][0] for n in names])
    err = np.hypot([obs[n][1] for n in names], 0.03)
    fits = {}
    for teff in (5800, 6000, 6200):
        surf = sed.spectrum(teff, "g35")
        best = None
        for Av in np.arange(0.5, 1.81, 0.01):
            mm = np.array([sed.mag(sed.observed(surf, 1.0, d, Av), n) for n in names])
            off = np.sum((y - mm) / err ** 2) / np.sum(1 / err ** 2)
            chi2 = float(np.sum(((y - mm - off) / err) ** 2))
            if best is None or chi2 < best[0]:
                best = (chi2, float(Av), float(10 ** (-off / 5)), dict(zip(names, map(float, y - mm - off))))
        Lsun = (best[2] * RSUN_CM) ** 2 * 4 * np.pi * SIGMA_SB * teff ** 4 / 3.828e33
        fits[f"{teff}K"] = {"chi2": best[0], "n_bands": len(names), "Av": best[1], "R_rsun": best[2], "L_lsun": float(Lsun),
                            "resid_obs_minus_model_mag": best[3]}
    g = fits["6000K"]
    f_star = sed.observed(sed.spectrum(6000, "g35"), g["R_rsun"], d, g["Av"])
    uvzp = {"UVW2": 19.11, "UVM2": 18.54, "UVW1": 18.95}
    prim = {b: sed.ab(f_star, b) for b in ("GALEX FUV", "GALEX NUV", "SDSS u")}
    prim.update({b: sed.uvot(f_star, b, uvzp[b])[1] for b in uvzp})
    prim_rates = {b: sed.uvot(f_star, b, uvzp[b])[0] for b in uvzp}
    # UV red-leak share of the primary's UVOT counts
    red = {}
    for b in ("UVW2", "UVM2"):
        lam, A, _, _ = sed.curves[b]
        dens = np.interp(lam, sed.wave, f_star) * A * lam
        red[b] = float(np.trapezoid(dens[lam > 2800], lam[lam > 2800]) / np.trapezoid(dens, lam))
    wd = {}
    for mwd in (1.0, 1.2, 1.3, 1.38):
        Rw = wd_radius(mwd)
        for T in (6000, 10000, 15000, 20000, 30000, 50000):
            fw = sed.observed(sed.blackbody(T), Rw, d, g["Av"])
            row = {"R_wd_rsun": Rw, "L_wd_lsun": float(Rw ** 2 * (T / 5772) ** 4)}
            for b in ("GALEX FUV", "GALEX NUV", "SDSS u"):
                row[f"{b}_wd_AB"] = sed.ab(fw, b)
                row[f"{b}_excess_mag"] = float(sed.ab(f_star, b) - sed.ab(f_star + fw, b))
            for b in uvzp:
                rate_w = sed.uvot(fw, b, uvzp[b])[0]
                row[f"{b}_wd_rate"] = rate_w
                row[f"{b}_excess_mag"] = float(2.5 * np.log10((prim_rates[b] + rate_w) / prim_rates[b]))
            for b in ("Gaia BP", "Gaia G"):
                row[f"{b}_flux_fraction"] = float(sed.band(fw, b)[0] / sed.band(f_star + fw, b)[0])
            blue = (sed.wave > 3300) & (sed.wave < 4000)
            row["flux_fraction_330_400nm"] = float(np.trapezoid(fw[blue], sed.wave[blue]) /
                                                  np.trapezoid((f_star + fw)[blue], sed.wave[blue]))
            wd[f"M{mwd}_T{T}"] = row
    # K dwarf of a WD + K-dwarf inner pair: light fractions in G, Ks, W1
    kd = {}
    for m in (0.5, 0.6, 0.7, 0.8):
        L, T, R, MGd = ms_star(m)
        fk = sed.observed(sed.spectrum(max(T, 3500), "g45"), R, d, g["Av"])
        kd[f"{m}"] = {"teff": T, "R": R, **{f"{b}_fraction": float(sed.band(fk, b)[0] / sed.band(f_star + fk, b)[0])
                                            for b in ("Gaia G", "2MASS Ks", "WISE W1", "WISE W2")}}
    return {"single_star_fits": fits, "primary_model_uv_AB": prim, "primary_model_uvot_rates_cps": prim_rates,
            "uvot_red_leak_share_of_primary_counts": red, "wd_companion_predictions": wd,
            "k_dwarf_light_fractions": kd, "observed_mags": obs,
            "notes": "CK04 solar-metallicity log g 3.5 model at the parallax distance, A_V and R free; WDs as blackbodies "
                     "with Nauenberg radii (approximate); UVOT AB zero points Breeveld et al. 2011"}


def xp_blue_test(cache, K, ra, dec):
    """Gaia DR3 XP sampled spectra (VizieR I/355/xpsample): target against matched control stars.
    Blue index = mean flux 336-400 nm (and 400-450 nm) over mean flux 550-900 nm; controls' index is
    regressed on Teff, A_G and BP-RP to remove colour/extinction trends."""
    q = ("SELECT TOP 80 g.source_id, g.teff, g.logg, g.ag, g.bp_rp, g.phot_g_mean_mag, g.ruwe "
         "FROM gaiadr4.gaia_source AS g WHERE 1=CONTAINS(POINT(g.ra, g.dec), CIRCLE(%.5f, %.5f, 4.0)) "
         "AND g.phot_g_mean_mag BETWEEN 12.6 AND 13.8 AND g.teff BETWEEN 5800 AND 6300 AND g.logg BETWEEN 3.5 AND 3.95 "
         "AND g.ag BETWEEN 0.75 AND 1.25 AND g.ruwe < 1.2 AND g.phot_variable_flag = 'NON_VARIABLE' "
         "AND g.astrometry_origin = 'all_source_astrometry' ORDER BY g.random_index" % (ra, dec))
    ctl = tap(q, cache, "xp_controls")

    def xp(sid):
        rows = viz_rows({"-source": "I/355/xpsample", "Source": sid, "-out": "lambda,Flux,e_Flux", "-out.max": 400},
                        cache, f"xp_{sid}")
        if not rows:
            return None
        lam = np.array([float(r["lambda"]) for r in rows])
        fl = np.array([float(r["Flux"]) for r in rows])
        return lam, fl

    def index(lam, fl):
        red = fl[(lam >= 550) & (lam <= 900)].mean()
        return fl[(lam >= 336) & (lam < 400)].mean() / red, fl[(lam >= 400) & (lam < 450)].mean() / red
    tgt = xp(str(SID))
    if tgt is None:
        return {"status": "target XP spectrum not available"}
    ti = index(*tgt)
    rows = []
    for r in ctl:
        s = xp(r["source_id"])
        if s is None:
            continue
        rows.append([f(r, "teff"), f(r, "ag"), f(r, "bp_rp"), *index(*s)])
    a = np.array(rows)
    X = np.column_stack([np.ones(len(a)), a[:, 0] - 6000, a[:, 1] - 1, a[:, 2] - 1.2])
    gsrc = K["atmosphere"]["gspphot"]
    xt = np.array([1, gsrc["teff_gspphot"] - 6000, gsrc["ag_gspphot"] - 1, K["identity"]["bp_rp"] - 1.2])
    out = {"n_controls": int(len(a)), "control_query": q}
    for j, lab in ((3, "336_400nm"), (4, "400_450nm")):
        y = np.log(a[:, j])
        beta, *_ = np.linalg.lstsq(X, y, rcond=None)
        res = y - X @ beta
        rob = 1.4826 * np.median(np.abs(res - np.median(res)))
        tr = math.log(ti[j - 3]) - xt @ beta
        out[lab] = {"target_ln_excess": float(tr), "control_robust_sigma": float(rob), "z": float(tr / rob),
                    "fraction_of_controls_above_target": float(np.mean(res >= tr)),
                    "detectable_excess_3sigma_fraction": float(math.exp(3 * rob) - 1)}
    return out


def ephemeris(o, L0, Kdark):
    P, e, om, Tp = f(o, "period"), f(o, "eccentricity"), f(o, "arg_periastron"), f(o, "t_periastron")
    sP = f(o, "period_error")
    jd_tp = JD_J2017p5 + Tp
    nxt = []
    for n in range(1, 6):
        jd = jd_tp + n * P
        if jd > 2461383.5:  # after 2026-12-09
            nxt.append({"jd": jd, "date": jd_to_date(jd), "sigma_days": math.hypot(n * sP, f(o, "t_periastron_error"))})
    gam = f(L0, "center_of_mass_velocity") if L0 else 0.0
    dates = ["2027-01-15", "2027-04-15", "2027-07-15", "2027-10-15", "2027-12-22", "2028-03-15", "2028-07-15"]
    rv = {}
    for s in dates:
        t = date_to_jd(s) - JD_J2017p5
        rv[s] = {"dark_prediction_kms": float(rv_model(np.array([t]), P, e, om, Tp, Kdark, gam)[0]),
                 "phase": float(np.mod((t - Tp) / P, 1))}
    tt = np.linspace(date_to_jd("2026-12-10") - JD_J2017p5, date_to_jd("2031-06-30") - JD_J2017p5, 40000)
    vv = rv_model(tt, P, e, om, Tp, Kdark, gam)
    return {"t_periastron_jd": jd_tp, "t_periastron_date": jd_to_date(jd_tp), "next_periastra": nxt,
            "rv_predictions": rv, "gamma_used_kms": gam,
            "rv_max_next": {"date": jd_to_date(tt[np.argmax(vv)] + JD_J2017p5), "kms": float(vv.max())},
            "rv_min_next": {"date": jd_to_date(tt[np.argmin(vv)] + JD_J2017p5), "kms": float(vv.min())},
            "peak_to_peak_kms": float(vv.max() - vv.min())}


def print_summary(K):
    mf = K["mass_function"]
    print(f"plx_corr {K['distance']['parallax_corrected']:.4f} d {K['distance']['distance_pc']:.0f} pc  fMa {mf['fMa']:.3f}  Kdark {mf['K1_pred_dark']:.2f}")
    for k, v in K["m2"].items():
        print(f"{k:42s} M1 {v['m1']['median']:.2f}  M2 {v['m2_dark']['median']:.2f} [{v['m2_dark']['p05']:.2f}-{v['m2_dark']['p95']:.2f}] 0.135% {v['m2_dark']['p0.135']:.2f} P>1.4 {v['P_m2_gt_1.4']:.4f}")
    for fe, v in K["isochrone_mist"].items():
        if "mass" in v:
            print("MIST", fe, round(v["mass"]["median"], 3), round(v["mass"]["p16"], 3), round(v["mass"]["p84"], 3))
    ea = K["epoch_astrometry"]
    if "blind_clipped" in ea:
        b = ea["blind_clipped"]
        print(f"blind (clipped {ea['outliers']['n_clipped']}): P {b['P']:.1f} e {b['e']:.3f} a0 {b['a0']:.3f} i {b['inc']:.1f} dBIC {b['dBIC']:.0f} vsGaia {ea['vs_gaia_sigma']}")
    er = K["epoch_rv"]
    if "astrometric_shape_fixed" in er:
        print("epoch RV", er["n_valid"], "valid;", er["astrometric_shape_fixed"], er["K1_over_dark_prediction"]["median"])
    else:
        print("epoch RV:", er.get("status"))


if __name__ == "__main__":
    main()
