"""Gaia DR3 cone (ESA TAP) at each audited object's 2016.0 position.

The Gaia ultracool-dwarf catalogues (Reyle 2018, Smart et al. 2019, Sarro et al. 2023) list Gaia sources only, so an
object with no Gaia source at its 2016.0 position cannot be in them. Radius 15"; a source within 3" of the 2016.0
track position counts as a possible counterpart. Positive control: the K dwarf 6.3" from CWISE J0213+3832
(Gaia DR3 332322617789492608) must be returned. Writes gaia_results.tsv.
"""
import csv, io, os, time
from common import *
GAIA = "https://gea.esac.esa.int/tap-server/tap/sync"
out = open(os.path.join(HERE, "gaia_results.tsv"), "w")
out.write("object\tstatus\tn_within_15arcsec\tn_within_3arcsec_of_2016_position\tnearest_source_id\tnearest_sep_arcsec\tnearest_G\n")
for o in load_objects():
    if o["role"] != "target": continue
    ra, dec = track(o, 2016.0)
    q = ("select source_id,ra,dec,phot_g_mean_mag from gaiadr3.gaia_source where 1=contains(point(ra,dec),circle(%.6f,%.6f,%.6f))" % (ra, dec, 15 / 3600.0))
    st, txt = http(GAIA, dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q))
    rows = list(csv.DictReader(io.StringIO(txt))) if st == "ok" and txt.startswith("source_id") else []
    if st == "ok" and not txt.startswith("source_id"): st = "error: unexpected answer"
    seps = sorted((sep_arcsec(ra, dec, float(r["ra"]), float(r["dec"])), r) for r in rows)
    near = seps[0] if seps else None
    out.write("\t".join([o["name"], st, str(len(rows)), str(sum(1 for s, r in seps if s <= 3.0)),
                         near[1]["source_id"] if near else "", "%.2f" % near[0] if near else "", near[1]["phot_g_mean_mag"] if near else ""]) + "\n")
    print(o["name"], st, len(rows), "%.2f" % near[0] if near else "-", flush=True)
    time.sleep(0.5)
