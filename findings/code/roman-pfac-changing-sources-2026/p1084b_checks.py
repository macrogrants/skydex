"""Known-object checks for the thirteen program-1084 changing sources (anonymous public read-only queries, generic client, sequential).
Every path is first run on a control; each result carries its UTC time.  Failures are recorded as "not checked".
 - TNS copy through the Fink mirror (code/skydex/tns_mirror.py; cache refreshed for 2026 first): 30 arcsec; control cone 263.03981 73.05540 10
 - Skydex index (code/skydex/build_index.py, match.py): 10 arcsec; control: the position of the published P1084_T60
 - ZTF alert objects: ALeRCE cone and Fink cone, 5 arcsec; control: ZTF22acahksl
 - Rubin alert objects through ALeRCE, 5 arcsec (the field is outside the Rubin sky; control C1049_T07)
 - Legacy Surveys Tractor (viewer cat.json, northern DR9 layer), 6 arcsec half-box: all thirteen (the merged DR10 layer answers 500 for empty boxes); control: a Gaia star of the field
 - SIMBAD, NED, Gaia: taken from work/transients2/pfac1084/xmatch_v_p1084.json (2026-12-12 02:48-03:20 UT, controls passed); VSX: not checked (HTTP 403)
usage: p1084b_checks.py [steps: tns,skydex,ztf,rubin,legacy]  -> work/transients2/p1084_b/checks.json, checks.txt"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import os, sys, re, json, time, subprocess, numpy as np, pandas as pd, requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p1084b_lib as B
UA = {"User-Agent": "python-requests"}; PY = ".venv/bin/python"; OUT = B.OUT + "checks.json"; C = B.cands()
steps = sys.argv[1].split(",") if len(sys.argv) > 1 else ["tns", "skydex", "ztf", "rubin", "legacy"]
R = json.load(open(OUT)) if os.path.exists(OUT) else {}
def now(): return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
def sep(a, d, a2, d2): return float(3600 * np.hypot((a2 - a) * np.cos(np.radians(d)), d2 - d))
def sh(*a): return subprocess.run(list(a), capture_output=True, text=True, timeout=1800)
def save(): json.dump(R, open(OUT, "w"), indent=1)
if "tns" in steps:
    t = dict(route="Fink mirror of the TNS catalogue (code/skydex/tns_mirror.py); the TNS itself was not queried", radius_arcsec=30)
    f = sh(PY, "code/skydex/tns_mirror.py", "fetch", "2026"); t["cache_refresh"] = (f.stdout.strip().splitlines() or [f.stderr.strip()[-200:]])[-1]; t["cache_refresh_ok"] = f.returncode == 0
    c = sh(PY, "code/skydex/tns_mirror.py", "cone", "263.03981", "73.05540", "10"); t["control_time"] = now(); t["control_output"] = c.stdout.strip()[-400:]; t["control_passed"] = "2026amvp" in c.stdout
    t["objects"] = {}
    for cid in B.IDS:
        q = sh(PY, "code/skydex/tns_mirror.py", "cone", "%.6f" % C.loc[cid, "ra"], "%.6f" % C.loc[cid, "dec"], "30"); t["objects"][cid] = dict(time=now(), output=q.stdout.strip()[-400:], ok=q.returncode == 0)
    R["tns_mirror"] = t; save()
if "skydex" in steps:
    s = dict(radius_arcsec=10); b = sh(PY, "code/skydex/build_index.py"); s["index_refresh"] = (b.stdout.strip().splitlines() or [b.stderr.strip()[-200:]])[-1]; s["index_refresh_ok"] = b.returncode == 0; s["index_time"] = now()
    c = sh(PY, "code/skydex/match.py", "264.882793", "72.960745", "10"); s["control_output"] = c.stdout.strip()[-500:]; s["control_passed"] = "p1084" in c.stdout.lower() or "J173931" in c.stdout; s["objects"] = {}
    for cid in B.IDS:
        q = sh(PY, "code/skydex/match.py", "%.6f" % C.loc[cid, "ra"], "%.6f" % C.loc[cid, "dec"], "10"); s["objects"][cid] = dict(time=now(), output=q.stdout.strip()[-400:], ok=q.returncode == 0)
    R["skydex"] = s; save()
def alerce(ra, dec, rad):
    r = requests.get("https://api.alerce.online/ztf/v1/objects", params=dict(ra=ra, dec=dec, radius=rad, page_size=50), headers=UA, timeout=(20, 60)); r.raise_for_status()
    return [dict(oid=o["oid"], ndet=o.get("ndet"), firstmjd=o.get("firstmjd"), lastmjd=o.get("lastmjd"), sep=round(sep(ra, dec, o["meanra"], o["meandec"]), 2), cls=o.get("class")) for o in r.json().get("items", [])]
def fink(ra, dec, rad):
    r = requests.post("https://api.ztf.fink-portal.org/api/v1/conesearch", json=dict(ra=ra, dec=dec, radius=rad, columns="i:objectId,i:ra,i:dec,i:jd,v:classification"), headers=UA, timeout=(20, 120)); r.raise_for_status()
    return [dict(oid=o.get("i:objectId"), jd=o.get("i:jd"), sep=round(sep(ra, dec, float(o["i:ra"]), float(o["i:dec"])), 2), cls=o.get("v:classification")) for o in r.json()]
def rubin(ra, dec, rad):
    r = requests.get("https://api-lsst.alerce.online/object_api/list_objects", params=dict(ra=ra, dec=dec, radius=rad, survey="lsst", page_size=50, page=1), headers=UA, timeout=(15, 90)); r.raise_for_status()
    return [dict(oid=str(o["oid"]), sep=round(sep(ra, dec, o["meanra"], o["meandec"]), 2), n_det=o.get("n_det")) for o in r.json()["items"]]
def legacy(ra, dec, half=6.0):
    """Legacy Surveys Tractor catalogue box through the viewer.  The merged layer ls-dr10 answers HTTP 500 for a box that holds no source at these
    declinations (found 2026-12-12: 6 arcsec boxes fail where 10 arcsec boxes succeed), so the northern DR9 layer (BASS/MzLS, the data behind the
    merged layer at Dec +73) is asked first: it answers 'No sources' for an empty box."""
    dd = half / 3600; dr = dd / np.cos(np.radians(dec)); layer = "ls-dr9-north" if dec > 33 else "ls-dr10"
    r = requests.get("https://www.legacysurvey.org/viewer/%s/cat.json" % layer, params=dict(ralo=ra - dr, rahi=ra + dr, declo=dec - dd, dechi=dec + dd), headers=UA, timeout=(20, 90)); r.raise_for_status()
    if r.text.strip() == "No sources": return []
    rows = {}
    for m in re.finditer(r"<tr>\s*<th>([^<]+)</th>(.*?)</tr>", r.text, re.S): rows[m.group(1).strip()] = [x.strip() for x in re.findall(r"<td>(.*?)</td>", m.group(2), re.S)]
    if "ra" not in rows: raise RuntimeError("unexpected response: %s" % r.text[:80])
    out = []
    for i in range(len(rows["ra"])):
        o = dict(layer=layer, type=rows["type"][i], sep=round(sep(ra, dec, float(rows["ra"][i]), float(rows["dec"][i])), 2), ra=float(rows["ra"][i]), dec=float(rows["dec"][i]))
        for b in "grz":
            try: f = float(rows["flux_" + b][i]); o[b] = round(22.5 - 2.5 * np.log10(f), 2) if f > 0 else None
            except Exception: o[b] = None
        for k in ("shape_r", "sersic"):
            try: o[k] = float(rows[k][i])
            except Exception: pass
        out.append(o)
    return sorted(out, key=lambda o: o["sep"])
def cone_set(key, fn, rad, control, expect):
    S = dict(radius_arcsec=rad, objects={})
    for k in range(3):
        try:
            c = fn(control[0], control[1], control[2]); S["control"] = dict(time=now(), args=control, result=c[:3], passed=bool(expect(c))); break
        except Exception as e: S["control"] = dict(time=now(), args=control, passed=False, error=str(e)[:120]); time.sleep(3)
    for cid in B.IDS:
        for k in range(3):
            try: S["objects"][cid] = dict(time=now(), status="OK", result=fn(float(C.loc[cid, "ra"]), float(C.loc[cid, "dec"]), rad)); break
            except Exception as e: S["objects"][cid] = dict(time=now(), status="not checked: %s" % str(e)[:100]); time.sleep(4)
        time.sleep(0.5)
    R[key] = S; save()
if "ztf" in steps:
    cone_set("ztf_alerce", alerce, 5, (140.9112335, 26.9276533, 3), lambda c: any(o["oid"] == "ZTF22acahksl" for o in c))
    cone_set("ztf_fink", fink, 5, (140.9112335, 26.9276533, 3), lambda c: any(o["oid"] == "ZTF22acahksl" for o in c))
if "rubin" in steps: cone_set("rubin_alerce", rubin, 5, (149.940998, 2.395029, 5), lambda c: any(o["oid"] == "171303966952914962" for o in c))
if "legacy" in steps:
    G = pd.read_csv("work/transients2/pfac1084/gaia.csv"); g = G[(G.gmag > 18.5) & (G.gmag < 19.5)].iloc[0]       # control: a Gaia star of the field must be returned as a point source
    cone_set("legacy_dr9_north", legacy, 6.0, (float(g.ra), float(g.dec), 3.0), lambda c: len(c) > 0 and c[0]["sep"] < 1.0)
if "fink" in steps: cone_set("ztf_fink", fink, 5, (140.9112335, 26.9276533, 3), lambda c: any(o["oid"] == "ZTF22acahksl" for o in c))
# ---- text summary
L = []
for key, S in R.items():
    if key in ("tns_mirror", "skydex"):
        L.append("%s: refresh %s | control passed %s (%s)" % (key, S.get("cache_refresh", S.get("index_refresh")), S["control_passed"], S.get("control_time", S.get("index_time"))))
        for cid, v in S["objects"].items(): L.append("  %s %s %s" % (cid, v["time"], v["output"].replace("\n", " | ")[:200]))
    else:
        L.append("%s (%s arcsec): control %s" % (key, S["radius_arcsec"], json.dumps(S.get("control"))[:300]))
        for cid, v in S["objects"].items(): L.append("  %s %s %s %s" % (cid, v["time"], v["status"], json.dumps(v.get("result", ""))[:700]))
open(B.OUT + "checks.txt", "w").write("\n".join(L) + "\n"); print("\n".join(L))
