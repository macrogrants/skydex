"""Offline Roman FACE check. Run with Python 3.10+ and no third-party packages."""
import csv
from datetime import datetime
import math
from pathlib import Path
from statistics import fmean, median, pstdev

with Path(__file__).with_name("rotation.csv").open() as f:
    rows = list(csv.DictReader(f))
keep = [r for r in rows if r["quality"] == "AQ_DOF_3" and int(r["stars"]) > 0]
assert len(rows) == 463 and len(keep) == 462
assert rows[0]["quality"] == "AQ_DEFAULT_BAD" and rows[0]["stars"] == "0"
assert rows[0]["timestamp"].startswith("1958-01-01")
t = [datetime.fromisoformat(r["timestamp"]) for r in keep]
dt = [(b-a).total_seconds() for a,b in zip(t,t[1:])]
assert min(dt) > 0
x = [math.degrees(float(r["epsilon_rad"]))*3600000 for r in keep]
assert all(map(math.isfinite,x))
m = len(x)//2
sd = [pstdev(v) for v in (x,x[:m],x[m:])]
mu = fmean(x)
ss = [(v-mu)**2 for v in x]
share = 100*sum(ss[:30])/sum(ss)
print("span, median step, first 30 span (s)", (t[-1]-t[0]).total_seconds(),
      median(dt), (t[29]-t[0]).total_seconds())
print("population SD in mas (all, early, late)", *sd)
print("SD ratio", sd[1]/sd[2])
print("first 30 share (%)",share)
print("SD excluding first 30 (mas)",pstdev(x[30:]))
print("SD excluding first 30 in first half (mas)",pstdev(x[30:m]))
print("median stars in first 30 and rest",*[median(int(r["stars"]) for r in v)
      for v in (keep[:30],keep[30:])])
assert [round(v,2) for v in sd] == [98.59,139.15,3.35]
assert round(share,2)==98.24
