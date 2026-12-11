"""Positive control of the data path used by 43_ct1_rubin_alerts.py: do the detections of a faint moving object that was UNKNOWN at
the time appear in the ALeRCE object list as single-night objects first seen at the detection time?
Test objects: the short-arc distant objects that Rubin itself discovered in this field in early 2026 (their MPC astrometry, station
X05, is cached by 31b_fetch_mpc.py). For every published X05 position: ALeRCE cone search (radius 3 arcsec) for objects first seen
within +-0.01 d of the observation time.
usage: 46_rubin_datapath_control.py "<desig>" ["<desig>" ...]   -> work/transients/followup/CT1_third_rubin_datapath_control.csv / .txt"""
import sys, os, json, time, numpy as np, pandas as pd, requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import orbfit as of
out = "work/transients/followup"; CACHE = out + "/third/alerce_cache"; os.makedirs(CACHE, exist_ok=True); L = []
API = "https://api-lsst.alerce.online"; UA = {"User-Agent": "python-requests (astrometry lookup script)"}
def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); L.append(s)
def api(path, params, ckey):
    f = "%s/%s.json" % (CACHE, ckey)
    if os.path.exists(f): return json.load(open(f))
    for attempt in range(5):
        try:
            t_ = time.time(); r = requests.get(API + path, params=params, headers=UA, timeout=240)
            open(out + "/third/queries_rubin.log", "a").write("%s | GET | %s | %d | %d bytes | %.1f s\n" % (time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime()), r.url, r.status_code, len(r.content), time.time() - t_))
            if r.status_code == 200:
                j = r.json(); json.dump(j, open(f, "w")); time.sleep(0.35); return j
        except Exception: pass
        time.sleep(4 * (attempt + 1))
    raise RuntimeError("ALeRCE request failed: " + path)
rows = []
for des in sys.argv[1:]:
    o = of.load_mpc(des); m = o["stn"] == "X05"; mj = o["t"].utc.mjd
    for k in np.where(m)[0]:
        j = api("/object_api/list_objects", [("ra", "%.6f" % o["ra"][k]), ("dec", "%.6f" % o["dec"][k]), ("radius", 3), ("survey_id", "lsst"), ("firstmjd", "%.4f" % (mj[k] - 0.01)), ("firstmjd", "%.4f" % (mj[k] + 0.01)), ("page_size", 50), ("page", 1), ("order_by", "firstmjd"), ("order_mode", "ASC")],
                "dp_%s_%.5f" % (des.replace(" ", "_"), mj[k]))
        it = pd.DataFrame(j.get("items", [])); d = dict(desig=des, mjd=mj[k], ra=o["ra"][k], dec=o["dec"][k], mag=o["mag"][k], band=o["band"][k], n_alerce=0)
        if len(it):
            it = it.drop_duplicates("oid"); it["sep"] = np.hypot((it.meanra - o["ra"][k]) * np.cos(np.radians(o["dec"][k])), it.meandec - o["dec"][k]) * 3600; it["dts"] = (it.firstmjd - mj[k]) * 86400; b = it.sort_values("sep").iloc[0]
            d.update(n_alerce=len(it), oid=str(b.oid), sep_arcsec=round(float(b.sep), 3), dt_s=round(float(b.dts), 1), n_det=int(b.n_det), deltamjd=float(b.deltamjd), class_name=b.class_name, single_night=bool(b.deltamjd < 0.5))
        rows.append(d)
D = pd.DataFrame(rows); D.to_csv(out + "/CT1_third_rubin_datapath_control.csv", index=False)
for des, g in D.groupby("desig"):
    hit = g[g.n_alerce > 0]
    P("%s: %d published X05 positions (%s .. MJD %.1f-%.1f, mag %.1f-%.1f); with an ALeRCE object first seen within 3 arcsec and 0.01 d: %d (%.0f per cent); of these single-night objects: %d; median separation %.2f arcsec; n_det of the matched objects: %s" % (
      des, len(g), ",".join(sorted(set(g.band.astype(str)))), g.mjd.min(), g.mjd.max(), np.nanmin(g.mag), np.nanmax(g.mag), len(hit), 100.0 * len(hit) / len(g), int(hit.single_night.sum()) if len(hit) else 0, hit.sep_arcsec.median() if len(hit) else np.nan, hit.n_det.value_counts().to_dict() if len(hit) else {}))
P("all objects: %d of %d published positions have a matching ALeRCE object first seen at that time (%.0f per cent)" % ((D.n_alerce > 0).sum(), len(D), 100.0 * (D.n_alerce > 0).mean()))
open(out + "/CT1_third_rubin_datapath_control.txt", "w").write("\n".join(L) + "\n")
