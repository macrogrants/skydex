"""WISE-independent proper motion for listed sources: weighted linear fit to the VHS J position and NSC DR2 per-exposure DECam
positions (nsc_dr2.meas) of every NSC object within 3" of the motion track. Error floors: VHS 0.10", DECam 0.05" (frame ties).
No parallax term (epoch coverage too sparse); parallax of a few tens of mas is absorbed in the floors.
Usage: 12_astrom.py res name1 name2 ...   -> res/astrom_<name>.csv, res/astrom.json"""
import sys, os, csv, json, math, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import dlq, fl, offs, prop, sep
res = sys.argv[1]; names = sys.argv[2:]
s4 = {r["source_name"]: r for r in csv.DictReader(open(os.path.join(res, "stage4.csv")))}
cache = json.load(open(os.path.join(res, "s4cache.json")))
af = os.path.join(res, "astrom.json"); out = json.load(open(af)) if os.path.exists(af) else {}
for n in names:
    r = s4[n]; va, vd, vm = fl(r["v_ra2000"]), fl(r["v_dec2000"]), fl(r["v_jmjd"]); pa, pd = fl(r["pmra"]), fl(r["pmdec"])
    pts = [dict(src="VHS J", mjd=vm, dE=0.0, dN=0.0, err=0.10, band="J", mag=r["v_japermag3"])]
    ok = True
    for o in cache[n]["nsc"]:
        om = fl(o["mjd"]); a, d = prop(va, vd, pa, pd, vm, om)
        if sep(a, d, fl(o["ra"]), fl(o["dec"])) > 1.0: continue      # not on the track
        st, m = dlq("SELECT ra,dec,raerr,decerr,mjd,filter,mag_auto,magerr_auto,exposure FROM nsc_dr2.meas WHERE objectid='%s'" % o["nscid"], timeout=120, tries=3); time.sleep(1.2)
        if st != "ok": ok = False; continue
        for x in m:
            e, nn = offs(fl(x["ra"]), fl(x["dec"]), va, vd)
            pts.append(dict(src="DECam " + x["exposure"], mjd=fl(x["mjd"]), dE=round(e, 3), dN=round(nn, 3), err=round(math.hypot(max(fl(x["raerr"]), fl(x["decerr"])), 0.05), 3), band=x["filter"], mag="%.2f" % fl(x["mag_auto"])))
    for t in cache[n]["tm"]:
        if r.get("tm_des") and t["designation"] == r["tm_des"]:
            e, nn = offs(fl(t["ra"]), fl(t["dec"]), va, vd); pts.append(dict(src="2MASS", mjd=fl(t["jdate"]) - 2400000.5, dE=round(e, 3), dN=round(nn, 3), err=0.25, band="J", mag=t["j_m"]))
    pts.sort(key=lambda p: p["mjd"])
    t = np.array([(p["mjd"] - vm) / 365.25 for p in pts]); w = 1 / np.array([p["err"] for p in pts]) ** 2
    fit = {}
    for key in ("dE", "dN"):
        y = np.array([p[key] for p in pts]); A = np.vstack([np.ones_like(t), t]).T
        cov = np.linalg.inv(A.T @ (A * w[:, None])); coef = cov @ (A.T @ (w * y)); chi2 = float(np.sum(w * (y - A @ coef) ** 2))
        fit[key] = dict(pm=round(float(coef[1]), 4), err=round(float(math.sqrt(cov[1, 1])), 4), chi2=round(chi2, 2), dof=len(pts) - 2)
    nights = sorted({int(p["mjd"]) for p in pts})
    out[n] = dict(n_points=len(pts), n_nights=len(nights), span_yr=round(float(t.max() - t.min()), 2), pmra_fit=fit["dE"], pmdec_fit=fit["dN"],
                  catwise=dict(pmra=pa, pmdec=pd, sigpmra=fl(r["sigpmra"]), sigpmdec=fl(r["sigpmdec"])), lookups_ok=ok)
    with open(os.path.join(res, "astrom_%s.csv" % n), "w", newline="") as fh:
        wtr = csv.DictWriter(fh, fieldnames=list(pts[0].keys())); wtr.writeheader(); wtr.writerows(pts)
    print(n, json.dumps(out[n]), flush=True)
json.dump(out, open(af, "w"), indent=1)
