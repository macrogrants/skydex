"""Recheck derived tables in this directory with Python 3, offline.

For a fresh Gaia sampling check, export the following Gaia DR4 ADQL query
to a CSV and pass its path as the only argument (source_id is signed).
SELECT epoch FROM gaiadr4.sso_observation
WHERE source_id = -4280526996 ORDER BY epoch

Epoch is in Gaia days. The gap grouping is a cadence diagnostic.
These inputs do not include the along-scan residuals, full orbit fit
or bootstrap, so this script cannot reproduce those exploratory scores.
"""
import csv
import math
import statistics
import sys
from pathlib import Path

base = Path(__file__).resolve().parent

def read_table(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def group(t):
    visits = []
    for time in sorted(t):
        if not visits or time - visits[-1][-1] > 0.5:
            visits.append([])
        visits[-1].append(time)
    return visits

visits = read_table(base / "visits.csv")
print("Gaia rows / visits / span (days)",
      sum(int(r["count"]) for r in visits), len(visits),
      float(visits[-1]["end"]) - float(visits[0]["start"]))
if len(sys.argv) > 1:
    sets = group(float(r["epoch"]) for r in read_table(Path(sys.argv[1])))
    assert len(sets) == len(visits)
    for v, r in zip(sets, visits):
        assert len(v) == int(r["count"])
        assert abs(statistics.mean(v) - float(r["mean"])) < 1e-6
    print("Independent epoch grouping matches")

webb = read_table(base / "measurements.csv")
for year in ("2022", "2024"):
    band = [r for r in webb if "NT33" in r["object"] and r["year"] == year
            and float(r["um_min"]) == 3.4]
    assert len(band) == 5
    for r in band:
        print(year, r["level"], r["sep_mas"], r["PA_deg"])

# Spherical volume-equivalent diameter <= area-equivalent diameter.
# Circular-orbit test only. The 6000 and 510 km values are assumptions.
for period in (5.05134, 8.39731, 15.4083, 20.2035):
    minimum = 3*math.pi*(6000/255)**3 / (6.67430e-11*(86400*period)**2)
    print("Conditional minimum density", period, round(minimum/1000, 3), "g/cm^3")

axis = math.radians(154.1)
def miss(east, north, ratio):
    # Relative secondary vector -> primary about barycenter.
    x = 6.18 + east*ratio/(1+ratio)
    y = 5.86 + north*ratio/(1+ratio)
    along = x*math.sin(axis) + y*math.cos(axis)
    cross = x*math.cos(axis) - y*math.sin(axis)
    return math.hypot(along, max(0, abs(cross)-5.09))

models = read_table(base / "models.csv")
assert len(models) == 6
for row in models:
    e, n = float(row["east_mas"]), float(row["north_mas"])
    scores = [round(miss(e, n, q), 2) for q in (0.025, 0.05, 0.075, 0.12, 0.15)]
    print("P (d), strip misses (mas)", row["period_d"], scores)
