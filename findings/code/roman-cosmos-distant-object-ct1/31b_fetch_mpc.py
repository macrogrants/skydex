"""Fetch (and cache) public data for the linkage test: MPC observatory codes, JPL SBDB census of short-arc distant objects
(q > 4.5 au, data arc < 500 d) with their nominal two-body positions at the candidate's time, and the published MPC astrometry
(get-obs API) of every census object within <radius> deg of the candidate plus any designation given on the command line.
Read-only public queries; generic User-Agent.
usage: 31b_fetch_mpc.py <cand_id> <radius_deg> [designation ...]   -> work/transients/followup/mpc/"""
import sys, os, json, time, numpy as np, pandas as pd, requests
from astropy.time import Time
UA = {"User-Agent": "python-requests (astrometry lookup script)"}; out = "work/transients/followup/mpc"; os.makedirs(out, exist_ok=True); cid = sys.argv[1]; rad = float(sys.argv[2]); extra = sys.argv[3:]
f = out + "/ObsCodes.html"
if not os.path.exists(f): r = requests.get("https://minorplanetcenter.net/iau/lists/ObsCodes.html", headers=UA, timeout=120); r.raise_for_status(); open(f, "w").write(r.text)
f = out + "/sbdb_census_shortarc.json"
if not os.path.exists(f):
    r = requests.get("https://ssd-api.jpl.nasa.gov/sbdb_query.api", params={"fields": "pdes,full_name,class,a,e,i,om,w,ma,epoch,q,condition_code,data_arc,n_obs_used,H,first_obs,last_obs",
                     "sb-cdata": json.dumps({"AND": ["q|GT|4.5", "data_arc|LT|500"]})}, headers=UA, timeout=300); r.raise_for_status(); j = r.json(); j["_query_time_utc"] = Time.now().isot; json.dump(j, open(f, "w"))
j = json.load(open(f)); d = pd.DataFrame(j["data"], columns=j["fields"])
for c in ["a", "e", "i", "om", "w", "ma", "epoch", "q", "data_arc", "H"]: d[c] = pd.to_numeric(d[c], errors="coerce")
ntot = len(d); d = d[(d.e < 1) & d.a.notna() & d.ma.notna()].reset_index(drop=True)
F = np.load("work/transients/followup/family_%s.npz" % cid); t0 = float(F["t0"]); R0 = F["R0"]; ra0 = float(F["ra0"]); dec0 = float(F["dec0"])
tt = Time(t0, format="mjd", scale="utc").tdb.jd; a = d.a.values; e = d.e.values; M = np.radians(d.ma.values) + 0.01720209895 / a ** 1.5 * (tt - d.epoch.values); E = M.copy()
for _ in range(60): E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
xp = a * (np.cos(E) - e); yp = a * np.sqrt(1 - e * e) * np.sin(E); w = np.radians(d.w.values); O = np.radians(d.om.values); i = np.radians(d.i.values)
x = (np.cos(O) * np.cos(w) - np.sin(O) * np.sin(w) * np.cos(i)) * xp + (-np.cos(O) * np.sin(w) - np.sin(O) * np.cos(w) * np.cos(i)) * yp
y = (np.sin(O) * np.cos(w) + np.cos(O) * np.sin(w) * np.cos(i)) * xp + (-np.sin(O) * np.sin(w) + np.cos(O) * np.cos(w) * np.cos(i)) * yp
z = (np.sin(w) * np.sin(i)) * xp + (np.cos(w) * np.sin(i)) * yp; eps = np.radians(23.4392911); X = np.c_[x, y * np.cos(eps) - z * np.sin(eps), y * np.sin(eps) + z * np.cos(eps)] - R0[None, :]
dl = np.linalg.norm(X, axis=1); d["ra_nom"] = np.degrees(np.arctan2(X[:, 1], X[:, 0])) % 360; d["dec_nom"] = np.degrees(np.arcsin(X[:, 2] / dl)); d["delta_nom"] = dl
d["sep_deg"] = np.hypot((d.ra_nom - ra0) * np.cos(np.radians(dec0)), d.dec_nom - dec0); s = d[d.sep_deg < rad].sort_values("sep_deg"); s.to_csv("%s/census_near_%s.csv" % (out, cid), index=False)
print("SBDB census (q>4.5 au, arc<500 d): %d objects, %d elliptic; %d with nominal (two-body) position within %.1f deg of %s" % (ntot, len(d), len(s), rad, cid))
for des in list(s.pdes) + extra:
    f = "%s/obs_%s.json" % (out, des.replace(" ", "_"))
    if os.path.exists(f): continue
    try:
        r = requests.get("https://data.minorplanetcenter.net/api/get-obs", json={"desigs": [des], "output_format": ["ADES_DF"]}, headers=UA, timeout=180); r.raise_for_status(); open(f, "w").write(r.text); print("  fetched", des, len(r.text)); time.sleep(1)
    except Exception as e_: print("  FAILED", des, repr(e_)[:150])
