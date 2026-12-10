"""Optical counterparts and redshifts around the host and the NE radio peak.
Sources: Astro Data Lab TAP (DESI DR1 zpix, SDSS DR17 specobj, Legacy Surveys DR9/DR10/DR11 tractor + photo_z),
SDSS SkyServer DR17 SQL (PhotoObj + Photoz), SPARCL (all public spectra, incl. any DESI release it serves).
Control: the host must come back from SDSS specobj with the parent's BOSS redshift."""
import json, sys, requests, numpy as np, pyvo
from astropy.table import Table, join
from astropy.coordinates import SkyCoord
import astropy.units as u
from common import *
host = SkyCoord(HOST_RA*u.deg, HOST_DEC*u.deg)
pk = json.load(open("tables/lotss_peaks.json"))["high"]["NE"]
NE = SkyCoord(pk["ra"]*u.deg, pk["dec"]*u.deg)
tap = pyvo.dal.TAPService("https://datalab.noirlab.edu/tap")
log = open("tables/optical_query_log.txt", "w")
def run(name, q):
    try:
        t = tap.search(q).to_table()
        log.write(f"OK\t{name}\t{len(t)} rows\t{q}\n"); log.flush()
        return t
    except Exception as e:
        log.write(f"FAIL\t{name}\t{e!r}\t{q}\n"); log.flush()
        print("FAIL", name, repr(e)[:300]); return None
def addsep(t, ra="ra", dec="dec"):
    c = SkyCoord(np.array(t[ra], float), np.array(t[dec], float), unit="deg")
    t["sep_host_arcsec"] = np.round(c.separation(host).arcsec, 2); t["sep_NEpeak_arcsec"] = np.round(c.separation(NE).arcsec, 2)
    t["pa_from_host_deg"] = np.round(host.position_angle(c).deg, 1)
    t.sort("sep_NEpeak_arcsec"); return t
R = 5/60
# --- spectra within 5' of the host
t = run("desi_dr1.zpix", f"SELECT targetid, mean_fiber_ra AS ra, mean_fiber_dec AS dec, z, zerr, zwarn, deltachi2, spectype, survey, program, zcat_primary, desiname FROM desi_dr1.zpix WHERE mean_fiber_ra BETWEEN {HOST_RA-0.12} AND {HOST_RA+0.12} AND mean_fiber_dec BETWEEN {HOST_DEC-0.1} AND {HOST_DEC+0.1}")
if t is not None:
    t = addsep(t); t = t[t["sep_host_arcsec"] < 300]; t.write("tables/desi_dr1_zpix_5arcmin.csv", overwrite=True); print("DESI DR1"); t.pprint(max_lines=-1, max_width=-1)
t = run("sdss_dr17.specobj", f"SELECT specobjid, ra, dec, z, zerr, zwarning, class, plate, mjd, fiberid, survey FROM sdss_dr17.specobj WHERE ra BETWEEN {HOST_RA-0.12} AND {HOST_RA+0.12} AND dec BETWEEN {HOST_DEC-0.1} AND {HOST_DEC+0.1}")
if t is not None:
    t = addsep(t); t = t[t["sep_host_arcsec"] < 300]; t.write("tables/sdss_dr17_specobj_5arcmin.csv", overwrite=True); print("SDSS DR17 spec"); t.pprint(max_lines=-1, max_width=-1)
# --- Legacy Surveys tractor + photo-z within 20" of the NE peak and 3" of host (control)
for dr, idc in [("ls_dr9", "ls_id"), ("ls_dr10", "ls_id"), ("ls_dr11", "ls_id_dr11")]:
    cols = tap.search(f"SELECT column_name FROM tap_schema.columns WHERE table_name='{dr}.tractor'").to_table()["column_name"]
    cols = [str(c) for c in cols]
    want = [c for c in [idc, "ls_id", "ra", "dec", "type", "brickname", "objid", "mag_g", "mag_r", "mag_i", "mag_z", "mag_w1", "mag_w2", "shape_r", "snr_r", "snr_z", "maskbits", "fitbits"] if c in cols]
    want = list(dict.fromkeys(want))
    pid = idc if idc in cols else "ls_id"
    sel = ", ".join("t." + c for c in want)
    for nm, c0, rad in [("NE", NE, 20), ("host", host, 3)]:
        q = (f"SELECT {sel}, p.z_phot_mean, p.z_phot_median, p.z_phot_std, p.z_phot_l68, p.z_phot_u68, p.z_phot_l95, p.z_phot_u95, p.z_spec "
             f"FROM {dr}.tractor AS t LEFT JOIN {dr}.photo_z AS p ON t.{pid} = p.{idc} "
             f"WHERE 't'=Q3C_RADIAL_QUERY(t.ra, t.dec, {c0.ra.deg}, {c0.dec.deg}, {rad/3600})")
        t = run(f"{dr}.tractor+photo_z {nm}", q)
        if t is not None:
            t = addsep(t); t.write(f"tables/{dr}_tractor_photoz_{nm}.csv", overwrite=True); print(dr, nm); t.pprint(max_lines=-1, max_width=-1)
# --- SDSS DR17 PhotoObj + Photoz via SkyServer
for nm, c0, rad in [("NE", NE, 20), ("host", host, 3)]:
    sql = (f"SELECT p.objID, p.ra, p.dec, p.type, p.clean, p.modelMag_g, p.modelMag_r, p.modelMag_i, p.modelMag_z, p.modelMagErr_r, p.petroRad_r, "
           f"z.z AS photoz, z.zErr AS photozErr, z.nnCount, z.photoErrorClass, s.z AS specz, s.specObjID "
           f"FROM fGetNearbyObjEq({c0.ra.deg},{c0.dec.deg},{rad/60}) n JOIN PhotoObj p ON p.objID=n.objID "
           f"LEFT JOIN Photoz z ON z.objID=p.objID LEFT JOIN SpecObj s ON s.bestObjID=p.objID")
    try:
        r = requests.get("https://skyserver.sdss.org/dr17/SkyServerWS/SearchTools/SqlSearch", params={"cmd": sql, "format": "csv"}, headers=UA, timeout=120)
        r.raise_for_status()
        txt = r.text
        lines = [l for l in txt.splitlines() if not l.startswith("#")]
        open(f"tables/sdss_dr17_photoobj_{nm}.csv", "w").write("\n".join(lines) + "\n")
        t = Table.read(f"tables/sdss_dr17_photoobj_{nm}.csv", format="ascii.csv")
        if len(t):
            t = addsep(t); t.write(f"tables/sdss_dr17_photoobj_{nm}.csv", overwrite=True)
        log.write(f"OK\tskyserver dr17 photoobj {nm}\t{len(t)} rows\t{sql}\n"); print("SDSS photo", nm); t.pprint(max_lines=-1, max_width=-1)
    except Exception as e:
        log.write(f"FAIL\tskyserver dr17 photoobj {nm}\t{e!r}\t{sql}\n"); print("FAIL skyserver", repr(e)[:300])
log.close()
