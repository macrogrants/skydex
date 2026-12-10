"""SDSS DR17 photometric objects near the NE peak (Data Lab mirror of PhotoObj; SkyServer timed out on 2026-12-10 UTC),
and SPARCL: every public spectrum (all data sets it serves) within 30" of the NE peak and 3" of the host (control)."""
import json, requests, numpy as np, pyvo
from astropy.coordinates import SkyCoord
import astropy.units as u
from common import *
host = SkyCoord(HOST_RA*u.deg, HOST_DEC*u.deg)
pk = json.load(open("tables/lotss_peaks.json"))["high"]["NE"]; NE = SkyCoord(pk["ra"]*u.deg, pk["dec"]*u.deg)
tap = pyvo.dal.TAPService("https://datalab.noirlab.edu/tap")
log = open("tables/optical_query_log.txt", "a")
tabs = [str(x) for x in tap.search("SELECT table_name FROM tap_schema.tables WHERE schema_name='sdss_dr17'").to_table()["table_name"]]
print([t for t in tabs if "photo" in t.lower()])
for nm, c0, rad in [("NE", NE, 20), ("host", host, 3)]:
    q = (f"SELECT objid, ra, dec, type, clean, u, g, r, i, z, err_r, petrorad_r FROM sdss_dr17.photoplate WHERE 't'=Q3C_RADIAL_QUERY(ra, dec, {c0.ra.deg}, {c0.dec.deg}, {rad/3600})")
    for tb in ["sdss_dr17.photoobj", "sdss_dr17.photoplate", "sdss_dr16.photoplate"]:
        if tb.split(".")[0] == "sdss_dr17" and tb not in tabs: continue
        qq = q.replace("sdss_dr17.photoplate", tb)
        try:
            t = tap.search(qq).to_table()
            c = SkyCoord(np.array(t["ra"], float), np.array(t["dec"], float), unit="deg")
            t["sep_NEpeak_arcsec"] = np.round(c.separation(NE).arcsec, 2); t["sep_host_arcsec"] = np.round(c.separation(host).arcsec, 2)
            t["sdss_name"] = ["SDSS J" + x.to_string("hmsdms", sep="", precision=2, pad=True).replace(" ", "") for x in c]
            t.sort("sep_NEpeak_arcsec"); t.write(f"tables/{tb.replace('.', '_')}_{nm}.csv", overwrite=True)
            log.write(f"OK\t{tb} {nm}\t{len(t)} rows\t{qq}\n"); print(tb, nm); t.pprint(max_lines=-1, max_width=-1); break
        except Exception as e:
            log.write(f"FAIL\t{tb} {nm}\t{e!r}\t{qq}\n"); print("FAIL", tb, repr(e)[:200])
# SPARCL
for nm, c0, rad in [("NE", NE, 30), ("host", host, 3)]:
    d = rad/3600; cd = np.cos(np.deg2rad(c0.dec.deg))
    body = {"outfields": ["sparcl_id", "ra", "dec", "redshift", "redshift_err", "redshift_warning", "spectype", "data_release", "specid"],
            "search": [["ra", c0.ra.deg - d/cd, c0.ra.deg + d/cd], ["dec", c0.dec.deg - d, c0.dec.deg + d]]}
    try:
        r = requests.post("https://astrosparcl.datalab.noirlab.edu/sparc/find/?limit=500", json=body, headers=UA, timeout=120); r.raise_for_status()
        js = r.json(); recs = [x for x in js if "sparcl_id" in x or "ra" in x]
        json.dump(js, open(f"tables/sparcl_find_{nm}.json", "w"), indent=1)
        log.write(f"OK\tSPARCL find {nm} box +-{rad} arcsec\t{len(recs)} records\t{json.dumps(body)}\n")
        print("SPARCL", nm, len(recs)); [print("  ", x) for x in recs]
    except Exception as e:
        log.write(f"FAIL\tSPARCL find {nm}\t{e!r}\n"); print("FAIL SPARCL", repr(e)[:300])
try:
    r = requests.get("https://astrosparcl.datalab.noirlab.edu/sparc/datasets/", headers=UA, timeout=60); print("SPARCL data sets:", r.text[:300]); log.write(f"OK\tSPARCL datasets\t{r.text[:300]}\n")
except Exception as e: print("FAIL datasets", e)
