"""Cross-match positions against the Skydex index (work/skydex_index/positions.csv).
usage: match.py <ra_deg> <dec_deg> [radius_arcsec=10]
       match.py --csv <file with ra/dec columns> [--ra-col ra] [--dec-col dec] [--id-col id] [--radius 10] [--out matches.csv]
       match.py --program <roman program id>          (list Skydex findings that mention that Roman program)
Exit status 0 always; prints one line per match, nearest first. Rebuild the index first with build_index.py: a stale
index can miss entries published since."""
import argparse, sys, numpy as np, pandas as pd
ap = argparse.ArgumentParser(); ap.add_argument("pos", nargs="*"); ap.add_argument("--csv"); ap.add_argument("--ra-col", default="ra"); ap.add_argument("--dec-col", default="dec")
ap.add_argument("--id-col", default=None); ap.add_argument("--radius", type=float, default=10.0); ap.add_argument("--out"); ap.add_argument("--program")
a = ap.parse_args(); D = "work/skydex_index"
print(open(D + "/VERSION.txt").read().split("\n")[0])
if a.program:
    p = pd.read_csv(D + "/roman_programs.csv", dtype=str); print(p[p.roman_program == a.program].to_string(index=False)); sys.exit(0)
P = pd.read_csv(D + "/positions.csv"); F = pd.read_csv(D + "/findings.csv").set_index("id")
def unit(ra, dec):
    ra, dec = np.radians(np.asarray(ra, float)), np.radians(np.asarray(dec, float))
    return np.c_[np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)]
from scipy.spatial import cKDTree
tree = cKDTree(unit(P.ra_deg, P.dec_deg))
if a.csv:
    q = pd.read_csv(a.csv); ids = q[a.id_col].astype(str).values if a.id_col else q.index.astype(str).values; ra, dec = q[a.ra_col].values, q[a.dec_col].values
else:
    ra, dec = [float(a.pos[0])], [float(a.pos[1])]; ids = ["query"]
    if len(a.pos) > 2: a.radius = float(a.pos[2])
r = 2 * np.sin(np.radians(a.radius / 3600) / 2); out = []
for i, hits in enumerate(tree.query_ball_point(unit(ra, dec), r)):
    for j in hits:
        sep = np.degrees(2 * np.arcsin(np.linalg.norm(unit(ra[i], dec[i])[0] - tree.data[j]) / 2)) * 3600
        f = P.finding_id[j]; m = F.loc[f] if f in F.index else None
        out.append(dict(query=ids[i], sep_arcsec=round(sep, 2), finding_id=f, origin=P.origin[j], label=P.label[j], kind=m.kind if m is not None else "",
                        discoverer=m.discoverer if m is not None else "", date=m.discovered_date if m is not None else "", reported_to=m.reported_to if m is not None else "", source_file=P.source_file[j]))
o = pd.DataFrame(out)
print("%d query position(s), radius %.1f arcsec: %d match(es) in %d Skydex finding(s)" % (len(ids), a.radius, len(o), o.finding_id.nunique() if len(o) else 0))
if len(o):
    o = o.sort_values(["query", "sep_arcsec"]); pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 60); print(o.to_string(index=False))
    if a.out: o.to_csv(a.out, index=False)
