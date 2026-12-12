"""Blind recovery of known ultracool dwarfs (UltracoolSheet main): L5 or later, UCS mu>=0.15"/yr, |b|>15, in finished boxes,
W2<=15.5 (roughly the w2snr>10 cut), no Gaia G magnitude in UCS, and inside VHS DR5 coverage (any VHS source within 20").
A known object counts as selected / confirmed when a stage-4 row's CatWISE track (1995-2027) passes within 5" of the UCS position
(UCS positions are at mixed epochs, so the track is used rather than one epoch).
Usage: 05_recover.py ucs_main.csv boxes.txt raw res"""
import sys, os, csv, json, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import dlq, fl, sep, prop, EPOCH0
ucs = list(csv.DictReader(open(sys.argv[1], encoding="utf-8", errors="replace")))
boxes = [l.split() for l in open(sys.argv[2]) if not l.startswith("#")]; raw = sys.argv[3]; res = sys.argv[4]
done = [(b[0], float(b[1]), float(b[2]), float(b[3]), float(b[4])) for b in boxes if os.path.exists(os.path.join(raw, b[0] + ".json"))]
s4 = list(csv.DictReader(open(os.path.join(res, "stage4.csv"))))
sg = list(csv.DictReader(open(os.path.join(res, "stage3_gaia.csv"))))
kn = []
for r in ucs:
    a, d, sp = fl(r["ra_j2000_formula"]), fl(r["dec_j2000_formula"]), fl(r["sptnum_formula"])
    pa, pd = fl(r["pmra_formula"]), fl(r["pmdec_formula"]); gl = fl(r["glat_j2000"]); w2 = fl(r["W2"])
    if None in (a, d, sp, pa, pd, gl, w2) or sp < 15 or abs(gl) <= 15 or math.hypot(pa, pd) < 150 or w2 > 15.5 or fl(r.get("G_Gaia")) is not None: continue
    bx = [b[0] for b in done if b[1] <= a < b[2] and b[3] <= d < b[4]]
    if not bx: continue
    kn.append(dict(name=r["name"], ra=a, dec=d, spt=sp, mu=round(math.hypot(pa, pd) / 1000, 3), W2=w2, J=r.get("J_MKO") or r.get("J_2MASS"), box=bx[0]))
# VHS coverage flag: reuse the lookups stored by the first run (res/recovery_pass1.csv); query Data Lab only for objects not in it
prev = {r["name"]: r["in_vhs"] for r in csv.DictReader(open(os.path.join(res, "recovery_pass1.csv")))} if os.path.exists(os.path.join(res, "recovery_pass1.csv")) else {}
for k in kn:
    if k["name"] in prev: k["vhs_status"] = "ok"; k["in_vhs"] = int(prev[k["name"]])
miss = [k for k in kn if "in_vhs" not in k]
for i in range(0, len(miss), 100):
    ch = miss[i:i + 100]
    vals = ",".join("(%d,%.6f,%.6f)" % (j, k["ra"], k["dec"]) for j, k in enumerate(ch))
    st, v = dlq("SELECT c.id,v.japermag3 FROM (VALUES %s) AS c(id,ra,dec) JOIN LATERAL (SELECT * FROM vhs_dr5.vhs_cat_v3 v "
                "WHERE q3c_join(c.ra,c.dec,v.ra2000,v.dec2000,0.005556)) v ON true" % vals, timeout=120, tries=3); time.sleep(2)
    ids = {int(x["id"]) for x in v}
    for j, k in enumerate(ch): k["vhs_status"] = st; k["in_vhs"] = int(j in ids)
def near(rows, k):
    for r in rows:
        a0, d0 = fl(r["ra_pm"]), fl(r["dec_pm"])
        if abs(d0 - k["dec"]) > 0.02 or sep(a0, d0, k["ra"], k["dec"]) > 60: continue
        if min(sep(*prop(a0, d0, fl(r["pmra"]), fl(r["pmdec"]), EPOCH0, 51544.5 + 365.25 * (y - 2000)), k["ra"], k["dec"]) for y in range(1995, 2028)) <= 5: return r
for k in kn:
    m = near(s4, k); k["in_stage3"] = int(m is not None); k["A"] = m["A"] if m else ""; k["B"] = m["B"] if m else ""; k["C"] = m["C"] if m else ""
    k["confirmed"] = int(bool(m) and (m["confirmed"] == "1" or m["confirmed_C"] == "1")); k["cw_name"] = m["source_name"] if m else ""
    k["gaia_vetoed"] = int(near(sg, k) is not None)
with open(os.path.join(res, "recovery.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(kn[0].keys())); w.writeheader(); w.writerows(kn)
el = [k for k in kn if k["in_vhs"]]
S = {"known_L5plus_mu015_W2le15.5_noGaiaG_in_boxes": len(kn), "inside_VHS_coverage": len(el), "pass_stages_1_3": sum(k["in_stage3"] for k in el),
     "confirmed_stage4": sum(k["confirmed"] for k in el), "gaia_vetoed": sum(k["gaia_vetoed"] for k in el), "lookup_errors": sum(1 for k in kn if k["vhs_status"] != "ok")}
json.dump(S, open(os.path.join(res, "recovery_summary.json"), "w"), indent=1); print(S)
