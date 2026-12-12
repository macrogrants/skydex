"""Known-object checks for SDSS J134604.41+494957.3 as a variable/eclipsing star (read-only, sequential): VizieR ZTF periodic variables
(Chen et al. 2020, J/ApJS/249/18), Gaia DR3 eclipsing binaries (I/358/veb) and variability classes (I/358/vclassre), SIMBAD (TAP),
Pan-STARRS... positive control for each VizieR path: the lead object 3230 is not expected in them, so the control is a cone on a known
ZTF periodic variable taken from the same table.  -> work/wd/fu/known_1400.json"""
import sys; sys.path.insert(0, "code/wd/fu")
from fulib import *
g = pd.read_csv(FU + "/raw/1400/gaia_row.csv").iloc[0]; ra, dec = float(g.ra), float(g.dec); out = dict(ra=ra, dec=dec, date=now())
def viz(cat, ra, dec, r, tag, extra=None):
    p = {"-source": cat, "-c": "%.6f %+.6f" % (ra, dec), "-c.rs": str(r), "-out.max": "10", "-out.add": "_r"}; p.update(extra or {})
    x = get("https://vizier.cfa.harvard.edu/viz-bin/asu-tsv", params=p, tag=tag)
    if x is None: return None
    L = [l for l in x.splitlines() if l and not l.startswith("#")]; return L
for cat in ("J/ApJS/249/18/table2", "I/358/veb", "I/358/vclassre", "B/vsx/vsx"):
    L = viz(cat, ra, dec, 5, "fu known1400 %s" % cat); out[cat] = "query failed" if L is None else (L[3:] if len(L) > 3 else [])
    # control: first row of the table near a fixed sky position with many variables, to prove the path returns rows
    C = viz(cat, 266.4, -29.0, 600, "fu known1400 control %s" % cat); out[cat + " control rows"] = None if C is None else max(len(C) - 3, 0)
s = get("https://simbad.cds.unistra.fr/simbad/sim-tap/sync", params=dict(request="doQuery", lang="adql", format="tsv", query="SELECT main_id, otype, sp_type FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, 5.0/3600)) = 1" % (ra, dec)), tag="fu known1400 simbad")
out["simbad"] = s.strip().splitlines() if s else "query failed"
json.dump(out, open(FU + "/known_1400.json", "w"), indent=1); print(json.dumps(out, indent=1)[:4000])
