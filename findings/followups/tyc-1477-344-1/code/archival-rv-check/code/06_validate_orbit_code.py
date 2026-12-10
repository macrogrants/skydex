"""Check orbit.py against the parents' own published numbers (known-signal recovery)."""
import csv, json, numpy as np, datetime as dt
from orbit import *
R=__import__("orbit").REPO_CODE
# HD 241325: 20 Gaia DR4 epoch RVs, parent chi2 = 11.1, rms 0.14; predictions +9.9 (2026-12-15), +16.9 (2027-02-15)
rows=list(csv.DictReader(open(R+"hd-241325/plot-epoch-rv.csv")))
t=np.array([float(r["t_days_from_J2010_TCB"]) for r in rows])-J2010_TO_REF; v=np.array([float(r["rv_kms"]) for r in rows]); s=np.array([float(r["rv_err_kms"]) for r in rows])
m=predict("hd-241325",t); res=v-m
print("HD 241325: chi2=%.2f (parent 11.1)  rms=%.3f (parent 0.14) n=%d"%(np.sum((res/s)**2),np.sqrt(np.mean(res**2)),len(v)))
for d in ("2026-12-15","2027-02-15"):
    y,mo,da=map(int,d.split("-")); mjd=(dt.date(y,mo,da)-dt.date(1858,11,17)).days
    med,lo,hi=predict_mc("hd-241325",mjd_to_trel(mjd))
    print("   %s predicted %+.2f (MC 16-84: %+.2f..%+.2f)  parent: %s"%(d,predict("hd-241325",mjd_to_trel(mjd))[0],lo[0],hi[0],{"2026-12-15":"+9.9","2027-02-15":"+16.9"}[d]))
# TYC 5538: 32 Gaia DR4 epoch RVs; parent K1=13.56, gamma=11.70, chi2 45.86/31 (453.27 flipped)
d=json.load(open(R+"tyc-5538-1204-1/results.json"))["rv_epochs"]
t=np.array(d["obs_time_tcb_days_j2010"])-J2010_TO_REF; v=np.array(d["radial_velocity_kms"]); s=np.array(d["radial_velocity_error_kms"])
print("TYC 5538: K1 from astrometry = %.2f km/s (parent 13.56)"%K_of(ORBITS["tyc-5538-1204-1"]))
for sg in (+1,-1):
    sh=predict("tyc-5538-1204-1",t,sign=sg,gamma=0.0); g=np.sum((v-sh)/s**2)/np.sum(1/s**2)
    print("   sign %+d: best gamma=%.2f chi2=%.2f ; chi2 at parent gamma 11.70 = %.2f  (parent: 45.86 / 453.27, gamma 11.70)"%(sg,g,np.sum(((v-sh-g)/s)**2),np.sum(((v-sh-11.70)/s)**2)))
for nme in ("gaia-bh-4041396","gaia-dr4-5805568321200905728"):
    print(nme,"K1 from astrometry (dark companion) = %.1f km/s"%K_of(ORBITS[nme]), "(parent 5805: 23.4)" if "5805" in nme else "")
