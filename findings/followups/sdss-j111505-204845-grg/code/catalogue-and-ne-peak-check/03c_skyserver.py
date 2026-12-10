"""SDSS SkyServer: photometric objects and any spectra within 20" of the NE LoTSS peak (and 3" of the host as control),
tried on DR17, DR18 and DR19 (DR18/19 would carry SDSS-V spectra). Appends to tables/optical_query_log.txt."""
import io, json, requests, numpy as np
from astropy.table import Table
from astropy.coordinates import SkyCoord
import astropy.units as u
from common import *
host = SkyCoord(HOST_RA*u.deg, HOST_DEC*u.deg)
pk = json.load(open("tables/lotss_peaks.json"))["high"]["NE"]; NE = SkyCoord(pk["ra"]*u.deg, pk["dec"]*u.deg)
log = open("tables/optical_query_log.txt", "a")
for dr in ["dr17", "dr18", "dr19"]:
    for nm, c0, rad in [("host", host, 3), ("NE", NE, 20)]:
        sql = (f"SELECT p.objID, p.ra, p.dec, p.type, p.clean, p.modelMag_g, p.modelMag_r, p.modelMag_i, p.modelMag_z, p.modelMagErr_r, "
               f"z.z AS photoz, z.zErr AS photozErr, z.nnCount, z.photoErrorClass, s.z AS specz, s.specObjID "
               f"FROM fGetNearbyObjEq({c0.ra.deg},{c0.dec.deg},{rad/60}) n JOIN PhotoObj p ON p.objID=n.objID "
               f"LEFT JOIN Photoz z ON z.objID=p.objID LEFT JOIN SpecObj s ON s.bestObjID=p.objID")
        try:
            r = requests.get(f"https://skyserver.sdss.org/{dr}/SkyServerWS/SearchTools/SqlSearch", params={"cmd": sql, "format": "csv"}, headers=UA, timeout=90); r.raise_for_status()
            lines = [l for l in r.text.splitlines() if not l.startswith("#")]
            if not lines or "objID" not in lines[0]: raise RuntimeError("unexpected reply: " + r.text[:150].replace("\n", " "))
            t = Table.read("\n".join(lines), format="ascii.csv")
            if len(t):
                c = SkyCoord(np.array(t["ra"], float), np.array(t["dec"], float), unit="deg")
                t["sep_NEpeak_arcsec"] = np.round(c.separation(NE).arcsec, 2); t["sep_host_arcsec"] = np.round(c.separation(host).arcsec, 2)
                t["sdss_name"] = ["SDSS J" + x.ra.to_string(u.hour, sep="", precision=2, pad=True) + x.dec.to_string(sep="", precision=1, alwayssign=True, pad=True) for x in c]
                t.sort("sep_NEpeak_arcsec")
            t.write(f"tables/sdss_{dr}_photoobj_{nm}.csv", overwrite=True)
            log.write(f"OK\tskyserver {dr} photoobj {nm} r={rad} arcsec\t{len(t)} rows\t{sql}\n"); print("OK", dr, nm, len(t)); t.pprint(max_lines=-1, max_width=-1)
        except Exception as e:
            log.write(f"FAIL\tskyserver {dr} photoobj {nm}\t{e!r}\n"[:400] + "\n"); print("FAIL", dr, nm, repr(e)[:200])
