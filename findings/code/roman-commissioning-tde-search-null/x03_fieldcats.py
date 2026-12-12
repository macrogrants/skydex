"""Active-nucleus indicator catalogues for a whole field (one cone query per catalogue through the VizieR mirror; read-only), matched to the sample.
usage: x03_fieldcats.py <field>
Catalogues: Chandra COSMOS Legacy (COSMOS only), Chandra CSC 2.1, XMM 4XMM-DR13, eROSITA eRASS1, VLA-COSMOS 3 GHz (COSMOS only), VLASS QL, FIRST,
RACS-mid, Milliquas v8, AllWISE (W1-W2 >= 0.8 Vega with W2 S/N >= 5: Stern et al. 2012 cut; their stated depth is W2 = 15.0).
Output: work/tde/<field>/fieldcats/<name>.csv (rows returned), fieldcats_status.csv (rows, HTTP status, NOT CHECKED if the query failed or
returned nothing), sample_agn.parquet (oid, xray, radio, mq, wise_agn, any_agn; separation limits 2.0 / 2.0 / 1.5 / 2.0 arcsec)"""
import sys, tdelib as L, extlib as X
from tdelib import np, pd, T, json, os
from scipy.spatial import cKDTree
field = sys.argv[1]; OUT = L.field_dir(field); S = pd.read_parquet(OUT + "/sample.parquet"); m = json.load(open(OUT + "/sample_meta.json")); os.makedirs(OUT + "/fieldcats", exist_ok=True)
rad = float(np.hypot(S.xi, S.eta).max()) + 30
Q = [("xray", "Chandra COSMOS Legacy (Civano 2016)", "J/ApJ/819/62/table5", 2.0), ("xray", "Chandra CSC 2.1", "IX/70/csc21mas", 2.0), ("xray", "XMM 4XMM-DR13", "IX/69/xmm4d13s", 3.0), ("xray", "eROSITA eRASS1 main", "J/A+A/682/A34/erass1-m", 8.0),
     ("radio", "VLA-COSMOS 3 GHz (Smolcic 2017)", "J/A+A/602/A1/table1", 2.0), ("radio", "VLASS QL epoch 1 (Gordon 2021)", "J/ApJS/255/30/comp", 2.0), ("radio", "FIRST 2014", "VIII/92/first14", 2.0), ("radio", "RACS-mid", "J/other/PASA/41.3/gausscut", 4.0),
     ("mq", "Milliquas v8", "VII/294/catalog", 1.5), ("wise", "AllWISE", "II/328/allwise", 2.0)]
flags = {k: np.zeros(len(S), bool) for k in ("xray", "radio", "mq", "wise_agn")}; st = []; tree = cKDTree(np.c_[S.xi, S.eta])
for kind, name, src, r in Q:
    fn = OUT + "/fieldcats/" + name.split(" (")[0].replace(" ", "_").replace("+", "") + ".csv"
    if os.path.exists(fn): t = pd.read_csv(fn); status = "cached"
    else:
        t, status = X.vizier_cone(src, m["ra0"], m["dec0"], rad, maxrows=200000, allcols=(kind != "wise"))
        if t is not None and len(t): t.to_csv(fn, index=False)
    n = 0 if t is None else len(t); nm = 0
    if n:
        if kind == "wise":
            w1 = pd.to_numeric(t.get("W1mag"), errors="coerce"); w2 = pd.to_numeric(t.get("W2mag"), errors="coerce"); e2 = pd.to_numeric(t.get("e_W2mag"), errors="coerce")
            t = t[(w1 - w2 >= 0.8) & (e2 < 0.217)]; key = "wise_agn"
        else: key = kind
        if len(t):
            xi, eta = T.tan_project(t["_RAJ2000"].values.astype(float), t["_DEJ2000"].values.astype(float), m["ra0"], m["dec0"]); d, j = tree.query(np.c_[xi, eta]); ok = d < r; flags[key][j[ok]] = True; nm = int(ok.sum())
    st.append(dict(catalogue=name, table=src, kind=kind, radius_arcsec=round(rad, 1), status=status, rows=n, matched_to_sample=nm, verdict="checked" if n else ("NOT CHECKED (query failed)" if t is None else "no rows in the field: not covered or NOT CHECKED")))
    print(st[-1])
pd.DataFrame(st).to_csv(OUT + "/fieldcats_status.csv", index=False)
o = pd.DataFrame(dict(oid=S.oid, **flags)); o["any_agn"] = o.xray | o.radio | o.mq | o.wise_agn; o.to_parquet(OUT + "/sample_agn.parquet", index=False)
print(field, {k: int(v.sum()) for k, v in flags.items()}, "any", int(o.any_agn.sum()))
