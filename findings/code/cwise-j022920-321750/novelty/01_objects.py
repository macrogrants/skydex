"""Build objects.json for the novelty check: targets (candidates) and positive controls (published wide ultracool
companions recovered by the same pipeline). Positions and motions from CatWISE2020 (IRSA TAP), motion replaced by the
primary's Gaia DR3 motion for the track. Usage: python3 01_objects.py name:role:note:pmra_mas:pmdec_mas ..."""
import sys, json, csv, io, time
from common import *
out = []
for a in sys.argv[1:]:
    name, role, note, pmra, pmdec = a.split(":")
    q = "SELECT source_name,ra,dec,pmra,pmdec,sigpmra,sigpmdec,w1mpro_pm,w2mpro_pm,meanobsmjd,ab_flags,cc_flags FROM catwise_2020 WHERE source_name='%s'" % name
    st, txt = http(IRSA_TAP, dict(QUERY=q, FORMAT="csv"))
    rows = list(csv.DictReader(io.StringIO(txt))) if st == "ok" else []
    if not rows: print("FAILED", name, st); continue
    r = rows[0]
    out.append(dict(name="CWISE " + name, role=role, parent="wd-ultracool-companions", group=role, parent_note=note,
                    ra0=float(r["ra"]), dec0=float(r["dec"]), epoch0=2000 + (float(r["meanobsmjd"]) - 51544.5) / 365.25,
                    pmra=float(pmra) / 1000, pmdec=float(pmdec) / 1000, pm_catwise=[float(r["pmra"]), float(r["pmdec"])],
                    w1=float(r["w1mpro_pm"]), w2=float(r["w2mpro_pm"]), astrometry="CatWISE2020 ra/dec at meanobsmjd + primary Gaia DR3 proper motion"))
    print(out[-1]["name"], out[-1]["ra0"], out[-1]["dec0"], round(out[-1]["epoch0"], 2)); time.sleep(0.5)
json.dump(out, open(os.path.join(HERE, "objects.json"), "w"), indent=1)
