"""Light at the wavelengths of hydrogen and helium against the colours next to them.
    python3 lines.py ../tables/J160650.2-521220_all_measurements.csv FIRST_MJD LAST_MJD"""
import sys
import numpy as np
import pandas as pd

LINES = {"He I 1.083": 1.0833, "Pa-beta 1.282": 1.2822, "Pa-alpha 1.876": 1.8756, "Br-gamma 2.166": 2.1661, "Br-beta 2.626": 2.6259,
         "Pf-gamma 3.741": 3.7406, "Br-alpha 4.052": 4.0523, "Pf-beta 4.654": 4.6538}
WIDTH = {1: 41, 2: 41, 3: 41, 4: 35, 5: 110, 6: 130}       # colour resolution of each detector
d = pd.read_csv(sys.argv[1])
d = d[(d.left_out == 0) & d.mjd.between(float(sys.argv[2]), float(sys.argv[3]))]
for name, w in LINES.items():
    r = d.assign(off=(d.wavelength_um - w) * d.detector.map(WIDTH) / w)
    on = r[abs(r.off) < .6]; near = r[(abs(r.off) > 1.6) & (abs(r.off) < 6)]
    if len(on) and len(near) >= 3:
        k = on.flux_mjy.max(); m = near.flux_mjy.median(); s = 1.48 * np.median(abs(near.flux_mjy - m))
        print(f"{name:15s} points {len(on)}  brightest {k:8.1f}  next to it {m:8.1f} +- {s:6.1f} ({len(near)} points)  ratio {k / m:5.1f}")
