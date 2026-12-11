"""Host/context queries for the COSMOS candidates C1049_T07 and C1049_T08: IRSA TAP cones (6 arcsec) on COSMOS2020 (Classic and Farmer),
COSMOS2015, the DEIMOS redshift catalogue, the 2008 photo-z catalogue, Chandra-COSMOS Legacy, VLA 3 GHz; NED and SIMBAD cones (10 arcsec); Milky Way extinction (IRSA dust service).
Anonymous public endpoints, generic client name.   usage: cos_host.py  -> work/transients2/cosmos_t/host.json"""
import requests, io, json, time, numpy as np, pandas as pd
UA = {"User-Agent": "python-requests"}; out = {}
C = {"C1049_T07": (149.940998, 2.395029), "C1049_T08": (150.264663, 2.394148)}
def now(): return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
def sep(ra1, dec1, ra2, dec2):
    a1, d1, a2, d2 = map(np.radians, (ra1, dec1, ra2, dec2)); h = np.sin((d2 - d1) / 2) ** 2 + np.cos(d1) * np.cos(d2) * np.sin((a2 - a1) / 2) ** 2
    return np.degrees(2 * np.arcsin(np.sqrt(h))) * 3600
def tap(url, q, fmt="csv"):
    r = requests.post(url, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT=fmt, QUERY=q), headers=UA, timeout=(20, 180)); r.raise_for_status(); return r.text
IR = "https://irsa.ipac.caltech.edu/TAP/sync"      # VizieR TAP did not answer on 2026-12-11 (connect timeout); IRSA serves the same COSMOS catalogues
COLS = {"cosmos2020c": "id, ra, dec, flux_radius, hsc_r_mag_auto, hsc_i_mag_auto, uvista_j_mag_auto, uvista_h_mag_auto, uvista_ks_mag_auto, acs_f814w_mag, lp_zbest, lp_type, lp_zpdf, lp_zpdf_l68, lp_zpdf_u68, lp_zq, lp_mass_med, lp_sfr_med, ez_z_phot, ez_z160, ez_z840, id_cosmos2015",
        "cosmos2020f": "id, ra, dec, hsc_r_mag, hsc_i_mag, uvista_j_mag, uvista_h_mag, uvista_ks_mag, acs_f814w_mag, lp_zbest, lp_type, lp_zpdf, lp_zpdf_l68, lp_zpdf_u68, lp_mass_med, ez_z_phot, ez_z160, ez_z840, id_classic",
        "cosmos2015": "id, ra, dec, ip_mag_auto, h_mag_auto, ks_mag_auto, photoz, type, zpdf, zpdf_l68, zpdf_h68, mass_med", "cosmos_deimos": "*", "cosmos_zphot_mag25": "*", "cosmos_chandra_2016": "*", "cosmos_vla3ghz": "*"}
def irsa(table, ra, dec, r=6.0):
    cols = COLS[table]
    try: t = tap(IR, "SELECT %s FROM %s WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%f,%f,%f))=1" % (cols, table, ra, dec, r / 3600))
    except Exception: t = tap(IR, "SELECT * FROM %s WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%f,%f,%f))=1" % (table, ra, dec, r / 3600))
    d = pd.read_csv(io.StringIO(t))
    if not len(d): return []
    d["sep_arcsec"] = sep(ra, dec, d.ra, d.dec).round(2); d["pa_deg"] = (np.degrees(np.arctan2((d.ra - ra) * np.cos(np.radians(dec)), d["dec"] - dec)) % 360).round(0)
    keep = [c for c in d.columns if c in cols.replace(" ", "").split(",") + ["sep_arcsec", "pa_deg"]] if cols != "*" else [c for c in d.columns if not c.startswith(("x", "y", "z", "htm", "spt")) or c in ("zspec", "zphot")]
    return json.loads(d.sort_values("sep_arcsec")[keep].dropna(axis=1, how="all").to_json(orient="records"))
def step(name, fn):
    try: out[name] = dict(status="OK", time=now(), result=fn())
    except Exception as e: out[name] = dict(status="FAILED", time=now(), error=repr(e)[:300])
    print(name, json.dumps(out[name])[:600])
tabs = list(COLS)
for cid, (ra, dec) in C.items():
    for t in tabs: step("%s|%s" % (cid, t), lambda t=t: irsa(t, ra, dec))
    step(cid + "|ned_10arcsec", lambda: pd.read_csv(io.StringIO(tap("https://ned.ipac.caltech.edu/tap/sync", "SELECT prefname, prefphytype, ra, dec, z, zflag FROM NEDTAP.objdir WHERE CONTAINS(POINT('J2000',ra,dec),CIRCLE('J2000',%f,%f,%f))=1" % (ra, dec, 10 / 3600)))).assign(sep_arcsec=lambda d: sep(ra, dec, d.ra, d.dec).round(2)).sort_values("sep_arcsec").to_dict("records"))
    def dust():
        import re
        r = requests.get("https://irsa.ipac.caltech.edu/cgi-bin/DUST/nph-dust", params={"locstr": "%.6f %.6f equ j2000" % (ra, dec)}, headers=UA, timeout=(20, 90)); r.raise_for_status(); f = lambda tag: float(re.search(r"<%s>\s*([-\d.]+)" % tag, r.text).group(1))
        return dict(ebv_sandf_mean=f("meanValueSandF"), ebv_sfd_mean=f("meanValueSFD"))
    step(cid + "|mw_dust", dust)
json.dump(out, open("work/transients2/cosmos_t/host.json", "w"), indent=1, default=str)
