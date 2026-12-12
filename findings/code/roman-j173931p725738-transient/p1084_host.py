"""Host/context queries for the program-1084 candidates P1084_T57 and P1084_T60 (adapted from c1020_host.py): NED and SIMBAD cones, SDSS DR16 (VizieR V/154: photometry, photometric and
spectroscopic redshift), Legacy Surveys DR8 photometric redshifts (VizieR VII/292, Duncan 2022), NOIRLab Data Lab TAP (Legacy DR10
tractor + photo_z, DESI DR1 redshift catalogue), Milky Way extinction (IRSA dust service).  Anonymous public endpoints, generic client.
usage: p1084_host.py <id>  -> work/transients2/p1084_t/<id>/host.json"""
import sys, requests, io, json, time, numpy as np, pandas as pd
UA = {"User-Agent": "python-requests"}; CID = sys.argv[1]; RA, DEC = {"P1084_T57": (265.096375, 73.050169), "P1084_T60": (264.882793, 72.960745)}[CID]; out = {}
def now(): return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
def sep(ra1, dec1, ra2, dec2):
    a1, d1, a2, d2 = map(np.radians, (ra1, dec1, np.asarray(ra2, float), np.asarray(dec2, float))); h = np.sin((d2 - d1) / 2) ** 2 + np.cos(d1) * np.cos(d2) * np.sin((a2 - a1) / 2) ** 2
    return np.degrees(2 * np.arcsin(np.sqrt(h))) * 3600
def tap(url, q, fmt="csv"):
    r = requests.post(url, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT=fmt, QUERY=q), headers=UA, timeout=(20, 120)); r.raise_for_status()
    if "QUERY_STATUS" in r.text[:2000] and "ERROR" in r.text[:2000]: raise RuntimeError(r.text[:300])
    return r.text
def step(name, fn):
    try: out[name] = dict(status="OK", time=now(), result=fn())
    except Exception as e: out[name] = dict(status="FAILED", time=now(), error=repr(e)[:300])
    print(name, json.dumps(out[name], default=str)[:1800])
def tab(t, racol, deccol, sepname="sep_arcsec", s="\t"):
    d = pd.read_csv(io.StringIO(t), sep=s)
    if not len(d): return []
    d[sepname] = np.round(sep(RA, DEC, d[racol], d[deccol]), 2); return d.sort_values(sepname).to_dict("records")
C = lambda r, a="ra", b="dec", s="ICRS": "CONTAINS(POINT('%s',%s,%s),CIRCLE('%s',%f,%f,%f))=1" % (s, a, b, s, RA, DEC, r / 3600)
SIM = "https://simbad.harvard.edu/simbad/sim-tap/sync"; NED = "https://ned.ipac.caltech.edu/tap/sync"; VIZ = "https://tapvizier.cds.unistra.fr/TAPVizieR/tap/sync"; DL = "https://datalab.noirlab.edu/tap/sync"
steps = [
 ("simbad_30arcsec", lambda: tab(tap(SIM, "SELECT main_id, otype, ra, dec, rvz_redshift FROM basic WHERE " + C(30), "tsv"), "ra", "dec")),
 ("simbad_galaxies_5arcmin", lambda: tab(tap(SIM, "SELECT main_id, otype, ra, dec, rvz_redshift, galdim_majaxis FROM basic WHERE " + C(300) + " AND rvz_redshift IS NOT NULL", "tsv"), "ra", "dec")[:12]),
 ("ned_15arcsec", lambda: tab(tap(NED, "SELECT prefname, prefphytype, ra, dec, z, zunc, zflag FROM NEDTAP.objdir WHERE " + C(15, s="J2000")), "ra", "dec", s=",")),
 ("ned_with_z_3arcmin", lambda: tab(tap(NED, "SELECT prefname, prefphytype, ra, dec, z, zflag FROM NEDTAP.objdir WHERE " + C(180, s="J2000") + " AND z IS NOT NULL"), "ra", "dec", s=",")[:15]),
 ("control_sdss_dr16_known_galaxy", lambda: tab(tap(VIZ, 'SELECT TOP 3 objID, RA_ICRS, DE_ICRS, class, rmag, zsp, zph FROM "V/154/sdss16" WHERE CONTAINS(POINT(\'ICRS\',RA_ICRS,DE_ICRS),CIRCLE(\'ICRS\',140.686920,27.093573,0.002))=1', "tsv"), "RA_ICRS", "DE_ICRS")),
 ("sdss_dr16_10arcsec", lambda: tab(tap(VIZ, 'SELECT objID, RA_ICRS, DE_ICRS, class, mode, umag, gmag, rmag, imag, zmag, e_rmag, zsp, e_zsp, zph, e_zph, "<zph>" AS zph_avg FROM "V/154/sdss16" WHERE ' + C(10, "RA_ICRS", "DE_ICRS"), "tsv"), "RA_ICRS", "DE_ICRS")),
 ("legacy_dr8_photoz_duncan_10arcsec", lambda: tab(tap(VIZ, 'SELECT * FROM "VII/292/north" WHERE ' + C(10, "RAJ2000", "DEJ2000"), "tsv"), "RAJ2000", "DEJ2000")),
 ("legacy_dr8_photoz_duncan_south_10arcsec", lambda: tab(tap(VIZ, 'SELECT * FROM "VII/292/south" WHERE ' + C(10, "RAJ2000", "DEJ2000"), "tsv"), "RAJ2000", "DEJ2000")),
 ("datalab_ls_dr10_photoz_10arcsec", lambda: tab(tap(DL, "SELECT t.ls_id, t.ra, t.dec, t.type, t.mag_g, t.mag_r, t.mag_i, t.mag_z, t.shape_r, p.z_phot_median, p.z_phot_l68, p.z_phot_u68, p.z_spec FROM ls_dr10.tractor AS t LEFT JOIN ls_dr10.photo_z AS p ON t.ls_id = p.ls_id WHERE q3c_radial_query(t.ra, t.dec, %f, %f, %f)" % (RA, DEC, 10 / 3600)), "ra", "dec", s=",")),
 ("datalab_desi_dr1_zpix_10arcsec", lambda: tab(tap(DL, "SELECT targetid, mean_fiber_ra, mean_fiber_dec, z, zerr, zwarn, spectype FROM desi_dr1.zpix WHERE q3c_radial_query(mean_fiber_ra, mean_fiber_dec, %f, %f, %f)" % (RA, DEC, 10 / 3600)), "mean_fiber_ra", "mean_fiber_dec", s=",")),
]
def dust():
    import re
    r = requests.get("https://irsa.ipac.caltech.edu/cgi-bin/DUST/nph-dust", params={"locstr": "%.6f %.6f equ j2000" % (RA, DEC)}, headers=UA, timeout=(20, 90)); r.raise_for_status(); s = r.text
    f = lambda tag: float(re.search(r"<%s>\s*([-\d.]+)" % tag, s).group(1)); return dict(ebv_sandf_mean=f("meanValueSandF"), ebv_sfd_mean=f("meanValueSFD"))
for n, f in steps + [("mw_dust", dust)]: step(n, f)
json.dump(out, open("work/transients2/p1084_t/%s/host.json" % CID, "w"), indent=1, default=str)
