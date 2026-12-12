"""Known objects in a field: every SIMBAD object in the bounding boxes (Harvard mirror TAP), plus the published
variable / young-star lists on VizieR that are specific to the field.  Control: V1118 Ori must be returned for Orion.
usage: 04_known.py <field>
Outputs: work/irvar/known/<field>_simbad.parquet, work/irvar/known/<field>_<list>.parquet, log lines in the query log.
"""
import sys, os, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import pandas as pd, requests, vz
from importlib import import_module
fa = import_module("02_fetch_arch")

field = sys.argv[1]
OUT = os.path.join(W, "known"); os.makedirs(OUT, exist_ok=True)
TAP = "https://simbad.harvard.edu/simbad/sim-tap/sync"
s = requests.Session(); s.headers.update(UA)
LISTS = {
    "orion": {"carpenter2001": "J/AJ/121/3160", "rice2015": "J/AJ/150/132", "ysovar_mc2011": "J/ApJ/733/50", "grossschedl2019": "J/A+A/622/A149",
              "megeath2012": "J/AJ/144/192", "megeath2016": "J/AJ/151/5", "furlan2016_hops": "J/ApJS/224/5", "robberto2010_ispi": "J/AJ/139/950",
              "dario2010": "J/ApJS/183/261", "kounkel2018": "J/AJ/156/84"},
    "carina": {"povich2011": "J/ApJS/194/14", "borissova2025_vvvx": "J/AJ/170/135", "ohlendorf2013": "J/A+A/552/A14", "zeidler2016": "J/A+A/585/A49", "preibisch2014_xray": "J/A+A/564/A120",
               "kuhn2021_spicy": "J/ApJS/254/33", "lucas2024": "J/MNRAS/528/1789", "contreras2017": "J/MNRAS/465/3011", "guo2021": "J/MNRAS/504/830"},
    "p1019": {"kuhn2021_spicy": "J/ApJS/254/33", "contreras2017": "J/MNRAS/465/3011", "lucas2017": "J/MNRAS/472/2990", "guo2021": "J/MNRAS/504/830",
              "lucas2024": "J/MNRAS/528/1789", "vivace": "J/A+A/660/A131"},
    "p1053": {"kuhn2021_spicy": "J/ApJS/254/33", "lucas2017": "J/MNRAS/472/2990", "contreras2014_gps": "J/MNRAS/439/1829"},
}
boxes = fa.field_boxes(field)
dest = os.path.join(OUT, field + "_simbad.parquet")
if not os.path.exists(dest):
    parts = []
    for b in boxes:
        nd = max(1, int(np.ceil((b[3] - b[2]) / 0.25))); ed = np.linspace(b[2], b[3], nd + 1)
        for j in range(nd):
            q = ("SELECT main_id, otype, ra, dec, pmra, pmdec, plx_value, sp_type, nbref FROM basic "
                 "WHERE ra BETWEEN %.5f AND %.5f AND dec BETWEEN %.5f AND %.5f" % (b[0], b[1], ed[j], ed[j + 1]))
            for a in range(4):
                try:
                    r = s.post(TAP, data=dict(request="doQuery", lang="adql", format="csv", maxrec=500000, query=q), timeout=300)
                    r.raise_for_status(); df = pd.read_csv(io.StringIO(r.text)); break
                except Exception as e:
                    df = None; time.sleep(3 * (a + 1)); err = str(e)
            if df is None:
                vz.log(dict(tag="simbad_%s" % field, error=err[:200], query=q)); print("SIMBAD FAILED", q); continue
            vz.log(dict(tag="simbad_%s" % field, url=TAP, query=q, rows=len(df)))
            parts.append(df)
    d = pd.concat(parts, ignore_index=True).drop_duplicates("main_id")
    d.to_parquet(dest)
d = pd.read_parquet(dest)
print(field, "SIMBAD objects", len(d)); print(d.otype.value_counts().head(40).to_string())
if field == "orion":
    print("control V1118 Ori present:", bool(d.main_id.str.contains("V1118 Ori").any()))
for nm, src in LISTS.get(field, {}).items():
    p = os.path.join(OUT, "%s_%s.parquet" % (field, nm))
    if os.path.exists(p): print(nm, "exists"); continue
    parts = []
    try:
        for ib, b in enumerate(boxes):
            for tn, df in vz.box(src, b[0], b[1], b[2], b[3], "known_%s_%s_b%d" % (field, nm, ib)):
                df["_table"] = tn; parts.append(df)
        if not parts: print(nm, src, "no rows (catalogue absent, or no positions in the box)"); continue
        x = pd.concat(parts, ignore_index=True)
        x = vz.num(x, [c for c in x.columns if c != "_table"]).drop_duplicates()
        x.to_parquet(p); print(nm, src, len(x), "rows; tables:", dict(x._table.value_counts()))
    except Exception as e:
        print(nm, src, "FAILED", str(e)[:200])
