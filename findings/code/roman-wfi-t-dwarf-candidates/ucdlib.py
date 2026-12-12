"""Shared helpers for the ultracool-dwarf search (code/ucd). Thread limits are set before numpy is imported."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import time, io, sys, numpy as np, pandas as pd, requests
import pyarrow as _pa
_pa.set_cpu_count(1); _pa.set_io_thread_count(1)

ARC = 3600.0
UA = {"User-Agent": "ucd-search/1.0"}
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))    # project root: two levels above this file
W = ROOT + "/work/ucd"
QLOG = W + "/logs/queries.log"
PY = ROOT + "/.venv/bin/python"
RFILT = ["f062", "f087", "f106", "f129", "f146", "f158", "f184", "f213"]


def log_query(ctx, url, query, status, nbytes, secs):
    os.makedirs(os.path.dirname(QLOG), exist_ok=True)
    with open(QLOG, "a") as f:
        f.write("%s | %s | %s | %s | %s | %d | %.1f\n" % (time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime()), ctx, url,
                                                         " ".join(str(query).split())[:600], status, nbytes, secs))


def http_get(url, dest=None, ctx="", timeout=300, tries=3, params=None, stream=False):
    """GET with a generic client name; returns bytes (or writes dest). Every attempt is logged."""
    if dest and os.path.exists(dest) and os.path.getsize(dest) > 0:
        return dest
    last = None
    for k in range(tries):
        t0 = time.time()
        try:
            r = requests.get(url, headers=UA, timeout=timeout, params=params, stream=bool(dest))
            if r.status_code != 200:
                log_query(ctx, url, params or "", r.status_code, 0, time.time() - t0); last = "HTTP %s" % r.status_code
                if r.status_code in (403, 404): break
                time.sleep(3 + 5 * k); continue
            if dest:
                os.makedirs(os.path.dirname(dest), exist_ok=True); n = 0
                with open(dest + ".part", "wb") as f:
                    for ch in r.iter_content(1 << 20): f.write(ch); n += len(ch)
                os.replace(dest + ".part", dest)
                log_query(ctx, url, params or "", 200, n, time.time() - t0); return dest
            log_query(ctx, url, params or "", 200, len(r.content), time.time() - t0)
            return r.content
        except Exception as e:
            log_query(ctx, url, params or "", "EXC:" + type(e).__name__, 0, time.time() - t0); last = repr(e)
            time.sleep(3 + 5 * k)
    raise RuntimeError("GET failed (%s): %s %s" % (ctx, url, last))


def tap_sync(url, query, ctx="", fmt="csv", timeout=600, tries=3):
    data = {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": fmt, "QUERY": query}
    last = None
    for k in range(tries):
        t0 = time.time()
        try:
            r = requests.post(url, data=data, headers=UA, timeout=timeout)
            log_query(ctx, url, query, r.status_code, len(r.content), time.time() - t0)
            if r.status_code == 200 and not r.text.lstrip().startswith("<"):
                return pd.read_csv(io.StringIO(r.text))
            last = "HTTP %s: %s" % (r.status_code, r.text[:300])
        except Exception as e:
            log_query(ctx, url, query, "EXC:" + type(e).__name__, 0, time.time() - t0); last = repr(e)
        time.sleep(3 + 5 * k)
    raise RuntimeError("TAP failed (%s): %s" % (ctx, last))


IRSA = "https://irsa.ipac.caltech.edu/TAP/sync"
GAIA = "https://gea.esac.esa.int/tap-server/tap/sync"
DATALAB = "https://datalab.noirlab.edu/tap/sync"
SIMBAD = "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"
VIZTAP = "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync"
VIZ = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
ESO = "https://archive.eso.org/tap_cat/sync"


def abmag(f):
    with np.errstate(invalid="ignore", divide="ignore"):
        return 31.4 - 2.5 * np.log10(f)


def tan_project(ra, dec, ra0, dec0):
    ra = np.radians(np.asarray(ra, float)); dec = np.radians(np.asarray(dec, float)); a0 = np.radians(ra0); d0 = np.radians(dec0)
    c = np.sin(d0) * np.sin(dec) + np.cos(d0) * np.cos(dec) * np.cos(ra - a0)
    xi = np.cos(dec) * np.sin(ra - a0) / c
    eta = (np.cos(d0) * np.sin(dec) - np.sin(d0) * np.cos(dec) * np.cos(ra - a0)) / c
    return np.degrees(xi) * ARC, np.degrees(eta) * ARC


def tan_deproject(xi, eta, ra0, dec0):
    xi = np.radians(np.asarray(xi, float) / ARC); eta = np.radians(np.asarray(eta, float) / ARC); a0 = np.radians(ra0); d0 = np.radians(dec0)
    den = np.cos(d0) - eta * np.sin(d0)
    ra = a0 + np.arctan2(xi, den)
    dec = np.arctan2((np.sin(d0) + eta * np.cos(d0)) * np.cos(ra - a0), den)
    return np.degrees(ra) % 360, np.degrees(dec)


def sep_arcsec(ra1, dec1, ra2, dec2):
    """angular separation in arcsec (haversine); checked on a known pair in 00_selftest"""
    a1, d1, a2, d2 = [np.radians(np.asarray(v, float)) for v in (ra1, dec1, ra2, dec2)]
    h = np.sin((d2 - d1) / 2) ** 2 + np.cos(d1) * np.cos(d2) * np.sin((a2 - a1) / 2) ** 2
    return np.degrees(2 * np.arcsin(np.sqrt(h))) * ARC


def mad_sigma(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return 1.4826 * np.median(np.abs(x - np.median(x))) if len(x) else np.nan


def load_ok():
    """True if a new worker may be started (1-minute load below 50)."""
    return float(open("/proc/loadavg").read().split()[0]) < 50.0
