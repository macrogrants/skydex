"""Stage 4: independent motion test vs 2MASS PSC and NSC DR2, for the real and the reversed CatWISE motion vector.
Usage: 03_motion.py res/stage3.csv res   -> res/stage4.csv (resumable through res/s4cache.json)"""
import sys, os, csv, json, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import fl, sep, prop, offs, dlq, EPOCH0
rows = list(csv.DictReader(open(sys.argv[1]))); res = sys.argv[2]
cf = os.path.join(res, "s4cache.json"); cache = json.load(open(cf)) if os.path.exists(cf) else {}
todo = [r for r in rows if r["source_name"] not in cache]
B = 150
for i in range(0, len(todo), B):
    ch = todo[i:i + B]
    vals = ",".join("('%s',%s,%s)" % (r["source_name"], r["v_ra2000"], r["v_dec2000"]) for r in ch)
    q1 = ("SELECT c.id,t.ra,t.dec,t.jdate,t.j_m,t.j_cmsig,t.h_m,t.k_m,t.ph_qual,t.cc_flg,t.designation FROM (VALUES %s) AS c(id,ra,dec) "
          "JOIN LATERAL (SELECT * FROM twomass.psc t WHERE q3c_join(c.ra,c.dec,t.ra,t.dec,0.0075)) t ON true" % vals)
    q2 = ("SELECT c.id,o.ra,o.dec,o.pmra,o.pmraerr,o.pmdec,o.pmdecerr,o.mjd,o.deltamjd,o.ndet,o.zmag,o.ymag,o.imag,o.rmag,o.class_star,o.id as nscid FROM (VALUES %s) AS c(id,ra,dec) "
          "JOIN LATERAL (SELECT * FROM nsc_dr2.object o WHERE q3c_join(c.ra,c.dec,o.ra,o.dec,0.002)) o ON true" % vals)
    s1, t = dlq(q1); time.sleep(1.5); s2, o = dlq(q2); time.sleep(1.5)
    print(time.strftime("%H:%M:%S"), i, len(ch), s1[:80], len(t), s2[:80], len(o), flush=True)
    for r in ch:
        k = r["source_name"]
        cache[k] = {"tm_status": s1, "nsc_status": s2, "tm": [x for x in t if x["id"] == k], "nsc": [x for x in o if x["id"] == k]}
    if s1 == "ok" and s2 == "ok": json.dump(cache, open(cf, "w"))
    else:
        for r in ch: cache.pop(r["source_name"], None)

def test(r, sign):
    """Return dict of stage-4 outcomes using motion vector sign*(pmra,pmdec)."""
    c = cache.get(r["source_name"])
    if c is None: return {"A": "notchecked", "B": "notchecked", "C": "notchecked"}
    pa, pd = sign * fl(r["pmra"]), sign * fl(r["pmdec"]); smu = fl(r["sig_mu"]); mu = fl(r["mu"])
    va, vd, vm, J = fl(r["v_ra2000"]), fl(r["v_dec2000"]), fl(r["v_jmjd"]), fl(r["v_japermag3"])
    out = {"A": "no2mass", "B": "nonsc", "tm_mu": "", "tm_pa_diff": "", "tm_J": "", "tm_des": "", "tm_disp": "", "tm_dt": "", "nsc_pm": "", "nsc_id": ""}
    static = False; hit = None
    for t in c["tm"]:
        tj = fl(t["j_m"]); mjd = fl(t["jdate"]) - 2400000.5
        if tj is None or abs(tj - J) >= 0.6: continue
        d_static = sep(va, vd, fl(t["ra"]), fl(t["dec"]))
        if d_static < 1.0: static = True
        dt = (vm - mjd) / 365.25
        a, d = prop(va, vd, pa, pd, vm, mjd)
        tol = min(2.0, max(1.0, 3 * smu * dt))
        s = sep(a, d, fl(t["ra"]), fl(t["dec"]))
        if s <= tol and d_static >= 1.0 and (hit is None or s < hit[0]): hit = (s, t, dt, d_static)
    if static: out["A"] = "static"
    elif hit:
        s, t, dt, disp = hit; out["A"] = "pass"; out["tm_mu"] = round(disp / dt, 4); out["tm_J"] = t["j_m"]; out["tm_des"] = t["designation"]
        out["tm_disp"] = round(disp, 2); out["tm_dt"] = round(dt, 2)
        e, nn = offs(va, vd, fl(t["ra"]), fl(t["dec"])); out["tm_pmra"] = round(e / dt, 4); out["tm_pmdec"] = round(nn / dt, 4)
    out["C"] = "nonsc"
    for o in c["nsc"]:      # amendment 1 (test C): displacement VHS -> NSC mean position, no NSC proper motion needed
        om = fl(o["mjd"])
        if om is None: continue
        a, d = prop(va, vd, pa, pd, vm, om)
        sp = sep(a, d, fl(o["ra"]), fl(o["dec"])); ss = sep(va, vd, fl(o["ra"]), fl(o["dec"]))
        if out["C"] == "nonsc" and min(sp, ss) <= 1.0: out["C"] = "fail"
        if abs(om - vm) / 365.25 >= 2.0 and sp <= 0.35 and ss >= 0.6:
            out["C"] = "pass"; out["nsc_disp"] = "%.2f/%.2f/%.1fyr" % (ss, sp, (om - vm) / 365.25)
    for o in c["nsc"]:
        om = fl(o["mjd"]); 
        if om is None: continue
        a, d = prop(va, vd, pa, pd, vm, om)
        if sep(a, d, fl(o["ra"]), fl(o["dec"])) > 1.0: continue
        out["B"] = "nsc_nopm"
        opa, opd, ea, ed = (fl(o[x]) for x in ("pmra", "pmdec", "pmraerr", "pmdecerr"))
        if None in (opa, opd, ea, ed) or ea <= 0 or ed <= 0 or ea > 1000: continue
        omu = math.hypot(opa, opd) / 1000.0; oe = math.hypot(ea, ed) / 1000.0 / math.sqrt(2)
        diff = math.hypot(opa / 1000.0 - pa, opd / 1000.0 - pd)
        out["nsc_pm"] = "%.3f,%.3f+-%.3f" % (opa / 1000.0, opd / 1000.0, oe); out["nsc_id"] = o["nscid"]
        if omu >= 3 * oe and diff < max(3 * math.hypot(oe, smu), 0.5 * mu): out["B"] = "pass"; break
        else: out["B"] = "nsc_inconsistent"
    return out

outrows = []
for r in rows:
    a = test(r, +1); b = test(r, -1)
    r.update({"A": a["A"], "B": a["B"], "C": a["C"], "ctrl_A": b["A"], "ctrl_B": b["B"], "ctrl_C": b["C"]})
    for k in ("tm_mu", "tm_pmra", "tm_pmdec", "tm_J", "tm_des", "tm_disp", "tm_dt", "nsc_pm", "nsc_id", "nsc_disp"): r[k] = a.get(k, "")
    r["confirmed"] = int(a["A"] == "pass" or a["B"] == "pass"); r["ctrl_confirmed"] = int(b["A"] == "pass" or b["B"] == "pass")
    r["confirmed_C"] = int(a["C"] == "pass" and a["A"] != "static"); r["ctrl_confirmed_C"] = int(b["C"] == "pass" and b["A"] != "static")
    outrows.append(r)
with open(os.path.join(res, "stage4.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(outrows[0].keys())); w.writeheader(); w.writerows(outrows)
from collections import Counter
summ = {"n": len(outrows), "A": Counter(r["A"] for r in outrows), "B": Counter(r["B"] for r in outrows),
        "ctrl_A": Counter(r["ctrl_A"] for r in outrows), "ctrl_B": Counter(r["ctrl_B"] for r in outrows),
        "C": Counter(r["C"] for r in outrows), "ctrl_C": Counter(r["ctrl_C"] for r in outrows),
        "confirmed": sum(r["confirmed"] for r in outrows), "ctrl_confirmed": sum(r["ctrl_confirmed"] for r in outrows),
        "confirmed_C": sum(r["confirmed_C"] for r in outrows), "ctrl_confirmed_C": sum(r["ctrl_confirmed_C"] for r in outrows),
        "confirmed_any": sum(1 for r in outrows if r["confirmed"] or r["confirmed_C"]), "ctrl_confirmed_any": sum(1 for r in outrows if r["ctrl_confirmed"] or r["ctrl_confirmed_C"]),
        "untested": sum(1 for r in outrows if r["A"] == "no2mass" and r["B"] in ("nonsc",) and r["C"] == "nonsc")}
json.dump(summ, open(os.path.join(res, "stage4_summary.json"), "w"), indent=1); print(json.dumps(summ))
