#!/usr/bin/env python3
"""Standalone analysis of the Roman strong-lens candidate J210514.06-072018.9 (Roman PID 1020, skycell 315m06x32y30),
published as grade A candidate f23-28-A03 in arXiv:2612.33956 (Nagam & Kelly); this is an independent analysis of the
same public data.

Version 3 (2026-12-22). Downloads the 7 public NASA Roman WFI Program 1020 Level-3 skycell coadds (F062-F213, one 120 s
exposure each, ~493 MB each, one at a time, deleted after cutting) from STScI's AWS Open Data bucket, plus the Roman WFI
SCA01 effective areas, the arXiv:2612.33956 e-print source and live catalogue replies, and writes every number used by
the finding to results.json. Stages:

 1. Cut an 800 px (44") stamp per band and 31 px stamps of up to 2,500 bright compact peaks across the skycell.
 2. PSF per band from stars selected across the full skycell.
 3. Seven-band photometry of the two arcs, the knots, a detector artefact and the host light at the same radii
    (annulus-median host model with the arcs masked; bands Gaussian-matched to the broadest PSF; blank-sky errors plus a
    host-model systematic). A straight F106 satellite trail is modelled and subtracted first.
 4. Host-redshift star-forming (HII) ring template vs the same template at background redshifts (pre-set verdict rule,
    600 synthetic SEDs as calibration). The intended control, a compact blue spot SW of the centre, is a detector
    artefact (it sits beside zero-weight pixels and moves with them from band to band), so the test has no valid control
    and its verdict can only be INCONCLUSIVE.
 5. Parametric host light (Sersic; Sersic + exponential) on the native F087, F106, F129, F158 images.
 6. Opposite-point test on the Sersic-subtracted images: radii and brightness of ring points 180 deg apart.
 7. Lens models on the summed F087+F106+F129+F158 residual: SIE with a pixel-grid source (centre on the host light,
    and free from 4 starts), the same on the annulus-host residual and on F158 and F106 alone, a simulated lens
    (recovery check), nearly lens-free fits (theta_E <= 4 px) as the non-lens comparison, and the earlier
    two-Gaussian-source SIE + shear fit for comparison.
    Knot flux ratio of data and models in the same apertures.
 8. Mass: Einstein mass and SIS velocity dispersion against the early-type M*-sigma relation.
 9. Live Gate 0, run twice (before and after the model fits; each source reports its latest answered round; a failed
    source is UNCHECKED, never zero): arXiv (XML parser tested on a known ID), the arXiv:2612.33956 candidate table
    (position match, J-name/position check of every row, a second listed object as control), source files of the other
    Roman strong-lens papers, Zenodo, SIMBAD, NED, VizieR (error lines raise; controls), lenscat, Lines et al. 2026,
    Skydex main and open PRs, ESO archive, SDSS, DESI DR1, LS DR10 photo-z (with a control), Gaia DR3.
10. North-up/East-left WebP figures with compass, 1" scale bar and colour bars.
11. external_results.json (same folder; built by make_external_results.py from the shipped copies in cited/ of the
    separate ESO/EFOSC2 spectrum reduction, which this script does not re-run; its code is not public) is copied into
    results.json with its SHA-256.

Usage (needs numpy, scipy, astropy, asdf, gwcs, lz4, requests, matplotlib, pillow, git):
    python -I findings/code/roman-j210514-072018/reproduce_j210514_072018.py --data-dir ./roman_315m06x32y30_cache
Runtime: see results.json run.started_utc / finished_utc (about 0.5-1 h on 3 cores, mostly downloads of ~3.5 GB, at
most one ~0.5 GB file on disk at a time).
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import csv
import io
import json
import math
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.parse

import numpy as np
from scipy import ndimage, optimize
from scipy.signal import fftconvolve
from scipy.stats import chi2 as chi2_dist


HERE = pathlib.Path(__file__).resolve().parent
SLUG = "roman-j210514-072018"
RA0, DEC0 = 316.30859291, -7.33859979  # search position (deg); the galaxy centre is re-measured from the data
SKYCELL = "315m06x32y30"
S3 = "https://stpubdata.s3.amazonaws.com"
L3_KEYS = {  # key, size in bytes (public PID 1020 L3 coadds of this skycell; one per band)
    "f158": ("roman/public/1020/L3/r01020_p_v05008001001001_315m06x32y30_f158_coadd.asdf", 493071077),
    "f062": ("roman/public/1020/L3/r01020_p_v05048001001001_315m06x32y30_f062_coadd.asdf", 493655623),
    "f087": ("roman/public/1020/L3/r01020_p_v05028001001001_315m06x32y30_f087_coadd.asdf", 493143394),
    "f106": ("roman/public/1020/L3/r01020_p_v05067001001001_315m06x32y30_f106_coadd.asdf", 493512518),
    "f129": ("roman/public/1020/L3/r01020_p_v05068001001001_315m06x32y30_f129_coadd.asdf", 493219892),
    "f184": ("roman/public/1020/L3/r01020_p_v05027001001001_315m06x32y30_f184_coadd.asdf", 493624970),
    "f213": ("roman/public/1020/L3/r01020_p_v05047001001001_315m06x32y30_f213_coadd.asdf", 493115587),
}
BANDS = ("f062", "f087", "f106", "f129", "f158", "f184", "f213")
EFFAREA_URL = ("https://raw.githubusercontent.com/RomanSpaceTelescope/roman-technical-information/"
               "14a9b0c98b0da723d0f2e4c6277956183c1fdd06/roman_technical_information/data/WideFieldInstrument/Imaging/"
               "EffectiveAreas/Roman_effarea_v8_SCA01_20240301.ecsv")
UA = {"User-Agent": "Mozilla/5.0 (compatible; generic-astro-client)"}
N = 800  # stamp size (px)
C0 = 400  # search position in stamp coordinates
SH = 15  # star stamp half size
WB = ("f087", "f106", "f129", "f158")  # bands summed for the 2D model fits
HALF = 50  # lens-fit crop half size (px)
OS = 2  # model oversampling
R_IN, R_OUT = 12.0, 46.0  # fit annulus (px)
# Literature constants (inputs, recorded in results.json):
M_SUN_J_AB = 4.54  # assumed AB absolute magnitude of the Sun near 1.05 micron (rest J)
ML_GRID = (0.4, 0.7, 1.0)  # assumed stellar M/L (solar units) near rest 1 micron
Z_SOURCE_GRID = (1.0, 1.5, 2.0, 3.0)  # assumed source redshifts (unmeasured)
# early-type stellar mass - velocity dispersion relation (Zahid et al. 2016, arXiv:1607.04275, Table 1, SDSS; Chabrier IMF):
# sigma = sigma_b (M*/M_b)^alpha, alpha = alpha1 below M_b and alpha2 above
ZAHID = {"log_Mb": 10.26, "log_sigma_b": 2.073, "alpha1": 0.403, "alpha2": 0.293, "ref": "Zahid et al. 2016, arXiv:1607.04275, Table 1 (SDSS)"}
ARXIV_KNOWN_ID = "2612.29317"  # Lines et al. 2026, used to test the arXiv parser on a known answer
ARXIV_KNOWN_TITLE_WORDS = ("strong lenses", "roman")
PRIOR_PAPER = {"arxiv": "2612.33956", "zenodo_record": "25469161", "doi_zenodo": "10.5281/zenodo.25469161",
               "authors": "Nagam & Kelly", "title_words": ("strong-lens candidates", "roman")}
ESO_TAP = "https://archive.eso.org/tap_obs/sync"
DL_CONNS = 8  # parallel HTTP Range connections in total
DL_CHUNK_BYTES = 16 << 20
DL_CONNECT_TIMEOUT_S = 20
DL_READ_TIMEOUT_S = 60
DL_CHUNK_ATTEMPTS = 5

# ----------------------------------------------------------------------------------------------- helpers
def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def http_get(url: str, timeout_s: float = 90, params: dict | None = None, data: dict | None = None, tries: int = 3):
    """GET (or POST with data). Retries network errors and HTTP 429/502/503/504 (rate limits, gateways) with backoff;
    any other HTTP error is raised at once. The caller marks the source UNCHECKED if this raises."""
    import requests
    last = None
    for i in range(tries):
        try:
            r = (requests.post(url, data=data, headers=UA, timeout=timeout_s) if data is not None
                 else requests.get(url, params=params, headers=UA, timeout=timeout_s))
            if r.status_code in (429, 502, 503, 504) and i < tries - 1:
                last = RuntimeError(f"HTTP {r.status_code} from {url[:80]}")
                time.sleep(15 * (i + 1))
                continue
            r.raise_for_status()
            return r
        except (requests.ConnectionError, requests.Timeout) as ex:  # network errors only
            last = ex
            time.sleep(5 * (i + 1))
    raise last




def download(url: str, dst: pathlib.Path, size: int | None = None) -> pathlib.Path:
    """Download url to dst as HTTP Range chunks over DL_CONNS connections. Each chunk must come back as HTTP 206 with
    exactly the requested bytes and Content-Range, and with If-Match on the ETag of the first probe (a file that changes
    on the server mid-download gives HTTP 412 and the download raises). A chunk is retried DL_CHUNK_ATTEMPTS times on
    network errors, short reads or HTTP 500/503, then the download raises. The finished file must equal the server's
    total size (and `size`, if given) before it replaces dst."""
    import os
    import threading
    import requests
    to = (DL_CONNECT_TIMEOUT_S, DL_READ_TIMEOUT_S)
    hdr0 = dict(UA, **{"Accept-Encoding": "identity"})  # raw bytes, so chunk lengths are exact
    r = requests.get(url, headers=dict(hdr0, Range="bytes=0-0"), timeout=to)
    if r.status_code != 206:
        raise RuntimeError(f"{url}: Range probe returned HTTP {r.status_code}, need 206")
    total = int(r.headers["Content-Range"].rsplit("/", 1)[1])
    if size is not None and total != size:
        raise RuntimeError(f"{url}: server size {total} != expected {size}")
    etag = r.headers.get("ETag")
    if etag:
        hdr0["If-Match"] = etag
    tmp = dst.with_suffix(dst.suffix + ".part")
    tmp.unlink(missing_ok=True)
    with open(tmp, "wb") as f:
        f.truncate(total)
    local = threading.local()
    fd = os.open(tmp, os.O_WRONLY)

    def get_chunk(lo: int) -> int:
        hi = min(lo + DL_CHUNK_BYTES, total) - 1
        need = hi - lo + 1
        last = None
        for i in range(DL_CHUNK_ATTEMPTS):
            if getattr(local, "s", None) is None:
                local.s = requests.Session()
            try:
                rr = local.s.get(url, headers=dict(hdr0, Range=f"bytes={lo}-{hi}"), timeout=to)
                if rr.status_code in (500, 503):
                    raise IOError(f"HTTP {rr.status_code}")
                if rr.status_code != 206:
                    raise RuntimeError(f"{url}: chunk {lo}-{hi} returned HTTP {rr.status_code}, need 206")
                if rr.headers.get("Content-Range", "").split("/")[0] != f"bytes {lo}-{hi}":
                    raise RuntimeError(f"{url}: chunk {lo}-{hi} got Content-Range {rr.headers.get('Content-Range')}")
                if len(rr.content) != need:
                    raise IOError(f"short chunk: {len(rr.content)} of {need} bytes")
                if os.pwrite(fd, rr.content, lo) != need:
                    raise RuntimeError(f"{dst.name}: short local write at byte {lo}")
                return need
            except (requests.ConnectionError, requests.Timeout, IOError) as ex:  # network errors and short reads only
                last = ex
                local.s = None
                print(f"chunk retry {i + 1}/{DL_CHUNK_ATTEMPTS} at byte {lo} after {type(ex).__name__}: {dst.name}", flush=True)
                time.sleep(5 * (i + 1))
        raise RuntimeError(f"{url}: chunk {lo}-{hi} failed after {DL_CHUNK_ATTEMPTS} attempts") from last

    try:
        with cf.ThreadPoolExecutor(max_workers=DL_CONNS) as ex:
            got = sum(ex.map(get_chunk, range(0, total, DL_CHUNK_BYTES)))  # map re-raises the first chunk failure
    finally:
        os.close(fd)
    if got != total or tmp.stat().st_size != total:
        raise RuntimeError(f"{url}: wrote {got} bytes, file {tmp.stat().st_size}, server total {total}")
    tmp.replace(dst)
    return dst


def sep_arcsec(ra1, dec1, ra2, dec2):
    r1, d1, r2, d2 = map(math.radians, (ra1, dec1, ra2, dec2))
    a = math.sin(0.5 * (d2 - d1)) ** 2 + math.cos(d1) * math.cos(d2) * math.sin(0.5 * (r2 - r1)) ** 2
    return math.degrees(2 * math.asin(min(1.0, math.sqrt(a)))) * 3600


def robust(v):
    v = np.asarray(v, float)
    v = v[np.isfinite(v)]
    med = np.median(v)
    sig = 1.4826 * np.median(np.abs(v - med))
    for _ in range(5):
        k = np.abs(v - med) < 3 * sig
        med, sig = np.median(v[k]), 1.4826 * np.median(np.abs(v[k] - np.median(v[k])))
    return float(med), float(sig)


def ab(f):
    f = np.asarray(f, float)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(f > 0, 23.9 - 2.5 * np.log10(f), np.nan)


def jsonable(x, depth=0):
    if depth > 6:
        return str(x)[:200]
    if isinstance(x, dict):
        return {str(k): jsonable(v, depth + 1) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [jsonable(v, depth + 1) for v in list(x)[:200]]
    if isinstance(x, (bool, int, float, str)) or x is None:
        return x
    if isinstance(x, np.generic):
        return x.item()
    if isinstance(x, np.ndarray):
        return f"ndarray{x.shape}" if x.size > 20 else x.tolist()
    if hasattr(x, "items"):
        try:
            return {str(k): jsonable(v, depth + 1) for k, v in x.items()}
        except Exception:  # noqa: BLE001
            pass
    return str(x)[:300]


def r4(x, n=4):
    if x is None:
        return None
    if isinstance(x, (list, tuple)):
        return [r4(v, n) for v in x]
    if isinstance(x, dict):
        return {k: r4(v, n) for k, v in x.items()}
    if isinstance(x, (float, np.floating)):
        return None if not np.isfinite(x) else round(float(x), n)
    if isinstance(x, np.integer):
        return int(x)
    return x


# ----------------------------------------------------------------------------------------------- stage 1: cut
def stage_cut(cache: pathlib.Path, keep: bool):
    """Returns the bands whose stamps were reused from an existing data directory (empty for a run from scratch)."""
    reused = []
    st, dl = cache / "stamps", cache / "download"
    st.mkdir(parents=True, exist_ok=True)
    dl.mkdir(parents=True, exist_ok=True)
    import asdf
    order = ["f158"] + [b for b in BANDS if b != "f158"]
    for b in order:
        if (st / f"{b}.npz").exists() and (st / f"{b}_stars.npz").exists():
            log(b, "cut already in cache")
            reused.append(b)
            continue
        key, size = L3_KEYS[b]
        p = dl / pathlib.Path(key).name
        if not (p.exists() and p.stat().st_size == size):
            log("downloading", key)
            download(f"{S3}/{key}", p, size)
        try:
            with asdf.open(p, memmap=True, lazy_load=True) as af:
                r = af["roman"]
                wcs = r["meta"]["wcs"]
                x, y = (float(v) for v in wcs.invert(RA0, DEC0))
                ix, iy = int(round(x)), int(round(y))
                data = np.asarray(r["data"], np.float32)
                weight = np.asarray(r["weight"], np.float32)
                err = np.asarray(r["err"], np.float32)
                ctx = np.asarray(r["context"])
                ctx = ctx[0] if ctx.ndim == 3 else ctx
                y0, x0 = iy - N // 2, ix - N // 2
                cut = {k: np.array(a[y0:y0 + N, x0:x0 + N]) for k, a in (("data", data), ("err", err), ("weight", weight),
                                                                         ("context", ctx))}
                gx, gy = np.meshgrid(np.linspace(x0, x0 + N - 1, 9), np.linspace(y0, y0 + N - 1, 9))
                gra, gdec = wcs(gx, gy)
                m = r["meta"]
                meta = {"band": b, "key": key, "size_bytes": size, "skycell_shape": list(data.shape), "cand_xy": [x, y],
                        "cut_origin_xy": [x0, y0], "grid_x": gx.tolist(), "grid_y": gy.tolist(),
                        "grid_ra": np.asarray(gra).tolist(), "grid_dec": np.asarray(gdec).tolist(),
                        "pixel_scale_deg": float(m["wcsinfo"]["pixel_scale"]),
                        "members": jsonable(m["resample"]["members"]),
                        "exposure_time_s": float(m["coadd_info"]["exposure_time"]),
                        "time_first": str(m["coadd_info"]["time_first"]),
                        "detector": jsonable(m["individual_image_meta"]["instrument"]["detector"]),
                        "outlier_detection": str(m["cal_step"]["outlier_detection"])}
                # star candidates: detected once in F158 over the whole skycell, cut at the same pixels in every band
                valid = np.isfinite(data) & (weight > 0)
                sky, sig = robust(data[valid][::37])
                img = np.where(valid, data - sky, 0.0).astype(np.float32)
                if b == "f158":
                    sm = ndimage.gaussian_filter(img, 1.0)
                    _, sig_sm = robust(sm[valid][::37])
                    mx = ndimage.maximum_filter(sm, size=15)
                    pk = np.argwhere((sm == mx) & (sm > 25 * sig_sm) & valid)
                    yy_, xx_ = pk[:, 0], pk[:, 1]
                    keepm = ((xx_ > 3 * SH) & (yy_ > 3 * SH) & (xx_ < data.shape[1] - 3 * SH) & (yy_ < data.shape[0] - 3 * SH)
                             & (np.hypot(xx_ - x, yy_ - y) > 80))
                    pk, amp = pk[keepm], sm[pk[keepm][:, 0], pk[keepm][:, 1]]
                    # isolation: distance to the nearest other peak brighter than 5% of this one (peaks > 5 sigma)
                    allpk = np.argwhere((sm == mx) & (sm > 5 * sig_sm) & valid)
                    allamp = sm[allpk[:, 0], allpk[:, 1]]
                    iso = np.full(len(pk), 999.0)
                    order_pk = np.argsort(-amp)[:2500]
                    for i in order_pk:
                        d = np.hypot(allpk[:, 0] - pk[i, 0], allpk[:, 1] - pk[i, 1])
                        k = (d > 0.5) & (allamp > 0.05 * amp[i])
                        iso[i] = float(d[k].min()) if k.any() else 999.0
                    pk, amp, iso = pk[order_pk], amp[order_pk], iso[order_pk]
                    sra, sdec = wcs(pk[:, 1].astype(float), pk[:, 0].astype(float))
                    (st / "star_list.json").write_text(json.dumps({"yx": pk.tolist(), "amp": amp.tolist(), "iso_px": iso.tolist(),
                                                                   "ra": np.asarray(sra).tolist(), "dec": np.asarray(sdec).tolist(),
                                                                   "sigma_smoothed": sig_sm, "n_peaks_25sigma": int(keepm.sum())}))
                sl = json.loads((st / "star_list.json").read_text())
                yx = np.array(sl["yx"], int)
                stars = np.zeros((len(yx), 2 * SH + 1, 2 * SH + 1), np.float32)
                swt = np.zeros_like(stars)
                for i, (yy0, xx0) in enumerate(yx):
                    stars[i] = img[yy0 - SH:yy0 + SH + 1, xx0 - SH:xx0 + SH + 1]
                    swt[i] = np.where(valid[yy0 - SH:yy0 + SH + 1, xx0 - SH:xx0 + SH + 1], 1, 0)
                meta["global_sky"], meta["global_sigma"] = sky, sig
            np.savez_compressed(st / f"{b}.npz", **cut)
            np.savez_compressed(st / f"{b}_stars.npz", stars=stars, valid=swt)
            (st / f"{b}_meta.json").write_text(json.dumps(meta, indent=1))
            log(b, "cut at", round(x, 3), round(y, 3), "stars", len(yx))
        finally:
            if not keep:
                p.unlink(missing_ok=True)
    shutil.rmtree(dl, ignore_errors=True)
    return reused


def load_band(cache, b):
    z = np.load(cache / "stamps" / f"{b}.npz")
    d = {k: np.array(z[k], np.float64) for k in z.files}
    d["valid"] = np.isfinite(d["data"]) & (d["weight"] > 0) & np.isfinite(d["err"])
    for k in ("data", "err"):
        d[k] = np.where(d["valid"], d[k], 0.0)
    d["meta"] = json.loads((cache / "stamps" / f"{b}_meta.json").read_text())
    return d


def orientation(meta):
    """Signs of East and North along +x and +y of the stamp, from the stored gwcs grid."""
    ra, dec = np.array(meta["grid_ra"]), np.array(meta["grid_dec"])
    cosd = math.cos(math.radians(DEC0))
    dra_dx = (ra[4, 8] - ra[4, 0]) * cosd
    ddec_dy = dec[8, 4] - dec[0, 4]
    ddec_dx = dec[4, 8] - dec[4, 0]
    rot_deg = math.degrees(math.atan2(ddec_dx, abs(dra_dx)))
    return {"east_along_plus_x": bool(dra_dx > 0), "north_along_plus_y": bool(ddec_dy > 0), "grid_rotation_deg": rot_deg}


def pa_east_of_north(phi_deg, ori):
    """Array angle (from +x toward +y) -> position angle East of North."""
    ex = 1.0 if ori["east_along_plus_x"] else -1.0
    ny = 1.0 if ori["north_along_plus_y"] else -1.0
    vx, vy = math.cos(math.radians(phi_deg)), math.sin(math.radians(phi_deg))
    return math.degrees(math.atan2(ex * vx, ny * vy))


def pix_to_radec(meta, x, y):
    """Bilinear interpolation of the stored 9x9 gwcs grid (stamp pixel coordinates)."""
    gx = np.array(meta["grid_x"])[0] - meta["cut_origin_xy"][0]
    gy = np.array(meta["grid_y"])[:, 0] - meta["cut_origin_xy"][1]
    from scipy.interpolate import RegularGridInterpolator
    ra = RegularGridInterpolator((gy, gx), np.array(meta["grid_ra"]))([[y, x]])[0]
    dec = RegularGridInterpolator((gy, gx), np.array(meta["grid_dec"]))([[y, x]])[0]
    return float(ra), float(dec)


def sky_and_sigma(img, valid, rmin_px=200.0):
    yy, xx = np.mgrid[:img.shape[0], :img.shape[1]]
    far = (np.hypot(yy - C0, xx - C0) > rmin_px) & valid & np.isfinite(img)
    med, sig = robust(img[far])
    src = ndimage.binary_dilation(ndimage.gaussian_filter(np.where(valid, img - med, 0), 1.0) > 3 * sig / 2.0, iterations=3)
    k = far & ~src
    v = img[k]
    med, sig = float(np.median(v)), float(1.4826 * np.median(np.abs(v - np.median(v))))
    return med, sig, src


def centroid(img, x0, y0, rad=6.0, it=5):
    yy, xx = np.mgrid[:img.shape[0], :img.shape[1]]
    for _ in range(it):
        m = np.hypot(yy - y0, xx - x0) < rad
        w = np.clip(np.nan_to_num(img), 0, None) * m
        x0, y0 = float((xx * w).sum() / w.sum()), float((yy * w).sum() / w.sum())
    return x0, y0


def ell_radius(xx, yy, x0, y0, q, pa_deg):
    c, s = np.cos(np.radians(pa_deg)), np.sin(np.radians(pa_deg))
    dx, dy = xx - x0, yy - y0
    u, v = dx * c + dy * s, -dx * s + dy * c
    return np.sqrt(u * u + (v / q) ** 2)


def annulus_model(img, mask_bad, x0, y0, q, pa_deg, rmax=150.0, dr=1.0, stat="median"):
    yy, xx = np.mgrid[:img.shape[0], :img.shape[1]]
    re_ = ell_radius(xx, yy, x0, y0, q, pa_deg)
    edges = np.arange(0, rmax + dr, dr)
    prof = np.full(len(edges) - 1, np.nan)
    good = ~mask_bad & np.isfinite(img)
    idx = np.digitize(re_, edges) - 1
    for i in range(len(edges) - 1):
        k = (idx == i) & good
        if k.sum() >= 5:
            prof[i] = np.median(img[k]) if stat == "median" else np.percentile(img[k], float(stat))
    rc = 0.5 * (edges[1:] + edges[:-1])
    ok = np.isfinite(prof)
    return np.interp(re_, rc[ok], prof[ok], right=0.0), rc, prof


def gauss_match(img, fwhm_px, target_fwhm_px):
    s = math.sqrt(max(target_fwhm_px ** 2 - fwhm_px ** 2, 0.0)) / 2.3548
    return ndimage.gaussian_filter(img, s) if s > 0.05 else img.copy()


def gfit(st, h):
    yy, xx = np.mgrid[:st.shape[0], :st.shape[1]]

    def f(p):
        a, x0, y0, s, b = p
        return (a * np.exp(-((xx - x0) ** 2 + (yy - y0) ** 2) / (2 * s * s)) + b - st).ravel()
    r = optimize.least_squares(f, [st.max(), h, h, 1.2, 0.0],
                               bounds=([0, h - 3, h - 3, 0.3, -np.inf], [np.inf, h + 3, h + 3, 6, np.inf]))
    return r.x


# ----------------------------------------------------------------------------------------------- stage 2: PSF
def stage_psf(cache):
    st = cache / "stamps"
    sl = json.loads((st / "star_list.json").read_text())
    S = {b: np.load(st / f"{b}_stars.npz") for b in BANDS}
    nst = len(sl["yx"])
    h = 7  # Gaussian fits on the central 15x15 px
    yy, xx = np.mgrid[:2 * SH + 1, :2 * SH + 1]
    rr = np.hypot(xx - SH, yy - SH)
    meas = {b: [] for b in BANDS}
    for b in BANDS:
        sig = json.loads((st / f"{b}_meta.json").read_text())["global_sigma"]
        for i in range(nst):
            s_, v_ = S[b]["stars"][i].astype(float), S[b]["valid"][i] > 0
            if not v_[rr <= 8].all():
                meas[b].append(None)
                continue
            bg = float(np.median(s_[(rr >= 11) & (rr <= 15) & v_]))
            c = s_[SH - h:SH + h + 1, SH - h:SH + h + 1] - bg
            a, x0, y0, sg, bb = gfit(c, h)
            m = np.clip(c, 0, None) * (np.hypot(*np.mgrid[:2 * h + 1, :2 * h + 1] - h) <= 5)
            Y, X = np.mgrid[:2 * h + 1, :2 * h + 1]
            mxx = (m * (X - x0) ** 2).sum() / m.sum(); myy = (m * (Y - y0) ** 2).sum() / m.sum()
            mxy = (m * (X - x0) * (Y - y0)).sum() / m.sum()
            lam = np.linalg.eigvalsh([[mxx, mxy], [mxy, myy]])
            ell = 1 - math.sqrt(max(lam[0], 1e-9) / max(lam[1], 1e-9))
            meas[b].append({"fwhm": 2.3548 * sg, "x0": x0 - h + SH, "y0": y0 - h + SH, "snr": float(c[h, h] / sig),
                            "ell": float(ell), "bg": bg, "sig": sig})
    ok = [i for i in range(nst) if all(meas[b][i] is not None for b in BANDS)]
    ok = [i for i in ok if all(meas[b][i]["snr"] >= 30 for b in BANDS)]
    ok = [i for i in ok if sl["iso_px"][i] >= 20]
    ok = [i for i in ok if all(math.hypot(meas[b][i]["x0"] - meas["f158"][i]["x0"], meas[b][i]["y0"] - meas["f158"][i]["y0"]) < 0.6
                               for b in BANDS)]
    # single exposures carry cosmic rays and hot pixels (FWHM < 2 px); requiring S/N >= 30 in all 7 independent exposures
    # removes most of them; the stellar size locus is then the mode of the FWHM histogram above 1.8 px
    ok = [i for i in ok if all(meas[b][i]["fwhm"] > 1.8 for b in BANDS)]
    sel = {}
    for b in ("f106", "f158"):
        fw = np.array([meas[b][i]["fwhm"] for i in ok])
        h_, e_ = np.histogram(fw, bins=np.arange(1.8, 6.01, 0.1))
        h_ = np.convolve(h_, [1, 2, 3, 2, 1], mode="same")
        sel[b] = float(e_[int(np.argmax(h_))] + 0.05)
    ok = [i for i in ok if all(abs(meas[b][i]["fwhm"] / sel[b] - 1) < 0.12 for b in ("f106", "f158"))]
    ok = [i for i in ok if meas["f158"][i]["ell"] < 0.15 and meas["f106"][i]["ell"] < 0.15]
    out = {"n_candidates_cut": nst, "n_peaks_25sigma_f158": sl["n_peaks_25sigma"], "size_locus_fwhm_px": sel, "selected_index": ok,
           "n_stars_selected": len(ok), "selection": "valid r<=8 px and S/N>=30 in all 7 bands; isolated >=20 px from any peak "
           ">5% as bright; centroid within 0.6 px of F158 in all bands; FWHM within 12% of the F106 and F158 size locus "
           "(mode of the FWHM histogram above 1.8 px, after the S/N cut); ellipticity < 0.15 in F106 and F158", "bands": {}}
    stacks = {}
    for b in BANDS:
        cut, raw = [], []
        for i in ok:
            mm = meas[b][i]
            s_ = S[b]["stars"][i].astype(float) - mm["bg"]
            raw.append((s_, mm))
            sh_ = ndimage.shift(s_, (SH - mm["y0"], SH - mm["x0"]), order=3, mode="nearest")
            cut.append(sh_ / sh_[rr <= 6].sum())
        med = np.median(np.array(cut), 0)
        cleaned, n_masked, n_star_hit = [], 0, 0
        for (s_, mm), _ in zip(raw, cut):
            model = ndimage.shift(med, (mm["y0"] - SH, mm["x0"] - SH), order=3, mode="nearest")
            sc = float((s_ * model)[rr <= 6].sum() / (model * model)[rr <= 6].sum())
            res = s_ - sc * model
            bad = res > 6 * mm["sig"] + 0.25 * sc * model  # compact positive outliers: cosmic rays, hot pixels, faint neighbours
            lab_, nlab = ndimage.label(bad)
            if nlab:
                sz = ndimage.sum(bad, lab_, index=np.arange(1, nlab + 1))
                bad = np.isin(lab_, 1 + np.where(sz <= 12)[0])
            bad = ndimage.binary_dilation(bad, iterations=1)
            n_masked += int(bad.sum()); n_star_hit += int(bad.any())
            fixed = np.where(bad, sc * model, s_)
            sh_ = ndimage.shift(fixed, (SH - mm["y0"], SH - mm["x0"]), order=3, mode="nearest")
            cleaned.append(sh_ / sh_[rr <= 6].sum())
        cl = np.array(cleaned)
        lo, hi = np.percentile(cl, 10, axis=0), np.percentile(cl, 90, axis=0)
        w = (cl >= lo) & (cl <= hi)
        stk = (cl * w).sum(0) / np.maximum(w.sum(0), 1)
        stk = np.where(rr <= SH, stk, 0.0)
        stk = stk / stk.sum()
        stacks[b] = stk
        a, x0, y0, sg, bb = gfit(stk[SH - 7:SH + 8, SH - 7:SH + 8], 7)
        fws = np.array([meas[b][i]["fwhm"] for i in ok])
        pix = 3600 * json.loads((st / f"{b}_meta.json").read_text())["pixel_scale_deg"]
        out["bands"][b] = {"n_stars": len(ok), "fwhm_px_median": float(np.median(fws)),
                           "fwhm_px_p16_p84": [float(np.percentile(fws, 16)), float(np.percentile(fws, 84))],
                           "fwhm_arcsec_median": float(np.median(fws) * pix), "fwhm_px_stack": float(2.3548 * sg),
                           "n_outlier_pixels_masked": n_masked, "n_stars_with_masked_pixels": n_star_hit}
        log("psf", b, out["bands"][b])
    np.savez_compressed(cache / "psf_stack.npz", **stacks)
    return out



# ----------------------------------------------------------------------------------------------- stage 3: SED
def trail_model_f106(cache):
    """Straight faint trail crossing the F106 stamp (seen by eye from stamp pixel ~(250, 310) at ~31 deg); fine grid
    in angle 20-42 deg and offset +/-40 px, perpendicular median profile x along-track extent; other bands as controls."""
    yy, xx = np.mgrid[:N, :N].astype(float)

    def prep(b):
        d = load_band(cache, b)
        sky, sig, src = sky_and_sigma(d["data"], d["valid"])
        im = np.where(d["valid"], d["data"] - sky, 0.0)
        x0, y0 = centroid(im, C0, C0)
        return im, sig, ndimage.binary_dilation(src, iterations=3) | ~d["valid"], x0, y0
    im, sig, bad, x0, y0 = prep("f106")
    gal = np.hypot(xx - x0, yy - y0) < 55
    P1 = np.array([250.0, 310.0])
    best = None
    for ang in np.arange(20, 42.01, 0.25):
        t = np.radians(ang)
        for off in np.arange(-40, 40.5, 0.5):
            rho = (xx - P1[0]) * np.sin(t) - (yy - P1[1]) * np.cos(t) - off
            k = (np.abs(rho) < 1.5) & ~bad & ~gal
            if k.sum() < 100:
                continue
            v = np.median(im[k]) / sig * np.sqrt(k.sum()) / 1.25
            if best is None or v > best[0]:
                best = (float(v), float(ang), float(off))
    snr, ang, off = best
    t = np.radians(ang)
    rho = (xx - P1[0]) * np.sin(t) - (yy - P1[1]) * np.cos(t) - off
    along = (xx - x0) * np.cos(t) + (yy - y0) * np.sin(t)
    out = {"best_snr": snr, "angle_deg_array": ang, "offset_px": off,
           "dist_track_to_host_centre_px": float(abs((x0 - P1[0]) * np.sin(t) - (y0 - P1[1]) * np.cos(t) - off)), "bands": {}}
    for b in BANDS:
        im_b, sig_b, bad_b, _, _ = prep(b)
        ext = []
        for a0 in range(-560, 560, 40):
            k = ~bad_b & ~gal & (np.abs(rho) < 1.5) & (along >= a0) & (along < a0 + 40)
            ctl = ~bad_b & ~gal & (np.abs(rho) > 8) & (np.abs(rho) < 20) & (along >= a0) & (along < a0 + 40)
            if k.sum() > 20 and ctl.sum() > 50:
                ext.append((a0, float((np.median(im_b[k]) - np.median(im_b[ctl])) / sig_b * np.sqrt(k.sum()) / 1.25)))
        prof = [float(np.median(im_b[~bad_b & ~gal & (np.abs(rho - r) < 0.5)]) / sig_b) for r in np.arange(-8, 8.5, 1)]
        out["bands"][b] = {"perp_profile_over_sigma": prof, "max_chunk_snr": max(e[1] for e in ext) if ext else None,
                           "n_chunks_snr_gt3": int(sum(e[1] > 3 for e in ext))}
        if b == "f106":
            chunks = ext
    pr = np.array(out["bands"]["f106"]["perp_profile_over_sigma"]) * sig
    rr_ = np.arange(-8, 8.5, 1)
    pr = pr - np.median(pr[np.abs(rr_) >= 6]); pr[np.abs(rr_) > 4] = 0; pr = np.clip(pr, 0, None)
    on = [e for e in chunks if e[1] > 3]
    amin, amax = (min(e[0] for e in on), max(e[0] for e in on) + 40) if on else (0, 0)
    out["f106_track_extent_along_px"] = [amin, amax]
    model = np.interp(rho, rr_, pr, left=0, right=0) * ((along >= amin) & (along <= amax))
    return model, out


def stage_sed(cache, psf):
    rng = np.random.default_rng(20261220)
    fwhm = {b: psf["bands"][b]["fwhm_px_median"] for b in BANDS}
    tgt = max(fwhm.values())
    raw, sig, valid, ujy, metas = {}, {}, {}, {}, {}
    trail, trail_info = trail_model_f106(cache)
    for b in BANDS:
        z = load_band(cache, b)
        sky, sg, _ = sky_and_sigma(z["data"], z["valid"])
        raw[b] = np.where(z["valid"], z["data"] - sky, 0.0)
        if b == "f106":
            raw[b] = raw[b] - trail
        p = z["meta"]["pixel_scale_deg"] * math.pi / 180
        sig[b], valid[b], ujy[b], metas[b] = sg, z["valid"], 1e12 * p * p, z["meta"]
    allvalid = np.logical_and.reduce([valid[b] for b in BANDS])
    for b in BANDS:
        raw[b] = np.where(valid[b], raw[b], ndimage.median_filter(raw[b], size=5))
    pm = {b: gauss_match(raw[b], fwhm[b], tgt) for b in BANDS}
    x0, y0 = centroid(raw["f158"], C0, C0)
    yy, xx = np.mgrid[:N, :N].astype(float)
    rr = np.hypot(xx - x0, yy - y0)
    ph = np.degrees(np.arctan2(yy - y0, xx - x0)) % 360
    m = (rr < 10) * np.clip(raw["f158"], 0, None)
    mxx, myy, mxy = [(m * a).sum() / m.sum() for a in ((xx - x0) ** 2, (yy - y0) ** 2, (xx - x0) * (yy - y0))]
    lam = np.linalg.eigvalsh([[mxx, mxy], [mxy, myy]])
    q_host, pa_host = float(np.sqrt(lam[0] / lam[1])), float(np.degrees(0.5 * np.arctan2(2 * mxy, mxx - myy)))
    det = np.zeros((N, N))
    for b in BANDS:
        mod, _, _ = annulus_model(pm[b], ~allvalid, x0, y0, q_host, pa_host, stat="40")
        s_pm = 1.4826 * np.median(np.abs(pm[b][rr > 200] - np.median(pm[b][rr > 200])))
        det += (pm[b] - mod) / s_pm
    det /= np.sqrt(len(BANDS))
    det_s = ndimage.gaussian_filter(det, 1.0)
    s_det = 1.4826 * np.median(np.abs(det_s[rr > 200] - np.median(det_s[rr > 200])))
    feat = (det_s > 2.5 * s_det) & (rr > 10) & (rr < 50)
    lab, n = ndimage.label(feat)
    sizes = ndimage.sum(feat, lab, index=np.arange(1, n + 1))
    feat = np.isin(lab, 1 + np.where(sizes >= 20)[0])
    others = ndimage.binary_dilation((det_s > 3 * s_det) & (rr >= 50), iterations=3)
    hostmask = ndimage.binary_dilation(feat, iterations=2) | others | ~allvalid
    res, res_alt, hostmod = {}, {}, {}
    for b in BANDS:
        mod, _, _ = annulus_model(pm[b], hostmask, x0, y0, q_host, pa_host, stat="median")
        alt, _, _ = annulus_model(pm[b], hostmask, x0, y0, 1.0, 0.0, stat="40")
        res[b], res_alt[b], hostmod[b] = pm[b] - mod, pm[b] - alt, mod
    stk = sum(res[b] / sig[b] for b in BANDS)
    stk_s = ndimage.gaussian_filter(stk, 1.0)
    stk_noise = 1.4826 * np.median(np.abs(stk_s[rr > 200] - np.median(stk_s[rr > 200])))
    ridges = {}
    for name, (p_lo, p_hi, r_lo, r_hi) in {"upper": (0, 175, 24, 42), "lower": (175, 305, 13, 27)}.items():
        pts = []
        for p in np.arange(p_lo + 2.5, p_hi, 5.0):
            rs = np.arange(r_lo, r_hi, 0.25)
            v = ndimage.map_coordinates(stk_s, [y0 + rs * np.sin(np.radians(p)), x0 + rs * np.cos(np.radians(p))], order=1)
            k = int(np.argmax(v))
            pts.append((float(p), float(rs[k]), float(v[k])))
        ridges[name] = pts

    def arc_mask(name, p_lo, p_hi, hw=3.0):
        pts = [t for t in ridges[name] if p_lo <= t[0] <= p_hi and t[2] > 3 * stk_noise]
        M = np.zeros((N, N), bool)
        for p, r, _ in pts:
            M |= (np.abs(((ph - p) + 180) % 360 - 180) <= 2.5) & (np.abs(rr - r) <= hw)
        return M & allvalid, pts

    def peak_ap(img, p_c, r_c, search=4.0, rad=3.0):
        px, py = x0 + r_c * np.cos(np.radians(p_c)), y0 + r_c * np.sin(np.radians(p_c))
        box = np.hypot(xx - px, yy - py) <= search
        sm = ndimage.gaussian_filter(img, 0.8)
        ky, kx = np.unravel_index(int(np.argmax(np.where(box, sm, -np.inf))), sm.shape)
        return (np.hypot(xx - kx, yy - ky) <= rad) & allvalid, (float(kx), float(ky))

    masks, info = {}, {}
    masks["upper_arc"], info["upper_arc_ridge"] = arc_mask("upper", 0, 175)
    masks["lower_arc"], info["lower_arc_ridge"] = arc_mask("lower", 175, 305)
    stack_red = res["f106"] / sig["f106"] + res["f158"] / sig["f158"]
    up_pk = max([t for t in ridges["upper"] if 30 <= t[0] <= 110], key=lambda t: t[2])
    lo_pk = max([t for t in ridges["lower"] if 200 <= t[0] <= 280], key=lambda t: t[2])
    masks["upper_knot"], info["upper_knot_xy"] = peak_ap(stack_red, up_pk[0], up_pk[1])
    masks["lower_knot"], info["lower_knot_xy"] = peak_ap(stack_red, lo_pk[0], lo_pk[1])
    masks["artefact"], info["artefact_xy"] = peak_ap(res["f062"] / sig["f062"], 312.0, 21.0)
    ax_, ay_ = info["artefact_xy"]
    info["artefact_check"] = {}
    for b in BANDS:
        w_b = load_band(cache, b)["weight"]
        near = np.hypot(xx - ax_, yy - ay_) <= 8
        wn = np.where(near, w_b / np.median(w_b), np.inf)
        jy, jx = np.unravel_index(int(np.argmin(wn)), wn.shape)
        info["artefact_check"][b] = {"min_weight_over_median_within_8px": float(wn[jy, jx]), "dx_px": float(jx - ax_), "dy_px": float(jy - ay_)}
    knots_all = masks["upper_knot"] | masks["lower_knot"] | masks["artefact"]
    masks["upper_arc_noknot"] = masks["upper_arc"] & ~ndimage.binary_dilation(knots_all, iterations=1)
    masks["lower_arc_noknot"] = masks["lower_arc"] & ~ndimage.binary_dilation(knots_all, iterations=1)
    r_up = float(np.median([t[1] for t in info["upper_arc_ridge"]]))
    r_lo = float(np.median([t[1] for t in info["lower_arc_ridge"]]))
    pix = 3600 * metas["f158"]["pixel_scale_deg"]
    masks["host_at_upper_r"] = (np.abs(rr - r_up) <= 3) & ((ph > 185) & (ph < 355)) & ~hostmask
    masks["host_at_lower_r"] = (np.abs(rr - r_lo) <= 3) & ((ph > 10) & (ph < 170)) & ~hostmask
    masks["host_core"] = (rr <= 0.5 / pix) & allvalid
    ori = orientation(metas["f158"])
    ra_c, dec_c = pix_to_radec(metas["f158"], x0, y0)
    info.update({"centre_xy": [x0, y0], "centre_radec": [ra_c, dec_c], "q_host": q_host, "pa_host_array_deg": pa_host,
                 "fwhm_px": fwhm, "matched_to_px": tgt, "r_upper_px": r_up, "r_lower_px": r_lo, "pix_arcsec": pix,
                 "npix": {k: int(v.sum()) for k, v in masks.items()}, "orientation": ori})
    for k in ("upper_knot_xy", "lower_knot_xy", "artefact_xy"):
        kx, ky = info[k]
        dx, dy = kx - x0, ky - y0
        info[k.replace("_xy", "_r_arcsec")] = math.hypot(dx, dy) * pix
        info[k.replace("_xy", "_pa_deg")] = pa_east_of_north(math.degrees(math.atan2(dy, dx)), ori)
    kxu, kyu = info["upper_knot_xy"]; kxl, kyl = info["lower_knot_xy"]
    a_u = math.degrees(math.atan2(kyu - y0, kxu - x0)); a_l = math.degrees(math.atan2(kyl - y0, kxl - x0))
    info["knot_pair_opening_angle_deg"] = abs(((a_u - a_l) + 180) % 360 - 180)
    blank_ok = ~ndimage.binary_dilation(others | (det_s > 2 * s_det), iterations=4) & allvalid & (rr > 70)
    phot = {}
    for k, M in masks.items():
        ys, xs = np.nonzero(M)
        cy, cx = int(np.round(ys.mean())), int(np.round(xs.mean()))
        dy_, dx_ = ys - cy, xs - cx
        offs, tries = [], 0
        while len(offs) < 200 and tries < 20000:
            tries += 1
            oy, ox = rng.integers(60, N - 60, 2)
            Y, X = dy_ + oy, dx_ + ox
            if Y.min() < 0 or X.min() < 0 or Y.max() >= N or X.max() >= N:
                continue
            if blank_ok[Y, X].all():
                offs.append((Y, X))
        if len(offs) < 150:
            raise RuntimeError(f"{k}: only {len(offs)} blank placements")
        phot[k] = {"n_blank": len(offs), "bands": {}}
        is_host = k.startswith("host")
        for b in BANDS:
            img = pm[b] if is_host else res[b]
            f = float(img[M].sum()) * ujy[b]
            bl = np.array([res[b][Y, X].sum() for Y, X in offs]) * ujy[b]
            e_stat = float(1.4826 * np.median(np.abs(bl - np.median(bl))))
            e_sys = 0.0 if is_host else float(abs(res_alt[b][M].sum() - res[b][M].sum()) * ujy[b])
            e = float(math.hypot(e_stat, e_sys))
            phot[k]["bands"][b] = {"flux_ujy": f, "err_stat": e_stat, "err_sys_hostmodel": e_sys, "err": e,
                                   "snr": f / e if e > 0 else None, "ab": float(ab(f)),
                                   "ab_err": float(1.0857 * e / f) if f > 0 else None,
                                   "host_model_flux_in_mask_ujy": float(hostmod[b][M].sum()) * ujy[b]}

    def sedvec(k):
        return (np.array([phot[k]["bands"][b]["flux_ujy"] for b in BANDS]), np.array([phot[k]["bands"][b]["err"] for b in BANDS]))

    def compare(a, b_, floor=0.03):
        fa, ea = sedvec(a); fb, eb = sedvec(b_)
        ea2, eb2 = ea ** 2 + (floor * fa) ** 2, eb ** 2 + (floor * fb) ** 2
        s_ = np.exp(np.linspace(np.log(1e-3), np.log(1e3), 6001))
        c2 = np.array([np.sum((fa - s * fb) ** 2 / (ea2 + s * s * eb2)) for s in s_])
        i = int(np.argmin(c2))
        return {"chi2": float(c2[i]), "dof": len(BANDS) - 1, "p": float(chi2_dist.sf(c2[i], len(BANDS) - 1)), "scale": float(s_[i]),
                "floor_frac": floor}
    pairs = [("upper_arc", "lower_arc"), ("upper_arc_noknot", "lower_arc_noknot"), ("upper_knot", "lower_knot"),
             ("upper_arc", "artefact"), ("lower_arc", "artefact"), ("upper_arc", "host_core"),
             ("upper_arc", "host_at_upper_r"), ("lower_arc", "host_at_lower_r")]
    tests = {f"{a}__vs__{b_}": compare(a, b_) for a, b_ in pairs}
    # how much of the subtracted F106 trail model falls in each photometry mask (raw pixels, before PSF matching)
    t_ = math.radians(trail_info["angle_deg_array"])
    trail_info["model_flux_in_masks_ujy"] = {k: float(trail[masks[k]].sum() * ujy["f106"]) for k in
                                             ("upper_arc", "lower_arc", "upper_knot", "lower_knot", "artefact")}
    trail_info["f106_flux_in_masks_ujy"] = {k: phot[k]["bands"]["f106"]["flux_ujy"] for k in trail_info["model_flux_in_masks_ujy"]}
    trail_info["track_distance_px"] = {k: float(abs((info[f"{k}_xy"][0] - 250.0) * math.sin(t_) - (info[f"{k}_xy"][1] - 310.0) * math.cos(t_)
                                                    - trail_info["offset_px"])) for k in ("upper_knot", "lower_knot", "artefact")}
    sed = {"info": info, "phot": phot, "tests": tests, "stk_noise": float(stk_noise), "trail_f106": trail_info,
           "ridges": ridges}
    arrays = {"res": res, "pm": pm, "host": hostmod, "sig": sig, "ujy": ujy, "allvalid": allvalid, "hostmask": hostmask,
              "feat": feat, "stk_s": stk_s, "masks": masks, "raw": raw, "others": others}
    return sed, arrays


# ----------------------------------------------------------------------------------------------- stage 4: lines
def load_throughputs(cache):
    p = cache / "roman_effarea_sca01.ecsv"
    if not p.exists():
        download(EFFAREA_URL, p)
    rows = [ln for ln in p.read_text().splitlines() if ln.strip() and not ln.startswith("#")]
    hdr = [h.strip() for h in rows[0].split(",")]
    a = np.array([[float(x) for x in ln.split(",")] for ln in rows[1:]])
    w = a[:, 0]
    T = {b: a[:, hdr.index(b.upper())] for b in BANDS}
    info = {}
    for b in BANDS:
        t = T[b]
        m = t > 0.5 * t.max()
        info[b] = {"half_power_um": [float(w[m].min()), float(w[m].max())],
                   "pivot_um": float(np.sqrt(np.trapezoid(t * w, w) / np.trapezoid(t / w, w)))}
    return w, T, info


# Host-redshift star-forming (HII) ring test. Template grid set before any fit (2026-12-20 pre-registration of this test):
# continuum f_nu ~ lambda^alpha (-3..3) with an optional 4000 A step, plus one free amplitude on a fixed-ratio line list.
# Case-B recombination, T = 1e4 K, n_e = 100 cm^-3 (Hummer & Storey 1987; Osterbrock & Ferland 2006), relative to H-beta;
# typical HII-region metal-line ratios (Kennicutt 1992; Kewley & Dopita 2002; Izotov et al. 2014; Vilchez & Esteban 1996).
HII_RECOMB = [(4101.7, 0.259), (4340.5, 0.468), (4861.3, 1.0), (6562.8, 2.86), (9545.9, 0.037), (10049.4, 0.055),
              (10938.1, 0.090), (12818.1, 0.162), (5875.6, 0.11)]
HII_HEI10830 = (0.15, 0.30, 0.60)
HII_SIII9069 = (0.1, 0.3, 0.6)
HII_CLASSES = {"lowZ": {"OII": 2.5, "OIII": 4.0, "NII_Ha": 0.05, "SII_Ha": 0.12},
               "solar": {"OII": 2.5, "OIII": 1.0, "NII_Ha": 0.35, "SII_Ha": 0.25},
               "highZ": {"OII": 1.0, "OIII": 0.3, "NII_Ha": 0.50, "SII_Ha": 0.30}}
HII_AV = (0.0, 0.5, 1.0, 2.0)
HII_Z_HOST = np.round(np.arange(0.43, 0.5901, 0.01), 2)
HII_Z_BG = np.round(np.arange(0.65, 3.0001, 0.01), 2)
HII_DCHI2_BAR = 9.0  # pre-set: joint-arc delta chi2 above which a host-z ring is disfavoured


def ccm(lam_um, rv=3.1):
    """Cardelli, Clayton & Mathis (1989) A_lambda / A_V, IR and optical branches."""
    x = 1.0 / lam_um
    if x < 1.1:
        a, b = 0.574 * x ** 1.61, -0.527 * x ** 1.61
    else:
        y = x - 1.82
        a = 1 + 0.17699 * y - 0.50447 * y ** 2 - 0.02427 * y ** 3 + 0.72085 * y ** 4 + 0.01979 * y ** 5 - 0.77530 * y ** 6 + 0.32999 * y ** 7
        b = 1.41338 * y + 2.28305 * y ** 2 + 1.07233 * y ** 3 - 5.38434 * y ** 4 - 0.62251 * y ** 5 + 5.30260 * y ** 6 - 2.09002 * y ** 7
    return a + b / rv


def stage_hii(cache, sed):
    """Fit each SED with the same continuum + fixed-ratio HII line template at host redshifts (0.43-0.59) and at background
    redshifts (0.65-3.00). delta chi2 = chi2_min(host z) - chi2_min(background z); positive favours a background source.
    Verdict rules (set before the first run): PASS if the control (a blue spot then taken for a host object) prefers host z,
    the synthetic false-background rate is <= 5%, the joint-arc delta chi2 > 9 and each arc alone > 4; FAIL if the control
    and calibration pass and the joint delta chi2 <= 0; otherwise INCONCLUSIVE. The blue spot was later found to be a
    detector artefact, so there is no valid control: the verdict is INCONCLUSIVE whatever the other numbers are."""
    w, T, _ = load_throughputs(cache)
    grid = np.linspace(0.40, 2.60, 22001)
    wt = {b: np.interp(grid, w, T[b], left=0, right=0) / grid for b in BANDS}
    norm = {b: np.trapezoid(wt[b], grid) for b in BANDS}

    def band_avg(fnu):
        return np.array([np.trapezoid(fnu * wt[b], grid) / norm[b] for b in BANDS])

    def line_band(lam_um):
        return np.array([lam_um * np.interp(lam_um, w, T[b], left=0, right=0) / norm[b] for b in BANDS])
    alpha = np.round(np.arange(-3.0, 3.0001, 0.1), 2)
    dstep = (1.0, 1.3, 1.7, 2.5)
    z_all = np.concatenate([HII_Z_HOST, HII_Z_BG])
    floor = 0.03

    def line_list(cls, s3, he, av):
        c = HII_CLASSES[cls]
        L = list(HII_RECOMB) + [(10830.3, he), (9068.6, s3), (9530.6, 2.47 * s3), (3727.4, c["OII"]), (5006.8, c["OIII"]),
                                (4958.9, c["OIII"] / 2.98), (6583.5, c["NII_Ha"] * 2.86), (6548.1, c["NII_Ha"] * 2.86 / 3.05),
                                (6716.4, 0.58 * c["SII_Ha"] * 2.86), (6730.8, 0.42 * c["SII_Ha"] * 2.86)]
        return [(lam, r * 10 ** (-0.4 * av * ccm(lam / 1e4))) for lam, r in L]
    templates = [(cls, s3, he, av) for cls in HII_CLASSES for s3 in HII_SIII9069 for he in HII_HEI10830 for av in HII_AV]
    lines = [line_list(*t) for t in templates]
    CL = {}
    for z in z_all:
        C = [band_avg(np.where(grid < 0.4 * (1 + z), grid ** a / D, grid ** a)) for D in dstep for a in alpha]
        L = [sum(r * line_band(lam * (1 + z) / 1e4) for lam, r in ll) for ll in lines]
        CL[float(z)] = (np.array(C), np.array(L))
    cpars = [(D, float(a)) for D in dstep for a in alpha]

    def fit_z(f, e, z):  # two-column non-negative least squares over every (continuum, template) pair
        C, L = CL[float(z)]
        a, l_, y = C / e, L / e, f / e
        aa, ll, al = (a * a).sum(1), (l_ * l_).sum(1), a @ l_.T
        ay, ly, yy = a @ y, l_ @ y, float(y @ y)
        det = aa[:, None] * ll[None, :] - al ** 2
        with np.errstate(divide="ignore", invalid="ignore"):
            c1 = (ay[:, None] * ll[None, :] - al * ly[None, :]) / det
            c2 = (aa[:, None] * ly[None, :] - al * ay[:, None]) / det
        chi_i = np.where((c1 >= 0) & (c2 >= 0) & (det > 1e-12 * aa[:, None] * ll[None, :]), yy - c1 * ay[:, None] - c2 * ly[None, :], np.inf)
        f1, f2 = np.maximum(ay, 0) / aa, np.maximum(ly, 0) / ll
        cand = np.stack([chi_i, np.broadcast_to((yy - f1 * ay)[:, None], chi_i.shape), np.broadcast_to((yy - f2 * ly)[None, :], chi_i.shape)])
        k = int(np.argmin(cand))
        which, i, j = np.unravel_index(k, cand.shape)
        cc = (float(c1[i, j]), float(c2[i, j])) if which == 0 else ((float(f1[i]), 0.0) if which == 1 else (0.0, float(f2[j])))
        return float(cand[which, i, j]), (int(i), int(j), cc)

    def errs(f, e):
        return np.sqrt(e ** 2 + (floor * np.abs(f)) ** 2)

    def scan(f, e):
        e2 = errs(f, e)
        o = [fit_z(f, e2, z) for z in z_all]
        return np.array([x[0] for x in o]), [x[1] for x in o], e2

    def halpha_ew(z, best):
        i, j, (c1, c2) = best
        D, a = cpars[i]
        av = templates[j][3]
        lam = 0.65628 * (1 + z)
        fc = c1 * lam ** a
        return float(c2 * 2.86 * 10 ** (-0.4 * av * ccm(0.65628)) / (fc / lam ** 2) / (1 + z) * 1e4) if fc > 0 else None

    def fv(k):
        return (np.array([sed["phot"][k]["bands"][b]["flux_ujy"] for b in BANDS]), np.array([sed["phot"][k]["bands"][b]["err"] for b in BANDS]))
    nh = len(HII_Z_HOST)
    feats = ("upper_arc", "lower_arc", "upper_knot", "lower_knot", "upper_arc_noknot", "lower_arc_noknot", "artefact",
             "host_at_upper_r", "host_at_lower_r")
    out = {"z_host_grid": [float(HII_Z_HOST[0]), float(HII_Z_HOST[-1]), 0.01], "z_bg_grid": [float(HII_Z_BG[0]), float(HII_Z_BG[-1]), 0.01],
           "n_line_templates": len(templates), "n_continua": len(cpars), "error_floor_frac": floor, "dchi2_bar": HII_DCHI2_BAR,
           "features": {}}
    scans = {}
    for k in feats:
        f, e = fv(k)
        chi, bests, _ = scan(f, e)
        scans[k] = chi
        ih, ib = int(np.argmin(chi[:nh])), nh + int(np.argmin(chi[nh:]))
        out["features"][k] = {"chi2_host_min": float(chi[ih]), "z_host_best": float(z_all[ih]), "chi2_bg_min": float(chi[ib]),
                              "z_bg_best": float(z_all[ib]), "delta_chi2_host_minus_bg": float(chi[ih] - chi[ib]),
                              "halpha_ew_rest_A_host_best": halpha_ew(z_all[ih], bests[ih]), "halpha_ew_rest_A_bg_best": halpha_ew(z_all[ib], bests[ib]),
                              "template_host_best": dict(zip(("class", "SIII9069_Hb", "HeI10830_Hb", "A_V_lines"), templates[bests[ih][1]]))}
    cj = scans["upper_arc"] + scans["lower_arc"]
    ih, ib = int(np.argmin(cj[:nh])), nh + int(np.argmin(cj[nh:]))
    out["joint_arcs"] = {"chi2_host_min": float(cj[ih]), "z_host_best": float(z_all[ih]), "chi2_bg_min": float(cj[ib]), "z_bg_best": float(z_all[ib]),
                         "delta_chi2_host_minus_bg": float(cj[ih] - cj[ib]), "n_data": 2 * len(BANDS)}
    out["joint_dchi2_at_fixed_host_z"] = {f"{z:.2f}": float(cj[i] - cj[nh:].min()) for i, z in enumerate(HII_Z_HOST)}
    ok = [float(z) for i, z in enumerate(HII_Z_HOST) if cj[i] - cj[nh:].min() <= HII_DCHI2_BAR]
    out["host_z_allowed_dchi2_le_bar"] = ok
    out["host_z_disfavoured_dchi2_gt_bar"] = [float(z) for z in HII_Z_HOST if float(z) not in ok]
    out["host_z_note"] = "fixed-host-z rows were added after the pre-set verdict (post hoc); the verdict uses the free host-z minimum"
    place = {}
    for z in (0.43, 0.51, 0.59):
        row = {}
        for nm, lam in {"Halpha+[NII]": 6563, "[SIII]9069": 9069, "[SIII]9532": 9531, "HeI10830": 10830, "Pa-gamma": 10938, "Pa-beta": 12818,
                        "[OIII]5007": 5007, "[OII]3727": 3727}.items():
            v = line_band(lam * (1 + z) / 1e4)
            row[nm] = BANDS[int(np.argmax(v))] if v.max() > 0 else None
        place[f"{z:.2f}"] = row
    out["line_band_at_host_z"] = place
    rng = np.random.default_rng(20261221)
    fu, eu = fv("upper_arc")
    fl, el = fv("lower_arc")
    i158 = BANDS.index("f158")

    def synth(zrange, n):
        rows = []
        for _ in range(n):
            z = round(float(rng.uniform(*zrange)), 3)
            a = float(rng.uniform(-1.5, 1.0))
            D = float(rng.choice([1.0, 1.3]))
            j = int(rng.integers(len(templates)))
            ew = float(rng.uniform(20, 300))
            Cv = band_avg(np.where(grid < 0.4 * (1 + z), grid ** a / D, grid ** a))
            Lv = sum(r * line_band(lam * (1 + z) / 1e4) for lam, r in lines[j])
            lam_ha = 0.65628 * (1 + z)
            F_ha = ew / 1e4 * (1 + z) * (lam_ha ** a / lam_ha ** 2)
            c2 = F_ha / (2.86 * 10 ** (-0.4 * templates[j][3] * ccm(0.65628)))
            sv0 = Cv + c2 * Lv
            chis = []
            for fo, eo in ((fu, eu), (fl, el)):
                d = sv0 * fo[i158] / sv0[i158] + rng.normal(0, 1, len(BANDS)) * errs(fo, eo)
                chis.append(scan(d, eo)[0])
            cjs = chis[0] + chis[1]
            rows.append((float(cjs[:nh].min() - cjs[nh:].min()), float(chis[0][:nh].min() - chis[0][nh:].min()),
                         float(chis[1][:nh].min() - chis[1][nh:].min())))
        return np.array(rows)

    def stats(r):
        pas = (r[:, 0] > HII_DCHI2_BAR) & (r[:, 1] > 4) & (r[:, 2] > 4)
        return {"n": len(r), "frac_dchi2_joint_gt_bar": float((r[:, 0] > HII_DCHI2_BAR).mean()), "frac_pass_rule": float(pas.mean()),
                "dchi2_joint_p05_p50_p95": [float(np.percentile(r[:, 0], q)) for q in (5, 50, 95)]}
    out["calibration"] = {"synthetic_host_z_0.44_0.59": stats(synth((0.44, 0.59), 300)), "synthetic_bg_z_1.0_1.5": stats(synth((1.0, 1.5), 300)),
                          "note": "synthetic SEDs from the same template family: tests noise and degeneracy, not template mismatch"}
    d_ctrl = out["features"]["artefact"]["delta_chi2_host_minus_bg"]
    d_j = out["joint_arcs"]["delta_chi2_host_minus_bg"]
    d_u = out["features"]["upper_arc"]["delta_chi2_host_minus_bg"]
    d_l = out["features"]["lower_arc"]["delta_chi2_host_minus_bg"]
    fbr = out["calibration"]["synthetic_host_z_0.44_0.59"]["frac_dchi2_joint_gt_bar"]
    ctrl_ok, cal_ok = d_ctrl < 0, fbr <= 0.05
    control_valid = False  # the control feature is a detector artefact (sed info "artefact_check")
    v = ("INCONCLUSIVE" if not control_valid else
         "PASS" if ctrl_ok and cal_ok and d_j > HII_DCHI2_BAR and d_u > 4 and d_l > 4 else
         "FAIL" if ctrl_ok and cal_ok and d_j <= 0 else "INCONCLUSIVE")
    out["verdict"] = {"verdict": v, "control_valid": control_valid, "delta_chi2_artefact_former_control": d_ctrl,
                      "false_background_rate": fbr, "calibration_ok": bool(cal_ok), "delta_chi2_joint": d_j,
                      "delta_chi2_upper": d_u, "delta_chi2_lower": d_l}
    log("hii", out["verdict"], "allowed host z", ok)
    return out

# ----------------------------------------------------------------------------------------------- stage 5: host light
HOST_H = 80  # host-fit cutout half size (px): 161 x 161
HOST_OS = 3  # Sersic oversampling


def _sersic_bn(n):
    from scipy import special
    return special.gammaincinv(2 * n, 0.5)


def _sersic_img(shape, I, re, n, q, pa, xc, yc):
    Yc, Xc = np.indices(shape, dtype=float)
    g = (np.arange(HOST_OS) - (HOST_OS - 1) / 2) / HOST_OS
    out = np.zeros(shape)
    ca, sa = math.cos(pa), math.sin(pa)
    bn = _sersic_bn(n)
    for dy in g:
        for dx in g:
            u = (Xc + dx - xc) * ca + (Yc + dy - yc) * sa
            v = -(Xc + dx - xc) * sa + (Yc + dy - yc) * ca
            out += np.exp(-bn * ((np.sqrt(q * u * u + v * v / q) / re) ** (1 / n) - 1))
    return I * out / HOST_OS ** 2


def host_fit_band(args):
    """Sersic (k=1) and Sersic + exponential (k=2, same centre) host models on one native-resolution band, convolved with
    that band's stacked PSF. Fit region: the 161 px cutout minus a mask that starts as the whole arc annulus (12-46 px)
    and is then rebuilt 4 times from the residual (> 2.5 sigma after 1.2 px smoothing, outside 10 px). soft-L1 loss."""
    b, c, var, P, cx, cy = args
    sig = np.sqrt(var)
    Yc, Xc = np.indices(c.shape)
    R = np.hypot(Xc - cx, Yc - cy)
    s0 = float(np.sqrt(np.median(var[R > 60])))

    def model(t, k):
        m = _sersic_img(c.shape, math.exp(t[0]), math.exp(t[1]), t[2], t[3], t[4], t[5], t[6])
        if k == 2:
            m = m + _sersic_img(c.shape, math.exp(t[7]), math.exp(t[8]), 1.0, t[9], t[10], t[5], t[6])
        return fftconvolve(m, P, mode="same") + t[-1]
    res = {}
    for k in (1, 2):
        lo = [-20, -1, 0.3, 0.3, -10, cx - 4, cy - 4] + ([-20, 0, 0.3, -10] if k == 2 else []) + [-1]
        hi = [9, 6, 9, 1, 10, cx + 4, cy + 4] + ([9, 6, 1, 10] if k == 2 else []) + [1]
        t0 = ([math.log(0.05), math.log(15), 2.5, 0.95, 0.0, cx, cy, 0.0] if k == 1 else
              [math.log(0.3), math.log(6), 2.0, 0.9, 0.1, cx, cy, math.log(0.03), math.log(20), 0.95, 0.0, 0.0])
        m = (R > 12) & (R < 46)
        for _ in range(4):
            f = lambda t: ((c - model(t, k)) / sig)[~m]  # noqa: E731
            o = optimize.least_squares(f, np.clip(t0, np.array(lo) + 1e-6, np.array(hi) - 1e-6), bounds=(lo, hi),
                                       x_scale="jac", max_nfev=120, loss="soft_l1")
            x = o.x
            rr = c - model(x, k)
            sm = ndimage.gaussian_filter(rr, 1.2)
            ss = 1.4826 * np.median(np.abs(sm[R > 50] - np.median(sm[R > 50])))
            m = ndimage.binary_dilation((sm > 2.5 * ss * sig / s0) & (R > 10), iterations=2)
            t0 = x
        mod = model(x, k) - x[-1]
        chi = ((c - model(x, k)) / sig) ** 2
        p = {"I": math.exp(x[0]), "re_px": math.exp(x[1]), "n": float(x[2]), "q": float(x[3]), "pa_rad_array": float(x[4]),
             "xc": float(x[5]), "yc": float(x[6]), "sky": float(x[-1])}
        if k == 2:
            p.update({"I_exp": math.exp(x[7]), "re_exp_px": math.exp(x[8]), "q_exp": float(x[9]), "pa_exp_rad_array": float(x[10])})
            e_ = _sersic_img(c.shape, math.exp(x[7]), math.exp(x[8]), 1.0, x[9], x[10], x[5], x[6]).sum()
            p["exp_light_fraction"] = float(e_ / (mod.sum()))
        at_b = [i for i in range(len(x)) if abs(x[i] - lo[i]) < 1e-4 * (1 + abs(lo[i])) or abs(x[i] - hi[i]) < 1e-4 * (1 + abs(hi[i]))]
        res[k] = {"params": p, "n_params": len(x), "param_index_at_bounds": at_b, "model_flux_ujy": float(mod.sum()),
                  "model_ab": float(ab(mod.sum())), "chi2_per_px_r_lt_10": float(chi[R < 10].mean()),
                  "chi2_per_px_10_46_unmasked": float(chi[(R > 10) & (R < 46) & ~m].mean()),
                  "n_masked_px": int(m.sum()), "resid": rr - x[-1], "mask": m}
    return b, res


def stage_host(cache, sed, arrays, workers):
    """Parametric host-light model per band (Sersic, and Sersic + exponential) on the native images of the bands used
    for the lens tests (F087, F106, F129, F158), each with its own stacked PSF. The Sersic + exponential residuals are
    the 'Sersic-subtracted' images used by the opposite-point test and the pixel-grid lens models. Noise: the L3 error
    array scaled so that its median far from the galaxy equals the blank-sky pixel scatter."""
    x0, y0 = sed["info"]["centre_xy"]
    ix, iy = int(round(x0)), int(round(y0))
    H = HOST_H
    sl = (slice(iy - H, iy + H + 1), slice(ix - H, ix + H + 1))
    cx, cy = x0 - (ix - H), y0 - (iy - H)
    stacks = np.load(cache / "psf_stack.npz")
    jobs, noise = [], {}
    for b in WB:
        z = load_band(cache, b)
        c = arrays["raw"][b][sl] * arrays["ujy"][b]
        e = z["err"] * arrays["ujy"][b]
        yy, xx = np.mgrid[:N, :N]
        far = (np.hypot(xx - x0, yy - y0) > 200) & arrays["allvalid"] & ~arrays["others"]
        scale = arrays["sig"][b] * arrays["ujy"][b] / float(np.median(e[far]))
        var = (np.where(arrays["allvalid"], e, np.median(e[far])) * scale)[sl] ** 2
        noise[b] = {"blank_sigma_ujy": float(arrays["sig"][b] * arrays["ujy"][b]), "err_scale_to_blank": float(scale)}
        jobs.append((b, c, var, stacks[b], cx, cy))
    out = {"cutout_half_px": H, "oversampling": HOST_OS, "centre_light_crop_xy": [cx, cy], "crop_origin_xy": [ix - H, iy - H],
           "noise": noise, "bands": {}}
    arr = {"resid2": {}, "resid1": {}, "var": {}, "mask2": {}}
    t0 = time.time()
    with cf.ProcessPoolExecutor(max_workers=workers) as ex:
        for b, res in ex.map(host_fit_band, jobs):
            for k in (1, 2):
                arr[f"resid{k}"][b] = res[k].pop("resid")
                m_ = res[k].pop("mask")
                if k == 2:
                    arr["mask2"][b] = m_
            out["bands"][b] = {"sersic": res[1], "sersic_plus_exp": res[2]}
            log("host", b, "n", round(res[1]["params"]["n"], 2), "AB", round(res[2]["model_ab"], 3), f"{time.time() - t0:.0f}s")
    for j in jobs:
        arr["var"][j[0]] = j[2]
    pix = sed["info"]["pix_arcsec"]
    s158 = out["bands"]["f158"]
    out["summary"] = {
        "sersic_n_by_band": {b: out["bands"][b]["sersic"]["params"]["n"] for b in WB},
        "sersic_re_arcsec_by_band": {b: out["bands"][b]["sersic"]["params"]["re_px"] * pix for b in WB},
        "sersic_q_by_band": {b: out["bands"][b]["sersic"]["params"]["q"] for b in WB},
        "exp_light_fraction_by_band": {b: out["bands"][b]["sersic_plus_exp"]["params"]["exp_light_fraction"] for b in WB},
        "f158_total_ab_sersic_plus_exp": s158["sersic_plus_exp"]["model_ab"],
        "centre_offset_from_light_centroid_arcsec": {b: math.hypot(out["bands"][b]["sersic_plus_exp"]["params"]["xc"] - cx,
                                                                   out["bands"][b]["sersic_plus_exp"]["params"]["yc"] - cy) * pix for b in WB}}
    return out, arr


# ----------------------------------------------------------------------------------------------- stage 6: opposite points
FOLD_PA = np.arange(0, 360, 5)  # position angles (deg East of North) of the radial cuts
FOLD_R = np.arange(11, 42, 0.25)  # radii sampled (px)
FOLD_UPPER = [float(p) for p in FOLD_PA if p >= 270 or p <= 70]  # one side of the ring: the bright NW arc (PA 270-70)
FOLD_SB_MIN = 4.0  # both points must have peak surface brightness > 4 sigma
FOLD_SHIFTS = list(range(120, 245, 10))


def fold_test(W, cx, cy, ori, pix):
    """Opposite-point test for a round isothermal lens centred on (cx, cy): every point of the ring at radius r(phi) has
    its partner at phi + 180 deg with r(phi) + r(phi + 180) = 2 theta_E and the same surface brightness. W is smoothed
    by a 0.7 px Gaussian; at each PA (5 deg steps) the radial profile (mean of cuts at PA - 2, PA, PA + 2 deg) gives the
    ridge radius (centroid of profile - 0.4 x peak within 10 samples of the peak) and the peak surface brightness in units
    of the blank-sky scatter of W. Selection (fixed before this run): PA 270-70 deg on one side, both points > 4 sigma.
    The same statistics are given for shifts of 120-240 deg in place of 180."""
    from scipy.stats import spearmanr
    Y, X = np.indices(W.shape)
    R = np.hypot(X - cx, Y - cy)
    s = float(1.4826 * np.median(np.abs(W[R > 60] - np.median(W[R > 60]))))
    G = ndimage.gaussian_filter(W, 0.7)
    ex = 1.0 if ori["east_along_plus_x"] else -1.0
    ny = 1.0 if ori["north_along_plus_y"] else -1.0
    rad, sb = [], []
    for p in FOLD_PA:
        prof = np.mean([ndimage.map_coordinates(G, [cy + ny * FOLD_R * np.cos(np.radians(p + d)), cx + ex * FOLD_R * np.sin(np.radians(p + d))], order=1)
                        for d in (-2, 0, 2)], 0)
        j = int(prof.argmax())
        lo, hi = max(0, j - 10), j + 11
        w = np.clip(prof[lo:hi] - 0.4 * prof[j], 0, None)
        rad.append(float((w * FOLD_R[lo:hi]).sum() / w.sum() * pix))
        sb.append(float(prof[j] / s))
    rad, sb = np.array(rad), np.array(sb)
    iu = np.array([int(np.where(FOLD_PA == p)[0][0]) for p in FOLD_UPPER])
    shifts = {}
    for D in FOLD_SHIFTS:
        j = (iu + D // 5) % len(FOLD_PA)
        g = (sb[iu] > FOLD_SB_MIN) & (sb[j] > FOLD_SB_MIN)
        su = rad[iu][g] + rad[j][g]
        dex = np.log10(np.clip(sb[iu][g], 1, None) / np.clip(sb[j][g], 1, None))
        shifts[str(D)] = {"n": int(g.sum()), "sum_median_arcsec": float(np.median(su)), "sum_std_arcsec": float(su.std()),
                          "sum_mad_arcsec": float(1.4826 * np.median(np.abs(su - np.median(su)))),
                          "sb_spearman": float(spearmanr(sb[iu][g], sb[j][g])[0]), "sb_rms_dex": float(dex.std())}
    j = (iu + 36) % len(FOLD_PA)
    g = (sb[iu] > FOLD_SB_MIN) & (sb[j] > FOLD_SB_MIN)
    used = [float(FOLD_PA[i]) for i in iu[g]]
    s180 = shifts["180"]
    sbs = np.r_[sb[iu][g], sb[j][g]]
    return {"pa_deg": FOLD_PA.tolist(), "r_arcsec": rad.tolist(), "sb_sigma": sb.tolist(), "sigma_W": s,
            "selection": "PA 270-70 deg East of North (5 deg steps) paired with PA + 180; both points > 4 sigma",
            "pa_used_deg": used, "n_used": len(used), "pa_used_span_deg": (used[-1] - used[0]) % 360 if used else None,
            "r_range_selected_side_arcsec": [float(rad[iu][g].min()), float(rad[iu][g].max())],
            "r_range_opposite_side_arcsec": [float(rad[j][g].min()), float(rad[j][g].max())],
            "sb_range_sigma": [float(sbs.min()), float(sbs.max())], "theta_E_arcsec": s180["sum_median_arcsec"] / 2,
            "at_180": s180, "by_shift_deg": shifts}


def stage_fold(sed, arrays, host, harr):
    ori, pix = sed["info"]["orientation"], sed["info"]["pix_arcsec"]
    cx, cy = host["centre_light_crop_xy"]
    W = {b: ndimage.gaussian_filter(harr["resid2"][b], 0.8) for b in WB}
    out = {"centre": "F158 light centroid", "smoothing_note": "each band's Sersic + exponential residual smoothed by 0.8 px, then summed",
           "sum_4band_sersic": fold_test(sum(W.values()), cx, cy, ori, pix),
           "f158_sersic": fold_test(W["f158"], cx, cy, ori, pix), "f106_sersic": fold_test(W["f106"], cx, cy, ori, pix)}
    # the annulus-median host model of the photometry stage (PSF-matched bands), same test
    x0, y0 = sed["info"]["centre_xy"]
    ix, iy = int(round(x0)), int(round(y0))
    H = HOST_H
    sl = (slice(iy - H, iy + H + 1), slice(ix - H, ix + H + 1))
    Wa = sum(arrays["res"][b][sl] * arrays["ujy"][b] for b in WB)
    out["sum_4band_annulus_median_host"] = fold_test(Wa, cx, cy, ori, pix)
    log("fold", {k: (v["n_used"], round(v["theta_E_arcsec"], 3), round(v["at_180"]["sum_std_arcsec"], 3), round(v["at_180"]["sb_spearman"], 2),
                     round(v["at_180"]["sb_rms_dex"], 3)) for k, v in out.items() if isinstance(v, dict) and "at_180" in v})
    return out


# ----------------------------------------------------------------------------------------------- stage 7: pixel-grid lens
INV_N = 100  # crop (px), centred on the host light pixel
INV_SS = 2  # image-plane supersampling for ray shooting
INV_NS = 44  # source grid (NS x NS)
INV_SSZ = 0.9  # source pixel (image px) for the lens fits
INV_FC = 2.0  # noise variance inflation for pixel-correlated noise in the evidence
INV_LAMBDAS = np.exp(np.linspace(np.log(3), np.log(3e5), 9))  # gradient-regularisation strengths searched (max evidence)
INV_SIEC_STARTS = [(2.0, 2.0), (-2.0, 2.0), (0.0, -3.0)]  # extra free-centre starts (px) on the data: does the centre converge?
INV_MAXFEV = {"SIS0": 25, "SIE0": 150, "SIEc": 250}  # Nelder-Mead evaluation limits
INV_FREE_TH = [0, 4]  # theta_E (px) of the nearly lens-free fits (theta_E <= 0.22"), source grid scaled to cover the fit annulus
INV_BANDS_SINGLE = ("f158", "f106")  # single bands also fitted (own PSF), for the lens vs lens-free comparison


def sie_ray(x, y, b, q, phi, g1, g2):
    """Source-plane position for an SIE (Kormann et al. 1994 form, theta_E = b) + external shear."""
    ca, sa = np.cos(phi), np.sin(phi)
    u, v = x * ca + y * sa, -x * sa + y * ca
    if q > 0.999:
        r = np.hypot(u, v) + 1e-9
        au, av = b * u / r, b * v / r
    else:
        f = np.sqrt(1 - q * q)
        psi = np.sqrt(q * q * u * u + v * v) + 1e-9
        au = b * np.sqrt(q) / f * np.arctan(f * u / psi)
        av = b * np.sqrt(q) / f * np.arctanh(np.clip(f * v / psi, -0.999999, 0.999999))
    return x - (au * ca - av * sa) - (g1 * x + g2 * y), y - (au * sa + av * ca) - (g2 * x - g1 * y)


class PixInv:
    """Linear pixel-grid source inversion (Warren & Dye 2003; Suyu et al. 2006 evidence): source on an NS x NS grid,
    bilinear ray-shooting from a 2x supersampled image plane, PSF by FFT, gradient regularisation, the regularisation
    strength chosen by maximum Bayesian evidence over 9 values. Fit region: 12-46 px from the host light."""

    def __init__(self, W, V, P, cx, cy):
        n = INV_N
        self.W, self.V, self.cx, self.cy = W, V, cx, cy
        Y, X = np.indices((n, n))
        self.R = np.hypot(X - cx, Y - cy)
        self.FIT = (self.R >= R_IN) & (self.R <= R_OUT)
        g = (np.arange(n * INV_SS) + 0.5) / INV_SS - 0.5
        self.XX, self.YY = np.meshgrid(g, g)
        pad = np.zeros((n + 2 * SH, n + 2 * SH))
        pad[:P.shape[0], :P.shape[1]] = P
        self.PF = np.fft.rfft2(np.roll(pad, (-(P.shape[0] // 2), -(P.shape[1] // 2)), (0, 1)))
        ns = INV_NS
        d1 = np.diff(np.eye(ns), n=1, axis=0)
        H1 = d1.T @ d1
        self.HH = np.kron(H1, np.eye(ns)) + np.kron(np.eye(ns), H1) + 1e-3 * np.eye(ns * ns)

    def build(self, p, ssz):
        n, ns, S = INV_N, INV_NS, INV_SS
        b, q, phi, g1, g2, xc, yc = p
        bx, by = sie_ray(self.XX - xc - self.cx, self.YY - yc - self.cy, b, q, phi, g1, g2)
        rr = np.hypot(self.XX - self.cx, self.YY - self.cy)
        use = (rr < 50) & (rr > 6)
        s, t = (bx / ssz + ns / 2 - 0.5).ravel(), (by / ssz + ns / 2 - 0.5).ravel()
        ok = use.ravel() & (s > 0) & (s < ns - 1.001) & (t > 0) & (t < ns - 1.001)
        idx = np.nonzero(ok)[0]
        i, j = s[ok].astype(int), t[ok].astype(int)
        fx, fy = s[ok] - i, t[ok] - j
        pix = (idx // (n * S)) // S * n + (idx % (n * S)) // S
        L = np.zeros((n * n, ns * ns), "f4")
        for di, dj, w in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
            np.add.at(L, (pix, (j + dj) * ns + i + di), w / S ** 2)
        act = np.nonzero(L.sum(0) > 0)[0]
        npad = n + 2 * SH
        M = np.zeros((len(act), npad, npad), "f4")
        M[:, :n, :n] = L[:, act].T.reshape(len(act), n, n)
        C = np.fft.irfft2(np.fft.rfft2(M) * self.PF, s=(npad, npad))[:, :n, :n]
        return C[:, self.FIT], act, C

    def solve(self, p, W, sig, ssz=INV_SSZ, full=False):
        Mf, act, C = self.build(p, ssz)
        from scipy import linalg
        w = 1 / sig[self.FIT]
        A = (Mf * w).astype("f8")
        d = W[self.FIT] * w
        F, D = A @ A.T, A @ d
        H = self.HH[np.ix_(act, act)]
        ldH = 2 * np.log(np.diag(linalg.cholesky(H, lower=True))).sum()
        best = None
        for lam in INV_LAMBDAS:
            try:
                c = linalg.cho_factor(F + lam * H, lower=True)
            except linalg.LinAlgError:
                continue
            s = linalg.cho_solve(c, D)
            chi = float(((d - s @ A) ** 2).sum())
            E = -0.5 * (chi + lam * s @ H @ s) - np.log(np.diag(c[0])).sum() + 0.5 * len(act) * np.log(lam) + 0.5 * ldH
            if best is None or E > best[0]:
                best = (float(E), float(lam), chi, s)
        if best is None:
            raise RuntimeError("pixel inversion: no regularisation strength gave a positive-definite system")
        if not full:
            return best
        src = np.zeros(INV_NS * INV_NS)
        src[act] = best[3]
        return best[:3] + (src.reshape(INV_NS, INV_NS), np.tensordot(best[3], C, 1), len(act))


def _inv_params(kind, t):
    e = math.hypot(t[1], t[2]) if len(t) > 1 else 0.0
    q = 1 - e if e < 0.6 else 0.4
    phi = math.atan2(t[2], t[1]) / 2 if len(t) > 1 else 0.0
    if kind == "SIS0":
        return (t[0], 1.0, 0.0, 0.0, 0.0, 0.0, 0.0)
    if kind == "SIE0":
        return (t[0], q, phi, 0.0, 0.0, 0.0, 0.0)
    return (t[0], q, phi, 0.0, 0.0, t[3], t[4])


def inv_fit(args):
    """Maximum-evidence lens parameters by Nelder-Mead (start theta_E = 25.5 px, round, centred; at most INV_MAXFEV
    evaluations). SIS0: round lens on the light centre; SIE0: elliptical lens on the light centre; SIEc:
    elliptical lens with a free centre (within 8 px)."""
    name, kind, W, V, P, cx, cy = args[:7]
    start_xy = args[7] if len(args) > 7 else (0.0, 0.0)
    t0 = time.time()
    pi = PixInv(W, V, P, cx, cy)
    sig = np.sqrt(V * INV_FC)
    n = {"SIS0": 1, "SIE0": 3, "SIEc": 5}[kind]
    st = [25.5, 0.03, 0.03, start_xy[0], start_xy[1]][:n]
    sc = [1.0, 0.08, 0.08, 1.0, 1.0][:n]
    sim = np.array([st] + [[st[i] + (sc[i] if i == k else 0) for i in range(n)] for k in range(n)])

    def f(t):
        if not 12 < t[0] < 36 or max(map(abs, t[3:]), default=0) > 8:
            return 1e9
        return -pi.solve(_inv_params(kind, t), W, sig)[0]
    o = optimize.minimize(f, st, method="Nelder-Mead", options=dict(initial_simplex=sim, maxfev=INV_MAXFEV[kind], xatol=0.01, fatol=0.3))
    p = _inv_params(kind, o.x)
    E, lam, chi, src, mod, nact = pi.solve(p, W, sig, full=True)
    return name, {"kind": kind, "start_centre_px": list(start_xy) if kind == "SIEc" else None, "t": o.x.tolist(), "params": list(map(float, p)), "log_evidence": E, "lambda": lam,
                  "n_eval": int(o.nfev), "n_active_source_px": int(nact), "runtime_s": time.time() - t0}, mod, src


def inv_lens_free(args):
    """Nearly lens-free pixel-grid fits: a round lens with theta_E in INV_FREE_TH on the light centre, the source grid
    scaled to cover the fit annulus (source pixel 2 (48 - theta_E) / NS), so the source can simply draw the arcs."""
    name, W, V, P, cx, cy = args
    t0 = time.time()
    pi = PixInv(W, V, P, cx, cy)
    sig = np.sqrt(V * INV_FC)
    rows = []
    for t in INV_FREE_TH:
        E, lam, chi, _ = pi.solve((t, 1, 0, 0, 0, 0, 0), W, sig, ssz=2 * (48 - t) / INV_NS)
        rows.append({"theta_E_px": t, "log_evidence": E, "chi2_per_px_inflated_noise": chi * 1.0 / pi.FIT.sum(), "lambda": lam})
    return name, {"rows": rows, "runtime_s": time.time() - t0}, None, None


def mock_lens(W, V, P, cx, cy, truth, seed):
    """A simulated lens, made independently of the inversion's matrices: an SIE + no shear with known parameters lensing a
    two-component elliptical Gaussian source, ray-shot on a 4x supersampled grid, convolved with the same PSF, scaled to
    the data's flux in the fit annulus, plus Gaussian noise with the data's per-pixel sigma."""
    n, S = INV_N, 4
    g = (np.arange(n * S) + 0.5) / S - 0.5
    XX, YY = np.meshgrid(g, g)
    b, q, phi, xc, yc = truth["theta_E_px"], truth["q"], truth["phi_rad"], truth["dx_px"], truth["dy_px"]
    bx, by = sie_ray(XX - xc - cx, YY - yc - cy, b, q, phi, 0.0, 0.0)
    src = np.zeros_like(bx)
    for (sx, sy, ss, sq, sp, amp) in truth["source"]:
        c_, s_ = math.cos(sp), math.sin(sp)
        u, v = (bx - sx) * c_ + (by - sy) * s_, -(bx - sx) * s_ + (by - sy) * c_
        src += amp * np.exp(-0.5 * (u * u + (v / sq) ** 2) / ss ** 2)
    img = fftconvolve(src.reshape(n, S, n, S).mean(axis=(1, 3)), P, mode="same")
    Y, X = np.indices((n, n))
    R = np.hypot(X - cx, Y - cy)
    fit = (R >= R_IN) & (R <= R_OUT)
    img *= np.clip(W[fit], 0, None).sum() / img[fit].sum()
    rng = np.random.default_rng(seed)
    return img + rng.normal(0, 1, img.shape) * np.sqrt(V)


MOCK_TRUTH = {"theta_E_px": 25.0, "q": 0.90, "phi_rad": 0.7, "dx_px": 1.5, "dy_px": -1.0,
              "source": [(1.2, 2.0, 1.2, 0.7, 0.3, 1.0), (0.0, 1.0, 4.0, 0.8, 1.0, 0.25)]}


def sectors(R, PA, fit):
    """Upper (bright NW arc) and lower (SE arc) sectors of the fit region for residual chi2 per pixel."""
    up = (R > 24) & (R < 40) & fit & ((PA > 285) | (PA < 75))
    lo = (R >= 12) & (R < 26) & (np.abs(PA - 165) < 60) & fit
    return up, lo


def stage_pixinv(cache, sed, arrays, host, harr, lens2g_job, workers):
    """Pixel-grid source lens models on the summed F087+F106+F129+F158 Sersic-subtracted native images, PSF = the bands'
    stacked PSFs weighted by their residual flux in the arc annulus. Jobs (run in parallel): SIE0 and SIEc (4 starts) on the
    data; SIEc on the annulus-median-host residual (the two-Gaussian fit's data, PSF-matched); SIEc on a simulated lens
    (recovery check); SIEc on F158 and F106 alone (own PSFs); nearly lens-free fits on the data, the single bands and
    the simulated lens (non-lens comparison); and the two-Gaussian-source fit."""
    pix, ori = sed["info"]["pix_arcsec"], sed["info"]["orientation"]
    o = HOST_H - INV_N // 2
    cx, cy = host["centre_light_crop_xy"][0] - o, host["centre_light_crop_xy"][1] - o
    crop = (slice(o, o + INV_N), slice(o, o + INV_N))
    W = sum(harr["resid2"][b] for b in WB)[crop]
    V = sum(harr["var"][b] for b in WB)[crop]
    stacks = np.load(cache / "psf_stack.npz")
    wts = {b: float(np.clip(harr["resid2"][b][harr["mask2"][b]], 0, None).sum()) for b in WB}
    P = sum(wts[b] * stacks[b] for b in WB) / sum(wts.values())
    P = P / P.sum()
    # the annulus-median-host data (PSF-matched) and its PSF, as used by the two-Gaussian fit
    Wa, Va, Pa = lens2g_job["W"], lens2g_job["noise"] ** 2, lens2g_job["psf"]
    Mk = mock_lens(W, V, P, cx, cy, MOCK_TRUTH, 777)
    single = {b: (harr["resid2"][b][crop], harr["var"][b][crop], stacks[b] / stacks[b].sum()) for b in INV_BANDS_SINGLE}
    jobs = [("data_SIE0", "SIE0", W, V, P, cx, cy), ("data_SIEc", "SIEc", W, V, P, cx, cy),
            ("annulus_host_SIEc", "SIEc", Wa, Va, Pa, lens2g_job["cx"], lens2g_job["cy"]), ("mock_SIEc", "SIEc", Mk, V, P, cx, cy)]
    jobs += [(f"data_SIEc_start{i + 2}", "SIEc", W, V, P, cx, cy, xy) for i, xy in enumerate(INV_SIEC_STARTS)]
    jobs += [(f"{b}_SIEc", "SIEc", *single[b], cx, cy) for b in INV_BANDS_SINGLE]
    free_jobs = [("lens_free_data", W, V, P, cx, cy), ("lens_free_mock", Mk, V, P, cx, cy)] + \
        [(f"lens_free_{b}", *single[b], cx, cy) for b in INV_BANDS_SINGLE]
    out, models, srcs = {"crop_px": INV_N, "supersampling": INV_SS, "source_grid": INV_NS, "source_pixel_px": INV_SSZ,
                         "noise_inflation_FC": INV_FC, "lambda_grid": INV_LAMBDAS.tolist(), "fit_region_px": [R_IN, R_OUT],
                         "psf_band_weights": wts, "runs": {}}, {}, {}
    t0 = time.time()
    with cf.ProcessPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(inv_fit, j) for j in jobs] + [ex.submit(inv_lens_free, j) for j in free_jobs]
        futs.append(ex.submit(fit_procedure, lens2g_job["args"]))
        for fu in cf.as_completed(futs):
            name, res, mod, src = fu.result()
            if name == "real":  # the two-Gaussian-source fit
                out["two_gaussian"] = res
                log("two-Gaussian fit", round(res["L3"]["chi2_red"], 3), res["L3"]["params_at_bounds"], f"{time.time() - t0:.0f}s")
                continue
            out["runs"][name] = res
            models[name], srcs[name] = mod, src
            log("pixinv", name, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in res.items() if k in ("params", "log_evidence", "runtime_s")} if "params" in res else f"{res['runtime_s']:.0f}s")
    Y, X = np.indices((INV_N, INV_N))
    ex_ = 1.0 if ori["east_along_plus_x"] else -1.0
    ny_ = 1.0 if ori["north_along_plus_y"] else -1.0
    desc = {"data_SIE0": (W, V, cx, cy), "data_SIEc": (W, V, cx, cy),
            "annulus_host_SIEc": (Wa, Va, lens2g_job["cx"], lens2g_job["cy"]), "mock_SIEc": (Mk, V, cx, cy)}
    desc.update({f"data_SIEc_start{i + 2}": (W, V, cx, cy) for i in range(len(INV_SIEC_STARTS))})
    desc.update({f"{b}_SIEc": (single[b][0], single[b][1], cx, cy) for b in INV_BANDS_SINGLE})
    for nm, (Wd, Vd, ccx, ccy) in desc.items():
        r_ = out["runs"][nm]
        R = np.hypot(X - ccx, Y - ccy)
        PA = np.degrees(np.arctan2(ex_ * (X - ccx), ny_ * (Y - ccy))) % 360
        fit = (R >= R_IN) & (R <= R_OUT)
        res = (Wd - models[nm]) / np.sqrt(Vd)
        up, lo = sectors(R, PA, fit)
        b_, q_, phi_, _, _, xc_, yc_ = r_["params"]
        r_.update({"theta_E_arcsec": b_ * pix, "q": q_, "pa_major_deg_east_of_north": pa_east_of_north(math.degrees(phi_), ori) % 180,
                   "centre_offset_arcsec": math.hypot(xc_, yc_) * pix, "chi2_per_px_fit": float((res[fit] ** 2).mean()),
                   "chi2_per_px_upper": float((res[up] ** 2).mean()), "chi2_per_px_lower": float((res[lo] ** 2).mean()),
                   "n_px": {"fit": int(fit.sum()), "upper": int(up.sum()), "lower": int(lo.sum())}})
    fc = [out["runs"]["data_SIEc"]] + [out["runs"][f"data_SIEc_start{i + 2}"] for i in range(len(INV_SIEC_STARTS))]
    best = max(fc, key=lambda r: r["log_evidence"])
    out["free_centre_summary"] = {"n_starts": len(fc), "centre_offset_arcsec_range": [min(r["centre_offset_arcsec"] for r in fc), max(r["centre_offset_arcsec"] for r in fc)],
                                  "theta_E_arcsec_range": [min(r["theta_E_arcsec"] for r in fc), max(r["theta_E_arcsec"] for r in fc)],
                                  "log_evidence_range": [min(r["log_evidence"] for r in fc), max(r["log_evidence"] for r in fc)],
                                  "best": {k: best[k] for k in ("start_centre_px", "params", "log_evidence", "theta_E_arcsec", "q", "centre_offset_arcsec",
                                                                "chi2_per_px_upper", "chi2_per_px_lower")},
                                  "dlogE_best_free_minus_fixed_centre": best["log_evidence"] - out["runs"]["data_SIE0"]["log_evidence"]}
    m = out["runs"]["mock_SIEc"]
    tr = MOCK_TRUTH
    out["mock_truth"] = {k: v for k, v in tr.items() if k != "source"} | {"theta_E_arcsec": tr["theta_E_px"] * pix,
                                                                        "centre_offset_arcsec": math.hypot(tr["dx_px"], tr["dy_px"]) * pix,
                                                                        "source_components": tr["source"]}
    out["mock_recovery"] = {"theta_E_err_arcsec": (m["params"][0] - tr["theta_E_px"]) * pix, "q_err": m["params"][1] - tr["q"],
                            "centre_err_arcsec": math.hypot(m["params"][5] - tr["dx_px"], m["params"][6] - tr["dy_px"]) * pix}
    def free_best(nm):
        rows = out["runs"][nm]["rows"]
        return max(rows, key=lambda r: r["log_evidence"])
    cmp_ = {}
    for lab, lens_run, free_run in (("simulated_lens_4band", out["runs"]["mock_SIEc"], "lens_free_mock"),
                                    ("data_4band", out["free_centre_summary"]["best"], "lens_free_data"),
                                    *[(f"data_{b}", out["runs"][f"{b}_SIEc"], f"lens_free_{b}") for b in INV_BANDS_SINGLE]):
        fb = free_best(free_run)
        cmp_[lab] = {"lens_SIEc_log_evidence": lens_run["log_evidence"], "lens_SIEc_theta_E_arcsec": lens_run["theta_E_arcsec"],
                     "lens_SIEc_centre_offset_arcsec": lens_run["centre_offset_arcsec"],
                     "lens_free_best_theta_E_px": fb["theta_E_px"], "lens_free_log_evidence": fb["log_evidence"],
                     "lens_free_chi2_per_px_inflated_noise": fb["chi2_per_px_inflated_noise"],
                     "dlogE_lens_minus_lens_free": lens_run["log_evidence"] - fb["log_evidence"]}
    out["non_lens_comparison"] = {"lens_free_theta_E_max_px": max(INV_FREE_TH), "lens_free_theta_E_max_arcsec": max(INV_FREE_TH) * pix,
                                  "by_dataset": cmp_,
                                  "dlogE_fixed_centre_minus_lens_free_4band": out["runs"]["data_SIE0"]["log_evidence"] - free_best("lens_free_data")["log_evidence"],
                                  "dlogE_free_centre_starts_minus_lens_free_4band": [r["log_evidence"] - free_best("lens_free_data")["log_evidence"] for r in fc],
                                  "free_centre_starts_at_evaluation_limit": int(sum(r["n_eval"] >= INV_MAXFEV["SIEc"] for r in fc)),
                                  "note": "free-centre SIE with a 0.9 px source grid against the best nearly lens-free fit (round lens, theta_E <= 4 px, "
                                          "source pixel 2 (48 - theta_E) / NS); the two use different source pixels, so the evidence difference is "
                                          "a model comparison under these choices, calibrated by the simulated lens"}
    full = {}
    for nm in models:
        if models[nm] is None:
            continue
        z_ = np.zeros((N, N))
        x0, y0 = sed["info"]["centre_xy"]
        ix0, iy0 = int(round(x0)) - INV_N // 2, int(round(y0)) - INV_N // 2
        z_[iy0:iy0 + INV_N, ix0:ix0 + INV_N] = models[nm]
        full[nm] = z_
    np.savez_compressed(cache / "pixinv_arrays.npz", W=W, V=V, Mk=Mk, **{f"model_{k}": v for k, v in models.items() if v is not None},
                        **{f"src_{k}": v for k, v in srcs.items() if v is not None})
    out["crop"] = {"cx": cx, "cy": cy, "origin_in_host_cutout": o}
    return out, full


# ----------------------------------------------------------------------------------------------- stage 5: 2D fits
def sie_deflection(x, y, theta_e, q, phi, g1, g2):
    """Kormann et al. (1994) singular isothermal ellipsoid + external shear (same form as the J162850 finding)."""
    c, s = math.cos(phi), math.sin(phi)
    xp, yp = x * c + y * s, -x * s + y * c
    qc = max(0.30, min(0.999, q))
    if qc > 0.995:
        r = np.sqrt(xp * xp + yp * yp + 1e-6)
        axp, ayp = theta_e * xp / r, theta_e * yp / r
    else:
        f = math.sqrt(1.0 - qc * qc)
        psi = np.sqrt(qc * qc * xp * xp + yp * yp + 1e-6)
        pref = theta_e * math.sqrt(qc) / f
        axp = pref * np.arctan(f * xp / psi)
        ayp = pref * np.arctanh(np.clip(f * yp / (psi + 1e-6), -0.9999, 0.9999))
    return axp * c - ayp * s + g1 * x + g2 * y, axp * s + ayp * c + g2 * x - g1 * y



def deflect(kind, p, x, y):
    """Deflection of the SIE + shear mass model of a fitted parameter vector (first 7 entries)."""
    return sie_deflection(x - p[0], y - p[1], *p[2:7])


def n_mass(kind):
    return 7


PARAM_NAMES = {"L1": ["xl", "yl", "theta_E", "q", "phi", "g1", "g2"] + [f"s1_{n}" for n in ("x", "y", "sigma", "q", "pa", "amp")]}
PARAM_NAMES["L3"] = PARAM_NAMES["L1"] + [f"s2_{n}" for n in ("x", "y", "sigma", "q", "pa", "amp")]
PARAM_NAMES["L3W"] = PARAM_NAMES["L3"]
PARAM_NAMES["EPL"] = PARAM_NAMES["L3"][:5] + ["gamma"] + PARAM_NAMES["L3"][5:]


class Problem:
    def __init__(self, W, noise, fit, psf, cx, cy):
        self.W, self.noise, self.fit, self.psf, self.cx, self.cy = W, noise, fit, psf, cx, cy
        n = W.shape[0]
        g = (np.arange(n * OS) + 0.5) / OS - 0.5
        self.xo, self.yo = np.meshgrid(g, g)
        self.npix = int(fit.sum())

    def render(self, hi):
        n = self.W.shape[0]
        img = hi.reshape(n, OS, n, OS).mean(axis=(1, 3))
        return fftconvolve(img, self.psf, mode="same")

    def lens_hi(self, kind, p, nsrc):
        ax, ay = deflect(kind, p, self.xo, self.yo)
        bx, by = self.xo - ax, self.yo - ay
        o0 = n_mass(kind)
        hi = 0.0
        for j in range(nsrc):
            xs, ys, ss, qs, ps, amp = p[o0 + 6 * j:o0 + 6 + 6 * j]
            c, s = math.cos(ps), math.sin(ps)
            u, v = (bx - xs) * c + (by - ys) * s, -(bx - xs) * s + (by - ys) * c
            hi = hi + amp * np.exp(-0.5 * (u * u + (v / qs) ** 2) / (ss * ss))
        return hi

    def model(self, kind, p):
        if kind not in PARAM_NAMES:
            raise ValueError(kind)
        return self.render(self.lens_hi(kind, p, 1 if kind == "L1" else 2))


def bounds(kind, cx, cy, amp0):
    """L1/L3: the frozen v1 bounds. L3W and EPL: source width and axis ratio bounds widened (sigma >= 0.2 px, q >= 0.02),
    because the v1 L3 compact source sat at its q = 0.15 bound."""
    wide = kind in ("L3W", "EPL")
    lo = [cx - 8, cy - 8, 8, 0.3, -np.pi] + ([1.2] if kind == "EPL" else []) + [-0.3, -0.3]
    hi = [cx + 8, cy + 8, 40, 0.999, np.pi] + ([2.8] if kind == "EPL" else []) + [0.3, 0.3]
    for _ in range(1 if kind == "L1" else 2):
        lo += [cx - 20, cy - 20, 0.2 if wide else 0.5, 0.02 if wide else 0.15, -np.pi, 0]
        hi += [cx + 20, cy + 20, 25, 1.0, np.pi, amp0 * 50]
    return np.array(lo, float), np.array(hi, float)


def random_start(kind, rng, lo, hi, cx, cy, amp0):
    p = lo + rng.random(len(lo)) * (hi - lo)
    o0 = n_mass(kind)
    if kind == "EPL":
        p[5] = rng.uniform(1.5, 2.5)
    for j in range(1 if kind == "L1" else 2):
        o = o0 + 6 * j
        p[o:o + 2] = [cx + rng.normal(0, 6), cy + rng.normal(0, 6)]
        p[o + 2] = 1 + 6 * rng.random()
        p[o + 5] = amp0 * (0.3 + 2 * rng.random())
    return np.clip(p, lo + 1e-9, hi - 1e-9)


NFEV_SHORT, NFEV_POLISH, N_POLISH = 120, 1500, 4


def fit_kind(pr, kind, W, rng, n_start, amp0, seeds=()):
    """Two tiers, identical for every model and dataset: every start runs a short least-squares fit (NFEV_SHORT
    function evaluations); the N_POLISH best are then refit to convergence (NFEV_POLISH)."""
    lo, hi = bounds(kind, pr.cx, pr.cy, amp0)
    starts = [np.clip(np.asarray(s, float), lo + 1e-9, hi - 1e-9) for s in seeds]
    starts += [random_start(kind, rng, lo, hi, pr.cx, pr.cy, amp0) for _ in range(n_start)]
    fun = lambda p: ((W - pr.model(kind, p)) / pr.noise)[pr.fit]  # noqa: E731
    short = []
    for p0 in starts:
        r = optimize.least_squares(fun, p0, bounds=(lo, hi), x_scale="jac", max_nfev=NFEV_SHORT, method="trf")
        short.append((float(np.sum(r.fun ** 2)), r.x))
    short.sort(key=lambda s: s[0])
    best, polished = None, []
    for c0, p0 in short[:N_POLISH]:
        r = optimize.least_squares(fun, np.clip(p0, lo + 1e-9, hi - 1e-9), bounds=(lo, hi), x_scale="jac", max_nfev=NFEV_POLISH, method="trf")
        c2 = float(np.sum(r.fun ** 2))
        polished.append(c2)
        if best is None or c2 < best[0]:
            best = (c2, r.x, int(r.status))
    k = len(lo)
    c2, p, status = best
    edge = [PARAM_NAMES[kind][i] for i in range(k) if abs(p[i] - lo[i]) < 1e-6 * (1 + abs(lo[i])) or abs(p[i] - hi[i]) < 1e-6 * (1 + abs(hi[i]))]
    periodic = {"phi", "s1_pa", "s2_pa"}  # orientation angles: an angle at the edge of its range is a wrap, not a bound
    at_b = [n_ for n_ in edge if n_ not in periodic]
    return {"kind": kind, "chi2": c2, "k": k, "npix": pr.npix, "chi2_red": c2 / (pr.npix - k), "p": p.tolist(), "n_starts": len(starts),
            "angles_at_range_edge": [n_ for n_ in edge if n_ in periodic],
            "n_polished": N_POLISH, "polished_chi2": polished, "best_status": status, "params_at_bounds": at_b}



def fit_procedure(args):
    """Two-Gaussian-source SIE + shear fit (v2 procedure, real data only): L1 (one source) from n random starts, then
    L3 (two sources) from n random starts plus 4 seeds built from the L1 best fit."""
    name, W, noise, fit, psf, cx, cy, n_start, seed = args
    rng = np.random.default_rng(seed)
    pr = Problem(W, noise, fit, psf, cx, cy)
    amp0 = float(np.percentile(W[fit], 99))
    t0 = time.time()
    out = {"L1": fit_kind(pr, "L1", W, rng, n_start, amp0)}
    p1 = out["L1"]["p"]
    seeds = [p1 + [p1[7] + dx, p1[8] + dy, 1.5, 0.8, 0.0, p1[12]] for dx, dy in ((3, 0), (-3, 0), (0, 3), (0, -3))]
    out["L3"] = fit_kind(pr, "L3", W, rng, n_start, amp0, seeds)
    out["runtime_s"] = time.time() - t0
    return name, out, None, None


def lens2g_prep(cache, sed, arrays, psf, n_start):
    """Data, noise, fit region and PSF of the two-Gaussian-source fit: the summed F087+F106+F129+F158 residual after the
    annulus-median host model (PSF-matched bands), as in v2."""
    x0, y0 = sed["info"]["centre_xy"]
    ix, iy = int(round(x0)), int(round(y0))
    sl = (slice(iy - HALF, iy + HALF), slice(ix - HALF, ix + HALF))
    ix0, iy0 = ix - HALF, iy - HALF
    ujy = arrays["ujy"]
    Wfull = sum(arrays["res"][b] * ujy[b] for b in WB)
    hostfull = sum(arrays["host"][b] * ujy[b] for b in WB)
    yy, xx = np.mgrid[:N, :N]
    rr = np.hypot(xx - x0, yy - y0)
    allvalid, hostmask, feat = arrays["allvalid"], arrays["hostmask"], arrays["feat"]
    blank = (rr > 150) & allvalid & ~hostmask
    sig_w = float(1.4826 * np.median(np.abs(Wfull[blank] - np.median(Wfull[blank]))))
    off = (~feat) & allvalid & (rr > 6) & (rr < 60) & ~hostmask
    bins = np.arange(6, 61, 6)
    vv, hh = [], []
    for i in range(len(bins) - 1):
        k = off & (rr >= bins[i]) & (rr < bins[i + 1])
        if k.sum() > 30:
            v = Wfull[k]
            vv.append((1.4826 * np.median(np.abs(v - np.median(v)))) ** 2)
            hh.append(np.median(hostfull[k]))
    slope = float(max(np.polyfit(hh, np.array(vv) - sig_w ** 2, 1)[0], 0.0)) if len(hh) >= 3 else 0.0
    noise = np.sqrt(sig_w ** 2 + slope * np.clip(hostfull, 0, None))[sl]
    W = Wfull[sl]
    cy_c, cx_c = y0 - iy0, x0 - ix0
    yc, xc = np.mgrid[:2 * HALF, :2 * HALF]
    rc = np.hypot(xc - cx_c, yc - cy_c)
    others = hostmask[sl] & ~ndimage.binary_dilation(feat[sl], iterations=3)
    fit = (rc >= R_IN) & (rc <= R_OUT) & allvalid[sl] & ~others
    stacks = np.load(cache / "psf_stack.npz")
    fw = {b: psf["bands"][b]["fwhm_px_median"] for b in BANDS}
    tgt = sed["info"]["matched_to_px"]
    wts = {b: max(sed["phot"]["upper_arc"]["bands"][b]["flux_ujy"], 0) for b in WB}
    P = sum(wts[b] * gauss_match(stacks[b], fw[b], tgt) for b in WB) / sum(wts.values())
    P = P / P.sum()
    return {"W": W, "noise": noise, "fit": fit, "psf": P, "cx": cx_c, "cy": cy_c, "ix0": ix0, "iy0": iy0,
            "noise_info": {"sigma_blank_ujy": sig_w, "poisson_slope": slope},
            "args": ("real", W, noise, fit, P, cx_c, cy_c, n_start, 1001)}


def lens2g_post(job, res, sed, arrays):
    pix, ori = sed["info"]["pix_arcsec"], sed["info"]["orientation"]
    real = res["L3"]
    pL = np.array(real["p"])
    pr = Problem(job["W"], job["noise"], job["fit"], job["psf"], job["cx"], job["cy"])
    m = pr.model("L3", pL)
    chi = ((job["W"] - m) / job["noise"]) ** 2
    Y, X = np.indices(m.shape)
    R = np.hypot(X - job["cx"], Y - job["cy"])
    ex_ = 1.0 if ori["east_along_plus_x"] else -1.0
    ny_ = 1.0 if ori["north_along_plus_y"] else -1.0
    PA = np.degrees(np.arctan2(ex_ * (X - job["cx"]), ny_ * (Y - job["cy"]))) % 360
    up, lo = sectors(R, PA, job["fit"])
    z_ = np.zeros((N, N))
    z_[job["iy0"]:job["iy0"] + 2 * HALF, job["ix0"]:job["ix0"] + 2 * HALF] = m
    out = {"chi2_red": real["chi2_red"], "n_random_starts": real["n_starts"], "params_at_bounds": real["params_at_bounds"],
           "lens": lens_describe("L3", pL, job["cx"], job["cy"], pix, ori), "noise": job["noise_info"],
           "chi2_per_px_upper": float(chi[up].mean()), "chi2_per_px_lower": float(chi[lo].mean()),
           "chi2_per_px_fit": float(chi[job["fit"]].mean()), "fits": res}
    return out, z_


def lens_describe(kind, p, cx, cy, pix, ori):
    xl, yl, te, q, phi = p[:5]
    g1, g2 = p[n_mass(kind) - 2:n_mass(kind)]
    d = {"theta_E_px": te, "theta_E_arcsec": te * pix, "q": q, "pa_major_deg_east_of_north": pa_east_of_north(math.degrees(phi), ori) % 180,
         "shear": math.hypot(g1, g2), "shear_pa_deg_east_of_north": pa_east_of_north(0.5 * math.degrees(math.atan2(g2, g1)), ori) % 180,
         "centre_offset_from_light_arcsec": math.hypot(xl - cx, yl - cy) * pix}
    if kind == "EPL":
        d["gamma"] = p[5]
    return d



def knot_ap_ratio(img, sed, arrays):
    """The observed-ratio procedure of knot_photometry applied to any full-size W image (e.g. a lens-model image):
    r = 3 px apertures on the knot peaks minus the mean of two r = 3 px ridge apertures at +/-7, 9, 11 px."""
    allvalid, info = arrays["allvalid"], sed["info"]
    x0, y0 = info["centre_xy"]
    yy, xx = np.mgrid[:N, :N]
    pts = {nm: np.array([(p_, r_) for p_, r_, _ in sed["ridges"][nm]]) for nm in ("upper", "lower")}

    def ap(x, y):
        return (np.hypot(xx - x, yy - y) <= 3.0) & allvalid
    out = {}
    for s_ in (7, 9, 11):
        net = {}
        for kn, nm in (("upper_knot", "upper"), ("lower_knot", "lower")):
            kx, ky = info[f"{kn}_xy"]
            th = math.degrees(math.atan2(ky - y0, kx - x0)) % 360
            rk = math.hypot(kx - x0, ky - y0)
            bg = []
            for sgn in (-1, 1):
                t2 = th + sgn * math.degrees(s_ / rk)
                rr_ = float(np.interp(t2, pts[nm][:, 0], pts[nm][:, 1]))
                bg.append(img[ap(x0 + rr_ * math.cos(math.radians(t2)), y0 + rr_ * math.sin(math.radians(t2)))].sum())
            net[kn] = float(img[ap(kx, ky)].sum() - np.mean(bg))
        out[str(s_)] = net["upper_knot"] / net["lower_knot"] if net["lower_knot"] else None
    return out



def stage_knot_ratio(sed, arrays, harr, host, model_imgs):
    """Upper/lower knot flux ratio, data and models, in the same apertures: r = 3 px on the knot peaks minus the mean of
    two r = 3 px ridge apertures at arc-length offsets of +/-7, 9 and 11 px (knot_ap_ratio). Data: the summed
    F087+F106+F129+F158 residual after (a) the annulus-median host (PSF-matched) and (b) the Sersic + exponential host
    (native). Models: the lens-model images (pixel-grid sources and the two-Gaussian source)."""
    x0, y0 = sed["info"]["centre_xy"]
    ix, iy = int(round(x0)), int(round(y0))
    H = HOST_H
    Ws = np.zeros((N, N))
    Ws[iy - H:iy + H + 1, ix - H:ix + H + 1] = sum(harr["resid2"][b] for b in WB)
    Wa = sum(arrays["res"][b] * arrays["ujy"][b] for b in WB)
    data = {"annulus_median_host": knot_ap_ratio(Wa, sed, arrays), "sersic_host": knot_ap_ratio(Ws, sed, arrays)}
    single = {b: knot_ap_ratio(arrays["res"][b] * arrays["ujy"][b], sed, arrays) for b in WB}
    models = {k: knot_ap_ratio(v, sed, arrays) for k, v in model_imgs.items()}
    rng_ = lambda ds: [min(v for d in ds for v in d.values()), max(v for d in ds for v in d.values())]  # noqa: E731
    pix_models = [v for k, v in models.items() if k.startswith(("data_", "annulus_host_"))]
    return {"offsets_px": [7, 9, 11], "data": data, "data_single_band_annulus_host": single, "models": models,
            "data_range": rng_(list(data.values())), "data_single_band_range": rng_(list(single.values())),
            "pixel_source_model_range": rng_(pix_models), "two_gaussian_model_range": rng_([models["two_gaussian_L3"]]),
            "data_annulus_host_by_offset": data["annulus_median_host"]}


def stage_mass(host, theta_E_arcsec, zl_list, zs_list):
    """Einstein mass and singular-isothermal-sphere velocity dispersion for each assumed (z_L, z_S), against the
    velocity dispersion expected for an early-type galaxy of the host's stellar mass (Zahid et al. 2016 M*-sigma
    relation, SDSS, Chabrier IMF). Stellar mass: total F158 light of the Sersic + exponential host model (rest ~1 um at
    z ~ 0.5) for M/L 0.4-1.0 (assumed). sigma_SIS is compared with the central stellar sigma as if equal (assumption)."""
    from astropy import constants as C
    from astropy import units as U
    from astropy.cosmology import FlatLambdaCDM
    cosmo = FlatLambdaCDM(H0=70, Om0=0.3)
    f_tot = 10 ** (-0.4 * (host["summary"]["f158_total_ab_sersic_plus_exp"] - 23.9))
    rows = []
    zb = ZAHID
    for zl in zl_list:
        DL = cosmo.luminosity_distance(zl).to(U.pc).value
        Dl = cosmo.angular_diameter_distance(zl)
        M = float(ab(f_tot)) - 5 * math.log10(DL / 10) + 2.5 * math.log10(1 + zl)
        Lsun = 10 ** (-0.4 * (M - M_SUN_J_AB))
        for zs in zs_list:
            Ds = cosmo.angular_diameter_distance(zs)
            Dls = cosmo.angular_diameter_distance(zl, zs)
            Scr = (C.c ** 2 * Ds / (4 * math.pi * C.G * Dl * Dls)).to(U.Msun / U.kpc ** 2).value
            RE = math.radians(theta_E_arcsec / 3600) * Dl.to(U.kpc).value
            sig_sis = 299792.458 * math.sqrt(math.radians(theta_E_arcsec / 3600) / (4 * math.pi * float((Dls / Ds).value)))
            for ml in ML_GRID:
                lm = math.log10(ml * Lsun)
                al = zb["alpha2"] if lm > zb["log_Mb"] else zb["alpha1"]
                sz = 10 ** (zb["log_sigma_b"] + al * (lm - zb["log_Mb"]))
                rows.append({"zl": zl, "zs": zs, "ML": ml, "M_rest_1um_AB": M, "logMstar": lm, "R_E_kpc": RE,
                             "logM_E": math.log10(Scr * math.pi * RE ** 2), "sigma_SIS_kms": sig_sis, "sigma_Zahid_kms": sz,
                             "sigma2_ratio_SIS_over_Zahid": (sig_sis / sz) ** 2})
    rg = lambda k: [min(r[k] for r in rows), max(r[k] for r in rows)]  # noqa: E731
    return {"theta_E_arcsec": theta_E_arcsec, "cosmology": "flat LCDM H0=70 Om=0.3", "M_sun_rest_J_AB_assumed": M_SUN_J_AB,
            "ML_grid": list(ML_GRID), "zl_list": list(zl_list), "zs_list": list(zs_list), "zahid2016": ZAHID, "rows": rows,
            "host_f158_total_ab": host["summary"]["f158_total_ab_sersic_plus_exp"],
            "R_E_kpc_range": rg("R_E_kpc"), "logM_E_range": rg("logM_E"), "logMstar_range": rg("logMstar"),
            "sigma_SIS_kms_range": rg("sigma_SIS_kms"), "sigma_Zahid_kms_range": rg("sigma_Zahid_kms"),
            "sigma2_ratio_range": rg("sigma2_ratio_SIS_over_Zahid"),
            "assumptions": "z_L = host photo-z values, z_S 1.0-3.0 (unmeasured), M/L 0.4-1.0 at rest ~1 um, sigma_SIS = stellar sigma"}


# ----------------------------------------------------------------------------------------------- stage 7: Gate 0
def gate0(cache, ra, dec):
    res = {"when_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "ra": ra, "dec": dec, "checks": {},
           "not_queried": ["public GitHub candidate dumps (not searched)"]}

    def run(name, fn):
        try:
            res["checks"][name] = {"status": "OK", **fn()}
        except Exception as ex:  # noqa: BLE001  (a failed source is UNCHECKED, never clear)
            res["checks"][name] = {"status": "UNCHECKED", "error": f"{type(ex).__name__}: {str(ex)[:300]}"}
        log("gate0", name, res["checks"][name]["status"], json.dumps(res["checks"][name], default=str)[:300])

    def tap(url, q, timeout_s=60):
        r = http_get(url, timeout_s=timeout_s, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q})
        if r.text.lstrip().startswith("<"):
            raise RuntimeError(f"TAP error: {r.text[:200]}")
        return list(csv.DictReader(io.StringIO(r.text)))
    lens_ot = ("gLe", "LeG", "LeQ", "gLS", "Lev", "LS?", "Le?", "LI?")

    def simbad(url):
        def f():
            out = {"url": url}
            for rad in (10, 60):
                rows = tap(url, f"SELECT main_id, otype, ra, dec, rvz_redshift FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),"
                                f"CIRCLE('ICRS',{ra},{dec},{rad / 3600}))")
                for r_ in rows:
                    r_["sep_as"] = round(sep_arcsec(ra, dec, float(r_["ra"]), float(r_["dec"])), 2)
                out[f"r{rad}"] = sorted(rows, key=lambda r_: r_["sep_as"])
            out["lens_type_within_60as"] = [r_ for r_ in out["r60"] if any(t in (r_.get("otype") or "") for t in lens_ot)]
            return out
        return f
    run("simbad_cds", simbad("https://simbad.cds.unistra.fr/simbad/sim-tap/sync"))
    run("simbad_cfa_mirror", simbad("https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"))


    def ned_tap():
        out = {}
        for rad in (10, 60):
            rows = tap("https://ned.ipac.caltech.edu/tap/sync", f"SELECT prefname, prefphytype, ra, dec, z, n_spectra FROM NEDTAP.objdir WHERE "
                       f"1=CONTAINS(POINT('J2000',ra,dec),CIRCLE('J2000',{ra},{dec},{rad / 3600}))", timeout_s=120)
            for r_ in rows:
                r_["sep_as"] = round(sep_arcsec(ra, dec, float(r_["ra"]), float(r_["dec"])), 2)
            out[f"r{rad}"] = sorted(rows, key=lambda r_: r_["sep_as"])
        out["lens_type_within_60as"] = [r_ for r_ in out["r60"] if "lens" in (r_.get("prefphytype") or "").lower() or (r_.get("prefphytype") or "") in ("GL", "GravLens")]
        out["with_redshift_within_60as"] = [r_ for r_ in out["r60"] if r_.get("z")]
        rows = tap("https://ned.ipac.caltech.edu/tap/sync", f"SELECT prefname, prefphytype, ra, dec, z FROM NEDTAP.objdir WHERE prefphytype='GClstr' AND "
                   f"1=CONTAINS(POINT('J2000',ra,dec),CIRCLE('J2000',{ra},{dec},{600 / 3600}))", timeout_s=120)
        for r_ in rows:
            r_["sep_as"] = round(sep_arcsec(ra, dec, float(r_["ra"]), float(r_["dec"])), 1)
        out["clusters_within_600as"] = sorted(rows, key=lambda r_: r_["sep_as"])
        return out
    run("ned_tap", ned_tap)

    def ned_names():
        out = {}
        for nm in ("SDSS J210514.07-072019.0", "WISEA J210514.07-072019.0", "SDSS J210514.01-072017.4"):
            r = http_get("https://ned.ipac.caltech.edu/srs/ObjectLookup", data={"json": json.dumps({"name": {"v": nm}})}, timeout_s=60)
            js = r.json()
            interp = js.get("Interpreted", {}) if isinstance(js, dict) else {}
            prof = js.get("Preferred", {}) if isinstance(js, dict) else {}
            out[nm] = {"result_code": js.get("ResultCode") if isinstance(js, dict) else None, "preferred_name": prof.get("Name"),
                       "type": (prof.get("ObjType") or {}).get("Value"), "redshift": (prof.get("Redshift") or {}).get("Value"),
                       "ra": (prof.get("Position") or {}).get("RA"), "dec": (prof.get("Position") or {}).get("Dec"), "interpreted": interp.get("Name")}
            p_ = out[nm]
            if p_["ra"] is not None:
                p_["sep_from_galaxy_centre_arcsec"] = round(sep_arcsec(ra, dec, float(p_["ra"]), float(p_["dec"])), 2)
        return {"objects": out}
    run("ned_name_lookups", ned_names)

    viz_cats = {"SLACS (Bolton+2008)": "J/ApJ/682/964", "Huang+2020 DESI lens cands": "J/ApJ/894/78",
                "Huang+2021 DESI lens cands": "J/ApJ/909/27", "Jacobs+2019 DES lens cands": "J/ApJS/243/17",
                "Storfer+2024 DESI lens cands": "J/ApJS/274/16", "Rojas+2022 DES lens cands": "J/A+A/668/A73",
                "Savary+2022 UNIONS lens cands": "J/A+A/666/A1", "Lemon+2023 Gaia lensed QSO cands": "J/MNRAS/520/3305",
                "AAVSO VSX": "B/vsx/vsx", "ASAS-SN variables": "II/366",
                "2dFGRS": "VII/250", "6dFGS": "VII/259", "SDSS DR16 (V/154)": "V/154"}
    # controls: a known object that must come back from the same query (SLACS lens J0946+1006; ASAS-SN RR Lyr)
    viz_controls = {"J/ApJ/682/964": (146.73617, 10.11461), "II/366": (291.36633, 42.78436)}

    def viz_rows(text):
        """Data rows of an asu-tsv reply (first column is the distance _r); raises on a VizieR error line."""
        err = [ln for ln in text.splitlines() if ln.startswith("#INFO\tError=")]
        if err:
            raise RuntimeError(err[0].split("=", 1)[1].strip()[:200])
        if not any(t in text[:4000] for t in ("#INFO", "#RESOURCE", "#Table")):
            raise RuntimeError(f"unexpected reply {text[:120]!r}")
        rows = []
        for ln in text.splitlines():
            if ln and not ln.startswith("#"):
                try:
                    float(ln.split("\t")[0])
                except ValueError:
                    continue
                rows.append(ln)
        return rows

    def vizier_all(mirror):
        def f():
            r = http_get(f"{mirror}/viz-bin/asu-tsv", params={"-c": f"{ra} {dec}", "-c.rs": "10", "-out.max": "1", "-out.add": "_r"}, timeout_s=300)
            viz_rows(r.text)
            names = re.findall(r"^#Name: (\S+)\n#Title: (.*)$", r.text, re.M)
            if not names:
                raise RuntimeError("no tables in reply: " + r.text[:200])
            kw = ("lens", "Lens", "LENS", "redshift", "Redshift", "spectr", "Spectr", "2dF", "6dF", "DESI", "merg", "interact", "Zoo", "ring")
            return {"mirror": mirror, "radius_arcsec": 10, "n_tables": len(names), "tables": [f"{a} {b}" for a, b in names],
                    "flagged": [f"{a} {b}" for a, b in names if any(k in b for k in kw)]}
        return f

    def vizier_targeted(mirror):
        def f():
            per, ctl = {}, {}
            for cat, (cra, cde) in viz_controls.items():
                rr = http_get(f"{mirror}/viz-bin/asu-tsv", params={"-source": cat, "-c": f"{cra} {cde}", "-c.rs": "30", "-out.add": "_r"}, timeout_s=120)
                ctl[cat] = len(viz_rows(rr.text))
                if ctl[cat] < 1:
                    raise RuntimeError(f"control object not returned by {cat}")
            for lab, cat in viz_cats.items():
                rr = http_get(f"{mirror}/viz-bin/asu-tsv", params={"-source": cat, "-c": f"{ra} {dec}", "-c.rs": "60", "-out.add": "_r"}, timeout_s=120)
                try:
                    rows = viz_rows(rr.text)
                    per[lab] = {"cat": cat, "status": "OK", "n_data_rows_60as": len(rows), "first_rows": rows[:3]}
                except RuntimeError as ex:
                    per[lab] = {"cat": cat, "status": "UNCHECKED", "error": str(ex)}
            return {"mirror": mirror, "radius_arcsec": 60, "controls_rows_30as": ctl, "per_catalogue_60as": per,
                    "n_unchecked": int(sum(v["status"] != "OK" for v in per.values()))}
        return f
    for kind, fn in (("vizier_all_catalogues", vizier_all), ("vizier_targeted_catalogues", vizier_targeted)):
        run(f"{kind}_cds", fn("https://vizier.cds.unistra.fr"))
        if res["checks"][f"{kind}_cds"]["status"] != "OK":
            run(f"{kind}_cfa_mirror", fn("https://vizier.cfa.harvard.edu"))

    def lenscat():
        r = http_get("https://raw.githubusercontent.com/lenscat/lenscat/main/lenscat/data/catalog.csv", timeout_s=120)
        rows = list(csv.DictReader(io.StringIO(r.text)))
        if len(rows) < 10000:
            raise RuntimeError(f"only {len(rows)} rows")
        hits = sorted([(x["name"], round(sep_arcsec(ra, dec, float(x["RA [deg]"]), float(x["DEC [deg]"])), 1)) for x in rows
                       if abs(float(x["DEC [deg]"]) - dec) < 0.5], key=lambda t: t[1])
        return {"n_rows": len(rows), "hits_within_60as": [h for h in hits if h[1] <= 60], "nearest": hits[0] if hits else None}
    run("lenscat", lenscat)

    def lines2026():
        rec = http_get("https://zenodo.org/api/records/25235257", timeout_s=60).json()
        f_ = [x for x in rec["files"] if x["key"] == "roman_lens_candidates.csv"][0]
        r = http_get(f_["links"]["self"], timeout_s=120)
        rows = list(csv.DictReader(io.StringIO(r.text)))
        hits = sorted([(x.get("name"), x.get("grade"), round(sep_arcsec(ra, dec, float(x["ra"]), float(x["dec"])), 1)) for x in rows], key=lambda t: t[2])
        return {"title": rec["metadata"]["title"], "doi": rec.get("doi"), "publication_date": rec["metadata"].get("publication_date"),
                "n_rows": len(rows), "hits_within_60as": [h for h in hits if h[2] <= 60], "nearest": hits[0] if hits else None,
                "_rows": [(float(x["ra"]), float(x["dec"])) for x in rows]}
    run("lines_2026_zenodo_roman_lens_candidates", lines2026)

    def lines_coverage():
        """Lines et al. publish no footprint file. Proxy: list the public PID 1020 L3 coadds (live S3 listing), group the
        skycells by projection region (e.g. 315m06 = RA 315, Dec -06) and count Lines candidates within 3 deg of each
        region centre. A region with full-size coadds but no candidates was probably outside their search."""
        import xml.etree.ElementTree as ET
        ns = {"s": "http://s3.amazonaws.com/doc/2006-03-01/"}
        keys, cont, pages = [], None, 0
        while True:
            prm = {"list-type": "2", "prefix": "roman/public/1020/L3/", "max-keys": "1000"}
            if cont:
                prm["continuation-token"] = cont
            root = ET.fromstring(http_get(f"{S3}/", params=prm, timeout_s=120).content)
            for c in root.findall("s:Contents", ns):
                keys.append((c.find("s:Key", ns).text, int(c.find("s:Size", ns).text)))
            pages += 1
            if root.find("s:IsTruncated", ns).text != "true":
                break
            cont = root.find("s:NextContinuationToken", ns).text
            if pages > 100:
                raise RuntimeError("more than 100 S3 listing pages; raise the limit")
        cells = {}
        for k, sz in keys:
            m = re.search(r"_(\d{3}[pm]\d{2})(x\d+y\d+)_f\d{3}_coadd\.asdf$", k)
            if m and sz > 100_000_000:
                cells.setdefault(m.group(1), set()).add(m.group(1) + m.group(2))
        if SKYCELL[:6] not in cells:
            raise RuntimeError(f"this skycell's region {SKYCELL[:6]} not found in the listing")
        rec = res["checks"]["lines_2026_zenodo_roman_lens_candidates"]
        if rec.get("status") != "OK":
            raise RuntimeError("Lines list unavailable")
        cand = rec.pop("_rows")
        reg = {}
        for rg, cs in cells.items():
            rra, rde = float(rg[:3]), (1 if rg[3] == "p" else -1) * float(rg[4:6])
            n = sum(sep_arcsec(rra, rde, a, d) <= 3 * 3600 for a, d in cand)
            reg[rg] = {"centre": [rra, rde], "n_full_skycells": len(cs), "n_lines_candidates_within_3deg": int(n)}
        this = reg[SKYCELL[:6]]
        return {"n_s3_keys": len(keys), "n_regions_with_full_coadds": len(reg),
                "n_regions_with_lines_candidates": int(sum(v["n_lines_candidates_within_3deg"] > 0 for v in reg.values())),
                "this_region": SKYCELL[:6], "this_region_info": this, "regions": reg,
                "this_skycell_full_coadd_listed": SKYCELL in cells[SKYCELL[:6]]}
    run("lines_2026_pid1020_coverage", lines_coverage)
    res["checks"].get("lines_2026_zenodo_roman_lens_candidates", {}).pop("_rows", None)

    def skydex_main():
        tmp = pathlib.Path(tempfile.mkdtemp(prefix="skydex_", dir=cache))
        try:
            subprocess.run(["git", "clone", "-q", "--depth", "1", "--filter=blob:none", "--sparse", "--no-checkout",
                            "https://github.com/macrogrants/skydex.git", str(tmp / "s")], check=True, timeout=600)
            subprocess.run(["git", "-C", str(tmp / "s"), "sparse-checkout", "set", "--no-cone", "/findings/*.md",
                            "/findings/code/roman-1020-lens-search-null/r3_real_min.csv"], check=True, timeout=120)
            subprocess.run(["git", "-C", str(tmp / "s"), "checkout", "-q"], check=True, timeout=900)
            sha = subprocess.run(["git", "-C", str(tmp / "s"), "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()
            files = sorted((tmp / "s" / "findings").glob("*.md"))
            hits, text_hits, n_coords = [], {}, 0
            pats = ("J2105", "210514", "316.308", "316.309", "315m06x32y30")
            for p in files:
                t = p.read_text(errors="replace")
                m = re.search(r"ra_deg:\s*([-\d.]+)\s*\n\s*dec_deg:\s*([-\d.]+)", t)
                if m:
                    n_coords += 1
                    s = sep_arcsec(ra, dec, float(m.group(1)), float(m.group(2)))
                    if s <= 600:
                        hits.append((p.name, round(s, 1)))
                for q in pats:
                    if q in t:
                        text_hits.setdefault(q, []).append(p.name)
            if len(files) < 100:
                raise RuntimeError(f"only {len(files)} findings checked out")
            null_csv = tmp / "s" / "findings/code/roman-1020-lens-search-null/r3_real_min.csv"
            scored = None
            if null_csv.exists():
                rows = list(csv.DictReader(io.StringIO(null_csv.read_text())))
                near = []
                for r_ in rows:
                    a, b = r_["k"].split("_")
                    s = sep_arcsec(ra, dec, float(a) / 3600, float(b) / 3600)
                    if s < 60:
                        near.append({"sep_as": round(s, 1), "cell": r_.get("cell")})
                scored = {"n_scored_rows": len(rows), "n_rows_in_skycell": sum(r_.get("cell") == SKYCELL for r_ in rows),
                          "this_galaxy_scored_within_1as": any(x["sep_as"] < 1.0 for x in near), "scored_within_60as": sorted(near, key=lambda x: x["sep_as"])[:5]}
            return {"origin_main_sha": sha, "n_findings_md": len(files), "n_with_coords": n_coords, "hits_within_600as": hits,
                    "text_hits": text_hits, "roman_1020_lens_search_null_scored": scored}
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    run("skydex_origin_main", skydex_main)

    def skydex_prs():
        prs, page = [], 1
        while True:
            r = http_get("https://api.github.com/repos/macrogrants/skydex/pulls", params={"state": "open", "per_page": 100, "page": page}, timeout_s=60)
            js = r.json()
            prs += js
            if len(js) < 100:
                break
            page += 1
            if page > 10:
                raise RuntimeError("more than 1000 open PRs; raise the page limit")
        hits, text_hits = [], []
        pats = ("J2105", "210514", "316.308", "316.309", "315m06x32y30")
        for pr_ in prs:
            files, fpage = [], 1
            while True:
                fr = http_get(f"https://api.github.com/repos/macrogrants/skydex/pulls/{pr_['number']}/files",
                              params={"per_page": 100, "page": fpage}, timeout_s=60).json()
                files += fr
                if len(fr) < 100:
                    break
                fpage += 1
            txt = (pr_.get("title") or "") + "\n" + (pr_.get("body") or "") + "\n" + "\n".join(x.get("patch") or "" for x in files)
            for m in re.finditer(r"ra_deg:\s*([-\d.]+)\s*\n\+?\s*dec_deg:\s*([-\d.]+)", txt):
                s = sep_arcsec(ra, dec, float(m.group(1)), float(m.group(2)))
                if s <= 600:
                    hits.append((pr_["number"], round(s, 1)))
            if any(q in txt for q in pats):
                text_hits.append(pr_["number"])
        return {"n_open_prs": len(prs), "pr_numbers": [p["number"] for p in prs], "coord_hits_within_600as": hits, "text_hits": text_hits}
    run("skydex_open_prs", skydex_prs)

    def arxiv_query(params):
        """One arXiv API call, parsed per <entry> with an XML parser (never a regex across elements)."""
        import xml.etree.ElementTree as ET
        ns = {"a": "http://www.w3.org/2005/Atom", "os": "http://a9.com/-/spec/opensearch/1.1/"}
        t = http_get("https://export.arxiv.org/api/query?" + urllib.parse.urlencode(params), timeout_s=120).text
        root = ET.fromstring(t)
        ents = root.findall("a:entry", ns)
        n_tags = len(re.findall(r"<entry[ >]", t))
        if len(ents) != n_tags:
            raise RuntimeError(f"parser saw {len(ents)} entries, feed has {n_tags} <entry> tags")
        tot = root.find("os:totalResults", ns)
        rows = []
        for e in ents:
            g = lambda tag: re.sub(r"\s+", " ", (e.find(f"a:{tag}", ns).text or "")).strip()  # noqa: E731
            rows.append({"id": g("id").split("/abs/")[-1], "published": g("published")[:10], "title": g("title"), "summary": g("summary")})
        time.sleep(4)
        return {"total_results": int(tot.text) if tot is not None else None, "rows": rows}

    def arxiv():
        known = arxiv_query({"id_list": ARXIV_KNOWN_ID, "max_results": "5"})
        ok = (len(known["rows"]) == 1 and known["rows"][0]["id"].startswith(ARXIV_KNOWN_ID)
              and all(w in known["rows"][0]["title"].lower() for w in ARXIV_KNOWN_TITLE_WORDS))
        if not ok:
            raise RuntimeError(f"known-answer test failed for id_list={ARXIV_KNOWN_ID}: {json.dumps(known['rows'])[:300]}")
        out = {"known_answer_test": {"id_list": ARXIV_KNOWN_ID, "returned": f"{known['rows'][0]['id']} {known['rows'][0]['title']}", "pass": True}}
        pat = re.compile(r"J2105|210514|316\.30|J2105-07")
        for label, q in (("roman_and_lens_by_date", "all:Roman AND all:lens"),
                         ("strong_lens_roman_by_date", 'abs:"strong lens" AND abs:Roman'),
                         ("lensed_quasar_gaia_by_date", 'abs:"lensed quasar" AND abs:Gaia'),
                         ("name_J2105-0720", 'all:"J2105-0720"'), ("name_J210514", "all:J210514"), ("name_J2105-07", 'all:"J2105-07"')):
            r = arxiv_query({"search_query": q, "sortBy": "submittedDate", "sortOrder": "descending", "start": "0", "max_results": "200"})
            while r["total_results"] is not None and len(r["rows"]) < r["total_results"]:
                if len(r["rows"]) >= 1000:
                    raise RuntimeError(f"arXiv query {q!r} has {r['total_results']} results; refusing to page past 1000")
                nxt = arxiv_query({"search_query": q, "sortBy": "submittedDate", "sortOrder": "descending", "start": str(len(r["rows"])), "max_results": "200"})
                if not nxt["rows"]:
                    raise RuntimeError(f"arXiv query {q!r}: empty page at start={len(r['rows'])} of {r['total_results']}")
                r["rows"] += nxt["rows"]
            if r["total_results"] is not None and len(r["rows"]) != r["total_results"]:
                raise RuntimeError(f"arXiv query {q!r}: parsed {len(r['rows'])} of {r['total_results']}")
            out[label] = {"query": q, "total_results": r["total_results"], "n_parsed": len(r["rows"]),
                          "newest": r["rows"][0]["published"] if r["rows"] else None,
                          "entries": [f"{x['published']} {x['id']} {x['title'][:110]}" for x in r["rows"][:25]],
                          "mention_this_object": [x["id"] for x in r["rows"] if pat.search(x["title"] + " " + x["summary"])],
                          "lines2026_in_list": any(x["id"].startswith(ARXIV_KNOWN_ID) for x in r["rows"]),
                          "ids": [x["id"] for x in r["rows"]]}
        out["n_entries_mentioning_this_object"] = int(sum(len(v["mention_this_object"]) for k, v in out.items() if isinstance(v, dict) and "mention_this_object" in v))
        out["scope_note"] = "titles and abstracts only (the arXiv API has no full-text search)"
        return out
    run("arxiv", arxiv)

    def eprint_texts(arxiv_id, max_bytes=80_000_000):
        """Text files (.tex, .csv, .txt, .dat, .tab) of an arXiv e-print (gzip tar, gzip file or bare text), read in memory;
        nothing is extracted to disk or executed."""
        import gzip
        import tarfile
        r = http_get(f"https://export.arxiv.org/e-print/{arxiv_id}", timeout_s=300)
        raw = r.content
        time.sleep(4)
        if len(raw) > max_bytes:
            raise RuntimeError(f"e-print {arxiv_id} is {len(raw)} bytes; limit {max_bytes}")
        out = {}
        try:
            with tarfile.open(fileobj=io.BytesIO(raw), mode="r:*") as tf:
                for m in tf.getmembers():
                    if m.isfile() and m.name.lower().endswith((".tex", ".csv", ".txt", ".dat", ".tab")) and m.size < 50_000_000:
                        out[m.name] = tf.extractfile(m).read().decode("utf-8", "replace")
        except tarfile.ReadError:
            try:
                t = gzip.decompress(raw).decode("utf-8", "replace")
            except OSError:
                t = raw.decode("utf-8", "replace") if raw[:5] != b"%PDF-" else None
            if t is None:
                raise RuntimeError(f"e-print {arxiv_id} is a PDF only (no source)")
            out["main"] = t
        return out

    def jname_radec(j):
        m = re.match(r"J(\d{2})(\d{2})(\d{2}(?:\.\d+)?)([+-])(\d{2})(\d{2})(\d{2}(?:\.\d+)?)", j)
        if not m:
            return None
        h, mi, se, sg, d, dm, ds = m.groups()
        return (15 * (int(h) + int(mi) / 60 + float(se) / 3600), (1 if sg == "+" else -1) * (int(d) + int(dm) / 60 + float(ds) / 3600))

    def prior_paper():
        """The candidate table of arXiv:2612.33956 (grade A rows in the e-print source): parse every row, check each row's
        J-name against its listed RA/Dec (parser control), match this galaxy by position, and check a different listed
        object (f21-A02, another field) by name. Only the matched row is recorded."""
        meta = arxiv_query({"id_list": PRIOR_PAPER["arxiv"], "max_results": "5"})
        if len(meta["rows"]) != 1 or not all(w in meta["rows"][0]["title"].lower() for w in PRIOR_PAPER["title_words"]):
            raise RuntimeError(f"arXiv id_list={PRIOR_PAPER['arxiv']} did not return the expected paper")
        texts = eprint_texts(PRIOR_PAPER["arxiv"])
        rx = re.compile(r"^\s*([A-Za-z][\w-]*-([ABC])\d+)\s*&\s*(J\d{6}\.\d+[+-]\d{6}\.\d+)\s*&\s*([^&]*?)\s*&\s*([\d.]+)\s*&\s*\$?([+-]?[\d.]+)\$?\s*&\s*([\d.]+)\s*&\s*([^\\&]*?)\s*\\\\", re.M)
        rows = []
        for t in texts.values():
            for m in rx.finditer(t):
                rows.append({"id": m.group(1), "grade": m.group(2), "jname": m.group(3), "field": m.group(4), "ra": float(m.group(5)),
                             "dec": float(m.group(6)), "score": float(m.group(7)), "rank": m.group(8)})
        if len(rows) < 20:
            raise RuntimeError(f"only {len(rows)} candidate rows parsed from the e-print")
        bad = [r_["id"] for r_ in rows if sep_arcsec(*jname_radec(r_["jname"]), r_["ra"], r_["dec"]) > 1.0]
        if bad:
            raise RuntimeError(f"{len(bad)} rows whose J-name disagrees with RA/Dec by > 1 arcsec")
        ctl = [r_ for r_ in rows if r_["id"] == "f21-A02"]
        if len(ctl) != 1:
            raise RuntimeError("control row f21-A02 not found")
        hits = sorted(({**r_, "sep_arcsec": round(sep_arcsec(ra, dec, r_["ra"], r_["dec"]), 2)} for r_ in rows
                       if sep_arcsec(ra, dec, r_["ra"], r_["dec"]) <= 5.0), key=lambda r_: r_["sep_arcsec"])
        text_hits = sorted({k for k, t in texts.items() if any(h["id"] in t for h in hits)})
        return {"arxiv": meta["rows"][0]["id"], "title": meta["rows"][0]["title"], "submitted": meta["rows"][0]["published"],
                "n_rows_parsed": len(rows), "grades_parsed": sorted({r_["grade"] for r_ in rows}),
                "jname_position_control": {"n_rows_checked": len(rows), "n_disagree_gt_1as": 0},
                "control_row": {"id": "f21-A02", "found": True, "jname_matches_position": True},
                "match_within_5as": hits, "files_mentioning_match": text_hits,
                "scope": "grade A table in the e-print source; the full table (grades A-C) is at CDS"}
    run("prior_paper_arxiv_2612_33956", prior_paper)

    def zenodo_prior():
        rec = http_get(f"https://zenodo.org/api/records/{PRIOR_PAPER['zenodo_record']}", timeout_s=60).json()
        return {"title": rec["metadata"]["title"], "doi": rec.get("doi"), "created": rec.get("created", "")[:10],
                "publication_date": rec["metadata"].get("publication_date"), "n_files": len(rec.get("files", []))}
    run("prior_paper_zenodo", zenodo_prior)

    def eprint_scan():
        """Source files of every paper returned by the 'strong lens' + Roman arXiv query (newest first, at most 20):
        search for this galaxy's name stems and for RA/Dec pairs within 5 arcsec. The known paper is the positive control."""
        a_ = res["checks"].get("arxiv", {})
        if a_.get("status") != "OK":
            raise RuntimeError("arXiv query failed")
        ids = a_["strong_lens_roman_by_date"]["ids"][:20]
        if not any(i.startswith(PRIOR_PAPER["arxiv"]) for i in ids):
            raise RuntimeError("the known paper is not in the query result (positive control failed)")
        pair = re.compile(r"(?<![\d.])(3\d{2}\.\d{3,})\D{1,40}?(-?\d{1,2}\.\d{3,})")
        per = {}
        for i in ids:
            try:
                texts = eprint_texts(i)
            except Exception as ex:  # noqa: BLE001  (one paper unreadable: recorded, not clear)
                per[i] = {"status": "UNCHECKED", "error": f"{type(ex).__name__}: {str(ex)[:150]}"}
                continue
            name_hits = sorted({k for k, t in texts.items() if re.search(r"J2105(1[34])|210514", t)})
            pos = 0
            for t in texts.values():
                for m in pair.finditer(t):
                    try:
                        if sep_arcsec(ra, dec, float(m.group(1)), float(m.group(2))) <= 5.0:
                            pos += 1
                    except ValueError:
                        continue
            per[i] = {"status": "OK", "n_text_files": len(texts), "files_with_name_hit": name_hits, "n_position_pairs_within_5as": pos}
        ctl = next(v for k, v in per.items() if k.startswith(PRIOR_PAPER["arxiv"]))
        if ctl.get("status") != "OK" or not (ctl["files_with_name_hit"] or ctl["n_position_pairs_within_5as"]):
            raise RuntimeError("positive control: the known paper's source was not matched")
        return {"query": a_["strong_lens_roman_by_date"]["query"], "n_papers": len(ids), "papers": per,
                "papers_matching": sorted(k for k, v in per.items() if v.get("status") == "OK" and (v["files_with_name_hit"] or v["n_position_pairs_within_5as"])),
                "n_unchecked": int(sum(v["status"] != "OK" for v in per.values()))}
    run("arxiv_eprint_scan", eprint_scan)

    def eso():
        """ESO archive: raw science frames pointed within 30" (dbo.raw) and phase-3 products within 10" (ivoa.ObsCore)."""
        B_ = 30 / 3600
        q1 = (f"SELECT dp_id, instrument, prog_id, prog_title, object, date_obs, exposure, dp_tech, ra, dec FROM dbo.raw "
              f"WHERE ra BETWEEN {ra - B_ / math.cos(math.radians(dec))} AND {ra + B_ / math.cos(math.radians(dec))} "
              f"AND dec BETWEEN {dec - B_} AND {dec + B_} AND dp_cat='SCIENCE'")
        raw = tap(ESO_TAP, q1, timeout_s=180)
        for r_ in raw:
            r_["sep_as"] = round(sep_arcsec(ra, dec, float(r_["ra"]), float(r_["dec"])), 2)
        q2 = (f"SELECT obs_collection, instrument_name, dataproduct_type, target_name, s_ra, s_dec FROM ivoa.ObsCore "
              f"WHERE INTERSECTS(s_region, CIRCLE('ICRS', {ra}, {dec}, {10 / 3600}))=1")
        p3 = tap(ESO_TAP, q2, timeout_s=180)
        coll = {}
        for r_ in p3:
            k_ = f"{r_['obs_collection']}/{r_['instrument_name']}/{r_['dataproduct_type']}"
            coll[k_] = coll.get(k_, 0) + 1
        return {"raw_science_within_30as": sorted(raw, key=lambda r_: r_["sep_as"]), "n_raw_science_within_30as": len(raw),
                "spectra_raw": [r_ for r_ in raw if "SPECTRUM" in (r_.get("dp_tech") or "").upper()],
                "phase3_within_10as_by_collection": coll,
                "n_phase3_spectra_within_10as": int(sum(v for k_, v in coll.items() if k_.endswith("/spectrum")))}
    run("eso_archive", eso)

    def gaia_dr3():
        """Gaia DR3 sources within 20" (ESA archive TAP): is either knot, or anything on the arcs, a Gaia source?"""
        q = (f"SELECT source_id, ra, dec, phot_g_mean_mag FROM gaiadr3.gaia_source WHERE "
             f"1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{20 / 3600}))")
        r = http_get("https://gea.esac.esa.int/tap-server/tap/sync", data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q},
                     timeout_s=120)
        if not r.text.lstrip().lower().startswith("source_id"):
            raise RuntimeError("Gaia TAP reply is not a CSV table: " + r.text[:120])
        rows = list(csv.DictReader(io.StringIO(r.text)))
        for r_ in rows:
            r_["sep_as"] = round(sep_arcsec(ra, dec, float(r_["ra"]), float(r_["dec"])), 2)
        rows.sort(key=lambda r_: r_["sep_as"])
        return {"radius_arcsec": 20, "n_within_20as": len(rows), "rows": rows[:5],
                "nearest_sep_arcsec": rows[0]["sep_as"] if rows else None}
    run("gaia_dr3", gaia_dr3)

    def sdss():
        base = "https://skyserver.sdss.org/dr17/SkyServerWS/SearchTools/SqlSearch"
        q1 = (f"SELECT TOP 3 p.objid, p.ra, p.dec, p.type, z.z, z.zErr, n.distance*60 AS dist_as FROM dbo.fGetNearbyObjEq({ra},{dec},0.2) n "
              f"JOIN PhotoPrimary p ON p.objid=n.objid LEFT JOIN Photoz z ON z.objid=p.objid ORDER BY n.distance")
        q2 = (f"SELECT specobjid, ra, dec, z, class FROM SpecObjAll WHERE ra BETWEEN {ra - 0.01} AND {ra + 0.01} AND dec BETWEEN {dec - 0.01} AND {dec + 0.01}")
        out = {}
        for k, q in (("photoz_nearest", q1), ("spec_36as_box", q2)):
            js = http_get(base, params={"cmd": q, "format": "json"}, timeout_s=90).json()
            if not (isinstance(js, list) and js and isinstance(js[0].get("Rows"), list)):
                raise RuntimeError(f"SDSS SqlSearch gave no Rows for {k}: {str(js)[:120]}")
            out[k] = js[0]["Rows"]
        return out
    run("sdss_dr17", sdss)

    def datalab(q):
        def f():
            r = http_get("https://datalab.noirlab.edu/tap/sync", data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, timeout_s=300)
            if not r.text.strip():
                raise RuntimeError("empty reply")
            if r.text.lstrip().startswith("<"):
                raise RuntimeError(r.text[:300])
            rows = list(csv.DictReader(io.StringIO(r.text)))
            for row in rows:
                a, b = row.get("ra") or row.get("mean_fiber_ra"), row.get("dec") or row.get("mean_fiber_dec")
                if a and b:
                    row["sep_as"] = round(sep_arcsec(ra, dec, float(a), float(b)), 2)
            return {"query": q, "n": len(rows), "rows": sorted(rows, key=lambda r_: r_.get("sep_as", 1e9))[:5]}
        return f
    B = 20 / 3600
    Bra = B / math.cos(math.radians(dec))
    run("desi_dr1_spectra", datalab(f"SELECT targetid, mean_fiber_ra, mean_fiber_dec, z, zwarn, spectype FROM desi_dr1.zpix WHERE "
                                    f"mean_fiber_ra BETWEEN {ra - Bra} AND {ra + Bra} AND mean_fiber_dec BETWEEN {dec - B} AND {dec + B}"))
    run("ls_dr10_photoz", datalab(f"SELECT p.ls_id, t.ra, t.dec, t.type, t.mag_g, t.mag_r, t.mag_z, t.mag_w1, t.mag_w2, p.z_phot_median, "
                                  f"p.z_phot_l68, p.z_phot_u68, p.z_spec FROM ls_dr10.photo_z p JOIN ls_dr10.tractor t ON p.ls_id=t.ls_id "
                                  f"WHERE t.ra BETWEEN {ra - Bra} AND {ra + Bra} AND t.dec BETWEEN {dec - B} AND {dec + B}"))

    def ls_control():
        """Same LS DR10 photo-z query at the SLACS lens J0946+1006 (spectroscopic lens z 0.222): the service must answer."""
        cra, cde, b_ = 146.73617, 10.11461, 2 / 3600
        q = (f"SELECT p.ls_id, t.ra, t.dec, p.z_phot_median FROM ls_dr10.photo_z p JOIN ls_dr10.tractor t ON p.ls_id=t.ls_id "
             f"WHERE t.ra BETWEEN {cra - b_} AND {cra + b_} AND t.dec BETWEEN {cde - b_} AND {cde + b_}")
        r = http_get("https://datalab.noirlab.edu/tap/sync", data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, timeout_s=300)
        rows = list(csv.DictReader(io.StringIO(r.text))) if r.text.strip() and not r.text.lstrip().startswith("<") else []
        if not rows:
            raise RuntimeError("control returned no rows: " + r.text[:200])
        near = min(rows, key=lambda x: sep_arcsec(cra, cde, float(x["ra"]), float(x["dec"])))
        return {"control": "SLACS J0946+1006", "z_phot_median": float(near["z_phot_median"]), "z_spec_lens": 0.222}
    run("ls_dr10_photoz_control", ls_control)
    return res


def host_photoz(g0):
    """Host photometric redshifts from the live LS DR10 and SDSS DR17 queries (nearest object within 1")."""
    out = {}
    c = g0["checks"].get("ls_dr10_photoz", {})
    if c.get("status") == "OK" and c["rows"] and float(c["rows"][0]["sep_as"]) < 1.0:
        r = c["rows"][0]
        out["ls_dr10"] = {"ls_id": r["ls_id"], "sep_as": r["sep_as"], "type": r["type"], "z_phot_median": float(r["z_phot_median"]),
                          "z_phot_l68": float(r["z_phot_l68"]), "z_phot_u68": float(r["z_phot_u68"]),
                          "mag_g": float(r["mag_g"]), "mag_r": float(r["mag_r"]), "mag_z": float(r["mag_z"]), "mag_w1": float(r["mag_w1"])}
    c = g0["checks"].get("sdss_dr17", {})
    if c.get("status") == "OK" and c["photoz_nearest"] and float(c["photoz_nearest"][0]["dist_as"]) < 1.0 and c["photoz_nearest"][0]["z"] is not None:
        r = c["photoz_nearest"][0]
        out["sdss_dr17"] = {"objid": str(r["objid"]), "sep_as": float(r["dist_as"]), "z": float(r["z"]), "zErr": float(r["zErr"])}
    if not out:
        raise RuntimeError("no live host photometric redshift; cannot set the host redshift range")
    lo = min([v["z_phot_l68"] for k, v in out.items() if k == "ls_dr10"] + [v["z"] - v["zErr"] for k, v in out.items() if k == "sdss_dr17"])
    hi = max([v["z_phot_u68"] for k, v in out.items() if k == "ls_dr10"] + [v["z"] + v["zErr"] for k, v in out.items() if k == "sdss_dr17"])
    zl_list = sorted({round(v, 3) for v in ([out["ls_dr10"]["z_phot_median"]] if "ls_dr10" in out else []) + ([out["sdss_dr17"]["z"]] if "sdss_dr17" in out else [])})
    return out, (round(lo, 2), round(hi, 2)), zl_list


# ----------------------------------------------------------------------------------------------- stage 8: figures
def save_webp(fig, path: pathlib.Path, max_bytes=150 * 1024):
    import matplotlib.pyplot as plt
    from PIL import Image
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=fig.dpi, facecolor=fig.get_facecolor(), bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)
    im = Image.open(io.BytesIO(buf.getvalue())).convert("RGB")
    path.parent.mkdir(parents=True, exist_ok=True)
    for q in (86, 80, 72, 64, 56, 48):
        im.save(path, "WEBP", quality=q, method=6)
        if path.stat().st_size <= max_bytes:
            break
    else:
        w, h = im.size
        im.resize((int(w * 0.8), int(h * 0.8)), Image.Resampling.LANCZOS).save(path, "WEBP", quality=60, method=6)
    return {"bytes": int(path.stat().st_size), "size_px": list(Image.open(path).size)}


def display(img, ori):
    """Return the array for imshow(origin='lower') with North up and East left."""
    a = img
    if ori["east_along_plus_x"]:
        a = a[:, ::-1]
    if not ori["north_along_plus_y"]:
        a = a[::-1, :]
    return a


def decorate(ax, n_px, pix, label=None, bar_as=1.0, color="w"):
    """Compass (N up, E left) and scale bar in axes-fraction units on a North-up/East-left panel n_px wide."""
    ax.set_xticks([]); ax.set_yticks([])
    ox, oy, L_ = 0.86, 0.10, 0.12
    ax.annotate("", xy=(ox, oy + L_), xytext=(ox, oy), xycoords="axes fraction", arrowprops=dict(arrowstyle="-|>", color=color, lw=1.4))
    ax.annotate("", xy=(ox - L_, oy), xytext=(ox, oy), xycoords="axes fraction", arrowprops=dict(arrowstyle="-|>", color=color, lw=1.4))
    ax.text(ox, oy + L_ + 0.02, "N", color=color, transform=ax.transAxes, ha="center", va="bottom", fontsize=9, fontweight="bold")
    ax.text(ox - L_ - 0.02, oy, "E", color=color, transform=ax.transAxes, ha="right", va="center", fontsize=9, fontweight="bold")
    frac = bar_as / pix / n_px
    ax.plot([0.06, 0.06 + frac], [0.07, 0.07], color=color, lw=2.5, transform=ax.transAxes)
    ax.text(0.06 + frac / 2, 0.09, f'{bar_as:g}"', color=color, transform=ax.transAxes, ha="center", va="bottom", fontsize=9)
    if label:
        ax.text(0.03, 0.97, label, color=color, transform=ax.transAxes, ha="left", va="top", fontsize=9,
                bbox=dict(facecolor="black", alpha=0.45, lw=0, pad=2))


def asinh_rgb(r, g, b, scale, stretch=0.08):
    st = np.stack([r, g, b], axis=-1)
    return np.clip(np.arcsinh(np.clip(st / scale, -0.5, 60) / stretch) / np.arcsinh(1 / stretch), 0, 1)

def stage_figures(cache, assets, sed, arrays, host, harr, fold, pinv, lens2g, tinfo):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ori = sed["info"]["orientation"]
    pix = sed["info"]["pix_arcsec"]
    x0, y0 = sed["info"]["centre_xy"]
    ix, iy = int(round(x0)), int(round(y0))
    out = {}
    H = 60  # 6.6" field
    s_ = (slice(iy - H, iy + H), slice(ix - H, ix + H))
    pm = arrays["pm"]
    # 1. RGB
    r_, g_, b_ = (pm["f158"] * arrays["ujy"]["f158"])[s_], (pm["f106"] * arrays["ujy"]["f106"])[s_], (pm["f062"] * arrays["ujy"]["f062"])[s_]
    sc = float(np.percentile(r_, 99.7))
    rgb = asinh_rgb(display(r_, ori), display(g_, ori) * 1.15, display(b_, ori) * 1.9, sc, 0.04)
    fig, ax = plt.subplots(figsize=(5.2, 5.2), dpi=110)
    ax.imshow(rgb, origin="lower", interpolation="nearest")
    decorate(ax, 2 * H, pix, f'Roman WFI F158 / F106 / F062 (PSF-matched)  {2 * H * pix:.1f}"')
    out["roman_rgb.webp"] = save_webp(fig, assets / "roman_rgb.webp")
    out["fov_arcsec"] = 2 * H * pix

    def to_disp(x, y, H_=H, ixc=ix, iyc=iy):
        X, Y = x - (ixc - H_), y - (iyc - H_)
        if ori["east_along_plus_x"]:
            X = 2 * H_ - 1 - X
        if not ori["north_along_plus_y"]:
            Y = 2 * H_ - 1 - Y
        return X, Y
    # 2. host-subtracted colour image and the S/N of the Sersic-subtracted 4-band sum
    fig, axs = plt.subplots(1, 2, figsize=(11.0, 5.2), dpi=105)
    resrgb = asinh_rgb(display(arrays["res"]["f158"][s_] * arrays["ujy"]["f158"], ori), display(arrays["res"]["f106"][s_] * arrays["ujy"]["f106"], ori) * 1.15,
                       display(arrays["res"]["f062"][s_] * arrays["ujy"]["f062"], ori) * 1.9, float(np.percentile(arrays["res"]["f158"][s_] * arrays["ujy"]["f158"], 99.7)), 0.08)
    axs[0].imshow(resrgb, origin="lower", interpolation="nearest")
    decorate(axs[0], 2 * H, pix, "F158 / F106 / F062 minus host light (annulus model)")
    hh = HOST_H
    Ws = sum(harr["resid2"][b] for b in WB)[hh - H:hh + H, hh - H:hh + H]
    Yh, Xh = np.indices(Ws.shape)
    far = np.hypot(Xh - H, Yh - H) > 55
    Wsm = ndimage.gaussian_filter(Ws, 1.0)
    snr = Wsm / (1.4826 * np.median(np.abs(Wsm[far] - np.median(Wsm[far]))))
    im = axs[1].imshow(display(snr, ori), origin="lower", cmap="magma", vmin=-3, vmax=float(np.ceil(np.percentile(snr, 99.5))), interpolation="nearest")
    cb = fig.colorbar(im, ax=axs[1], fraction=0.046, pad=0.02)
    cb.set_label("S/N per pixel, F087+F106+F129+F158 minus Sersic host (1 px smoothing)", fontsize=8)
    for k, lab, col in (("upper_knot_xy", "NW knot", "cyan"), ("lower_knot_xy", "SE knot", "cyan"), ("artefact_xy", "detector artefact", "deepskyblue")):
        X, Y = to_disp(*sed["info"][k])
        axs[1].add_patch(plt.Circle((X, Y), 4, fill=False, color=col, lw=1.2))
        axs[1].text(X + 5, Y + 5, lab, color=col, fontsize=8)
    Xc, Yc = to_disp(x0, y0)
    axs[1].plot(Xc, Yc, "+", color="lime", ms=10)
    th = fold["sum_4band_sersic"]["theta_E_arcsec"] / pix
    axs[1].add_patch(plt.Circle((Xc, Yc), th, fill=False, color="w", lw=0.8, ls=":"))
    decorate(axs[1], 2 * H, pix, "+ = light centre; dotted: theta_E (opposite-point test)")
    fig.tight_layout()
    out["roman_arc_residual.webp"] = save_webp(fig, assets / "roman_arc_residual.webp")
    # 3. opposite-point test
    f4 = fold["sum_4band_sersic"]
    pa_ = np.array(f4["pa_deg"]); r_a = np.array(f4["r_arcsec"]); sb_ = np.array(f4["sb_sigma"])
    used = np.array(sorted(f4["pa_used_deg"], key=lambda p: (p + 90) % 360))  # plot order: PA 270 -> 0 -> 70
    iu = np.array([int(np.where(pa_ == p)[0][0]) for p in used])
    jo = (iu + 36) % len(pa_)
    xx_ = (used + 90) % 360 - 90
    fig, axs = plt.subplots(1, 3, figsize=(13.2, 4.3), dpi=100)
    a_ = axs[0]
    a_.plot(xx_, r_a[iu], "o-", color="#2563eb", ms=3.5, label="r(PA), NW arc side")
    a_.plot(xx_, r_a[jo], "o-", color="#06b6d4", ms=3.5, label="r(PA + 180°), SE side")
    a_.plot(xx_, r_a[iu] + r_a[jo], "s-", color="crimson", ms=3.5, label="sum")
    a_.axhline(2 * f4["theta_E_arcsec"], color="crimson", lw=0.8, ls=":")
    a_.set_xlabel("PA (deg East of North; -90 = 270)"); a_.set_ylabel("ridge radius (arcsec)")
    a_.set_title(f'radii: sum = {f4["at_180"]["sum_median_arcsec"]:.3f}" ± {f4["at_180"]["sum_std_arcsec"]:.3f}" (scatter), {f4["n_used"]} PAs', fontsize=9)
    a_.legend(fontsize=7.5)
    a_ = axs[1]
    a_.loglog(sb_[iu], sb_[jo], "o", color="k", ms=4)
    lim = [min(sb_[iu].min(), sb_[jo].min()) * 0.8, max(sb_[iu].max(), sb_[jo].max()) * 1.25]
    a_.plot(lim, lim, color="crimson", lw=0.8, ls=":")
    a_.set_xlabel("peak S/N at PA (NW side)"); a_.set_ylabel("peak S/N at PA + 180°")
    a_.set_title(f'brightness: Spearman {f4["at_180"]["sb_spearman"]:.2f}, scatter {f4["at_180"]["sb_rms_dex"]:.2f} dex', fontsize=9)
    a_ = axs[2]
    D = np.array(FOLD_SHIFTS)
    for key, lab, col in (("sum_4band_sersic", "4-band sum", "k"), ("f158_sersic", "F158", "#b45309"), ("f106_sersic", "F106", "#2563eb"),
                          ("sum_4band_annulus_median_host", "4-band, annulus host", "0.55")):
        a_.plot(D, [fold[key]["by_shift_deg"][str(d)]["sb_rms_dex"] for d in D], "o-", ms=3, color=col, label=lab)
    a_.set_xlabel("angle between the paired points (deg)"); a_.set_ylabel("scatter of brightness ratio (dex)")
    a_.set_title("brightness match against pairing angle (180° = lens prediction)", fontsize=9)
    a_.legend(fontsize=7.5)
    fig.suptitle("Opposite-point test (chosen after seeing the images; a consistency check only)", fontsize=10)
    fig.tight_layout()
    out["fold_test.webp"] = save_webp(fig, assets / "fold_test.webp")
    # 4. pixel-grid lens model
    z = np.load(cache / "pixinv_arrays.npz")
    W, V = z["W"], z["V"]
    run = pinv["runs"]["data_SIE0"]
    mod, src = z["model_data_SIE0"], z["src_data_SIE0"]
    cx, cy = pinv["crop"]["cx"], pinv["crop"]["cy"]
    Y, X = np.indices(W.shape)
    fitm = (np.hypot(X - cx, Y - cy) >= R_IN) & (np.hypot(X - cx, Y - cy) <= R_OUT)
    v = float(np.percentile(W[fitm], 99.5))
    z2 = np.load(cache / "lensfit2g_arrays.npz")
    fig, axs = plt.subplots(2, 3, figsize=(12.4, 8.0), dpi=95)
    panels = [(axs[0, 0], np.where(fitm, W, np.nan), "data: F087+F106+F129+F158 minus Sersic host", "magma", (-0.1 * v, v), "uJy per pixel"),
              (axs[0, 1], np.where(fitm, mod, np.nan), f"SIE on the light centre, pixel-grid source: θ_E = {run['theta_E_arcsec']:.3f}\"", "magma", (-0.1 * v, v), "uJy per pixel"),
              (axs[0, 2], np.where(fitm, (W - mod) / np.sqrt(V), np.nan), f"data - model: χ²/px {run['chi2_per_px_upper']:.1f} (NW arc), {run['chi2_per_px_lower']:.1f} (SE arc)", "RdBu_r", (-5, 5), "residual (sigma)"),
              (axs[1, 1], np.where(z2["fit"], (z2["W"] - z2["model"]) / z2["noise"], np.nan),
               f"two-Gaussian source (annulus host): χ²/px {lens2g['chi2_per_px_upper']:.1f}, {lens2g['chi2_per_px_lower']:.1f}", "RdBu_r", (-5, 5), "residual (sigma)")]
    for a_, img, t, cm, (lo, hi), cl in panels:
        cmap = plt.get_cmap(cm).copy()
        cmap.set_bad("0.85" if cm == "RdBu_r" else "0.45")
        im = a_.imshow(display(img, ori), origin="lower", cmap=cmap, vmin=lo, vmax=hi, interpolation="nearest")
        a_.set_title(t, fontsize=8.5)
        cb = fig.colorbar(im, ax=a_, fraction=0.046, pad=0.02)
        cb.set_label(cl, fontsize=7.5)
        cb.ax.tick_params(labelsize=7)
        decorate(a_, INV_N, pix, None, color="k" if cm == "RdBu_r" else "w")
    a_ = axs[1, 0]
    ssz = INV_SSZ * pix
    ext = INV_NS * ssz / 2
    srcd = src[:, ::-1] if ori["east_along_plus_x"] else src
    srcd = srcd if ori["north_along_plus_y"] else srcd[::-1, :]
    im = a_.imshow(srcd, origin="lower", cmap="magma", extent=[ext, -ext, -ext, ext], vmin=0, vmax=float(np.percentile(src, 99.8)))
    a_.set_xlim(1.0, -1.0); a_.set_ylim(-1.0, 1.0)
    a_.set_xlabel("arcsec E (source plane)", fontsize=8); a_.set_ylabel("arcsec N", fontsize=8)
    a_.set_title("reconstructed source (same model)", fontsize=8.5)
    cb = fig.colorbar(im, ax=a_, fraction=0.046, pad=0.02)
    cb.set_label("source surface brightness (arb.)", fontsize=7.5)
    a_ = axs[1, 2]
    bd = pinv["non_lens_comparison"]["by_dataset"]
    nlc = pinv["non_lens_comparison"]
    st_ = nlc["dlogE_free_centre_starts_minus_lens_free_4band"]
    bars = [("simulated\nlens", bd["simulated_lens_4band"]["dlogE_lens_minus_lens_free"], None),
            ("4-band,\nlight\ncentre", nlc["dlogE_fixed_centre_minus_lens_free_4band"], None),
            (f"4-band,\nfree\n({len(st_)} starts)", max(st_), (min(st_), max(st_))),
            ("F158,\nfree\n(1 start)", bd["data_f158"]["dlogE_lens_minus_lens_free"], None),
            ("F106,\nfree\n(1 start)", bd["data_f106"]["dlogE_lens_minus_lens_free"], None)]
    for i, (lab_, v, rg) in enumerate(bars):
        col = "0.6" if i == 0 else ("#2563eb" if v > 0 else "#dc2626")
        if rg:
            a_.bar(i, rg[1] - rg[0], bottom=rg[0], color=col, alpha=0.55)
            a_.text(i, rg[1], f"{rg[0]:+.0f} to {rg[1]:+.0f}", ha="center", va="bottom", fontsize=8)
        else:
            a_.bar(i, v, color=col)
            a_.text(i, v, f"{v:+.0f}", ha="center", va="bottom" if v > 0 else "top", fontsize=8)
    a_.axhline(0, color="k", lw=0.8)
    a_.margins(y=0.08)
    a_.set_xticks(range(len(bars)), [b_[0] for b_ in bars], fontsize=8)
    a_.set_ylabel("ln evidence: lens minus lens-free fit", fontsize=8.5)
    a_.set_title("lens vs no lens: not decisive (above 0 favours a lens)", fontsize=8.5)
    fig.suptitle("Lens models on the summed F087+F106+F129+F158 residual (grey: not fitted); N up, E left", fontsize=10)
    fig.tight_layout()
    out["lens_model.webp"] = save_webp(fig, assets / "lens_model.webp")
    # 5. SED with real filter curves
    fig, ax = plt.subplots(figsize=(8.6, 5.4), dpi=105)
    w, T, _ = load_throughputs(cache)
    lam = [tinfo[b]["pivot_um"] for b in BANDS]
    ax2 = ax.twinx()
    for b in BANDS:
        ax2.plot(w, T[b] / T[b].max(), color="0.6", lw=0.9)
        ax2.text(tinfo[b]["pivot_um"], 1.04, b.upper(), ha="center", va="bottom", fontsize=7, color="0.4")
    ax2.set_ylim(0, 4.2)
    ax2.set_yticks([])
    ru, rl = sed["info"]["r_upper_px"] * pix, sed["info"]["r_lower_px"] * pix
    keys = (("upper_arc", f"NW arc (r = {ru:.2f}\")", "#2563eb"), ("lower_arc", f"SE arc (r = {rl:.2f}\")", "#06b6d4"),
            ("host_at_upper_r", "host light at the NW-arc radius", "#d97706"), ("host_at_lower_r", "host light at the SE-arc radius", "#b45309"))
    for k, lab, col in keys:
        m = [sed["phot"][k]["bands"][b]["ab"] for b in BANDS]
        e = [sed["phot"][k]["bands"][b]["ab_err"] for b in BANDS]
        ax.errorbar(lam, m, yerr=e, color=col, marker="o", ms=4, lw=1.3, capsize=2, label=lab, zorder=3)
    lo_m = min(min(sed["phot"][k]["bands"][b]["ab"] for b in BANDS) for k, _, _ in keys)
    hi_m = max(max(sed["phot"][k]["bands"][b]["ab"] for b in BANDS) for k, _, _ in keys)
    ax.set_ylim(hi_m + 1.6, lo_m - 0.4)
    ax.set_xlim(0.45, 2.4)
    ax.set_xlabel("observed wavelength (micron); grey curves = Roman WFI SCA01 throughputs (normalised)")
    ax.set_ylabel("AB magnitude in arc / host-light masks")
    ax.legend(fontsize=8, loc="lower right", bbox_to_anchor=(1.0, 0.27))
    ax.set_title("Arc SEDs vs host light at the same radii (PSF-matched, 7 Roman bands)", fontsize=9.5)
    out["roman_sed.webp"] = save_webp(fig, assets / "roman_sed.webp")
    return out


def sha256_file(p: pathlib.Path) -> str:
    import hashlib
    return hashlib.sha256(p.read_bytes()).hexdigest()




def merge_gate0_rounds(g0, g0b):
    """Each source reports its latest answered round; a source that never answered stays UNCHECKED."""
    out = {"rounds_utc": [g0["when_utc"], g0b["when_utc"]], "ra": g0["ra"], "dec": g0["dec"], "not_queried": g0["not_queried"]}
    keys = sorted(set(g0["checks"]) | set(g0b["checks"]))
    out["status_by_round"] = {k: [g0["checks"].get(k, {}).get("status"), g0b["checks"].get(k, {}).get("status")] for k in keys}
    merged = {}
    for k in keys:
        r1, r2 = g0["checks"].get(k, {}), g0b["checks"].get(k, {})
        if r2.get("status") == "OK":
            merged[k] = {**r2, "answered_in_round": 2}
        elif r1.get("status") == "OK":
            merged[k] = {**r1, "answered_in_round": 1, "round2": {"status": r2.get("status"), "error": r2.get("error")}}
        else:
            merged[k] = {**r2, "answered_in_round": None, "round1_error": r1.get("error")}
    out["checks"] = merged
    out["note_rounds"] = "each source reports its latest answered round; the host redshift range uses both rounds' answers"
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--data-dir", type=pathlib.Path, default=pathlib.Path("roman_315m06x32y30_cache"))
    ap.add_argument("--out-json", type=pathlib.Path, default=HERE / "results.json")
    ap.add_argument("--assets-dir", type=pathlib.Path, default=HERE.parent.parent / "assets" / SLUG)
    ap.add_argument("--starts", type=int, default=40, help="random starts per model for the two-Gaussian-source fit")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--keep-downloads", action="store_true")
    a = ap.parse_args()
    t0 = time.time()
    me = pathlib.Path(__file__).resolve()
    import scipy
    run_info = {"script": me.name, "script_sha256": sha256_file(me), "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "python": sys.version.split()[0], "isolated_mode": bool(sys.flags.isolated), "numpy": np.__version__, "scipy": scipy.__version__,
                "args": {"starts": a.starts, "workers": a.workers, "keep_downloads": a.keep_downloads}}
    log("run", run_info)
    cache = a.data_dir.resolve()
    cache.mkdir(parents=True, exist_ok=True)
    reused = stage_cut(cache, a.keep_downloads)
    run_info["reused_cache_bands"] = reused
    run_info["reused_cache"] = bool(reused)
    psf = stage_psf(cache)
    sed, arrays = stage_sed(cache, psf)
    ra_c, dec_c = sed["info"]["centre_radec"]
    g0 = gate0(cache, ra_c, dec_c)
    hii = stage_hii(cache, sed)
    host, harr = stage_host(cache, sed, arrays, a.workers)
    fold = stage_fold(sed, arrays, host, harr)
    job = lens2g_prep(cache, sed, arrays, psf, a.starts)
    pinv, full = stage_pixinv(cache, sed, arrays, host, harr, job, a.workers)
    lens2g, m2g = lens2g_post(job, pinv.pop("two_gaussian"), sed, arrays)
    np.savez_compressed(cache / "lensfit2g_arrays.npz", W=job["W"], noise=job["noise"], fit=job["fit"],
                        model=m2g[job["iy0"]:job["iy0"] + 2 * HALF, job["ix0"]:job["ix0"] + 2 * HALF])
    knot = stage_knot_ratio(sed, arrays, harr, host, {**full, "two_gaussian_L3": m2g})
    w_, T_, tinfo = load_throughputs(cache)
    # second Gate 0 round, after the model fits
    g0b = gate0(cache, ra_c, dec_c)
    gate = merge_gate0_rounds(g0, g0b)
    zp, zhost, zl_list = host_photoz(gate)
    mass = stage_mass(host, pinv["runs"]["data_SIE0"]["theta_E_arcsec"], zl_list, list(Z_SOURCE_GRID))
    figs = stage_figures(cache, a.assets_dir, sed, arrays, host, harr, fold, pinv, lens2g, tinfo)
    ext_p = HERE / "external_results.json"
    external = {"file": ext_p.name, "sha256": sha256_file(ext_p), "content": json.loads(ext_p.read_text())}
    ori = sed["info"]["orientation"]
    pixs = sed["info"]["pix_arcsec"]

    def geo(k):
        return {"r_arcsec": sed["info"][k.replace("_xy", "_r_arcsec")], "pa_deg_east_of_north": sed["info"][k.replace("_xy", "_pa_deg")]}
    out = {
        "run": run_info,
        "object": {"name_ra_dec_from": "F158 light centroid through the stored L3 gwcs grid", "ra_deg": ra_c, "dec_deg": dec_c,
                   "skycell": SKYCELL, "stamp_centre_xy_in_skycell": json.loads((cache / "stamps" / "f158_meta.json").read_text())["cand_xy"]},
        "inputs": {"l3_keys": {b: L3_KEYS[b][0] for b in BANDS}, "effarea_url": EFFAREA_URL},
        "orientation": ori, "pixel_scale_arcsec": pixs, "psf": psf,
        "geometry": {"r_upper_arc_arcsec": sed["info"]["r_upper_px"] * pixs, "r_lower_arc_arcsec": sed["info"]["r_lower_px"] * pixs,
                     "upper_knot": geo("upper_knot_xy"), "lower_knot": geo("lower_knot_xy"), "artefact": geo("artefact_xy"), "artefact_check": sed["info"]["artefact_check"],
                     "knot_pair_opening_angle_deg": sed["info"]["knot_pair_opening_angle_deg"],
                     "half_knot_separation_arcsec": 0.5 * math.hypot(sed["info"]["upper_knot_xy"][0] - sed["info"]["lower_knot_xy"][0],
                                                                     sed["info"]["upper_knot_xy"][1] - sed["info"]["lower_knot_xy"][1]) * pixs,
                     "host_q_moments": sed["info"]["q_host"], "n_pix": sed["info"]["npix"]},
        "photometry": {k: {b: {kk: r4(vv) for kk, vv in v.items()} for b, v in d["bands"].items()} for k, d in sed["phot"].items()},
        "sed_tests": r4(sed["tests"]), "trail_f106": r4(sed["trail_f106"]), "hii_ring_test": hii,
        "host_light": host, "opposite_point_test": fold, "pixel_source_lens": pinv, "two_gaussian_source_lens": lens2g,
        "knot_flux_ratio": knot, "host_photoz_live": zp, "host_z_range_68": list(zhost), "zl_list": zl_list, "mass": mass,
        "gate0": gate, "figures": figs, "external": external, "throughputs": tinfo,
    }
    out["runtime_s"] = time.time() - t0
    out["run"]["finished_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    a.out_json.parent.mkdir(parents=True, exist_ok=True)
    a.out_json.write_text(json.dumps(jsonable_deep(out), indent=1, default=float) + "\n")
    log("wrote", a.out_json, f"{time.time() - t0:.0f}s")


def jsonable_deep(x):
    """numpy scalars and arrays to plain JSON types, with no truncation (results.json holds every number)."""
    if isinstance(x, dict):
        return {str(k): jsonable_deep(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [jsonable_deep(v) for v in x]
    if isinstance(x, np.ndarray):
        return jsonable_deep(x.tolist())
    if isinstance(x, np.generic):
        return x.item()
    if isinstance(x, float) and not math.isfinite(x):
        return None
    return x


if __name__ == "__main__":
    main()

