"""External catalogue check of a list of positions.  usage: x01_external.py <positions.csv: id,ra,dec> <outdir> [--cats "A;B"]
Writes <outdir>/<id>_external.txt (readable) and <outdir>/external_summary.csv (position x catalogue), plus SIMBAD and NED cones (10 arcsec)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extlib as X, pandas as pd, numpy as np
c = pd.read_csv(sys.argv[1], dtype={"id": str}); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
cats = sys.argv[sys.argv.index("--cats") + 1].split(";") if "--cats" in sys.argv else None
pd.set_option("display.width", 300); pd.set_option("display.max_columns", 400); pd.set_option("display.max_colwidth", 40)
S = []
for r in c.itertuples():
    L = ["%s  RA %.6f Dec %+.6f" % (r.id, r.ra, r.dec)]
    for row in X.check_position(r.ra, r.dec, cats):
        d = row.pop("data", None); S.append(dict(id=r.id, **row))
        L.append("\n== %s (%s; %.1f arcsec): %s%s" % (row["catalogue"], row["table"], row["radius"], row["status"], ("; control: " + row["control"]) if "control" in row else ""))
        if d is not None:
            d = d.dropna(axis=1, how="all"); d = d.loc[:, [not (d[k].astype(str).str.strip() == "").all() for k in d.columns]]
            L.append(d.head(3).T.to_string())
    for nm, fn in (("SIMBAD", X.simbad_cone), ("NED", X.ned_cone)):
        t, st = fn(r.ra, r.dec, 10.0)
        S.append(dict(id=r.id, catalogue=nm, radius=10.0, status=st if t is None else ("found" if len(t) else "none"), n=-1 if t is None else len(t), sep=(float(t.sep.min()) if t is not None and len(t) else np.nan)))
        L.append("\n== %s cone 10 arcsec: %s" % (nm, st if t is None else ("%d objects" % len(t)))); 
        if t is not None and len(t): L.append(t.head(8).to_string(index=False))
    open("%s/%s_external.txt" % (out, r.id), "w").write("\n".join(L) + "\n")
    print(r.id, "done")
S = pd.DataFrame(S); S.to_csv(out + "/external_summary.csv", index=False)
print(S.pivot_table(index="catalogue", columns="id", values="status", aggfunc="first").to_string())
