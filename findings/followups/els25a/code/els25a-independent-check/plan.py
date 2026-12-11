"""Predict ELS25A positions in each DECam frame from the recent-only fit (2025-26) and the full fit, with linear
uncertainties and the 6-column Jacobian (arcsec per state unit). Fetch the frames with fetch_hdus.py.
Usage: plan.py RESULTS"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np, orb
from astropy.time import Time
res = Path(sys.argv[1])
dec = json.load(open(res / "decam_exposures.json"))
dec = [r for r in dec if float(r["mjd"]) < 58600 and r["filt"] in ("g", "r", "i", "z")]
mid = np.array([float(r["mjd"]) + float(r["exptime"]) / 2 / 86400 for r in dec])
rows = [dict(obsTime=Time(m, format="mjd", scale="utc").isot + "Z", ra="0", dec="0", rmsRA="1", rmsDec="1", stn="W84") for m in mid]
O = orb.Obs(rows)
t0 = 2460671.29034
plan = []
P = {}
for name in ("recent", "all"):
    s = np.load(res / f"state_{name}.npy"); cov = np.load(res / f"cov_{name}.npy")
    ra, de = orb.predict(s, t0, O)
    J = np.zeros((2 * len(mid), 6))
    for k in range(6):
        h = 1e-7 if k < 3 else 1e-9
        sp = s.copy(); sp[k] += h
        a, b = orb.predict(sp, t0, O)
        J[:len(mid), k] = ((a - ra + 180) % 360 - 180) * np.cos(np.radians(de)) * 3600 / h
        J[len(mid):, k] = (b - de) * 3600 / h
    P[name] = (ra, de, J, cov)
ra, de, J, cov = P["recent"]
# cov from orb.fit is in units where residuals were divided by sigma: it is the parameter covariance directly
sd = np.sqrt(np.einsum("ij,jk,ik->i", J, cov, J))
n = len(mid)
for i, r in enumerate(dec):
    ra2, de2 = P["all"][0][i], P["all"][1][i]
    off = (((ra2 - ra[i] + 180) % 360 - 180) * np.cos(np.radians(de[i])) * 3600, (de2 - de[i]) * 3600)
    plan.append(dict(image=r["image"], md5=r["md5"], filt=r["filt"], exptime=float(r["exptime"]), mjd=float(mid[i]),
                     ra=float(ra[i]), dec=float(de[i]), sd_ra=float(sd[i]), sd_dec=float(sd[n + i]),
                     J_ra=J[i].tolist(), J_dec=J[n + i].tolist(), all_fit_offset=[float(off[0]), float(off[1])],
                     target=r.get("target")))
json.dump(dict(frames=plan, cov_recent=P["recent"][3].tolist(), state_recent=np.load(res / "state_recent.npy").tolist(),
               state_all=np.load(res / "state_all.npy").tolist()), open(res / "old_plan.json", "w"), indent=0)
print(len(plan), "old griz frames; sd range", float(np.min(sd[:n])), float(np.max(np.hypot(sd[:n], sd[n:]))))
print("their-orbit offset from recent-only prediction (arcsec), first 5:", [p["all_fit_offset"] for p in plan[:5]])
