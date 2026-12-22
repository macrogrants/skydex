"""Recompute the rise from normalized Gaia measurements. Python 3 + NumPy.

For the target use the median on each AF strip outside ±0.05 cycles of
the parent eclipse phase. For each field star exclude the selected visit.
For AF2–8 image windows use row 4, untruncated ungated 12-sample strips.
Subtract six times the mean of the four outermost samples from the sum
of the central six. Both columns use the same target baseline on each
strip, preserving a linear calibration with a free intercept. Times run
from the target's AF1 exposure. Keep source and transit IDs as strings.
The estimator consumes the derived table, without reprocessing raw windows.
"""
import csv
from itertools import combinations
from pathlib import Path
import numpy as np

with Path(__file__).with_name("strips.csv").open() as f:
    rows = list(csv.DictReader(f))
ids = list(dict.fromkeys(r["source_id"] for r in rows))
assert len(ids) == 6 and ids[0] == "6078711198800209792"

def fit(x, y, kind):
    if kind == "least_squares":
        return np.polyfit(x, y, 1)
    a = np.median([(y[i]-y[j])/(x[i]-x[j]) for i,j in
                   combinations(range(len(x)), 2) if x[i] != x[j]])
    return a, np.median(y-a*x)

for mode in ("catalog", "windows"):
    samples = [[[float(row[k]) for k in ("seconds", "baseline", "observed")]
                for row in rows if row["source_id"] == s and row["extraction"] == mode]
               for s in ids]
    t,x,y = np.array(samples).transpose(2,0,1)
    def rate(i, values):
        return 3000*np.polyfit(t[i], values, 1)[0]
    print(mode, "raw target, points per 30 s", round(rate(0, y[0]/x[0]), 3))
    for method in ("least_squares","median_pairwise"):
        for i,drop in [(0,j) for j in range(6)] + [(j,j) for j in range(1,6)]:
            keep = [j for j in range(1,6) if j != drop]
            a,b = np.array([fit(u,v,method) for u,v in zip(x[keep].T,y[keep].T)]).T
            corrected = (y[i]-b)/a/x[i]
            print(mode, method, ids[i], "exclude", ids[drop] if drop else "none",
                  "points per 30 s", round(rate(i,corrected),3))
