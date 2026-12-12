#!/usr/bin/env python
"""Step 5: one table of every reference star of the M13 time series (both dates, all detectors) with
  * the cross-date identification (gid: same star on 2026-10-02 and 2026-11-04/05; different detectors),
  * Gaia DR3 match (positions propagated to the Roman epoch), proper-motion membership,
  * multi-band AB magnitudes from the program-1055 coadd catalogues (F062 ... F213),
  * matches to the known-variable lists (Clement, VSX, Gaia DR3 variables, SIMBAD, ATNF pulsars).
Separations are computed on the tangent plane in arcsec; the function is checked at start-up against
a pair with a known separation.

Outputs (work/m13/results/): startable.parquet, astrometry_check.txt, known_match.csv
"""
import os, sys, glob
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(__file__))
from common import *

SEARCH = os.path.join(WORK, "search"); RES = os.path.join(WORK, "results"); EXT = os.path.join(WORK, "ext"); COL = os.path.join(WORK, "colors")
PM_M13 = (-3.149, -2.574)          # mas/yr, Vasiliev & Baumgardt (2021)
PLX_M13 = 0.135                    # mas (7.4 kpc)
EPOCH_ROMAN = 2026.80
FILTS = {"f062": "v02001001002001", "f087": "v02001001016001", "f106": "v02001001003001", "f129": "v02001001004001",
         "f146": "v02001001007001", "f158": "v01001001014001", "f184": "v02001001006001", "f213": "v02001001001001"}
FILTS_D0 = {"f087": "v01001001002001", "f146": "v01001001003001", "f213": "v01001001001001"}


def tp(ra, dec):
    """Tangent-plane offsets (arcsec) from the cluster centre."""
    return np.c_[(np.asarray(ra) - M13_RA) * np.cos(np.radians(M13_DEC)) * 3600.0, (np.asarray(dec) - M13_DEC) * 3600.0]


def match(ra1, dec1, ra2, dec2, radius):
    """Nearest neighbour of each (ra1, dec1) in list 2 within `radius` arcsec: index (-1 if none), separation."""
    t = cKDTree(tp(ra2, dec2))
    d, j = t.query(tp(ra1, dec1), distance_upper_bound=radius)
    ok = np.isfinite(d)
    return np.where(ok, j, -1), np.where(ok, d, np.nan)


def selfcheck():
    # 1 arcsec in Dec and 1 arcsec in RA at the cluster declination must come out as 1.000
    j, d = match([M13_RA, M13_RA], [M13_DEC, M13_DEC], [M13_RA, M13_RA + 1 / 3600 / np.cos(np.radians(M13_DEC)) + 1], [M13_DEC + 1 / 3600, M13_DEC], 5)
    assert abs(d[0] - 1.0) < 1e-6, d
    j, d = match([M13_RA], [M13_DEC], [M13_RA + 1 / 3600 / np.cos(np.radians(M13_DEC))], [M13_DEC], 5)
    assert abs(d[0] - 1.0) < 1e-6, d
    # V55 (Skydex entry: 250.452012, +36.437174) vs Clement V55 (16:41:48.47 +36:26:13.6): 0.24 arcsec expected by hand
    cl = pd.read_csv(os.path.join(EXT, "known_clement.csv")); v = cl[cl.name == "V55"].iloc[0]
    j, d = match([250.452012], [36.437174], [v.ra], [v.dec], 5)
    return float(d[0])


if __name__ == "__main__":
    os.makedirs(RES, exist_ok=True)
    log = open(os.path.join(RES, "astrometry_check.txt"), "w")
    def say(*a):
        s = " ".join(str(x) for x in a); print(s, flush=True); log.write(s + "\n")
    say("separation self-check passed; V55 Skydex position vs Clement position:", round(selfcheck(), 3), "arcsec")
    st = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(os.path.join(SEARCH, "*_stars.parquet")))], ignore_index=True)
    st = st[np.isfinite(st.ra) & np.isfinite(st.dec)].reset_index(drop=True)
    st["r_arcmin"] = np.hypot(*tp(st.ra, st.dec).T) / 60
    say("reference stars:", st.groupby("date").size().to_dict(), "quality:", st[st.qual].groupby("date").size().to_dict())
    # ---------------- cross-date identification
    d0 = st[st.date == 0]; d1 = st[st.date == 1]
    j, sep = match(d0.ra.values, d0.dec.values, d1.ra.values, d1.dec.values, 1.0)
    ok = j >= 0
    off = tp(d1.ra.values[j[ok]], d1.dec.values[j[ok]]) - tp(d0.ra.values[ok], d0.dec.values[ok])
    br = ok.copy(); br[ok] = (d0.mag.values[ok] < 21) & (sep[ok] < 0.3)
    o2 = tp(d1.ra.values[j[br]], d1.dec.values[j[br]]) - tp(d0.ra.values[br], d0.dec.values[br])
    say(f"date1-date0 offsets (arcsec, stars < 21 mag within 0.3): median dRA* {np.median(o2[:, 0]):+.4f} dDec {np.median(o2[:, 1]):+.4f}; "
        f"robust scatter {1.4826 * np.median(np.abs(o2[:, 0] - np.median(o2[:, 0]))):.4f} / {1.4826 * np.median(np.abs(o2[:, 1] - np.median(o2[:, 1]))):.4f}; n={br.sum()}")
    # mutual nearest neighbours within 0.12 arcsec
    j01, s01 = match(d0.ra.values, d0.dec.values, d1.ra.values, d1.dec.values, 0.12)
    j10, s10 = match(d1.ra.values, d1.dec.values, d0.ra.values, d0.dec.values, 0.12)
    mutual = (j01 >= 0) & (j10[np.clip(j01, 0, None)] == np.arange(len(d0)))
    gid = np.full(len(st), -1, "i8")
    i0 = d0.index.values; i1 = d1.index.values
    gid[i0] = np.arange(len(d0))
    g1 = np.full(len(d1), -1, "i8"); g1[j01[mutual]] = np.arange(len(d0))[mutual]
    nun = (g1 < 0).sum(); g1[g1 < 0] = len(d0) + np.arange(nun)
    gid[i1] = g1
    st["gid"] = gid
    st["both_dates"] = st.groupby("gid").date.transform("nunique") == 2
    other = st[["gid", "date", "det", "sid", "mag", "qual"]].copy(); other["date"] = 1 - other.date
    other = other.rename(columns={"det": "det_other", "sid": "sid_other", "mag": "mag_other", "qual": "qual_other"})
    st = st.merge(other, on=["gid", "date"], how="left")
    say(f"cross-date pairs (mutual nearest within 0.12 arcsec): {int(mutual.sum())}; both quality: {int((st.qual & (st.qual_other == True) & (st.date == 0)).sum())}")
    b = st[(st.date == 0) & st.qual & (st.qual_other == True)]
    dm = b.mag_other - b.mag
    for lo in (16, 18, 20, 22):
        m = (b.mag >= lo) & (b.mag < lo + 2)
        say(f"   mag {lo}-{lo + 2}: n={int(m.sum())} date1-date0 median {dm[m].median():+.4f} mag, robust scatter {1.4826 * (dm[m] - dm[m].median()).abs().median():.4f}")
    # ---------------- Gaia DR3
    g = pd.read_csv(os.path.join(EXT, "gaia_dr3_field.csv"))
    dt = EPOCH_ROMAN - 2016.0
    gra = g.ra + np.nan_to_num(g.pmra) * dt / 3.6e6 / np.cos(np.radians(g.dec)); gdec = g.dec + np.nan_to_num(g.pmdec) * dt / 3.6e6
    j, sep = match(st.ra.values, st.dec.values, gra.values, gdec.values, 0.3)
    ok = j >= 0
    o = tp(st.ra.values[ok], st.dec.values[ok]) - tp(gra.values[j[ok]], gdec.values[j[ok]])
    for d in (0, 1):
        m = (st.date.values[ok] == d) & (st.mag.values[ok] < 20)
        say(f"Roman - Gaia(2026.8) date {d}: median dRA* {np.median(o[m, 0]) * 1000:+.1f} mas, dDec {np.median(o[m, 1]) * 1000:+.1f} mas, "
            f"robust scatter {1.4826 * np.median(np.abs(o[m, 0] - np.median(o[m, 0]))) * 1000:.1f} / {1.4826 * np.median(np.abs(o[m, 1] - np.median(o[m, 1]))) * 1000:.1f} mas (n={m.sum()})")
    for c in ("source_id", "phot_g_mean_mag", "bp_rp", "pmra", "pmdec", "pmra_error", "pmdec_error", "parallax", "parallax_error", "ruwe", "phot_variable_flag"):
        v = np.full(len(st), np.nan, object if c in ("phot_variable_flag",) else "f8") if c != "source_id" else np.zeros(len(st), "i8")
        v[ok] = g[c].values[j[ok]]; st["gaia_" + c] = v
    st["gaia_sep"] = sep
    e2 = st.gaia_pmra_error ** 2 + st.gaia_pmdec_error ** 2
    st["pm_chi"] = np.sqrt(((st.gaia_pmra - PM_M13[0]) ** 2 + (st.gaia_pmdec - PM_M13[1]) ** 2) / (0.5 * e2 + 0.25 ** 2))
    st["pm_member"] = np.where(np.isfinite(st.pm_chi), np.where(st.pm_chi < 3.5, "member", "nonmember"), "no_pm")
    say("Gaia matches:", int(ok.sum()), " PM membership of matched quality stars:", st[st.qual].pm_member.value_counts().to_dict())
    # ---------------- colours from the coadd catalogues
    for filt, visit in list(FILTS.items()) + [(k + "_d0", v) for k, v in FILTS_D0.items()]:
        f = os.path.join(COL, f"{visit}_{filt[:4]}.parquet")
        if not os.path.exists(f): say("missing colour catalogue", f); continue
        c = pd.read_parquet(f, columns=["ra", "dec", "psf_flux", "psf_flux_err", "is_extended"])
        j, sep = match(st.ra.values, st.dec.values, c.ra.values, c.dec.values, 0.12)
        ok = j >= 0
        fl = np.full(len(st), np.nan); fl[ok] = c.psf_flux.values[j[ok]]
        er = np.full(len(st), np.nan); er[ok] = c.psf_flux_err.values[j[ok]]
        with np.errstate(all="ignore"):
            st["m_" + filt] = np.where(fl > 0, 31.4 - 2.5 * np.log10(fl), np.nan); st["e_" + filt] = np.where(fl > 0, 1.0857 * er / fl, np.nan)
        say(f"colour match {filt}: {int(ok.sum())} of {len(st)}")
    # ---------------- known variables
    kn = pd.read_csv(os.path.join(EXT, "known_all.csv"))
    rows = []
    for src, rad in (("Clement", 1.0), ("VSX", 1.0), ("GaiaDR3", 0.4), ("SIMBAD", 1.0), ("ATNF", 0.5)):
        k = kn[kn.src == src].reset_index(drop=True)
        name = np.full(len(st), "", object); ksep = np.full(len(st), np.nan)
        for d in (0, 1):
            s = st[st.date == d]
            # nearest star to each known object (brightest-within-radius would be biased in the core)
            j, sep = match(k.ra.values, k.dec.values, s.ra.values, s.dec.values, rad)
            for kk in np.where(j >= 0)[0]:
                idx = s.index[j[kk]]
                if name[idx] == "" or sep[kk] < ksep[idx]: name[idx] = k.name[kk]; ksep[idx] = sep[kk]
                rows.append(dict(src=src, name=k.name[kk], type=k.type[kk], period_d=k.period_d[kk], kmag=k.mag[kk], kamp=k.amp[kk], k_ra=k.ra[kk], k_dec=k.dec[kk],
                                 date=d, det=st.det[idx], sid=int(st.sid[idx]), sep=float(sep[kk]), mag=float(st.mag[idx]), qual=bool(st.qual[idx]), gid=int(st.gid[idx])))
            for kk in np.where(j < 0)[0]:
                rows.append(dict(src=src, name=k.name[kk], type=k.type[kk], period_d=k.period_d[kk], kmag=k.mag[kk], kamp=k.amp[kk], k_ra=k.ra[kk], k_dec=k.dec[kk],
                                 date=d, det="", sid=-1, sep=np.nan, mag=np.nan, qual=False, gid=-1))
        st["k_" + src] = name; st["ksep_" + src] = ksep
    km = pd.DataFrame(rows); km.to_csv(os.path.join(RES, "known_match.csv"), index=False)
    say("known objects matched to a reference star (per source, per date):")
    say(km.assign(m=km.sid >= 0, q=km.qual).groupby(["src", "date"])[["m", "q"]].sum().to_string())
    st.to_parquet(os.path.join(RES, "startable.parquet"))
    say("wrote startable.parquet", len(st))
    log.close()
