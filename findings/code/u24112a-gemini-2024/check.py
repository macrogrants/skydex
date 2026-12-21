"""Verify both ten-position fits, shutter assignments and independent table arithmetic."""
import csv
import json
import math
from pathlib import Path

root = Path(__file__).resolve().parent

def rows(name):
    with (root / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

p = rows("measurements.csv")
frames = rows("frames.csv")
fits = json.loads((root / "fits.json").read_text(encoding="utf-8"))
assert [a["station"] for a in p] == ["T09"]*4 + ["T15"]*6
assert len(frames) == len(set(a["exposure"] for a in frames)) == 31
for a in p[4:]:
    group = [float(f["mid_mjd_utc"]) for f in frames if f["row"] == a["row"]]
    assert len(group) == int(a["exposures"])
    assert abs(sum(group)/len(group) - float(a["mjd_utc"])) < 1.e-6
print("Arc (days)", *[round(float(a["mjd_utc"]) - float(p[0]["mjd_utc"]), 6) for a in (p[3],p[-1])])

# Compute the joint statistic by forward substitution using a Cholesky factor.
c = fits["covariance_en_arcsec2"]
L = [[0.0]*20 for _ in range(20)]
for i in range(20):
    for j in range(i+1):
        assert abs(c[i][j] - c[j][i]) < 1e-10
        z = c[i][j] - sum(L[i][k]*L[j][k] for k in range(j))
        L[i][j] = math.sqrt(z) if i == j else z / L[j][j]
for model in fits["solutions"]:
    r = [v for pair in model["residuals_en_as"] for v in pair]
    assert len(r) == 20
    rms = math.sqrt(sum(x*x for x in r)/10)
    z = []
    for i in range(20):
        z.append((r[i]-sum(L[i][j]*z[j] for j in range(i)))/L[i][i])
    chi = sum(x*x for x in z)
    print(model["classification"], "RMS arcsec", round(rms,6), "chi squared", round(chi,5))
    assert abs(rms-model["radial_rms_as"]) < 1e-6 and abs(chi-model["chi2"]) < .001

for rec in rows("motion.csv"):
    day = int(float(rec["mjd_utc"]))
    lines = [a for a in rows("maps.csv") if int(a["mjd_day"]) == day]
    assert len(lines) == 47
    value = float(lines[23]["east_0"])
    fixed = (value-float(rec["local_median"]))/float(rec["local_scatter"])
    assert abs(fixed-float(rec["fixed_contrast"])) < 1.e-5
    print(day, "central contrast", round(fixed,3))
for a in rows("omissions.csv"):
    err = math.hypot(float(a["delta_E_arcsec"]),float(a["delta_N_arcsec"]))
    assert abs(err-float(a["radial_arcsec"])) < 1e-6
    print(a["omitted_mjd"],a["model"],"position offset (arcsec)",round(err,4))
