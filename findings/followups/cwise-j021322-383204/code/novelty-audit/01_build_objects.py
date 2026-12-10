"""Build objects.json: CatWISE2020 astrometry (IRSA TAP) for the 13 audited candidates and the controls.

Targets : the 12 'unpublished' sources of the parent's data file + CWISE J021322.97+383204.1.
Controls: the 36 sources of the same run that the parent lists as already published or typed
          (cold-dwarfs.json of Paulhb7/blinking-sky, groups 'published' and 'blind'), plus
          2MASSI J0415195-093506 and WISE J085510.83-071442.5. They must be found for a query path to count.
"""
import csv, io, json, os, sys, time
from common import *

src = json.load(open(sys.argv[1]))          # cold-dwarfs.json
objs = []
for t in src["targets"]:
    if t["group"] == "rejected":
        continue
    role = "target" if t["group"] == "unpublished" else "control"
    objs.append(dict(name=t["name"], role=role, parent="spherex-cold-dwarf-candidates", group=t["group"],
                     ra_in=t["ra"], dec_in=t["dec"], epoch_in=t["epoch"], pm_in=t["pm"],
                     parent_note=t["published"]))
objs.append(dict(name="CWISE J021322.97+383204.1", role="target", parent="cwise-j021322-383204", group="rhys",
                 ra_in=33.3457713, dec_in=38.5344915, epoch_in=2015.4, pm_in=[552.0, -369.0],
                 parent_note="parent: no prior identification found (2026-12-09)"))

for o in objs:
    # position near CatWISE mean epoch, from the parent's values
    dt = 2015.4 - o["epoch_in"]
    dec = o["dec_in"] + o["pm_in"][1] / 1000.0 * dt / 3600.0
    ra = o["ra_in"] + o["pm_in"][0] / 1000.0 * dt / 3600.0 / math.cos(math.radians(o["dec_in"]))
    q = ("select source_name,ra,dec,ra_pm,dec_pm,pmra,pmdec,sigpmra,sigpmdec,meanobsmjd,"
         "w1mpro_pm,w1sigmpro_pm,w2mpro_pm,w2sigmpro_pm,ab_flags,cc_flags from catwise_2020 where "
         "contains(point('ICRS',ra,dec),circle('ICRS',%.6f,%.6f,%.6f))=1" % (ra, dec, 20 / 3600.0))
    st, txt = http(IRSA_TAP, dict(QUERY=q, FORMAT="csv"))
    o["catwise_status"] = st
    rows = list(csv.DictReader(io.StringIO(txt))) if st == "ok" else []
    want = o["name"].split()[-1]
    hit = [r for r in rows if r["source_name"] == want]
    if not hit and rows:  # nearest
        rows.sort(key=lambda r: sep_arcsec(ra, dec, float(r["ra"]), float(r["dec"])))
        hit = rows[:1]
        o["catwise_match"] = "nearest (%.1f arcsec), not by name" % sep_arcsec(ra, dec, float(hit[0]["ra"]), float(hit[0]["dec"]))
    elif hit:
        o["catwise_match"] = "by designation"
    if hit and o["name"].startswith("CWISE"):
        r = hit[0]
        o.update(catwise_name=r["source_name"], ra0=float(r["ra_pm"]), dec0=float(r["dec_pm"]), epoch0=2015.405,
                 pmra=float(r["pmra"]), pmdec=float(r["pmdec"]), sigpm=max(float(r["sigpmra"]), float(r["sigpmdec"])),
                 w1=float(r["w1mpro_pm"] or "nan"), w2=float(r["w2mpro_pm"] or "nan"),
                 ab_flags=r["ab_flags"], cc_flags=r["cc_flags"], astrometry="CatWISE2020 ra_pm/dec_pm (MJD 57170) + pmra/pmdec")
    else:  # fast reference dwarfs: keep the parent's values
        o.update(ra0=o["ra_in"], dec0=o["dec_in"], epoch0=o["epoch_in"], pmra=o["pm_in"][0] / 1000.0,
                 pmdec=o["pm_in"][1] / 1000.0, sigpm=float("nan"), astrometry="parent data file values")
    print(o["name"], o["catwise_status"], o.get("catwise_match"), "pm=(%.3f,%.3f)" % (o["pmra"], o["pmdec"]))
    time.sleep(0.5)
# A classic T dwarf used to validate every query path: CFBDS J003402-005206 = ULAS J003402.77-005206.7 (T8.5).
# Astrometry from SIMBAD (CfA mirror, 2026-12-10): coordinates and proper motion of Dupuy & Liu 2012.
objs.append(dict(name="ULAS J003402.77-005206.7", role="control", parent="-", group="classic",
                 ra_in=8.5116546, dec_in=-0.8677628, epoch_in=2010.0, pm_in=[-16.67, -358.81],
                 parent_note="Classic T8.5 dwarf (Warren et al. 2007); listed by Kirkpatrick et al. 2021 and Kirkpatrick et al. 2024",
                 catwise_status="not queried", ra0=8.5116546, dec0=-0.8677628, epoch0=2010.0, pmra=-0.01667, pmdec=-0.35881,
                 sigpm=float("nan"), astrometry="SIMBAD coordinates and proper motion; epoch taken as 2010.0"))
json.dump(objs, open(os.path.join(HERE, "objects.json"), "w"), indent=1)
