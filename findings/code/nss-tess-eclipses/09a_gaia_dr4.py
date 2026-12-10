"""Step 9a: Gaia DR4 check in bulk for a candidate list (CSV with source_id = Gaia DR3 id).
DR3 -> DR4 id through gaiadr4.dr3_neighbourhood (nearest), then vari_eclipsing_binary, vari_classifier_result
and nss_two_body_orbit. Positive control: FU Pup (DR3 5718992633890406912) must come back as a DR4 eclipsing binary.
Usage: 09a_gaia_dr4.py cands.csv out.csv"""
import csv, sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tap import tap, GAIA
CTRL = "5718992633890406912"
ids = sorted({r["source_id"] for r in csv.DictReader(open(sys.argv[1]))} | {CTRL})
def chunks(x, n=150):
    for i in range(0, len(x), n): yield x[i:i + n]
nb = {}; err = set()
for c in chunks(ids):
    try:
        t = tap(GAIA, f"SELECT dr3_source_id, source_id, angular_distance FROM gaiadr4.dr3_neighbourhood WHERE dr3_source_id IN ({','.join(c)})", tries=3)
        for r in t:
            k = str(r["dr3_source_id"])
            if k not in nb or float(r["angular_distance"]) < nb[k][1]: nb[k] = (str(r["source_id"]), float(r["angular_distance"]))
    except Exception as e:
        err |= set(c); print("neigh error", str(e)[:100], flush=True)
d4 = sorted({v[0] for v in nb.values()})
eb = {}; cl = {}; ns = {}; e2 = set()
for c in chunks(d4):
    lst = ",".join(c)
    try:
        for r in tap(GAIA, f"SELECT source_id, frequency, global_ranking FROM gaiadr4.vari_eclipsing_binary WHERE source_id IN ({lst})", tries=3):
            eb[str(r["source_id"])] = 1.0 / float(r["frequency"])
        for r in tap(GAIA, f"SELECT source_id, classifier_name, classifier_best_class_name, classifier_best_class_prob FROM gaiadr4.vari_classifier_result WHERE source_id IN ({lst})", tries=3):
            cl.setdefault(str(r["source_id"]), []).append(f"{r['classifier_best_class_name']}({float(r['classifier_best_class_prob']):.2f})")
        for r in tap(GAIA, f"SELECT source_id, solution_type, period, inclination FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({lst})", tries=3):
            ns.setdefault(str(r["source_id"]), []).append(f"{r['solution_type']} P={float(r['period']):.5f}" + ("" if str(r["inclination"]) in ("--", "", "nan") else f" i={float(r['inclination']):.1f}"))
    except Exception as e:
        e2 |= set(c); print("dr4 table error", str(e)[:100], flush=True)
out = []
for s in ids:
    o = dict(source_id=s)
    if s in err or s not in nb: o["dr4_status"] = "error" if s in err else "no_dr4_neighbour"
    else:
        d = nb[s][0]
        o.update(dr4_source_id=d, dr4_dist_mas=nb[s][1], dr4_status="error" if d in e2 else "ok", dr4_vari_eb=int(d in eb), dr4_eb_period=eb.get(d, ""),
                 dr4_class="; ".join(cl.get(d, [])), dr4_nss="; ".join(ns.get(d, [])))
    out.append(o)
ctrl = [o for o in out if o["source_id"] == CTRL][0]
print("positive control FU Pup:", ctrl)
keys = ["source_id", "dr4_source_id", "dr4_dist_mas", "dr4_status", "dr4_vari_eb", "dr4_eb_period", "dr4_class", "dr4_nss"]
w = csv.DictWriter(open(sys.argv[2], "w"), fieldnames=keys); w.writeheader(); w.writerows(out)
import collections
print(collections.Counter((o["dr4_status"], o.get("dr4_vari_eb")) for o in out))
print(collections.Counter(o.get("dr4_class", "") for o in out).most_common(8))
print(collections.Counter((o.get("dr4_nss", "").split(" ")[0]) for o in out).most_common(8))
