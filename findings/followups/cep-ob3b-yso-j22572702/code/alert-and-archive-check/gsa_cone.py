"""Cone search of the Gaia Science Alerts index (Wayback snapshot 2026-12-05 23:27:39 UTC)
around 2MASS J22572702+6241074. Usage: python3 -I gsa_cone.py <alertsindex.html> <out.csv>"""
import re, json, sys, math, csv
RA0, DE0 = 344.36263, 62.68541
s = open(sys.argv[1]).read()
recs = []
for m in re.finditer(r'\{"name": "Gaia\d\d[a-z]+".*?"rvs": (?:true|false)\}', s):
    try: recs.append(json.loads(m.group(0)))
    except Exception as e: print("parse fail", m.group(0)[:80])
names = set(re.findall(r'"name": "(Gaia\d\d[a-z]+)", "tnsid"', s))
print("records parsed:", len(recs), "distinct names in html:", len(names))
pub = sorted(r["published"] for r in recs)
print("published range:", pub[0], "->", pub[-1])
print("no tnsid:", sum(1 for r in recs if not r["tnsid"]))
def sep(ra, de):
    a1, d1, a2, d2 = map(math.radians, (RA0, DE0, ra, de))
    c = math.sin(d1)*math.sin(d2)+math.cos(d1)*math.cos(d2)*math.cos(a1-a2)
    return math.degrees(math.acos(max(-1, min(1, c))))*3600
out = []
for r in recs:
    d = sep(float(r["ra"]), float(r["dec"]))
    if d < 1800: out.append((d, r))
out.sort(key=lambda x: x[0])
with open(sys.argv[2], "w", newline="") as f:
    w = csv.writer(f); w.writerow(["sep_arcsec","name","tnsid","obstime","ra","dec","alertMag","classification","published","comment"])
    for d, r in out:
        w.writerow([f"{d:.1f}", r["name"], r["tnsid"], r["obstime"], r["ra"], r["dec"], r["alertMag"], r["classification"], r["published"], r["comment"]])
        print(f"{d:8.1f}  {r['name']:10s} {r['tnsid']:10s} {r['obstime'][:10]} G={r['alertMag']}  {r['comment'][:90]}")
print("within 60 arcsec:", sum(1 for d, _ in out if d < 60), "| within 30 arcmin:", len(out))
# control: known alert Gaia23brz must be present and ~177" away
print("control Gaia23brz:", [(round(d,1)) for d, r in out if r["name"]=="Gaia23brz"])
