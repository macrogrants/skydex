"""SIMBAD footprint check for catalogued T and Y dwarfs (added 2026-12-12 09:40 UTC on resume).
Reason: the whole-field SIMBAD query of 05_known.py failed its control (HTTP 504, 2026-12-12 00:56 UTC) for every field,
so the statement that the known T7 is the only catalogued T4-or-later dwarf in the searched footprints rested on the
UltracoolSheet and VizieR lists and, for program 1062 only, a SIMBAD snapshot. This narrow query asks only for objects
with a T or Y spectral type or a brown-dwarf object type, one field at a time (circle of the field radius + 0.1 deg),
after a control at the known T7. It is a control of the selection (rules file, section 5a), not a selection rule.
Output: work/ucd/known/simbad_TY_footprint.csv, simbad_TY_footprint.txt"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[v] = "1"
import sys, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ucdlib import *


def q(ra, dec, r):
    s = ("SELECT main_id, otype, ra, dec, sp_type FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %f, %f, %f)) = 1"
         " AND (sp_type LIKE 'T%%' OR sp_type LIKE 'Y%%' OR sp_type LIKE 'sdT%%' OR otype IN ('BD*', 'BD?'))" % (ra, dec, r))
    return tap_sync(SIMBAD, s, ctx="simbad_TY", tries=3, timeout=300)


out = ["query date (UTC): " + time.strftime("%Y-%m-%d %H:%M", time.gmtime()), "service: " + SIMBAD]
c = q(58.13250, -49.18317, 0.05); ok = c.main_id.astype(str).str.contains("J035231.80-491059").any()
out.append("CONTROL at WISEA J035231.80-491059.4 (0.05 deg): %d rows, T7 returned: %s" % (len(c), ok)); print(out[-1], flush=True)
if not ok: open(W + "/known/simbad_TY_footprint.txt", "w").write("\n".join(out) + "\nNOT CHECKED: control failed\n"); sys.exit(1)
F = pd.read_csv(W + "/fields.csv"); rows = []
for f in F.itertuples():
    try:
        d = q(f.ra, f.dec, f.radius_deg + 0.1); d["field"] = f.field; rows.append(d); msg = "%s: %d rows" % (f.field, len(d))
    except Exception as ex: msg = "%s: NOT CHECKED (%s)" % (f.field, repr(ex)[:80])
    out.append(msg); print(msg, flush=True); time.sleep(1)
D = pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()
D.to_csv(W + "/known/simbad_TY_footprint.csv", index=False)
out.append("all rows:\n" + (D.to_string() if len(D) else "none"))
open(W + "/known/simbad_TY_footprint.txt", "w").write("\n".join(out) + "\n"); print("done")
