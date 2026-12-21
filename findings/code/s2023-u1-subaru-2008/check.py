"""Recalculate precovery diagnostics from archived inputs with the Python standard library."""
import csv
import json
from math import hypot, sqrt
from pathlib import Path
from collections import Counter

root=Path(__file__).resolve().parent
def read(n):
    return json.loads((root/n).read_text(encoding="utf-8"))

def mahalanobis(residual,covariance):
    v=list(residual)
    a=[row[:] for row in covariance]
    total=0.
    for i in range(len(v)):
        assert a[i][i]>0
        total+=v[i]**2/a[i][i]
        for j in range(i+1,len(v)):
            f=a[j][i]/a[i][i]
            v[j]-=f*v[i]
            for k in range(i+1,len(v)):
                a[j][k]-=f*a[i][k]
    return total

with (root/"frames.csv").open(encoding="utf-8",newline="") as f:
    frames=list(csv.DictReader(f))
assert len(frames)==len({r["exposure"] for r in frames})==196
assert Counter(int(r["night_mjd"]) for r in frames)=={54710:69,54711:68,54738:59}
data=read("orbit.json")
obs=data["observations"]
assert len(obs)==20 and all(o['kind']=='native_nightly' for o in obs[:3])
r=data["residuals_en_arcsec"]
t=[o["mjd"]for o in obs]
rad=[hypot(x,y) for x,y in r]
def rms(val):
    return sqrt(sum(x*x for x in val)/len(val))
cov=data["full_observation_covariance_EN_arcsec2"]
stat=mahalanobis([x for pair in r for x in pair],cov)
assert abs(stat-29.868954033)<1e-6
print("Subaru images by date",dict(Counter(row["night_mjd"] for row in frames)))
print("Arc in days, reference and extended",round(max(t)-min(t[3:]),3),round(max(t)-min(t),3))
print("3 archival, 17 reference and 20 combined radial RMS (arcsec)",*[round(x,6) for x in (rms(rad[:3]),rms(rad[3:]),rms(rad))])
print("Full covariance chi-square %.6f for %d dof"%(stat,2*len(obs)-6))
test=read("september2.json")
sep=hypot(*test["residual_prediction_minus_observation_EN_arcsec"][0])
chi=mahalanobis(test["conditional_innovation_EN_arcsec"],test["conditional_predictive_covariance_EN_arcsec2"])
assert abs(chi-1.635821267)<1e-6
print("September 2 withheld offset %.5f arcsec, conditional chi-square %.6f"%(sep,chi))
fo=read("findorb.json")
assert fo["used"]==fo["count"]==20 and not fo["excluded"]
print("Seeded Find_Orb replay (row errors only)",fo["used"],"used, chi-square",round(fo["chi2"],6))
