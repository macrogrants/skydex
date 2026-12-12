"""Alert-stream check of positions: Rubin (LSST) and ZTF objects in the public ALeRCE broker (anonymous, read-only), and the Transient Name
Server catalogue through the Fink mirror (cached tables of code/skydex/tns_mirror.py).
usage: x02_brokers.py <positions.csv: id,ra,dec> <out.csv> [radius_arcsec=3]
Controls run first and are written to the output: Rubin: 149.940998 +2.395029 must return diaObject 171303966952914962;
ZTF: the position of the first ZTF object returned by a 60-arcsec cone at 150.1 +2.2 must return that object again at 3 arcsec;
TNS mirror: 263.03981 +73.05540 must return AT 2026amvp.  For Rubin objects the light curve is saved (JSON) next to the output."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_k] = "1"
import sys, json, datetime, numpy as np, pandas as pd, requests
UA = {"User-Agent": "astro-catalogue-check/1.0"}; LSST = "https://api-lsst.alerce.online/"; ZTF = "https://api.alerce.online/ztf/v1/objects/"
c = pd.read_csv(sys.argv[1], dtype={"id": str}); out = sys.argv[2]; rad = float(sys.argv[3]) if len(sys.argv) > 3 else 3.0
now = lambda: datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
od = os.path.dirname(out) + "/rubin_lc"; os.makedirs(od, exist_ok=True)
def sep(ra1, dec1, ra2, dec2): return float(np.hypot((ra1 - ra2) * np.cos(np.radians(dec2)), dec1 - dec2) * 3600)
def lsst(ra, dec, r):
    q = requests.get(LSST + "object_api/list_objects", params=dict(ra=ra, dec=dec, radius=r, survey="lsst", page_size=50, page=1), headers=UA, timeout=(15, 90)); q.raise_for_status(); return q.json()["items"]
def ztf(ra, dec, r):
    q = requests.get(ZTF, params=dict(ra=ra, dec=dec, radius=r, page_size=20), headers=UA, timeout=(15, 90)); q.raise_for_status(); return q.json().get("items", [])
T = None
def tns(ra, dec, r):
    global T
    if T is None:
        fs = sorted(f for f in os.listdir("work/tns_mirror") if f.startswith("tns_")); T = pd.concat([pd.read_csv("work/tns_mirror/" + f) for f in fs]); T = T[np.isfinite(T.ra) & np.isfinite(T.declination)]
    s = np.hypot((T.ra.values - ra) * np.cos(np.radians(dec)), T.declination.values - dec) * 3600; m = s <= r
    return [dict(name=n, internal=i, sep=float(x), disc=str(d)) for n, i, x, d in zip(T.fullname.values[m], T.internalname.values[m], s[m], T.discoverydate.values[m])]
rows = []
# controls
try: it = lsst(149.940998, 2.395029, 5.0); ok = any(str(o["oid"]) == "171303966952914962" for o in it); rows.append(dict(id="CONTROL_rubin", service="ALeRCE LSST", time=now(), status="control passed" if ok else "CONTROL FAILED", n=len(it)))
except Exception as e: rows.append(dict(id="CONTROL_rubin", service="ALeRCE LSST", time=now(), status="FAILED " + repr(e)[:60], n=-1))
try:
    it = ztf(150.1, 2.2, 60.0)
    if it:
        o = it[0]; it2 = ztf(o["meanra"], o["meandec"], 3.0); ok = any(x["oid"] == o["oid"] for x in it2); rows.append(dict(id="CONTROL_ztf", service="ALeRCE ZTF", time=now(), status="control passed" if ok else "CONTROL FAILED", n=len(it2), oid=o["oid"]))
    else: rows.append(dict(id="CONTROL_ztf", service="ALeRCE ZTF", time=now(), status="CONTROL FAILED (no object in 60 arcsec cone)", n=0))
except Exception as e: rows.append(dict(id="CONTROL_ztf", service="ALeRCE ZTF", time=now(), status="FAILED " + repr(e)[:60], n=-1))
t = tns(263.03981, 73.05540, 10.0); rows.append(dict(id="CONTROL_tns", service="TNS (Fink mirror)", time=now(), status="control passed" if any(x["name"] == "AT 2026amvp" for x in t) else "CONTROL FAILED", n=len(t)))
for r in c.itertuples():
    for svc, fn in (("ALeRCE LSST", lsst), ("ALeRCE ZTF", ztf)):
        try:
            it = fn(r.ra, r.dec, rad)
            if not it: rows.append(dict(id=r.id, service=svc, time=now(), status="none", n=0)); continue
            for o in it:
                d = dict(id=r.id, service=svc, time=now(), status="found", n=len(it), oid=str(o["oid"]), sep=round(sep(o["meanra"], o["meandec"], r.ra, r.dec), 2), n_det=o.get("n_det", o.get("ndet")),
                         first_mjd=o.get("firstmjd"), last_mjd=o.get("lastmjd"), cls=o.get("class_name", o.get("class")))
                rows.append(d)
                if svc == "ALeRCE LSST":
                    try:
                        lc = requests.get(LSST + "lightcurve_api/lightcurve", params=dict(oid=o["oid"], survey_id="lsst"), headers=UA, timeout=(15, 120)); lc.raise_for_status()
                        open("%s/%s_%s.json" % (od, r.id, o["oid"]), "wb").write(lc.content)
                    except Exception as e: d["lc"] = "FAILED " + repr(e)[:40]
        except Exception as e: rows.append(dict(id=r.id, service=svc, time=now(), status="FAILED " + repr(e)[:60], n=-1))
    t = tns(r.ra, r.dec, max(rad, 5.0))
    if t:
        for x in t: rows.append(dict(id=r.id, service="TNS (Fink mirror)", time=now(), status="found", n=len(t), oid=x["name"] + " / " + str(x["internal"]), sep=round(x["sep"], 2), cls=x["disc"]))
    else: rows.append(dict(id=r.id, service="TNS (Fink mirror)", time=now(), status="none", n=0))
o = pd.DataFrame(rows); o.to_csv(out, index=False); pd.set_option("display.width", 250); print(o.to_string(index=False))
