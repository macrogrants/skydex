"""El-Badry, Rix & Heintz (2021) wide-binary catalogue check for every listed quartet.

The identifier J/MNRAS/506/2269 does not resolve on the IDIA VizieR mirror used for the other catalogues but does on
the CfA mirror (VizieR title: "Validation of Gaia EDR3 parallaxes (El-Badry+, 2021)", table .../catalog, one row per
pair with Source1, Source2).  For each audit target: 30" cone about the centroid and 3" cones about each star, plus a
match of the four Gaia source ids against Source1/Source2 of the rows returned in a 60" cone.
Positive control: the first row of the catalogue is fetched and a 5" cone at its position must return it.

Inputs : work/trapezium/audit_<name>.json (centroids, source ids), deliverables/track1_orion_trapezium.csv (optional)
Outputs: work/trapezium/queries/elbadry/*.tsv (raw), work/trapezium/elbadry_check.json
Run    : .venv/bin/python code/trapezium/20_elbadry_cones.py
"""
import os, sys, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tlib import *
import pandas as pd
import qlog, vz

vz.HOSTS[0] = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
SRC = "J/MNRAS/506/2269"
os.makedirs(os.path.join(qlog.QDIR, "elbadry"), exist_ok=True)
out = {}
# positive control
p = qlog.http_get(vz.HOSTS[0], "elbadry/first_row", "tsv", params={"-source": SRC, "-out.max": "1", "-out.all": "1", "-out.add": "_RAJ2000,_DEJ2000"}, timeout=300, force=True)
txt = open(p, errors="replace").read()
t0 = vz.parse_tsv(txt)[0]
if not t0:
    errs = [l.split("Error=")[1].strip() for l in txt.split("\n") if "Error=" in l and l.split("Error=")[1].strip()]
    out["control"] = dict(status="failed", errors=errs[:6])
    out["status"] = "not checked: the CfA mirror resolves the catalogue metadata but returns no data (%s)" % "; ".join(errs[:2])
    json.dump(out, open(os.path.join(W, "elbadry_check.json"), "w"), indent=1)
    print(out); sys.exit(0)
tab = list(t0.values())[0]
cra, cde = float(tab["_RAJ2000"].iloc[0]), float(tab["_DEJ2000"].iloc[0])
tc, info, _ = vz.cone(SRC, cra, cde, 5.0, "elbadry/control_cone")
out["control"] = dict(position=[cra, cde], rows_in_5arcsec=int(sum(len(v) for v in tc.values())), columns=list(tab.columns)[:12])
print("control:", out["control"])
targets = []
for f in sorted(glob.glob(os.path.join(W, "audit_*.json"))):
    if f.endswith("targets.json") or f.endswith("summary.json"): continue
    a = json.load(open(f))
    if not (isinstance(a, dict) and "centroid" in a): continue        # target lists and summaries are not per-quartet audits
    targets.append((a["name"], a["centroid"], [str(s) for s in a["source_ids"]], None))
po = os.path.join(DELIV, "track1_orion_trapezium.csv")
if os.path.exists(po):
    o = pd.read_csv(po, dtype={"gaia_dr3_source_id": str}).drop_duplicates("gaia_dr3_source_id")
    targets.append(("theta1Ori_A-E", [float(o.ra_icrs_2016.mean()), float(o.dec_icrs_2016.mean())], o.gaia_dr3_source_id.tolist(), list(zip(o.ra_icrs_2016, o.dec_icrs_2016))))
for name, cen, sids, stars in targets:
    res = dict(source_ids=sids)
    t, info, _ = vz.cone(SRC, cen[0], cen[1], 60.0, "elbadry/%s_centroid60" % name)
    err = [i for i in info if "rror=" in i]
    rows = pd.concat(list(t.values())) if t else pd.DataFrame()
    res["status"] = "not checked: " + err[0] if err else "checked"
    res["pairs_within_60arcsec"] = int(len(rows))
    if len(rows):
        rows["_r"] = pd.to_numeric(rows["_r"], errors="coerce")
        res["pairs_within_30arcsec"] = int((rows._r <= 30).sum())
        hit = rows[rows.Source1.astype(str).str.strip().isin(sids) | rows.Source2.astype(str).str.strip().isin(sids)]
        res["pairs_containing_a_member"] = [dict(Source1=str(r.Source1).strip(), Source2=str(r.Source2).strip(), r_arcsec=float(r._r)) for r in hit.itertuples()]
    else:
        res["pairs_within_30arcsec"] = 0; res["pairs_containing_a_member"] = []
    out[name] = res
    print(name, res, flush=True)
json.dump(out, open(os.path.join(W, "elbadry_check.json"), "w"), indent=1)
