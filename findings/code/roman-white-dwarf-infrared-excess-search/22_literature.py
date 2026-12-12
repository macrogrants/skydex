"""Literature and catalogue check of the flagged objects (read-only, positions only): SIMBAD bibliography of every SIMBAD object within 2 arcsec,
and every VizieR table (CfA mirror, all catalogues) with a row within 2 arcsec. usage: 22_literature.py <iwd> [...] -> work/wd/literature/<iwd>.json"""
import sys; sys.path.insert(0, "code/wd")
from wdlib import *
import pandas as pd, json, re, time
from wdq import tap, now
SIM = "https://simbad.harvard.edu/simbad/sim-tap/sync"; VIZ = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"; os.makedirs(W + "/literature", exist_ok=True)
T = pd.read_csv(W + "/wd_table_all.csv").set_index("iwd")
for i in [int(x) for x in sys.argv[1:]]:
    t = T.loc[i]; out = dict(iwd=i, wd=t.wd, ra=float(t.ra), dec=float(t.dec), date=now())
    d, s = tap(SIM, "SELECT basic.main_id, basic.otype, basic.sp_type, ref.bibcode, ref.title FROM basic JOIN has_ref ON has_ref.oidref = basic.oid JOIN ref ON ref.oidbib = has_ref.oidbibref WHERE CONTAINS(POINT('ICRS', basic.ra, basic.dec), CIRCLE('ICRS', %.7f, %.7f, %.7f)) = 1 ORDER BY 4" % (t.ra, t.dec, 2.0 / 3600), tag="simbad refs %d" % i, timeout=120)
    out["simbad_refs"] = dict(status=s, rows=None if d is None else d.to_dict("records"))
    try:
        import wdlib; r = wdlib._s.get(VIZ, params={"-c": "%.6f %+.6f" % (t.ra, t.dec), "-c.rs": "2", "-out.max": "3", "-out": "_r", "-c.eq": "J2000"}, timeout=300); r.raise_for_status(); txt = r.text; open(W + "/queries.log", "a").write("%s\tvizier.cfa.harvard.edu\tall-catalogue cone 2 arcsec %d\tOK bytes=%d\n" % (now(), i, len(txt)))
        tabs = re.findall(r"#Name: (\S+)", txt); titles = re.findall(r"#Title: (.*)", txt); out["vizier_tables"] = dict(status="OK", n=len(tabs), tables=tabs, titles=sorted(set(titles)))
    except Exception as e: out["vizier_tables"] = dict(status="FAILED: %s" % str(e)[:200])
    json.dump(out, open(W + "/literature/%d.json" % i, "w"), indent=1, default=str)
    print("=" * 20, i, t.wd); print("SIMBAD refs:", s, 0 if d is None else len(d))
    if d is not None and len(d): print(d.to_string(max_colwidth=110))
    v = out["vizier_tables"]; print("VizieR tables within 2 arcsec:", v["status"], v.get("n"));
    for x in v.get("tables", []): print("   ", x)
    time.sleep(1)
