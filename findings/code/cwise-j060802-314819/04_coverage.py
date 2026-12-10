"""VHS DR5 coverage per box: fraction of an 8x8 grid of points (|b|>15) with >=1 VHS J-detected source within 20 arcsec (filter applied client-side; filters inside the lateral defeat the q3c index)."""
import sys, os, csv, json, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import dlq
def glat(ra, dec):
    ra, dec = math.radians(ra), math.radians(dec); rp, dp = math.radians(192.85948), math.radians(27.12825)
    return math.degrees(math.asin(math.sin(dec) * math.sin(dp) + math.cos(dec) * math.cos(dp) * math.cos(ra - rp)))
boxes = [l.split() for l in open(sys.argv[1]) if not l.startswith("#")]; raw = sys.argv[2]; res = sys.argv[3]
pts = []
for b in boxes:
    if not os.path.exists(os.path.join(raw, b[0] + ".json")): continue
    ra0, ra1, d0, d1 = map(float, b[1:5])
    for i in range(8):
        for j in range(8):
            a = ra0 + (ra1 - ra0) * (i + 0.5) / 8; d = d0 + (d1 - d0) * (j + 0.5) / 8
            if abs(glat(a, d)) > 15: pts.append((b[0], len(pts), a, d))
hit = set(); ok = True
for i in range(0, len(pts), 400):
    ch = pts[i:i + 400]
    vals = ",".join("(%d,%.5f,%.5f)" % (p[1], p[2], p[3]) for p in ch)
    st, r = dlq("SELECT c.id, v.japermag3 FROM (VALUES %s) AS c(id,ra,dec) JOIN LATERAL (SELECT * FROM vhs_dr5.vhs_cat_v3 v "
                "WHERE q3c_join(c.ra,c.dec,v.ra2000,v.dec2000,0.005556)) v ON true" % vals, timeout=300)
    print(i, st, len(r), flush=True); time.sleep(1.2)
    if st != "ok": ok = False; break
    hit |= {int(x["id"]) for x in r if x["japermag3"] not in ("", "NaN") and float(x["japermag3"]) > 0}
cov = {}
for b, k, a, d in pts:
    c = cov.setdefault(b, [0, 0]); c[0] += 1; c[1] += (k in hit)
tot = 0.0; out = {}
for b in boxes:
    if b[0] in cov:
        f = cov[b[0]][1] / cov[b[0]][0]; out[b[0]] = {"frac_vhs": round(f, 3), "area_b15": float(b[6]), "area_vhs": round(f * float(b[6]), 1)}; tot += f * float(b[6])
json.dump({"complete": ok, "total_area_vhs_b15_deg2": round(tot, 1), "boxes": out}, open(os.path.join(res, "coverage.json"), "w"), indent=1)
print("total", round(tot, 1), "ok", ok)
