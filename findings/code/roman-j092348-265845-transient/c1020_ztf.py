"""Details of the one ZTF alert object that the ALeRCE broker lists within 5 arcsec of C1020_T14 (found by code/archives/coverage.py):
its summary, detections and non-detections from the public ALeRCE API, and ALeRCE cone searches (ZTF) of 5 and 15 arcsec at both
program-1020 candidates with a control (the same call at the alert's own position must return it).  Anonymous, generic client.
usage: c1020_ztf.py  -> work/transients2/c1020_t/ztf_alerce.json"""
import requests, json, time, numpy as np
UA = {"User-Agent": "python-requests"}; B = "https://api.alerce.online/ztf/v1/objects"; out = dict(queried=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
def cone(ra, dec, rad):
    r = requests.get(B, params=dict(ra=ra, dec=dec, radius=rad, page_size=50), headers=UA, timeout=(20, 60)); r.raise_for_status()
    return [dict(oid=o["oid"], ndet=o.get("ndet"), firstmjd=o.get("firstmjd"), lastmjd=o.get("lastmjd"), meanra=o.get("meanra"), meandec=o.get("meandec"), cls=o.get("class"),
                 sep_arcsec=round(float(3600 * np.hypot((o["meanra"] - ra) * np.cos(np.radians(dec)), o["meandec"] - dec)), 2)) for o in r.json().get("items", [])]
out["control_cone_at_ZTF22acahksl_3arcsec"] = cone(140.9112335, 26.9276533, 3)
for cid, ra, dec in (("C1020_T16", 140.951956, 26.979311), ("C1020_T14", 140.911679, 26.927392)):
    for rad in (5, 15): out["%s_cone_%darcsec" % (cid, rad)] = cone(ra, dec, rad)
oid = "ZTF22acahksl"; K = ("mjd", "fid", "magpsf", "sigmapsf", "ra", "dec", "rb", "drb", "isdiffpos", "distnr", "ssdistnr", "ssnamenr", "diffmaglim")
out["object"] = requests.get("%s/%s" % (B, oid), headers=UA, timeout=(20, 60)).json()
out["detections"] = [{k: d.get(k) for k in K} for d in requests.get("%s/%s/detections" % (B, oid), headers=UA, timeout=(20, 60)).json()]
out["non_detections"] = [{k: d.get(k) for k in ("mjd", "fid", "diffmaglim")} for d in requests.get("%s/%s/non_detections" % (B, oid), headers=UA, timeout=(20, 60)).json()]
json.dump(out, open("work/transients2/c1020_t/ztf_alerce.json", "w"), indent=1)
for k, v in out.items():
    if "cone" in k: print(k, v)
print("detections", out["detections"]); print("non-detections", len(out["non_detections"]), "limits", sorted(round(d["diffmaglim"], 1) for d in out["non_detections"]), "mjd", min(d["mjd"] for d in out["non_detections"]), max(d["mjd"] for d in out["non_detections"]))
