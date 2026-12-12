"""Shared helpers of the white-dwarf infrared-excess search. Paths are relative to the project root."""
import os
for _k in ["OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"]: os.environ[_k] = "1"
import sys, json, numpy as np, requests
W = "work/wd"; BUCKET = "https://stpubdata.s3.amazonaws.com/"; ARC = 3600.0
FILTS = ["f062", "f087", "f106", "f129", "f146", "f158", "f184", "f213"]
_s = requests.Session(); _s.headers["User-Agent"] = "python-requests"

def http_get(key, dest, retries=5, timeout=300):
    if os.path.exists(dest) and os.path.getsize(dest) > 0: return dest
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    for a in range(retries):
        try:
            r = _s.get(BUCKET + key, timeout=timeout, stream=True); r.raise_for_status()
            with open(dest + ".part", "wb") as f:
                for ch in r.iter_content(1 << 20): f.write(ch)
            os.replace(dest + ".part", dest); return dest
        except Exception:
            if a == retries - 1: raise

def tan_project(ra, dec, ra0, dec0):
    """-> xi (east), eta (north) in arcsec"""
    ra = np.radians(np.asarray(ra, float)); dec = np.radians(np.asarray(dec, float)); a0 = np.radians(ra0); d0 = np.radians(dec0)
    c = np.sin(d0) * np.sin(dec) + np.cos(d0) * np.cos(dec) * np.cos(ra - a0)
    return np.degrees(np.cos(dec) * np.sin(ra - a0) / c) * ARC, np.degrees((np.cos(d0) * np.sin(dec) - np.sin(d0) * np.cos(dec) * np.cos(ra - a0)) / c) * ARC

def tan_deproject(xi, eta, ra0, dec0):
    xi = np.radians(np.asarray(xi, float) / ARC); eta = np.radians(np.asarray(eta, float) / ARC); a0 = np.radians(ra0); d0 = np.radians(dec0)
    den = np.cos(d0) - eta * np.sin(d0); ra = a0 + np.arctan2(xi, den); dec = np.arctan2((np.sin(d0) + eta * np.cos(d0)) * np.cos(ra - a0), den)
    return np.degrees(ra) % 360, np.degrees(dec)

def sep_arcsec(ra1, dec1, ra2, dec2):
    a1, d1, a2, d2 = [np.radians(np.asarray(x, float)) for x in (ra1, dec1, ra2, dec2)]
    s = np.sin((d2 - d1) / 2) ** 2 + np.cos(d1) * np.cos(d2) * np.sin((a2 - a1) / 2) ** 2
    return np.degrees(2 * np.arcsin(np.sqrt(np.clip(s, 0, 1)))) * ARC

def abmag(f): return 31.4 - 2.5 * np.log10(np.maximum(np.asarray(f, float), 1e-9))

def geometry():
    """18 detector corner sets in the frame of WFI01: (u, v) arcsec = tangent-plane offsets about the WFI01 reference point rotated by -roll_ref."""
    return {int(k): np.array(v) for k, v in json.load(open(W + "/geometry.json")).items()}

def det_polys(ra_ref, dec_ref, roll_ref, geom):
    """sky polygons (ra, dec arrays) of the 18 detectors for a WFI01 reference pointing"""
    th = np.radians(roll_ref); c, s = np.cos(th), np.sin(th); out = {}
    for d, uv in geom.items():
        xi = uv[:, 0] * c + uv[:, 1] * s; eta = -uv[:, 0] * s + uv[:, 1] * c; out[d] = tan_deproject(xi, eta, ra_ref, dec_ref)
    return out

def to_uv(ra, dec, ra_ref, dec_ref, roll_ref):
    xi, eta = tan_project(ra, dec, ra_ref, dec_ref); th = np.radians(roll_ref); c, s = np.cos(th), np.sin(th)
    return xi * c - eta * s, xi * s + eta * c

def inside_poly(u, v, poly, margin=0.0):
    """points inside convex quadrilateral poly (4x2) by at least margin (arcsec)"""
    cen = poly.mean(0); ok = np.ones(np.shape(u), bool)
    for i in range(len(poly)):
        a = poly[i]; b = poly[(i + 1) % len(poly)]; n = np.array([-(b[1] - a[1]), b[0] - a[0]]); n = n / np.hypot(*n)
        if np.dot(cen - a, n) < 0: n = -n
        ok &= ((u - a[0]) * n[0] + (v - a[1]) * n[1]) >= margin
    return ok
