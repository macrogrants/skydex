"""D10: sensitivity check of two of the four links (not part of the RULES_D decision). On 2026-12-12 the parent entry added the
2026-10-24 tracks of SH-R1020-051 (8 rows) and SH-R1020-060 (13 rows) to its detections.csv. They are the same detections as this
project's tracklets 1024_S5_020 and 1024_S5_004. This script replaces the movers PSF positions of those two tracks with the parent's
positions (same exposure, same Roman state) and writes obs tables for D3_jointfit.py.
usage: D10_parent_positions.py -> work/satellite/D/SH-R1020-051_1024p_obs.csv, SH-R1020-060_1024p_obs.csv; prints position differences"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import numpy as np, pandas as pd
from astropy.time import Time
D = pd.read_csv("skydex_repo/findings/code/roman-1020-kbo-candidates/detections.csv"); D = D[D.exposure_start_utc.str.startswith("2026-10-24")].copy()
X = pd.read_csv("data/index/exposures_1020.csv"); st = dict(zip(X.exp, Time(list(X.start), scale="utc").mjd))
for sid, trk in (("SH-R1020-051", "1020_1024_r141_S5_020"), ("SH-R1020-060", "1020_1024_r141_S5_004")):
    o = pd.read_csv("work/satellite/D/%s_obs.csv" % trk); p = D[D.id == sid].copy(); p["mjd0"] = Time(list(p.exposure_start_utc), scale="utc").mjd; d = []
    for i, r in o.iterrows():
        c = p[(np.abs(p.mjd0 - st[r.exp]) < 30 / 86400.0) & (p.detector == r.det)]
        if len(c) != 1: raise SystemExit("%s %s: %d parent rows" % (sid, r.exp, len(c)))
        c = c.iloc[0]; d.append((np.hypot((c.ra_deg - r.ra) * np.cos(np.radians(r.dec)), c.dec_deg - r.dec) * 3.6e6)); o.loc[i, "ra"] = c.ra_deg; o.loc[i, "dec"] = c.dec_deg; o.loc[i, "mag"] = c.kron_ab_mag
    o.to_csv("work/satellite/D/%s_1024p_obs.csv" % sid, index=False)
    print("%s: %d of %d parent rows used; parent minus movers position: median %.1f mas, max %.1f mas" % (sid, len(o), len(p), np.median(d), np.max(d)))
