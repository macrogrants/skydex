"""NED and SIMBAD cone searches (4' around the host; 20" around the NE peak), with a control on a known giant (3C 236).
SIMBAD: Harvard and IDIA mirrors (Strasbourg down on 2026-12-10 UTC). NED: TAP objdir + astroquery region/refs."""
import json, sys, numpy as np, pyvo
from astropy.coordinates import SkyCoord
from astropy.table import Table
import astropy.units as u
from common import *
host = SkyCoord(HOST_RA*u.deg, HOST_DEC*u.deg)
pk = json.load(open("tables/lotss_peaks.json"))["high"]["NE"]; NE = SkyCoord(pk["ra"]*u.deg, pk["dec"]*u.deg)
log = open("tables/ned_simbad_log.txt", "w")
def L(s): print(s); log.write(s + "\n"); log.flush()
# ---------- SIMBAD
for srv in ["https://simbad.cfa.harvard.edu/simbad/sim-tap", "https://simbad.idia.ac.za/simbad/sim-tap"]:
    try:
        tap = pyvo.dal.TAPService(srv)
        ctl = tap.search("SELECT main_id, otype, ra, dec FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 151.5071, 34.9029, 0.02))=1").to_table()
        L(f"OK\tSIMBAD {srv}\tcontrol 3C 236 cone 1.2': {len(ctl)} rows: {list(ctl['main_id'])[:4]}")
        t = tap.search(f"SELECT b.main_id, b.otype, b.ra, b.dec, b.rvz_redshift, b.nbref FROM basic AS b WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', {HOST_RA}, {HOST_DEC}, {4/60}))=1").to_table()
        c = SkyCoord(np.array(t["ra"], float), np.array(t["dec"], float), unit="deg")
        t["sep_host_arcsec"] = np.round(c.separation(host).arcsec, 1); t["sep_NEpeak_arcsec"] = np.round(c.separation(NE).arcsec, 1); t.sort("sep_host_arcsec")
        t.write("tables/simbad_cone_4arcmin.csv", overwrite=True); L(f"OK\tSIMBAD {srv}\ttarget cone 4': {len(t)} rows"); t.pprint(max_lines=-1, max_width=-1)
        ids = tap.search(f"SELECT b.main_id, i.id FROM basic AS b JOIN ident AS i ON i.oidref=b.oid WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', {HOST_RA}, {HOST_DEC}, {4/60}))=1").to_table()
        ids.write("tables/simbad_identifiers_4arcmin.csv", overwrite=True)
        refs = tap.search(f"SELECT b.main_id, r.bibcode, r.title FROM basic AS b JOIN has_ref AS h ON h.oidref=b.oid JOIN ref AS r ON r.oidbib=h.oidbibref WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', {HOST_RA}, {HOST_DEC}, {4/60}))=1").to_table()
        refs.sort("bibcode"); refs.write("tables/simbad_refs_4arcmin.csv", overwrite=True); L(f"OK\tSIMBAD refs: {len(refs)} object-reference pairs, {len(set(refs['bibcode']))} distinct bibcodes")
        break
    except Exception as e:
        L(f"FAIL\tSIMBAD {srv}\t{e!r}"[:400])
# ---------- NED
from astroquery.ipac.ned import Ned
Ned.TIMEOUT = 180
try:
    ctl = Ned.query_region(SkyCoord(151.5071*u.deg, 34.9029*u.deg), radius=0.5*u.arcmin)
    L(f"OK\tNED control 3C 236 cone 0.5': {len(ctl)} rows: {[str(x) for x in ctl['Object Name'][:4]]}")
except Exception as e: L(f"FAIL\tNED control\t{e!r}"[:300])
try:
    t = Ned.query_region(host, radius=4*u.arcmin)
    DEC = "DEC" if "DEC" in t.colnames else "Dec"
    c = SkyCoord(np.array(t["RA"], float), np.array(t[DEC], float), unit="deg")
    t["sep_host_arcsec"] = np.round(c.separation(host).arcsec, 1); t["sep_NEpeak_arcsec"] = np.round(c.separation(NE).arcsec, 1); t.sort("sep_host_arcsec")
    t.write("tables/ned_cone_4arcmin.csv", overwrite=True); L(f"OK\tNED target cone 4': {len(t)} rows")
    zc = "Redshift (z)"
    keep = np.array(["Radio" in str(x) for x in t["EM Region"]])
    sel = t[keep | (t["sep_host_arcsec"] < 6) | (t["sep_NEpeak_arcsec"] < 12) | (~np.ma.getmaskarray(t[zc]))]
    sel["Object Name", "RA", DEC, "Phys Type", "EM Region", zc, "z flag", "Reference", "sep_host_arcsec", "sep_NEpeak_arcsec"].pprint(max_lines=-1, max_width=-1)
    sel.write("tables/ned_cone_selected.csv", overwrite=True)
    allrefs = {}
    for nm in list(sel["Object Name"]):
        try:
            r = Ned.get_table(str(nm), table="references")
            rc = [x for x in r.colnames if "refcode" in x.lower() or "ref" == x.lower()[:3]][0]
            tc = [x for x in r.colnames if "title" in x.lower()]
            for row in r: allrefs.setdefault(str(row[rc]), (str(row[tc[0]]) if tc else "", []))[1].append(str(nm))
            L(f"OK\tNED refs {nm}: {len(r)}")
        except Exception as e: L(f"FAIL/none\tNED refs {nm}\t{e!r}"[:200])
    with open("tables/ned_refs.tsv", "w") as f:
        for k in sorted(allrefs): f.write(f"{k}\t{allrefs[k][0]}\t{'; '.join(allrefs[k][1])}\n")
    L(f"NED distinct refcodes: {len(allrefs)}")
except Exception as e: L(f"FAIL\tNED target\t{e!r}"[:300])
