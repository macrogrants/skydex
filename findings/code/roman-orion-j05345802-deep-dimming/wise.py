"""WISE / NEOWISE single-exposure photometry from IRSA TAP (public, no account), binned per visit.
Control: V1118 Ori (83.6863, -5.5617) must return NEOWISE rows.  Library + command line:  wise.py <ra> <dec> [radius_arcsec]
"""
import os, sys, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import requests, pandas as pd, vz

TAP = "https://irsa.ipac.caltech.edu/TAP/sync"
_s = requests.Session(); _s.headers.update(UA)
TABLES = [("neowiser_p1bs_psd", "ra,dec,mjd,w1mpro,w1sigmpro,w2mpro,w2sigmpro,qual_frame,cc_flags,w1rchi2,w2rchi2"),
          ("allwise_p3as_mep", "ra,dec,mjd,w1mpro_ep,w1sigmpro_ep,w2mpro_ep,w2sigmpro_ep,qi_fact,cc_flags")]


def lightcurve(ra, dec, rad=2.5, cache=None):
    """All single-exposure rows within rad arcsec; returns DataFrame(mjd, w1, e1, w2, e2, src)."""
    if cache and os.path.exists(cache): return pd.read_csv(cache)
    parts = []
    for tab, cols in TABLES:
        q = "SELECT %s FROM %s WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.6f,%.6f,%.6f))=1" % (cols, tab, ra, dec, rad / 3600.0)
        err = None
        for a in range(3):
            try:
                r = _s.post(TAP, data=dict(QUERY=q, FORMAT="CSV"), timeout=180); r.raise_for_status()
                d = pd.read_csv(io.StringIO(r.text)); break
            except Exception as e:
                d = None; err = str(e)[:150]; time.sleep(3 * (a + 1))
        vz.log(dict(tag="irsa_" + tab, url=TAP, ra=round(ra, 5), dec=round(dec, 5), rows=(len(d) if d is not None else None), **({"error": err} if d is None else {})))
        if d is None or len(d) == 0: continue
        if tab.startswith("neowiser"):
            d = d.rename(columns=dict(w1mpro="w1", w1sigmpro="e1", w2mpro="w2", w2sigmpro="e2")); d = d[d.qual_frame > 0]
        else:
            d = d.rename(columns=dict(w1mpro_ep="w1", w1sigmpro_ep="e1", w2mpro_ep="w2", w2sigmpro_ep="e2"))
        d["src"] = tab; parts.append(d[["mjd", "w1", "e1", "w2", "e2", "src"]])
    out = pd.concat(parts, ignore_index=True).sort_values("mjd") if parts else pd.DataFrame(columns=["mjd", "w1", "e1", "w2", "e2", "src"])
    if cache: out.to_csv(cache, index=False)
    return out


def visits(lc, gap=30.0):
    """Median magnitude per visit (groups of exposures separated by more than `gap` days)."""
    if len(lc) == 0: return pd.DataFrame(columns=["mjd", "w1", "w1_sd", "w2", "w2_sd", "n"])
    g = (lc.mjd.diff().fillna(0) > gap).cumsum(); rows = []
    for _, d in lc.groupby(g):
        rows.append(dict(mjd=d.mjd.mean(), w1=d.w1.median(), w1_sd=d.w1.std(), w2=d.w2.median(), w2_sd=d.w2.std(), n=len(d)))
    return pd.DataFrame(rows)


if __name__ == "__main__":
    ra, dec = float(sys.argv[1]), float(sys.argv[2]); rad = float(sys.argv[3]) if len(sys.argv) > 3 else 2.5
    v = visits(lightcurve(ra, dec, rad)); print(v.round(3).to_string())
