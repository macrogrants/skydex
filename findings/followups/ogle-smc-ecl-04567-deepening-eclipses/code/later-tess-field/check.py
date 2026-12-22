"""Check the fixed-phase losses and the local frequency comparison from derived tables.

Use good finite rows of 9 by 9 TESScut images, radius 1.5 pixels,
subtracting the median sky outside radius 3 pixels. Approximate HJD UTC
from spacecraft time plus the Earth-Sun projection. For fixed losses
fit harmonics 1–4 with integration correction and one line per HJD day,
clipping once at five robust standard deviations. Compare phases 0 and
0.5 to the mean at 0.25 and 0.75. Use equal weights for sectors.

For the separate frequency check, fit harmonics 2, 4 and 6 with free
phases and half-day linear trends, masking outliers before scanning.
The fourth harmonic is the magnitude of the mean complex coefficient
over three sectors. Trial frequency is 1/0.5708799 plus offset/(4*span),
with span 76.8772648 d. A unit offset separates the fourth harmonic by
one cycle over the span. These correlated trials do not yield a p-value.
"""
from pathlib import Path
from statistics import mean
import csv

def rows(name):
    with Path(__file__).with_name(name).open() as f:
        return list(csv.DictReader(f))

sectors = rows("sectors.csv")
print("N",sum(int(r["kept"]) for r in sectors))
for k in ("primary","secondary"):
    print(k,mean(float(r[k]) for r in sectors))
grid = rows("fourth.csv")
center, = [r for r in grid if float(r["offset"]) == 0]
separated = [r for r in grid if abs(float(r["offset"])) >= 1]
print("trials",len(grid),"separated",len(separated))
for k in ("target","far_sky","no_sky","minus3","plus3"):
    print(k,"at OGLE",center[k],"best separated",max(float(r[k]) for r in separated),
          "best anywhere",max(float(r[k]) for r in grid))
