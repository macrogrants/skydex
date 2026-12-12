"""Photometric type and distance by nearest neighbours in colour space among UltracoolSheet objects with parallaxes.
Colours: W1-W2 and J-W2 (J: MKO J where available, else 2MASS J; VISTA J is close to MKO J for L/T dwarfs, a systematic of ~0.05-0.1 mag
that is inside the quoted scatter). k=15 nearest (colour distance in mag, each colour scaled by 0.15 mag). Type = median, range = 16-84%.
Distance from the median M_W2 of the neighbours; range from their 16-84% M_W2. Usage: 13_phot.py ucs_main.csv res name ..."""
import sys, os, csv, math, json
import numpy as np
def fl(x):
    try:
        v = float(x); return v if v == v else None
    except Exception: return None
ucs = list(csv.DictReader(open(sys.argv[1], encoding="utf-8", errors="replace"))); res = sys.argv[2]
ref = []
for r in ucs:
    sp, plx, e, w1, w2 = fl(r["sptnum_formula"]), fl(r["plx_formula"]), fl(r["plxerr_formula"]), fl(r["W1"]), fl(r["W2"])
    J = fl(r["J_MKO"]) or fl(r["J_2MASS"])
    if None in (sp, plx, e, w1, w2, J) or plx <= 0 or plx / e < 8 or sp < 10: continue
    if (r.get("multiplesystem_unresolved_in_this_table") or "").strip().upper() in ("Y", "YES", "TRUE"): continue
    ref.append((w1 - w2, J - w2, sp, w2 + 5 * math.log10(plx / 1000.0) + 5, J + 5 * math.log10(plx / 1000.0) + 5))
ref = np.array(ref); print("reference objects", len(ref))
s4 = {r["source_name"]: r for r in csv.DictReader(open(os.path.join(res, "stage4.csv")))}
def name(sp): return "%s%.1f" % ("MLTY"[int(sp // 10)], sp % 10)
out = {}
for n in sys.argv[3:]:
    r = s4[n]; J, w1, w2 = fl(r["v_japermag3"]), fl(r["w1mpro_pm"]), fl(r["w2mpro_pm"])
    d = np.hypot((ref[:, 0] - (w1 - w2)) / 0.15, (ref[:, 1] - (J - w2)) / 0.15); k = np.argsort(d)[:15]
    sp = np.percentile(ref[k, 2], [16, 50, 84]); M = np.percentile(ref[k, 3], [16, 50, 84])
    dist = [10 ** ((w2 - m + 5) / 5) for m in M]
    mu = fl(r["mu"]); 
    out[n] = dict(J=J, W1=w1, W2=w2, W1_W2=round(w1 - w2, 2), J_W2=round(J - w2, 2), spt_med=name(sp[1]), spt_range="%s-%s" % (name(sp[0]), name(sp[2])),
                  M_W2=round(float(M[1]), 2), dist_pc=round(dist[1], 1), dist_range_pc="%.0f-%.0f" % (dist[2], dist[0]), vtan_kms=round(4.74 * mu * dist[1], 1), max_colour_dist=round(float(d[k].max()), 2))
    print(n, json.dumps(out[n]))
json.dump(out, open(os.path.join(res, "phot.json"), "w"), indent=1)
