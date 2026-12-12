"""Archival infrared photometry at a position (read-only cone queries; every query logged by wdq.tap; a failed query is FAILED, never 'no match').
IRSA TAP: 2MASS point sources (fp_psc), AllWISE (allwise_p3as_psd), CatWISE2020 (catwise_2020). ESO TAP: VISTA Hemisphere Survey (safcat.VHS_CAT_V3).
Positions sent are those of catalogued Gaia sources; nothing else is sent."""
import sys; sys.path.insert(0, "code/wd")
from wdlib import *
from wdq import tap
import pandas as pd
IRSA = "https://irsa.ipac.caltech.edu/TAP/sync"; ESO = "https://archive.eso.org/tap_cat/sync"
# Vega -> AB offsets of the WISE bands (SVO zero points, from work/wd/filters_meta.csv) are read where needed by the caller
def cone(ra, dec, pmra, pmdec, radius=6.0, tag=""):
    """all rows within `radius` arcsec of the 2016.0 position; separations are also given from the position moved to each survey's mean epoch"""
    out = {}; cd = np.cos(np.radians(dec))
    def at(ep): return ra + pmra * (ep - 2016.0) / 3.6e6 / cd, dec + pmdec * (ep - 2016.0) / 3.6e6
    q = {"2MASS": (IRSA, "SELECT ra, dec, j_m, j_msigcom, h_m, h_msigcom, k_m, k_msigcom, ph_qual, cc_flg, jdate FROM fp_psc WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.6f)) = 1", 1999.0),
         "AllWISE": (IRSA, "SELECT ra, dec, w1mpro, w1sigmpro, w2mpro, w2sigmpro, w3mpro, w3sigmpro, w4mpro, w4sigmpro, cc_flags, ext_flg, ph_qual, nb, na FROM allwise_p3as_psd WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.6f)) = 1", 2010.5),
         "CatWISE2020": (IRSA, "SELECT ra, dec, w1mpro, w1sigmpro, w2mpro, w2sigmpro, pmra, pmdec, sigpmra, sigpmdec, ab_flags, cc_flags FROM catwise_2020 WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.6f)) = 1", 2014.1),
         "VHS": (ESO, "SELECT RA2000, DEC2000, YAPERMAG3, YAPERMAG3ERR, JAPERMAG3, JAPERMAG3ERR, HAPERMAG3, HAPERMAG3ERR, KSAPERMAG3, KSAPERMAG3ERR, MERGEDCLASS, JMJD FROM safcat.VHS_CAT_V3 WHERE CONTAINS(POINT('', RA2000, DEC2000), CIRCLE('', %.6f, %.6f, %.6f)) = 1", 2013.0)}
    for name, (url, adql, ep) in q.items():
        if name == "VHS" and dec > 3: out[name] = (None, "outside the survey (declination > 0)"); continue
        d, s = tap(url, adql % (ra, dec, radius / 3600), timeout=120, retries=1, tag="archival %s %s" % (name, tag))
        if d is not None and len(d):
            rc = [c for c in d.columns if c.lower() in ("ra", "ra2000")][0]; dc = [c for c in d.columns if c.lower() in ("dec", "dec2000")][0]; a, b = at(ep)
            d["sep_at_epoch"] = sep_arcsec(d[rc], d[dc], a, b); d["sep_2016"] = sep_arcsec(d[rc], d[dc], ra, dec); d["assumed_epoch"] = ep; d = d.sort_values("sep_at_epoch")
        out[name] = (d, s)
    return out
