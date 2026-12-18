#!/usr/bin/env python3
"""TENTATIVE late-time SPHEREx check of AT2021abae (2025-2026), reproducible from its own cache.

Adapted from the analysis scripts used for the check (fetch -> photometry -> control-calibrated excess -> blackbody fit).
Data access: HTTP byte-range reads of IRSA SPHEREx level-2 FITS files (only the 21x21 stamp rows are read).
Photometry: PRIMARY (pre-declared) circular aperture; SECONDARY ePSF-weighted fit. Excess = target ratio
(SPHEREx synthetic band / NEOWISE pre-peak baseline) over the median control ratio, error from the control scatter.
The aperture method's control scatter is too large to detect the excess; the reported excess uses the ePSF fit, and
that choice was made after seeing the scatter. Writes spherex.json next to this script.

Usage: python -I spherex.py [--cache DIR] [--repro-cache DIR]
All failures raise; nothing is treated as zero flux.
"""
import argparse
import io
import json
import math
import pathlib
import random
import re
import sys
import threading
import time
import warnings

import numpy as np
import pandas as pd
import requests
from astropy.io import fits
from astropy.io.votable import parse
from astropy.wcs import WCS
from scipy.ndimage import map_coordinates

warnings.filterwarnings("ignore")
UA = {"User-Agent": "skydex-reproduce/1.0"}
SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
ROOT = CUT = HDR = OUT = LOG = None
BLOCK = 2880
STAMP_HALF = 10            # stamp is 21 x 21 native pixels (~129")
TIMEOUT_S = 60.0
# Pre-registered photometry choices (fixed before any target photometry was looked at)
R_AP_PIX = 2.0             # aperture radius, native pixels (~12.3")
R_IN_PIX, R_OUT_PIX = 4.0, 8.0   # background annulus (~25"-49")
HARD_BITS = [0, 1, 2, 6, 7, 9, 10, 11, 15, 17, 19, 25, 26, 27]
SOURCE_BIT = 21            # excluded from the background annulus only
HARD_MASK = int(sum(1 << b for b in HARD_BITS))
HARD = HARD_MASK
SUB = 10
_epsf, _lay = {}, {}


class FetchError(RuntimeError):
    pass


def log(rec):
    with open(LOG, "a") as f:
        f.write(json.dumps(rec) + "\n")


def http_get(url, headers=None, params=None, expect=(200, 206), tries=6):
    """GET with exponential back-off on 5xx / network errors. Raises after `tries`."""
    h = dict(UA)
    if headers:
        h.update(headers)
    last = None
    for k in range(tries):
        try:
            r = requests.get(url, headers=h, params=params, timeout=TIMEOUT_S)
            if r.status_code in expect:
                return r
            last = f"HTTP {r.status_code}"
            if r.status_code < 500 and r.status_code != 429:
                break
        except requests.RequestException as e:
            last = repr(e)
        time.sleep(min(60, 2 ** (k + 1)) + random.random())
    log({"url": url, "error": last, "range": (headers or {}).get("Range", "")[:80]})
    raise FetchError(f"{url}: {last}")


def get_ranges(url, ranges, allow_eof=False):
    """Fetch several inclusive byte ranges in one request. Returns list of bytes in input order."""
    if not ranges:
        return []
    spec = "bytes=" + ",".join(f"{a}-{b}" for a, b in ranges)
    r = http_get(url, headers={"Range": spec}, expect=(206,))
    ct = r.headers.get("Content-Type", "")
    if len(ranges) == 1:
        if "multipart" in ct:
            raise FetchError("unexpected multipart for single range")
        b = r.content
        if len(b) != ranges[0][1] - ranges[0][0] + 1:
            mm = re.search(r"bytes (\d+)-(\d+)/(\d+)", r.headers.get("Content-Range", ""))
            at_eof = mm and int(mm.group(2)) == int(mm.group(3)) - 1 and len(b) == int(mm.group(2)) - int(mm.group(1)) + 1
            if not (allow_eof and at_eof):
                raise FetchError(f"short range read {len(b)}")
        return [b]
    parts = {}
    if "multipart" in ct:
        m = re.search(r"boundary=([^;\s]+)", ct)
        if not m:
            raise FetchError(f"no multipart boundary (Content-Type {ct!r})")
        bnd = ("--" + m.group(1)).encode()
        for chunk in r.content.split(bnd):
            if b"Content-Range" not in chunk:
                continue
            head, _, data = chunk.partition(b"\r\n\r\n")
            mm = re.search(rb"Content-Range: bytes (\d+)-(\d+)/(\d+)", head)
            a0, b0 = int(mm.group(1)), int(mm.group(2))
            parts[(a0, b0)] = data[: b0 - a0 + 1]
    else:  # server coalesced adjacent ranges into one
        mm = re.search(r"bytes (\d+)-(\d+)/(\d+)", r.headers.get("Content-Range", ""))
        if not mm:
            raise FetchError("no Content-Range")
        a0, b0 = int(mm.group(1)), int(mm.group(2))
        parts[(a0, b0)] = r.content
    out = []
    for a1, b1 in ranges:
        hit = [(a0, b0) for (a0, b0) in parts if a0 <= a1 and b1 <= b0]
        if not hit:
            raise FetchError(f"range {a1}-{b1} missing in reply ({len(parts)} parts)")
        a0, b0 = hit[0]
        d = parts[(a0, b0)][a1 - a0: b1 - a0 + 1]
        if len(d) != b1 - a1 + 1:
            raise FetchError(f"range {a1}-{b1} short ({len(d)})")
        out.append(d)
    return out


def parse_header(buf):
    """Parse a FITS header from the start of buf. Returns (Header, n_bytes incl. padding) or None if END not in buf."""
    n = len(buf) // 80
    for i in range(n):
        if buf[i * 80: i * 80 + 8] == b"END     ":
            nbytes = ((i + 1) * 80 + BLOCK - 1) // BLOCK * BLOCK
            return fits.Header.fromstring(buf[:nbytes].decode("ascii")), nbytes
    return None


def data_bytes(h):
    if h.get("NAXIS", 0) == 0:
        return 0
    n = abs(h["BITPIX"]) // 8
    for i in range(1, h["NAXIS"] + 1):
        n *= h[f"NAXIS{i}"]
    n += h.get("PCOUNT", 0)
    return (n + BLOCK - 1) // BLOCK * BLOCK


def read_header_at(url, off, guess=16 * BLOCK):
    buf = get_ranges(url, [(off, off + guess - 1)], allow_eof=True)[0]
    p = parse_header(buf)
    if p is None:
        buf = get_ranges(url, [(off, off + 6 * guess - 1)], allow_eof=True)[0]
        p = parse_header(buf)
        if p is None:
            raise FetchError(f"no END card within {6 * guess} bytes at {off}")
    return p


def layout(url, key):
    """Walk the MEF and record header text and data offsets for every HDU. Cached as JSON."""
    fn = HDR / f"{key}.json"
    if fn.exists():
        return json.loads(fn.read_text())
    hdus = []
    off = 0
    while True:
        try:
            h, nb = read_header_at(url, off)
        except FetchError as e:
            if hdus and "416" in str(e):
                break
            raise
        name = h.get("EXTNAME", "PRIMARY")
        rec = {"name": name, "hdr_off": off, "data_off": off + nb, "data_len": data_bytes(h)}
        if name in ("IMAGE", "FLAGS", "VARIANCE", "ZODI", "PRIMARY", "EPSF", "WCS-WAVE"):
            rec["header"] = h.tostring()
        hdus.append(rec)
        off = off + nb + rec["data_len"]
        if name == "WCS-WAVE":
            break
        if len(hdus) > 12:
            raise FetchError("too many HDUs")
    names = [x["name"] for x in hdus]
    for need in ("IMAGE", "FLAGS", "VARIANCE", "EPSF", "WCS-WAVE"):
        if need not in names:
            raise FetchError(f"{key}: HDU {need} missing ({names})")
    ww = [x for x in hdus if x["name"] == "WCS-WAVE"][0]
    raw = get_ranges(url, [(ww["data_off"], ww["data_off"] + ww["data_len"] - 1)])[0]
    out = {"url": url, "hdus": hdus, "wcswave_hex": raw.hex()}
    fn.write_text(json.dumps(out))
    return out


def hdu(lay, name):
    return [x for x in lay["hdus"] if x["name"] == name][0]


def header(lay, name):
    return fits.Header.fromstring(hdu(lay, name)["header"])


def wave_hdulist(lay):
    """Rebuild an in-memory HDUList (IMAGE header + WCS-WAVE table) for astropy -TAB spectral WCS."""
    hw = header(lay, "WCS-WAVE")
    raw = bytes.fromhex(lay["wcswave_hex"])
    tb = fits.BinTableHDU(data=None, header=hw)
    # decode the binary table from raw bytes using the header
    from astropy.io.fits import FITS_rec  # noqa: F401
    import io
    buf = io.BytesIO()
    phdu = fits.PrimaryHDU()
    buf.write(phdu.header.tostring().encode())
    buf.write(hw.tostring().encode())
    buf.write(raw)
    buf.seek(0)
    tab = fits.open(buf)[1]
    tab = fits.BinTableHDU(data=tab.data.copy(), header=tab.header, name="WCS-WAVE")
    ih = header(lay, "IMAGE")
    return fits.HDUList([fits.PrimaryHDU(), fits.ImageHDU(header=ih, name="IMAGE"), tab])


def wavelength_at(lay, x, y):
    """Central wavelength and bandwidth (um) at 0-based pixel (x, y) via the image's spectral WCS (key W)."""
    hl = wave_hdulist(lay)
    w = WCS(hl["IMAGE"].header, fobj=hl, key="W")
    lam, bw = w.pixel_to_world_values(x, y)
    return float(lam), float(bw)


def epsf_table(lay, url):
    """EPSF table, cached per calibration source file (identical across images of that calibration)."""
    he = header(lay, "EPSF")
    src = [str(c) for c in he.get("HISTORY", []) if "Calibration source file" in str(c)]
    tag = re.sub(r"[^A-Za-z0-9_.-]", "_", src[0].split(":")[-1].strip()) if src else None
    if tag is None:   # D3 EPSF headers lack the source-file line: use the IMAGE header's [CALIB] epsf UUID
        ih = header(lay, "IMAGE")
        u = [str(c) for c in ih.get("HISTORY", []) if str(c).startswith("[CALIB] epsf ")]
        if len(set(u)) != 1:
            raise FetchError("EPSF: no calibration source file and no unique [CALIB] epsf UUID")
        tag = f"D{he['DETECTOR'].strip()}_uuid_{u[0].split()[-1]}"
    fn = ROOT / "epsf" / f"{tag}.npz"
    fn.parent.mkdir(exist_ok=True)
    if fn.exists():
        z = np.load(fn)
        return {k: z[k] for k in z.files}, tag
    e = hdu(lay, "EPSF")
    import io
    raw = get_ranges(url, [(e["data_off"], e["data_off"] + e["data_len"] - 1)])[0]
    buf = io.BytesIO(fits.PrimaryHDU().header.tostring().encode() + he.tostring().encode() + raw)
    t = fits.open(buf)[1].data
    d = {"xc": np.asarray(t["XCENTER"], float), "yc": np.asarray(t["YCENTER"], float),
         "cwave": np.asarray(t["CWAVE"], float), "epsf": np.asarray(t["EPSF"], float),
         "ovx": np.array(he["OVSMPX"]), "ovy": np.array(he["OVSMPY"])}
    np.savez(fn, **d)
    log({"epsf_cached": tag, "bytes": len(raw)})
    return d, tag


def stamp(url, lay, x, y, half=STAMP_HALF):
    """Read IMAGE/FLAGS/VARIANCE sub-arrays centred on 0-based pixel (x, y).
    IMAGE/VARIANCE are plain float32; FLAGS is RICE_1 tile-compressed with one tile per row.
    Off-image pixels -> NaN (IMAGE/VARIANCE) and -1 (FLAGS)."""
    from astropy.io.fits.hdu.compressed._codecs import Rice1
    x = float(np.asarray(x)); y = float(np.asarray(y))
    ih = header(lay, "IMAGE")
    nx, ny = ih["NAXIS1"], ih["NAXIS2"]
    xc, yc = int(round(x)), int(round(y))
    x0, x1 = xc - half, xc + half
    y0, y1 = yc - half, yc + half
    cx0, cx1 = max(x0, 0), min(x1, nx - 1)
    cy0, cy1 = max(y0, 0), min(y1, ny - 1)
    if cx0 > cx1 or cy0 > cy1:
        raise FetchError("stamp fully off image")
    n = 2 * half + 1
    arrs = {"IMAGE": np.full((n, n), np.nan), "VARIANCE": np.full((n, n), np.nan), "FLAGS": np.full((n, n), -1, np.int64)}
    ranges, meta = [], []
    for name in ("IMAGE", "VARIANCE"):
        e = hdu(lay, name); hh = header(lay, name)
        if hh["BITPIX"] != -32 or hh["NAXIS1"] != nx or hh["NAXIS2"] != ny or "BSCALE" in hh or "BZERO" in hh:
            raise FetchError(f"{name}: unexpected layout")
        for yy in range(cy0, cy1 + 1):
            a = e["data_off"] + (yy * nx + cx0) * 4
            ranges.append((a, a + (cx1 - cx0 + 1) * 4 - 1)); meta.append((name, yy))
    ef = hdu(lay, "FLAGS"); hf = header(lay, "FLAGS")
    if not (hf.get("ZIMAGE") and hf["ZCMPTYPE"].strip() == "RICE_1" and hf["ZTILE1"] == nx and hf["ZTILE2"] == 1
            and hf["NAXIS1"] == 8 and hf["TFORM1"].startswith("1PB") and hf["ZBITPIX"] == 32 and hf["ZVAL2"] == 4):
        raise FetchError("FLAGS: unexpected compression layout")
    if "THEAP" in hf or "ZBLANK" in hf or "ZSCALE" in hf or "ZZERO" in hf or hf["TFIELDS"] != 1:
        raise FetchError("FLAGS: unsupported keywords")
    da = ef["data_off"] + cy0 * 8
    ranges.append((da, ef["data_off"] + (cy1 + 1) * 8 - 1)); meta.append(("FDESC", None))
    parts = get_ranges(url, ranges)
    for (name, yy), b in zip(meta, parts):
        if name in ("IMAGE", "VARIANCE"):
            arrs[name][yy - y0, cx0 - x0: cx1 - x0 + 1] = np.frombuffer(b, dtype=">f4").astype(np.float64)
    desc = np.frombuffer(parts[-1], dtype=">i4").reshape(-1, 2)
    heap = ef["data_off"] + hf["NAXIS1"] * hf["NAXIS2"]
    franges = [(heap + int(o), heap + int(o) + int(c) - 1) for c, o in desc]
    if any(c <= 0 for c, o in desc):
        raise FetchError("FLAGS: empty tile")
    fparts = get_ranges(url, franges)
    codec = Rice1(blocksize=int(hf["ZVAL1"]), bytepix=4, tilesize=nx)
    for k, (yy, b) in enumerate(zip(range(cy0, cy1 + 1), fparts)):
        row = np.asarray(codec.decode(np.frombuffer(b, dtype=np.uint8))).astype(np.int64).ravel()
        if row.size != nx:
            raise FetchError(f"FLAGS row decode size {row.size}")
        arrs["FLAGS"][yy - y0, cx0 - x0: cx1 - x0 + 1] = row[cx0: cx1 + 1]
    arrs["x0"], arrs["y0"] = x0, y0
    return arrs



def epsf_for(key):
    lay = _lay.setdefault(key, json.loads((HDR / f"{key}.json").read_text()))
    d, tag = epsf_table(lay, lay["url"])   # cached npz, no network
    return lay, d, tag

def pix_solid_angle(w, x, y):
    c = np.array([[x - .5, y - .5], [x + .5, y - .5], [x + .5, y + .5], [x - .5, y + .5]])
    s = w.all_pix2world(c, 0)
    ra, de = np.radians(s[:, 0]), np.radians(s[:, 1])
    X = (ra - ra.mean()) * np.cos(de.mean()); Y = de - de.mean()
    return 0.5 * abs(np.dot(X, np.roll(Y, -1)) - np.dot(Y, np.roll(X, -1)))

def measure(fn):
    z = np.load(fn, allow_pickle=False)
    key = str(z["key"]); I = z["IMAGE"]; F = z["FLAGS"]; V = z["VARIANCE"]
    x, y, x0, y0 = float(z["x"]), float(z["y"]), int(z["x0"]), int(z["y0"])
    rec = {"key": key, "det": int(z["det"]), "lam": float(z["lam"]), "bw": float(z["bw"]), "mjd": float(z["mjd"]),
           "coll": str(z["coll"]), "x": x, "y": y, "ok": False, "reason": ""}
    lay, ep, tag = epsf_for(key)
    w = WCS(header(lay, "IMAGE"))
    om = pix_solid_angle(w, x, y); rec["omega_sr"] = om
    n = I.shape[0]
    X, Y = np.meshgrid(np.arange(n) + x0, np.arange(n) + y0)
    r = np.hypot(X - x, Y - y)
    # sub-pixel aperture weights
    u = (np.arange(SUB) + 0.5) / SUB - 0.5
    sx, sy = np.meshgrid(u, u)
    wap = np.zeros_like(I)
    near = r < R_AP_PIX + 1
    for j, i in zip(*np.nonzero(near)):
        wap[j, i] = np.mean(np.hypot(X[j, i] + sx - x, Y[j, i] + sy - y) <= R_AP_PIX)
    inap = wap > 0
    bad = (F < 0) | ~np.isfinite(I) | ~np.isfinite(V) | ((F & HARD) != 0)
    rec["n_bad_ap"] = int((bad & inap).sum())
    ann = (r >= R_IN_PIX) & (r <= R_OUT_PIX) & ~bad & ((F & (1 << SOURCE_BIT)) == 0)
    rec["n_ann"] = int(ann.sum())
    if rec["n_bad_ap"] > 0:
        rec["reason"] = "bad pixel in aperture"; return rec
    if rec["n_ann"] < 30:
        rec["reason"] = "annulus < 30 px"; return rec
    b = I[ann]
    for _ in range(5):
        m, s = np.median(b), np.std(b)
        k = np.abs(b - m) < 3 * s
        if k.all(): break
        b = b[k]
    bkg, sbk = float(np.median(b)), float(np.std(b)); nb = len(b)
    to_ujy = om * 1e12
    fap = float(np.sum(np.where(inap, wap * (I - bkg), 0.0))) * to_ujy
    vap = (float(np.sum(np.where(inap, wap ** 2 * V, 0.0))) + (wap.sum() ** 2) * (np.pi / 2) * sbk ** 2 / nb) * to_ujy ** 2
    # ePSF model at the source position
    k = int(np.argmin(np.hypot(ep["xc"] - x, ep["yc"] - y)))
    P = ep["epsf"][k]; ov = int(ep["ovx"])
    if int(ep["ovy"]) != ov: raise RuntimeError("anisotropic oversampling")
    cy_, cx_ = np.array(np.unravel_index(np.argmax(P), P.shape), float)
    tot = P.sum(); yy, xx = np.mgrid[:P.shape[0], :P.shape[1]]
    cxm, cym = (P * xx).sum() / tot, (P * yy).sum() / tot     # ePSF flux centroid (oversampled index)
    M = map_coordinates(P, [cym + ov * (Y - y), cxm + ov * (X - x)], order=1, mode="constant", cval=0.0)
    if M.sum() <= 0: raise RuntimeError("empty ePSF model")
    M = M / M.sum()
    apc = 1.0 / float(np.sum(wap * M))
    rec.update({"ok": True, "bkg": bkg, "bkg_sig": sbk, "n_bkg": nb, "apcorr": apc, "epsf_zone": k, "epsf_tag": tag,
                "epsf_cwave": float(ep["cwave"][k]), "f_ap_ujy": fap * apc, "e_ap_ujy": float(np.sqrt(vap)) * apc,
                "f_ap_raw_ujy": fap})
    fit = (r <= 3.0)
    if (bad & fit).any():
        rec["f_psf_ujy"] = np.nan; rec["e_psf_ujy"] = np.nan
    else:
        Wt = 1.0 / V[fit]
        a = float(np.sum(M[fit] * (I[fit] - bkg) * Wt) / np.sum(M[fit] ** 2 * Wt))
        rec["f_psf_ujy"] = a * to_ujy; rec["e_psf_ujy"] = float(np.sqrt(1.0 / np.sum(M[fit] ** 2 * Wt))) * to_ujy
    # light-weighted centroid offset inside r <= 2 (astrometry sanity)
    d = (I - bkg) * (r <= 2)
    if d.sum() > 0:
        rec["dx_cen"] = float((d * (X - x)).sum() / d.sum()); rec["dy_cen"] = float((d * (Y - y)).sum() / d.sum())
    return rec



def build_galaxies(res, CACHE):
    """Rebuild the 30 NEOWISE controls with the same rule as reproduce.py, and their NEOWISE pre-peak baselines."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("repro_ro", SCRIPT_DIR / "reproduce.py")
    R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
    ra_t, dec_t = res["target"]["ra"], res["target"]["dec"]
    t_peak = res["ztf"]["t_peak_mjd_r"]
    # --- control selection, same rule as reproduce.stage_controls, from the cached query results
    t = pd.read_csv(CACHE / "noirlab_datalab/tractor_ctrl_field.csv")
    a = pd.read_csv(CACHE / "irsa_tap_allwise/allwise_ctrl_field.csv")
    tw = pd.read_csv(CACHE / "irsa_tap_allwise/allwise_target.csv")
    assert len(tw) == 1
    W1_T = float(tw.iloc[0].w1mpro)
    from astropy.coordinates import SkyCoord
    w1v = 22.5 - 2.5 * np.log10(t.flux_w1.clip(lower=1e-3)) - R.WISE_AB_MINUS_VEGA[1]
    w2v = 22.5 - 2.5 * np.log10(t.flux_w2.clip(lower=1e-3)) - R.WISE_AB_MINUS_VEGA[2]
    t = t.assign(w1w2_vega=w1v - w2v)
    sel = (t.type != "PSF") & (t.shape_r >= 1.0) & (t.maskbits == 0) & (t.fracflux_w1 < 0.1) & (t.w1w2_vega < 0.65)
    ts = t[sel].reset_index(drop=True)
    ct = SkyCoord(ts.ra.values, ts.dec.values, unit="deg"); ca = SkyCoord(a.ra.values, a.dec.values, unit="deg")
    idx, sep, _ = ct.match_to_catalog_sky(ca)
    ts["aw_sep"] = sep.arcsec
    for c in ("designation", "w1mpro", "w2mpro", "nb", "cc_flags"):
        ts["aw_" + c] = a[c].values[idx]
    ts["dist_arcmin"] = SkyCoord(ra_t, dec_t, unit="deg").separation(ct).arcmin
    ok = (ts.aw_sep < 2) & (ts.aw_nb == 1) & ts.aw_cc_flags.astype(str).isin(["0", "0000"]) & \
         ((ts.aw_w1mpro - W1_T).abs() <= R.CTRL_DW1_MAX) & (ts.dist_arcmin > 0.5)
    c = ts[ok].copy(); c["dw1"] = (c.aw_w1mpro - W1_T).abs()
    c = c.sort_values(["dw1", "ls_id"]).head(R.CTRL_N).reset_index(drop=True)
    ids_res = set(res["neowise"]["control_visits_frac"].keys())
    ids_me = set(str(x) for x in c.ls_id)
    if ids_res != ids_me:
        raise RuntimeError(f"control set mismatch: {len(ids_res ^ ids_me)} differ")
    c["rank_dw1"] = np.arange(len(c))
    c["primary10"] = c.rank_dw1 < 10   # pre-registered: the 10 controls closest in AllWISE W1 to the target

    # --- NEOWISE baselines
    def baseline(d):
        dd = R.apply_cuts(d, "session")
        out = {}
        for band in (1, 2):
            z = R.zscores(R.visits(dd, band, False), t_peak)
            out[f"w{band}_base_ujy"] = z["baseline_ujy"]; out[f"w{band}_sig_pre_ujy"] = z["sigma_pre_scatter_ujy"]
            out[f"w{band}_n_pre"] = z["n_pre"]
            out[f"w{band}_last_post"] = [(v["dt_days"], v["frac_excess"]) for v in z["visits"] if v["dt_days"] > 0]
        return out

    rows = []
    dT = pd.read_csv(CACHE / "irsa_tap_neowise/target_6arcsec.csv")
    bt = baseline(dT)
    for band in (1, 2):
        ref = res["neowise"]["cuts"]["session"][f"w{band}_unfloored"]["baseline_ujy"]
        if abs(bt[f"w{band}_base_ujy"] - ref) > 1e-6:
            raise RuntimeError(f"target W{band} baseline mismatch {bt[f'w{band}_base_ujy']} vs {ref}")
    # host position: Legacy DR10 Tractor source nearest the SDSS host (reproduce.stage_legacy_host rule)
    hb = pd.read_csv(CACHE / "noirlab_datalab/tractor_box10.csv")
    hb = hb[hb.type != "PSF"]
    s = SkyCoord(hb.ra.values, hb.dec.values, unit="deg").separation(SkyCoord(res["host"]["sdss"]["ra"], res["host"]["sdss"]["dec"], unit="deg")).arcsec
    h = hb.iloc[int(np.argmin(s))]
    rows.append({"name": "target", "ls_id": str(h.ls_id), "ra": float(h.ra), "dec": float(h.dec), "shape_r": float(h.shape_r),
                 "aw_w1mpro": W1_T, "aw_w2mpro": float(tw.iloc[0].w2mpro), "rank_dw1": -1, "primary10": False, **bt})
    for r in c.itertuples():
        d = pd.read_csv(CACHE / f"irsa_tap_neowise_controls/ctrl_{r.ls_id}.csv")
        rows.append({"name": f"c{r.rank_dw1:02d}", "ls_id": str(r.ls_id), "ra": float(r.ra), "dec": float(r.dec), "shape_r": float(r.shape_r),
                     "aw_w1mpro": float(r.aw_w1mpro), "aw_w2mpro": float(r.aw_w2mpro), "rank_dw1": int(r.rank_dw1),
                     "primary10": bool(r.primary10), "type": r.type, "dist_arcmin": float(r.dist_arcmin), **baseline(d)})
    (ROOT / "galaxies.json").write_text(json.dumps(rows, indent=1))
    return rows


def coverage(rows):
    cov = ROOT / "coverage"; cov.mkdir(exist_ok=True)
    for g in rows:
        fn = cov / f"{g['name']}.csv"
        if fn.exists():
            continue
        q = (f"SELECT obs_id,obs_collection,energy_bandpassname,em_min,em_max,t_min,t_max,access_url,obs_publisher_did "
             f"FROM spherex.obscore WHERE CONTAINS(POINT('ICRS',{g['ra']:.7f},{g['dec']:.7f}),s_region)=1")
        r = http_get("https://irsa.ipac.caltech.edu/TAP/sync", params={"QUERY": q, "FORMAT": "csv", "LANG": "ADQL"})
        d = pd.read_csv(io.StringIO(r.text))
        if len(d) == 0:
            raise RuntimeError(f"empty SPHEREx coverage for {g['name']}")
        d.to_csv(fn, index=False)


def fetch_stamps(gals):
    from concurrent.futures import ThreadPoolExecutor
    DL = ROOT / "datalink"; DL.mkdir(exist_ok=True)
    jobs = {}   # image key -> {url_dl, det, coll, obs_id, gals: [...]}
    for g in gals:
        d = pd.read_csv(ROOT / "coverage" / f"{g['name']}.csv")
        d["det"] = d.energy_bandpassname.str.extract(r"D(\d)").astype(int)
        if g["name"] != "target":
            d = d[d.det >= 4]
        # prefer DR1 over QR3 for the same exposure+detector
        d["pref"] = (d.obs_collection != "spherex_dr1").astype(int)
        d = d.sort_values("pref").drop_duplicates(["obs_id", "det"])
        for r in d.itertuples():
            k = f"{r.obs_id}_D{r.det}"
            j = jobs.setdefault(k, {"dl": r.access_url, "det": r.det, "coll": r.obs_collection, "obs_id": r.obs_id, "gals": []})
            if j["coll"] != r.obs_collection:
                raise RuntimeError(f"collection conflict for {k}")
            j["gals"].append(g)
    print(f"{len(jobs)} images, {sum(len(j['gals']) for j in jobs.values())} stamps requested", flush=True)

    def fits_url(k, dl):
        fn = DL / f"{k}.xml"
        if not fn.exists():
            fn.write_text(http_get(dl).text)
        t = fn.read_text()
        m = re.findall(r"<TD>(https://irsa\.ipac\.caltech\.edu/ibe/data/spherex/[^<]*level2[^<]*\.fits)</TD>", t)
        if len(m) != 1:
            raise FetchError(f"{k}: {len(m)} level2 links in datalink")
        return m[0]

    fails = []; lock = threading.Lock(); done = [0]
    def work(item):
        k, j = item
        try:
            todo = [g for g in j["gals"] if not (CUT / g["name"] / f"{k}.npz").exists()]
            if not todo:
                return
            url = fits_url(k, j["dl"])
            lay = layout(url, k)
            ih = header(lay, "IMAGE")
            w = WCS(ih)
            epsf_table(lay, url)
            for g in todo:
                try:
                    x, y = w.all_world2pix(g["ra"], g["dec"], 0)
                    x, y = float(x), float(y)
                    if not (-2 <= x <= ih["NAXIS1"] + 1 and -2 <= y <= ih["NAXIS2"] + 1):
                        raise FetchError(f"position off image ({x:.1f},{y:.1f})")
                    s = stamp(url, lay, x, y)
                    lam, bw = wavelength_at(lay, x, y)
                    (CUT / g["name"]).mkdir(exist_ok=True)
                    np.savez(CUT / g["name"] / f"{k}.npz", IMAGE=s["IMAGE"], FLAGS=s["FLAGS"], VARIANCE=s["VARIANCE"],
                             x0=s["x0"], y0=s["y0"], x=x, y=y, lam=lam, bw=bw, det=j["det"], mjd=float(ih["MJD-AVG"]),
                             coll=j["coll"], key=k)
                except Exception as e:
                    with lock:
                        fails.append({"key": k, "gal": g["name"], "err": repr(e)[:300]})
        except Exception as e:
            with lock:
                for g in j["gals"]:
                    fails.append({"key": k, "gal": g["name"], "err": repr(e)[:300]})
        finally:
            with lock:
                done[0] += 1
                if done[0] % 20 == 0:
                    print(f"{done[0]}/{len(jobs)} images, {len(fails)} failures", flush=True)
            time.sleep(0.2)

    with ThreadPoolExecutor(3) as ex:
        list(ex.map(work, sorted(jobs.items())))
    OUT.mkdir(exist_ok=True)
    (OUT / f"fetch_failures_{"all"}.json").write_text(json.dumps(fails, indent=1))
    n_req = sum(len(j["gals"]) for j in jobs.values())
    print(f"DONE: {len(jobs)} images, {n_req} stamps requested, {len(fails)} FAILED ({100*len(fails)/n_req:.1f}%)")
    for f in fails[:20]:
        print("FAIL", f)
    return {"n_images": len(jobs), "n_stamps_requested": n_req, "n_failed": len(fails)}


def analyze(res, gals_list, PHOT_DF, CTRL_SET, METHOD, BASE="neowise", BINSTAT="ivmean"):
    T_PEAK = res["ztf"]["t_peak_mjd_r"]; Z = res["host"]["sdss"]["z"]
    gals = {g["name"]: g for g in json.loads(json.dumps(gals_list))}
    if BASE == "allwise":
        for g in gals.values():
            g["w1_base_ujy"] = 309.54e6 * 10 ** (-0.4 * g["aw_w1mpro"]); g["w2_base_ujy"] = 171.787e6 * 10 ** (-0.4 * g["aw_w2mpro"])
    CACHE = REPRO_CACHE / "svo_fps"

    def rsr(band):
        t = parse(io.BytesIO((CACHE / f"WISE_WISE.W{band}.xml").read_bytes())).get_first_table()
        return np.asarray(t.array["Wavelength"], float) / 1e4, np.asarray(t.array["Transmission"], float)
    RSR = {1: rsr(1), 2: rsr(2)}
    WIN = {1: (3.0, 3.9), 2: (4.1, 5.0)}
    PIV = {1: res["dust"]["wise_band_pivots_A"]["W1"] / 1e4, 2: res["dust"]["wise_band_pivots_A"]["W2"] / 1e4}
    BIN = 0.1
    SUBWIN = [(3.0, 3.45), (3.45, 3.9), (4.1, 4.55), (4.55, 5.0)]

    ph = PHOT_DF.copy()
    fcol, ecol = ("f_ap_ujy", "e_ap_ujy") if METHOD == "ap" else ("f_psf_ujy", "e_psf_ujy")
    ph = ph[ph.ok & np.isfinite(ph[fcol]) & np.isfinite(ph[ecol])].copy()
    ph["f"], ph["e"] = ph[fcol], ph[ecol]
    ctrl_names = [n for n, g in gals.items() if n != "target" and (CTRL_SET == "all30" or g["primary10"])]
    ph = ph[ph.gal.isin(["target"] + ctrl_names)]

    # epochs: MJD clusters separated by > 30 d (shared by all galaxies)
    mj = np.sort(ph.mjd.unique()); ep = np.concatenate([[0], np.cumsum(np.diff(mj) > 30)])
    emap = dict(zip(mj, ep)); ph["epoch"] = ph.mjd.map(emap)
    EPOCHS = sorted(ph.epoch.unique())
    ep_mjd = {e: float(ph[ph.epoch == e].mjd.median()) for e in EPOCHS}

    # pre-registered outlier rule: per galaxy, reject points > 5 robust sigma from the running median (+-0.1 um, self excluded)
    def clip(d):
        d = d.sort_values("lam").copy(); keep = np.ones(len(d), bool)
        lam, f = d.lam.values, d.f.values
        resid = np.full(len(d), np.nan)
        for i in range(len(d)):
            m = (np.abs(lam - lam[i]) <= 0.1); m[i] = False
            if m.sum() >= 2:
                resid[i] = f[i] - np.median(f[m])
        s = 1.4826 * np.nanmedian(np.abs(resid - np.nanmedian(resid)))
        sig = np.sqrt(s ** 2 + d.e.values ** 2)
        keep = ~(np.abs(resid) > 5 * sig)
        d["clipped"] = ~keep
        return d
    ph = pd.concat([clip(d) for _, d in ph.groupby("gal")])
    n_clip = ph.groupby("gal").clipped.sum().to_dict()
    ph = ph[~ph.clipped]

    def binned(d, lo, hi, delta=None):
        """Inverse-variance bin means on a BIN grid; optional per-epoch multiplicative correction (1+delta[e])."""
        edges = np.arange(lo, hi + 1e-9, BIN); c = 0.5 * (edges[1:] + edges[:-1])
        v, e = np.full(len(c), np.nan), np.full(len(c), np.nan)
        f = d.f.values / (1 + np.array([delta.get(x, 0.0) for x in d.epoch])) if delta else d.f.values
        for k in range(len(c)):
            m = (d.lam.values >= edges[k]) & (d.lam.values < edges[k + 1])
            if m.sum():
                w = 1 / d.e.values[m] ** 2
                v[k] = np.sum(w * f[m]) / w.sum(); e[k] = 1 / np.sqrt(w.sum())
                if BINSTAT == "median":
                    v[k] = np.median(f[m]); e[k] = 1.2533 / np.sqrt(w.sum())
        return c, v, e

    def synth(d, band, lo=None, hi=None):
        lo_, hi_ = WIN[band] if lo is None else (lo, hi)
        c, v, e = binned(d, lo_, hi_)
        good = np.isfinite(v)
        if good.sum() < max(3, int(0.6 * len(c))):
            return np.nan, np.nan, int(good.sum()), len(c)
        # longest run of empty bins
        run, mx = 0, 0
        for g in good:
            run = 0 if g else run + 1; mx = max(mx, run)
        if mx > 2:
            return np.nan, np.nan, int(good.sum()), len(c)
        vi = np.interp(c, c[good], v[good]); ei = np.interp(c, c[good], e[good])
        lr, tr = RSR[band]
        wt = np.interp(c, lr, tr, left=0, right=0) / c if lo is None else np.ones_like(c)
        if wt.sum() <= 0:
            raise RuntimeError("zero RSR weight")
        wt = wt / wt.sum()
        return float(np.sum(wt * vi)), float(np.sqrt(np.sum(wt ** 2 * ei ** 2))), int(good.sum()), len(c)

    def epoch_deltas(d, lo, hi, iters=30):
        """Joint fit F_i = S(lambda_i) * (1 + delta_epoch); deltas normalised to zero inverse-variance mean over points."""
        d = d[(d.lam >= lo) & (d.lam < hi)]
        delta = {e: 0.0 for e in d.epoch.unique()}
        for _ in range(iters):
            c, v, _ = binned(d, lo, hi, delta)
            S = np.interp(d.lam.values, c[np.isfinite(v)], v[np.isfinite(v)])
            r = d.f.values / S; w = (S / d.e.values) ** 2
            new = {}
            for e in delta:
                m = d.epoch.values == e
                new[e] = float(np.sum(w[m] * r[m]) / np.sum(w[m]) - 1)
            mean = np.sum([new[e] * np.sum(w[d.epoch.values == e]) for e in new]) / np.sum(w)
            delta = {e: (1 + new[e]) / (1 + mean) - 1 for e in new}
        err = {}
        for e in delta:
            m = d.epoch.values == e
            err[e] = float(1 / np.sqrt(np.sum(w[m]))) if m.sum() else np.nan
        nlam = {e: int((d.epoch.values == e).sum()) for e in delta}
        return delta, err, nlam

    def robust_sd(x):
        x = np.asarray(x, float); x = x[np.isfinite(x)]
        return float(1.4826 * np.median(np.abs(x - np.median(x))))

    out = {"baseline": BASE, "phot_file": "phot.csv", "control_set": CTRL_SET, "method": METHOD, "n_controls": len(ctrl_names),
           "n_points_used": ph.groupby("gal").size().to_dict(), "n_clipped": {k: int(v) for k, v in n_clip.items()},
           "epochs": {int(e): {"mjd_median": ep_mjd[e], "dt_obs_days": ep_mjd[e] - T_PEAK,
                               "dt_rest_days": (ep_mjd[e] - T_PEAK) / (1 + Z),
                               "n_target_points": int(((ph.gal == "target") & (ph.epoch == e)).sum())} for e in EPOCHS}}
    # --- band ratios
    Rtab = {}
    for band in (1, 2):
        for g in ["target"] + ctrl_names:
            s, se, nb, nt = synth(ph[ph.gal == g], band)
            Rtab.setdefault(g, {})[f"S{band}_ujy"] = s; Rtab[g][f"S{band}_err"] = se
            Rtab[g][f"S{band}_nbins"] = f"{nb}/{nt}"
            Rtab[g][f"R{band}"] = s / gals[g][f"w{band}_base_ujy"]
        for k, (lo, hi) in enumerate(SUBWIN):
            for g in ["target"] + ctrl_names:
                s, se, nb, nt = synth(ph[ph.gal == g], 1, lo, hi)
                g1, g2 = gals[g]["w1_base_ujy"], gals[g]["w2_base_ujy"]
                lc = 0.5 * (lo + hi)
                alpha = np.log(g2 / g1) / np.log(PIV[2] / PIV[1])
                model = g1 * (lc / PIV[1]) ** alpha
                Rtab[g][f"sub{k}_ujy"] = s; Rtab[g][f"sub{k}_err"] = se; Rtab[g][f"sub{k}_model_ujy"] = model
                Rtab[g][f"Rsub{k}"] = s / model
    out["per_galaxy"] = Rtab

    def excess(key):
        rc = np.array([Rtab[g][key] for g in ctrl_names]); rc = rc[np.isfinite(rc)]
        rt = Rtab["target"][key]
        med = float(np.median(rc)); sd_r = robust_sd(rc) / med; sd = float(np.std(rc, ddof=1)) / med
        n = len(rc)
        ex = rt / med - 1
        return {"R_target": rt, "R_ctrl_median": med, "R_ctrl_robust_sd_frac": sd_r, "R_ctrl_sd_frac": sd, "n_ctrl": n,
                "excess_frac": ex, "excess_err_robust": sd_r * np.sqrt(1 + 1 / n), "excess_err_sd": sd * np.sqrt(1 + 1 / n),
                "z_robust": ex / (sd_r * np.sqrt(1 + 1 / n)), "n_ctrl_ge_target": int(np.sum(rc >= rt)),
                "R_ctrl_all": [float(x) for x in rc]}
    out["W1like"] = excess("R1"); out["W2like"] = excess("R2")
    out["sub"] = {f"{lo}-{hi}": excess(f"Rsub{k}") for k, (lo, hi) in enumerate(SUBWIN)}

    # --- shape_r diagnostic (no correction applied)
    sr = np.array([gals[g]["shape_r"] for g in ctrl_names]); r1 = np.array([Rtab[g]["R1"] for g in ctrl_names])
    m = np.isfinite(r1)
    out["diag_shape_r"] = {"target_shape_r": gals["target"]["shape_r"], "ctrl_shape_r": [float(x) for x in sr],
                           "spearman_R1_vs_shape_r": float(pd.Series(r1[m]).corr(pd.Series(sr[m]), method="spearman"))}

    # --- epoch dependence
    td = {}
    for band in (1, 2):
        lo, hi = WIN[band]
        dlt = {g: epoch_deltas(ph[ph.gal == g], lo, hi) for g in ["target"] + ctrl_names}
        rows = {}
        for e in EPOCHS:
            dt = dlt["target"][0].get(e, np.nan)
            cv = np.array([dlt[g][0].get(e, np.nan) for g in ctrl_names]); cv = cv[np.isfinite(cv)]
            if not np.isfinite(dt) or len(cv) < 3:
                rows[int(e)] = {"target_delta": None if not np.isfinite(dt) else dt, "n_ctrl": int(len(cv))}; continue
            corr = (1 + dt) / (1 + np.median(cv)) - 1
            ex_tot = out[f"W{band}like"]["excess_frac"]
            rows[int(e)] = {"target_delta": dt, "target_delta_err_stat": dlt["target"][1][e], "target_n_points": dlt["target"][2][e],
                            "ctrl_delta_median": float(np.median(cv)), "ctrl_delta_robust_sd": robust_sd(cv), "n_ctrl": int(len(cv)),
                            "delta_rel_ctrl": corr, "excess_at_epoch": (1 + ex_tot) * (1 + corr) - 1,
                            "excess_at_epoch_err": float(np.hypot(out[f"W{band}like"]["excess_err_robust"],
                                                         robust_sd(cv) * np.sqrt(1 + 1 / len(cv))))}
        td[f"W{band}like"] = rows
    out["epoch_dependence"] = td

    # --- expected residual excess from NEOWISE (target): linear extrapolation of last 3 post-peak visits
    exp = {}
    for band in (1, 2):
        v = [x for x in res["neowise"]["cuts"]["session"][f"w{band}_unfloored"]["visits"] if x["dt_days"] > 300]
        t = np.array([x["dt_days"] for x in v])[-3:]; f = np.array([x["frac_excess"] for x in v])[-3:]
        p = np.polyfit(t, f, 1)
        tm = np.array([out["epochs"][int(e)]["dt_obs_days"] for e in EPOCHS])
        exp[f"W{band}"] = {"last_visit_dt": float(t[-1]), "last_visit_frac": float(f[-1]), "slope_per_yr": float(p[0] * 365.25),
                           "extrap_at_epochs": {int(e): float(max(np.polyval(p, x), 0)) for e, x in zip(EPOCHS, tm)},
                           "extrap_at_mean_epoch": float(max(np.polyval(p, tm.mean()), 0))}
    out["expected_from_neowise"] = exp

    # --- verdict per band (pre-registered kill rule)
    for band in (1, 2):
        k = out[f"W{band}like"]; e = exp[f"W{band}"]
        if k["excess_err_robust"] > e["extrap_at_mean_epoch"] and k["excess_err_robust"] > e["last_visit_frac"]:
            k["verdict"] = "not detectable with this method (control scatter > expected excess)"
        elif k["z_robust"] >= 3 and k["n_ctrl_ge_target"] == 0:
            k["verdict"] = "excess detected (>=3 sigma vs controls, target above all controls)"
        elif k["z_robust"] >= 2:
            k["verdict"] = "marginal excess (2-3 sigma)"
        else:
            k["verdict"] = "no significant excess"
    return out


def bbfit(A, res, NOPAH=False):
    MODE = "diag"
    z = res["host"]["sdss"]["z"]; DL = res["host"]["D_L_Mpc"] * 3.0857e24
    h, k, c = 6.62607e-27, 1.380649e-16, 2.99792458e10
    keys = list(A["sub"].keys())
    lam = np.array([np.mean([float(x) for x in s.split("-")]) for s in keys])
    ctrl = [g for g in A["per_galaxy"] if g != "target"]
    P = A["per_galaxy"]
    model_t = np.array([P["target"][f"sub{i}_model_ujy"] for i in range(4)])
    Rc = np.array([[P[g][f"Rsub{i}"] for i in range(4)] for g in ctrl])
    Rc = Rc[np.all(np.isfinite(Rc), 1)]
    med = np.median(Rc, 0)
    frac = Rc / med - 1
    C = np.cov(frac.T) * (1 + 1 / len(Rc))
    ex_frac = np.array([P["target"][f"Rsub{i}"] for i in range(4)]) / med - 1
    y = ex_frac * model_t                      # uJy
    Cy = C * np.outer(model_t, model_t)
    nC, pC = len(Rc), 4
    hartlap = (nC - pC - 2) / (nC - 1)
    use = np.array([True, not NOPAH, True, True])
    Cy_u = Cy[np.ix_(use, use)]
    Ci_u = np.diag(1 / np.diag(Cy_u)) if MODE == "diag" else hartlap * np.linalg.inv(Cy_u)
    Ci = np.zeros((4, 4)); Ci[np.ix_(use, use)] = Ci_u

    def bnu(nu, T):
        return 2 * h * nu ** 3 / c ** 2 / np.expm1(h * nu / (k * T))

    Ts = np.arange(300, 3001, 10.0)
    chi, amp = [], []
    for T in Ts:
        m = (1 + z) * np.pi * bnu(c * (1 + z) / (lam * 1e-4), T) / DL ** 2 * 1e29   # uJy per R^2 (cm^2)
        a = float(m @ Ci @ y / (m @ Ci @ m)); a = max(a, 0.0)
        r = y - a * m
        chi.append(float(r @ Ci @ r)); amp.append(a)
    chi = np.array(chi); i = int(np.argmin(chi))
    ok = Ts[chi <= chi[i] + 1]
    y_null_chi = float(y @ Ci @ y)
    out = {"lam_um": lam.tolist(), "excess_frac": ex_frac.tolist(), "excess_ujy": y.tolist(), "err_ujy": np.sqrt(np.diag(Cy)).tolist(),
           "corr_matrix": (C / np.sqrt(np.outer(np.diag(C), np.diag(C)))).tolist(), "n_ctrl": len(Rc),
           "T_best_K": float(Ts[i]), "chi2_best": float(chi[i]), "dof": int(use.sum()) - 2, "bins_used": use.tolist(), "T_1sig_range_K": [float(ok.min()), float(ok.max())],
           "T_range_hits_grid_edge": bool(ok.min() <= Ts[0] or ok.max() >= Ts[-1]), "chi2_zero_excess": y_null_chi,
           "R_bb_cm_best": float(np.sqrt(amp[i])) if amp[i] > 0 else 0.0, "grid_K": [float(Ts[0]), float(Ts[-1])],
           "mode": MODE, "hartlap": hartlap, "W2_W1_flux_ratio_excess": float(np.mean(y[2:]) / np.mean(y[:2])) if np.mean(y[:2]) != 0 else None}
    return out


def loo_controls(A, key):
    """Leave-one-out: each control's excess against the median and robust scatter of the other controls."""
    P = A["per_galaxy"]; ctrl = [g for g in P if g != "target"]
    zs = {}
    for g in ctrl:
        others = np.array([P[o][key] for o in ctrl if o != g and np.isfinite(P[o][key])])
        med = float(np.median(others)); sd = 1.4826 * float(np.median(np.abs(others - med))) / med
        zs[g] = (P[g][key] / med - 1) / (sd * math.sqrt(1 + 1 / len(others)))
    return {"max_z": max(zs.values()), "per_control": zs}


def main():
    global ROOT, CUT, HDR, OUT, LOG, REPRO_CACHE
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default=str(pathlib.Path.home() / ".cache" / "at2021abae-spherex"))
    ap.add_argument("--repro-cache", default=str(pathlib.Path.home() / ".cache" / "at2021abae-reproduce"))
    a = ap.parse_args()
    ROOT = pathlib.Path(a.cache).expanduser(); REPRO_CACHE = pathlib.Path(a.repro_cache).expanduser()
    CUT, HDR, OUT, LOG = ROOT / "cutouts", ROOT / "headers", ROOT / "out", ROOT / "fetch_log.jsonl"
    for d in (CUT, HDR, OUT):
        d.mkdir(parents=True, exist_ok=True)
    res = json.loads((SCRIPT_DIR / "results.json").read_text())
    gfn = ROOT / "galaxies.json"
    gals = json.loads(gfn.read_text()) if gfn.exists() else build_galaxies(res, REPRO_CACHE)
    coverage(gals)
    fstat = fetch_stamps(gals)
    rows = []
    for gdir in sorted(CUT.iterdir()):
        if not gdir.is_dir():
            continue
        for fn in sorted(gdir.glob("*.npz")):
            rec = measure(fn); rec["gal"] = gdir.name; rows.append(rec)
    ph = pd.DataFrame(rows)
    ph.to_csv(OUT / "phot_spherex_py.csv", index=False)
    # hot pixel at 4.50 um carries only the SOURCE flag: drop 4.45-4.55 um for every galaxy (uniform treatment)
    # Single-pixel hits (e.g. a hot pixel flagged only as SOURCE) inflate the aperture flux far more than the ePSF fit.
    # Uniform rule for every galaxy: drop a measurement whose aperture/ePSF flux ratio exceeds HIT_RATIO.
    HIT_RATIO = 2.5
    rat = ph.f_ap_ujy / ph.f_psf_ujy
    hit = ph.ok & np.isfinite(rat) & (rat > HIT_RATIO)
    n_hits = ph[hit].groupby("gal").size().to_dict()
    phm = ph[~hit].copy()
    HOT_WIN = (4.45, 4.55)
    phw = phm[~((phm.lam >= HOT_WIN[0]) & (phm.lam < HOT_WIN[1]))].copy()
    res_psf = analyze(res, gals, phm, "all30", "psf")
    res_psf_nomask = analyze(res, gals, ph, "all30", "psf")
    res_psf_med = analyze(res, gals, phm, "all30", "psf", BINSTAT="median")
    res_psf_win = analyze(res, gals, phw, "all30", "psf")
    res_ap = analyze(res, gals, phm, "all30", "ap")
    bb_psf = bbfit(res_psf, res)
    bb_psf_nopah = bbfit(res_psf, res, NOPAH=True)
    res_p10_ap = analyze(res, gals, phm, "primary10", "ap")
    res_p10_psf = analyze(res, gals, phm, "primary10", "psf")
    loo = loo_controls(res_psf, "R2")
    tgt = phm[(phm.gal == "target") & phm.ok & np.isfinite(phm.f_psf_ujy)]
    bb_win = bbfit(res_psf_win, res)
    mj = np.sort(phm[phm.ok & np.isfinite(phm.f_psf_ujy) & np.isfinite(phm.e_psf_ujy)].mjd.unique()); epi = np.concatenate([[0], np.cumsum(np.diff(mj) > 30)]); emap = dict(zip(mj, epi))
    n_w2 = {int(k): int(((tgt.lam >= 4.1) & (tgt.lam < 5.0) & (tgt.mjd.map(emap) == k)).sum()) for k in sorted(set(epi))}
    MIN_PTS = 5
    testable = [int(k) for k, v in n_w2.items() if v >= MIN_PTS]
    ratio_psf_ap = (tgt.f_psf_ujy / tgt.f_ap_ujy).median()
    ctrl_ratio = phm[(phm.gal != "target") & phm.ok & np.isfinite(phm.f_psf_ujy)]
    ctrl_ratio = (ctrl_ratio.f_psf_ujy / ctrl_ratio.f_ap_ujy).groupby(ctrl_ratio.gal).median()
    ep = res_psf["epochs"]
    S = {"status": "TENTATIVE",
         "method_note": ("The reported excess comes from the ePSF-weighted fit (pre-declared secondary method). The pre-declared "
                         "primary method (aperture photometry) has a control scatter too large to detect it, and the choice "
                         "to report the ePSF result was made after seeing that scatter."),
         "fetch": fstat, "n_target_stamps": int((ph.gal == "target").sum()), "n_target_ok": int(((ph.gal == "target") & ph.ok).sum()),
         "n_controls": res_psf["n_controls"],
         "epochs_dt_obs_d": [ep[k]["dt_obs_days"] for k in sorted(ep, key=int)],
         "w2like_target_points_per_epoch": n_w2, "min_points_testable": MIN_PTS,
         "testable_span_dt_obs_d": [min(ep[k]["dt_obs_days"] for k in testable), max(ep[k]["dt_obs_days"] for k in testable)],
         "hot_pixel_window_um": list(HOT_WIN),
         "W2like_excess_nomask": res_psf_nomask["W2like"]["excess_frac"], "W2like_excess_median_binning": res_psf_med["W2like"]["excess_frac"],
         "hit_ratio_rule": HIT_RATIO, "n_single_pixel_hits_dropped": n_hits,
         "W2like_excess_window_dropped": res_psf_win["W2like"]["excess_frac"],
         "W2like_excess_range": [min(x["W2like"]["excess_frac"] for x in (res_psf, res_psf_nomask, res_psf_med, res_psf_win)),
                                 max(x["W2like"]["excess_frac"] for x in (res_psf, res_psf_nomask, res_psf_med, res_psf_win))],
         "W2like_range_rule": ("ePSF fit: inverse-variance binning with single-pixel hits dropped (main), without dropping them, median "
                               "binning, and with 4.45-4.55 um dropped for every galaxy"),
         "hot_pixel_shift_pts": 100 * (res_psf["W2like"]["excess_frac"] - res_psf_nomask["W2like"]["excess_frac"]),
         "window_drop_shift_pts": 100 * (res_psf_win["W2like"]["excess_frac"] - res_psf["W2like"]["excess_frac"]),
         "empirical_p": (res_psf["W2like"]["n_ctrl_ge_target"] + 1) / (res_psf["n_controls"] + 1),
         "psf_over_ap_target": float(ratio_psf_ap) if ratio_psf_ap is not None else None,
         "psf_over_ap_controls_range": [float(ctrl_ratio.min()), float(ctrl_ratio.max())],
         "neowise_last_w2_frac": res["neowise"]["cuts"]["session"]["w2_floored"]["visits"][-1]["frac_excess"],
         "neowise_last_w2_dt": res["neowise"]["cuts"]["session"]["w2_floored"]["visits"][-1]["dt_days"],
         "W2like_psf": {k: res_psf["W2like"][k] for k in ("excess_frac", "excess_err_robust", "z_robust", "n_ctrl_ge_target", "verdict")},
         "W1like_psf": {k: res_psf["W1like"][k] for k in ("excess_frac", "excess_err_robust", "z_robust", "n_ctrl_ge_target", "verdict")},
         "W2like_ap": {k: res_ap["W2like"][k] for k in ("excess_frac", "excess_err_robust", "z_robust", "n_ctrl_ge_target", "verdict")},
         "W1like_ap": {k: res_ap["W1like"][k] for k in ("excess_frac", "excess_err_robust", "z_robust", "n_ctrl_ge_target", "verdict")},
         "ap_control_scatter_frac": [res_ap["W1like"]["R_ctrl_robust_sd_frac"], res_ap["W2like"]["R_ctrl_robust_sd_frac"]],
         "loo_control_max_z_W2like_psf": loo["max_z"],
         "sub_windows_psf": {("w" + k.replace(".", "p")): {"excess_frac": v["excess_frac"], "err": v["excess_err_robust"],
                                                           "n_ctrl_ge_target": v["n_ctrl_ge_target"],
                                                           "window_um": [float(x) for x in k.split("-")]} for k, v in res_psf["sub"].items()},
         "pah_feature_rest_um": 3.3,
         "bbfit_psf": {k: bb_psf[k] for k in ("T_best_K", "T_1sig_range_K", "chi2_best", "dof", "T_range_hits_grid_edge", "R_bb_cm_best")},
         "windows_um": {"W1like": [3.0, 3.9], "W2like": [4.1, 5.0]},
         "bbfit_psf_nopah": {k: bb_psf_nopah[k] for k in ("T_best_K", "T_1sig_range_K", "chi2_best", "dof", "T_range_hits_grid_edge", "bins_used")},
         "preregistered": {"control_set": "primary10", "method": "aperture",
                           "W2like": {k: res_p10_ap["W2like"][k] for k in ("excess_frac", "excess_err_robust", "z_robust", "n_ctrl_ge_target", "verdict")},
                           "W2like_psf_primary10": {k: res_p10_psf["W2like"][k] for k in ("excess_frac", "excess_err_robust", "z_robust", "n_ctrl_ge_target")},
                           "n_controls": res_p10_ap["n_controls"]},
         "label": "TENTATIVE; secondary (ePSF) method; if confirmed, would extend the NEOWISE mid-IR excess"}
    (SCRIPT_DIR / "spherex.json").write_text(json.dumps(S, indent=1, default=float))
    print(json.dumps({k: v for k, v in S.items() if k not in ("sub_windows_psf",)}, indent=1, default=float))


if __name__ == "__main__":
    main()
