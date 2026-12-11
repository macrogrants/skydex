"""Shared helpers for the proper-motion search (code/pm). Single-thread limits are set before numpy is imported."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import time, io, numpy as np, pandas as pd, requests
import pyarrow as _pa
_pa.set_cpu_count(1); _pa.set_io_thread_count(1)

ARC = 3600.0
UA = {"User-Agent": "pm-search/1.0"}
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))    # project root: two levels above this file
W = ROOT + "/work/pm"
QLOG = W + "/queries.log"


def log_query(ctx, url, query, status, nbytes, secs):
    with open(QLOG, "a") as f:
        f.write("%s | %s | %s | %s | %s | %d | %.1f\n" % (time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime()), ctx, url,
                                                         " ".join(query.split())[:600], status, nbytes, secs))


def tap_sync(url, query, ctx="", fmt="csv", timeout=600, tries=3, extra=None):
    """Synchronous TAP query -> DataFrame (CSV). Logs every attempt."""
    data = {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": fmt, "QUERY": query}
    if extra: data.update(extra)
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
            log_query(ctx, url, query, "EXC:" + type(e).__name__, 0, time.time() - t0)
            last = repr(e)
        time.sleep(3 + 5 * k)
    raise RuntimeError("TAP failed (%s): %s" % (ctx, last))


IRSA = "https://irsa.ipac.caltech.edu/TAP/sync"
GAIA = "https://gea.esac.esa.int/tap-server/tap/sync"
DATALAB = "https://datalab.noirlab.edu/tap/sync"


def abmag(f):
    with np.errstate(invalid="ignore", divide="ignore"):
        return 31.4 - 2.5 * np.log10(f)


def tan_project(ra, dec, ra0, dec0):
    """gnomonic projection -> (xi, eta) in arcsec"""
    ra = np.radians(np.asarray(ra, float)); dec = np.radians(np.asarray(dec, float)); a0 = np.radians(ra0); d0 = np.radians(dec0)
    c = np.sin(d0) * np.sin(dec) + np.cos(d0) * np.cos(dec) * np.cos(ra - a0)
    xi = np.cos(dec) * np.sin(ra - a0) / c
    eta = (np.cos(d0) * np.sin(dec) - np.sin(d0) * np.cos(dec) * np.cos(ra - a0)) / c
    return np.degrees(xi) * ARC, np.degrees(eta) * ARC


def tan_deproject(xi, eta, ra0, dec0):
    xi = np.radians(np.asarray(xi, float) / ARC); eta = np.radians(np.asarray(eta, float) / ARC); a0 = np.radians(ra0); d0 = np.radians(dec0)
    rho = np.hypot(xi, eta); c = np.arctan(rho)
    with np.errstate(invalid="ignore", divide="ignore"):
        dec = np.arcsin(np.cos(c) * np.sin(d0) + np.where(rho > 0, eta * np.sin(c) * np.cos(d0) / rho, 0))
        ra = a0 + np.arctan2(xi * np.sin(c), rho * np.cos(d0) * np.cos(c) - eta * np.sin(d0) * np.sin(c))
    ra = np.where(rho > 0, ra, a0); dec = np.where(rho > 0, dec, d0)
    return np.degrees(ra) % 360, np.degrees(dec)


def mad_sigma(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    if len(x) == 0: return np.nan
    return 1.4826 * np.median(np.abs(x - np.median(x)))


def decyear(mjd):
    return 2000.0 + (np.asarray(mjd, float) - 51544.5) / 365.25
