"""Check the sign of the projected loss using derived DECam positions.

The nominal alternative is 0.353 arcsec west and 2.298 arcsec north of
the propagated white dwarf. Project onto this axis from the midpoint,
positive toward the alternative. Compute (s*M_base - M_event) divided by
(s*F_base - F_event) with F the aperture sum, M its first spatial moment
and s the median event to baseline flux ratio of nearby comparison stars.

Radius and distances are in arcseconds. Tilted 0 uses a median sky, 1 a
clipped plane, in an annulus from 3.6 to 4.6 arcsec. Omit -1 uses all
eligible comparison stars, other values drop that reference. In the shift
test move the two mappings oppositely by 0.15 arcsec each in eight
directions. Rows share two exposures. These are sensitivity ranges.
The method estimates a projected location and cannot rule out a blend.
"""
import csv
from pathlib import Path

def read(name):
    with Path(__file__).with_name(name).open() as f:
        return list(csv.DictReader(f))

positions = read("positions.csv")
shifts = read("shifts.csv")
for event in ("y252764","z512600"):
    u = [float(r["location_arcsec"]) for r in positions if r["event"] == event]
    v = [r for r in shifts if r["event"] == event]
    print(event, len(u), "nominal range", min(u), max(u))
    print(event, sum(int(r["count"]) for r in v), "shifted range",
          min(float(r["min_distance"]) for r in v),
          max(float(r["max_distance"]) for r in v))
