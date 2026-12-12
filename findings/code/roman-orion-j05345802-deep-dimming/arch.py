"""Archival catalogues in one standard form (RULES section 3).
load(field, survey) -> DataFrame with id, ra, dec, mjd (per band: mjd_<b>), and per band b: m_<b>, e_<b>, ok_<b> (usable),
plus ext (survey says extended) and survey-specific carry-along columns.  Magnitudes are in the survey's own (Vega) system.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import pandas as pd

RBEAM = dict(tmass=2.0, denis=2.0, vision=1.0, vcns=1.0, vvv=1.0, virac2=1.0, vhs=1.0, gcs=1.0, gps=1.0)
BANDS = dict(tmass=["J", "H", "K"], vision=["J", "H", "K"], vcns=["J", "H", "K"], vvv=["Z", "Y", "J", "H", "K"], virac2=["Z", "Y", "J", "H", "K"],
             vhs=["J", "H", "K"], gcs=["Z", "Y", "J", "H", "K"], gps=["J", "H", "K"])
SATLIM = dict(vision=dict(J=12.0, H=11.5, K=11.0), vcns=dict(J=12.0, H=11.5, K=11.0), vvv=dict(Z=12.5, Y=12.0, J=12.0, H=12.0, K=11.5),
              virac2=dict(Z=12.5, Y=12.0, J=12.0, H=12.0, K=11.5), vhs=dict(J=12.0, H=11.5, K=11.0, Y=12.0),
              gcs=dict(Z=11.5, Y=11.5, J=11.0, H=11.5, K=10.5), gps=dict(J=12.0, H=12.0, K=11.0), tmass=dict(J=4.0, H=4.0, K=4.0))


def _p(field, name):
    return os.path.join(W, "arch", field, name + ".parquet")


def tmass(field):
    d = pd.read_parquet(_p(field, "tmass"))
    o = pd.DataFrame(dict(id=d["2MASS"].astype(str).str.strip(), ra=d.RAJ2000.astype(float), dec=d.DEJ2000.astype(float)))
    mjd = d.JD.astype(float) - 2400000.5
    q = d.Qflg.astype(str).str.strip(); r = d.Rflg.astype(str).str.strip().str.zfill(3)
    b = d.Bflg.astype(str).str.strip().str.zfill(3); c = d.Cflg.astype(str).str.strip().str.zfill(3)
    x = pd.to_numeric(d.Xflg, errors="coerce").fillna(0).values; a = pd.to_numeric(d.Aflg, errors="coerce").fillna(0).values
    for i, (bn, col) in enumerate(zip("JHK", ["J", "H", "K"])):
        m = pd.to_numeric(d[col + "mag"], errors="coerce").values; e = pd.to_numeric(d["e_" + col + "mag"], errors="coerce").values
        o["m_" + bn] = m; o["e_" + bn] = e; o["mjd_" + bn] = mjd.values
        o["ok_" + bn] = (q.str[i].isin(list("ABC")).values & r.str[i].isin(list("123")).values & (c.str[i] == "0").values
                         & (b.str[i] == "1").values & (x == 0) & (a == 0) & np.isfinite(m) & np.isfinite(e))
    o["ext"] = x != 0
    o["prox"] = pd.to_numeric(d.prox, errors="coerce").values
    o["qflg"] = q.values; o["cflg"] = c.values
    return o


def vision(field):
    d = pd.read_parquet(_p(field, "vision"))
    o = pd.DataFrame(dict(id=d.VISION.astype(str).str.strip(), ra=d.RAJ2000.astype(float), dec=d.DEJ2000.astype(float)))
    for bn, col in zip("JHK", ["J", "H", "Ks"]):
        m = pd.to_numeric(d[col + "mag"], errors="coerce").values; e = pd.to_numeric(d["e_" + col + "mag"], errors="coerce").values
        org = d[col + "origin"].astype(str).str.strip().values
        o["m_" + bn] = m; o["e_" + bn] = e; o["mjd_" + bn] = pd.to_numeric(d[col + "MJD"], errors="coerce").values
        o["ok_" + bn] = np.isfinite(m) & (e <= 0.15) & (org == "VISION") & (m >= SATLIM["vision"][bn] + 0.5)
        o["org_" + bn] = org
    o["ext"] = (pd.to_numeric(d.ClassSex, errors="coerce").values < 0.5)
    o["classsex"] = pd.to_numeric(d.ClassSex, errors="coerce").values
    return o


def gcs(field):
    """UKIDSS GCS DR9 (VizieR II/319/gcs9). K = first K epoch (Kmag1); the second K epoch is carried as m_K2.
    Usable (RULES section 3): error <= 0.15, saturation bit (65536) of the post-processing error bits not set, fainter
    than saturation + 0.5.  The other error bits are carried as bits_<band> (labels)."""
    d = pd.read_parquet(_p(field, "gcs"))
    o = pd.DataFrame(dict(id=d.UGCS.astype(str).str.strip(), ra=pd.to_numeric(d.RAJ2000, errors="coerce"), dec=pd.to_numeric(d.DEJ2000, errors="coerce")))
    ep = pd.to_numeric(d.Epoch, errors="coerce").values
    cl = pd.to_numeric(d.cl, errors="coerce").values
    for bn, col, fl in (("Z", "Zmag", "Zflags"), ("Y", "Ymag", "Yflags"), ("J", "Jmag", "Jflags"), ("H", "Hmag", "Hflags"), ("K", "Kmag1", "Kflags1")):
        m = pd.to_numeric(d[col], errors="coerce").values; e = pd.to_numeric(d["e_" + col], errors="coerce").values
        f = pd.to_numeric(d[fl], errors="coerce").fillna(0).values
        o["m_" + bn] = m; o["e_" + bn] = e; o["mjd_" + bn] = (ep - 1858.879) * 365.25
        o["ok_" + bn] = np.isfinite(m) & (e <= 0.15) & ((f.astype(np.int64) & 65536) == 0) & (m >= SATLIM["gcs"][bn] + 0.5)
        o["bits_" + bn] = f
    o["m_K2"] = pd.to_numeric(d.Kmag2, errors="coerce").values; o["e_K2"] = pd.to_numeric(d.e_Kmag2, errors="coerce").values
    o["ext"] = ~np.isin(cl, (-1, -2))
    o["cl"] = cl
    return o


def vhs(field):
    """VISTA Hemisphere Survey DR5 (VizieR II/367/vhs_dr5): 2 arcsec diameter aperture-corrected magnitudes (ap3)."""
    d = pd.read_parquet(_p(field, "vhs"))
    o = pd.DataFrame(dict(id=d.Name.astype(str).str.strip(), ra=pd.to_numeric(d.RAJ2000, errors="coerce"), dec=pd.to_numeric(d.DEJ2000, errors="coerce")))
    mc = pd.to_numeric(d.Mclass, errors="coerce").values
    for bn, col in (("J", "J"), ("H", "H"), ("K", "Ks")):
        m = pd.to_numeric(d[col + "ap3"], errors="coerce").values; e = pd.to_numeric(d["e_" + col + "ap3"], errors="coerce").values
        f = pd.to_numeric(d[col + "perrbits"], errors="coerce").fillna(0).values.astype(np.int64)
        o["m_" + bn] = m; o["e_" + bn] = e; o["mjd_" + bn] = pd.to_numeric(d[col + "MJD"], errors="coerce").values
        o["ok_" + bn] = np.isfinite(m) & (e <= 0.15) & ((f & 65536) == 0) & (m >= SATLIM["vhs"][bn] + 0.5)
        o["bits_" + bn] = f
    o["ext"] = ~np.isin(mc, (-1, -2))
    o["cl"] = mc
    return o


def vcns(field):
    """VISTA Carina Nebula Survey (Preibisch+ 2014, VizieR J/A+A/572/A116/catalog): JHKs, observed 2012-03-06 to 04-11.
    The table gives magnitudes and S/N only; positions come from the IAU name (0.01 s, 0.1 arcsec).  Rows whose
    photometry was substituted from 2MASS (Src = 1) are not used."""
    d = pd.read_parquet(_p(field, "vcns"))
    o = pd.DataFrame(dict(id=d.Name.astype(str).str.strip(), ra=pd.to_numeric(d._RA, errors="coerce"), dec=pd.to_numeric(d._DE, errors="coerce")))
    src = pd.to_numeric(d.Src, errors="coerce").values
    for bn, col, sn in (("J", "Jmag", "S/N(J)"), ("H", "Hmag", "S/N(H)"), ("K", "Ksmag", "S/N(Ks)")):
        m = pd.to_numeric(d[col], errors="coerce").values; snr = pd.to_numeric(d[sn], errors="coerce").values
        with np.errstate(divide="ignore", invalid="ignore"): e = np.where(snr > 0, 1.0857 / snr, np.nan)
        o["m_" + bn] = m; o["e_" + bn] = e; o["mjd_" + bn] = 56010.0
        o["ok_" + bn] = np.isfinite(m) & (e <= 0.15) & (src == 0) & (m >= SATLIM["vcns"][bn] + 0.5)
    o["ext"] = False
    return o[np.isfinite(o.ra) & np.isfinite(o.dec)]


def virac2(field):
    """VIRAC2 (Smith+ 2025, VizieR II/387/virac2): PSF photometry of the VVV survey, mean magnitudes over 2010-2019
    (Ks from the time series, ZYJH from the few multi-colour epochs); positions at epoch 2014.0 with proper motions."""
    d = pd.read_parquet(_p(field, "virac2"))
    o = pd.DataFrame(dict(id=d.srcid.astype(str).str.strip(), ra=pd.to_numeric(d.RAJ2000, errors="coerce"), dec=pd.to_numeric(d.DEJ2000, errors="coerce")))
    for bn, col in (("Z", "Z"), ("Y", "Y"), ("J", "J"), ("H", "H"), ("K", "Ks")):
        m = pd.to_numeric(d[col + "mag"], errors="coerce").values; e = pd.to_numeric(d["e_" + col + "mag"], errors="coerce").values
        o["m_" + bn] = m; o["e_" + bn] = e; o["mjd_" + bn] = 56800.0
        o["ok_" + bn] = np.isfinite(m) & (e <= 0.15) & (m >= SATLIM["virac2"][bn] + 0.5)
    o["ext"] = False
    for c in ("pmRA", "pmDE", "KsEp1", "KsEpl", "MedKsmag", "SIKsmag", "etaKs", "Nep", "UWE"):
        if c in d: o[c] = pd.to_numeric(d[c], errors="coerce").values
    return o


def vvv(field):
    """VVV DR2 (VizieR II/348/vvv2): 2 arcsec aperture magnitudes of the 2010-2011 multi-colour epoch."""
    d = pd.read_parquet(_p(field, "vvv"))
    o = pd.DataFrame(dict(id=d.iauname.astype(str).str.strip(), ra=pd.to_numeric(d.RAJ2000, errors="coerce"), dec=pd.to_numeric(d.DEJ2000, errors="coerce")))
    mc = pd.to_numeric(d.mClass, errors="coerce").values
    for bn, col in (("Z", "Z"), ("Y", "Y"), ("J", "J"), ("H", "H"), ("K", "Ks")):
        m = pd.to_numeric(d[col + "mag3"], errors="coerce").values; e = pd.to_numeric(d["e_" + col + "mag3"], errors="coerce").values
        f = pd.to_numeric(d[col + "perrbits"], errors="coerce").fillna(0).values.astype(np.int64)
        o["m_" + bn] = m; o["e_" + bn] = e; o["mjd_" + bn] = 55500.0
        o["ok_" + bn] = np.isfinite(m) & (e <= 0.15) & ((f & 65536) == 0) & (m >= SATLIM["vvv"][bn] + 0.5)
    o["ext"] = ~np.isin(mc, (-1, -2)); o["cl"] = mc
    return o


def gps(field):
    """UKIDSS Galactic Plane Survey DR6 (VizieR II/316/gps6): 2 arcsec aperture magnitudes; K = first K epoch, the
    second K epoch is carried as m_K2.  Duplicated sources (m = 2) are dropped."""
    d = pd.read_parquet(_p(field, "gps"))
    d = d[pd.to_numeric(d.m, errors="coerce").values != 2]
    o = pd.DataFrame(dict(id=d.UGPS.astype(str).str.strip(), ra=pd.to_numeric(d.RAICRS, errors="coerce"), dec=pd.to_numeric(d.DEICRS, errors="coerce")))
    ep = pd.to_numeric(d.Epoch, errors="coerce").values; mjd = (ep - 1858.879) * 365.25
    cl = pd.to_numeric(d.cl, errors="coerce").values
    for bn, col, fl in (("J", "Jmag", "Jflags"), ("H", "Hmag", "Hflags"), ("K", "Kmag1", "Kflag1")):
        m = pd.to_numeric(d[col], errors="coerce").values; e = pd.to_numeric(d["e_" + col], errors="coerce").values
        f = pd.to_numeric(d[fl], errors="coerce").fillna(0).values.astype(np.int64)
        o["m_" + bn] = m; o["e_" + bn] = e; o["mjd_" + bn] = mjd
        o["ok_" + bn] = np.isfinite(m) & (e <= 0.15) & ((f & 65536) == 0) & (m >= SATLIM["gps"][bn] + 0.5)
    o["m_K2"] = pd.to_numeric(d.Kmag2, errors="coerce").values; o["e_K2"] = pd.to_numeric(d.e_Kmag2, errors="coerce").values
    o["ext"] = ~np.isin(cl, (-1, -2)); o["cl"] = cl
    return o


LOADERS = dict(tmass=tmass, vision=vision, gcs=gcs, vhs=vhs, vcns=vcns, virac2=virac2, vvv=vvv, gps=gps)


def load(field, survey):
    """Amendment 10 (2026-12-12): the VizieR extractions of 02_fetch_arch.py repeat every source that lies in the overlap
    of two query boxes or strips (drop_duplicates there compared the per-query distance columns _r/_x/_y/_p, which differ),
    so a duplicated source sat on top of its own copy.  Exact repeats (same id and same position) are removed here."""
    o = LOADERS[survey](field)
    o = o[~o.duplicated(subset=["id", "ra", "dec"])]
    return o.reset_index(drop=True)
