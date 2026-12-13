"""Observation tables (form of C1's <obj>_obs.csv) for SH-R1020 objects of field r141 without waiting for C1's ranging:
positions and magnitudes from the parent's detections.csv; exposure identified through the movers tracklet detections of the same
exposure and filter within 0.1 arcsec (D1); Roman's heliocentric state from that exposure's L2 wcs file (clib, as C1).
usage: D0b_sh_obs.py 054 055 ... -> work/satellite/D/SH-R1020-<id>_obs.csv; prints the difference from C1's table where one exists"""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, "code"); sys.path.insert(0, "code/satellite")
import numpy as np, pandas as pd, clib, s3util
from astropy.time import Time
D = pd.read_csv("skydex_repo/findings/code/roman-1020-kbo-candidates/detections.csv"); D["mjd_start"] = Time(list(D.exposure_start_utc), scale="utc").mjd
S = pd.concat([pd.read_csv("work/movers/search/1020_%s_r141_S5_survivor_dets.csv" % s) for s in ("1024", "1101")])
for i in sys.argv[1:]:
    o = "SH-R1020-" + i; rows = []
    for r in D[D.id == o].itertuples():
        c = S[(np.abs(S.mjd - r.mjd_start) < 0.01) & (S.filt.str.upper() == r.filter)]
        sep = np.hypot((c.ra_psf - r.ra_deg) * np.cos(np.radians(r.dec_deg)), c.dec_psf - r.dec_deg) * 3600
        if not len(c) or sep.min() >= 0.1: print(o, "detection without exposure match, skipped:", r.exposure_start_utc); continue
        exp = c.exp.values[np.argmin(sep)]; base = "%s_wfi%02d_%s_wcs.asdf" % (exp, r.detector, r.filter.lower()); f = "work/satellite/C/wcs/" + base
        if not os.path.exists(f): f = s3util.get("roman/public/1020/L2/" + base, f)
        m = clib.wcs_meta(f); R, V = clib.roman_helio(m, m["mid"])
        rows.append(dict(exp=exp, det=r.detector, filt=m["filt"], mjd=m["mid"], ra=r.ra_deg, dec=r.dec_deg, mag=r.kron_ab_mag, Rx=R[0], Ry=R[1], Rz=R[2], Vx=V[0], Vy=V[1], Vz=V[2]))
    t = pd.DataFrame(rows).sort_values("mjd"); t.to_csv("work/satellite/D/%s_obs.csv" % o, index=False); msg = "%s: %d positions" % (o, len(t))
    cf = "work/satellite/C/%s_obs.csv" % o
    if os.path.exists(cf):
        c1 = pd.read_csv(cf).sort_values("mjd"); msg += "; against C1: max |dt| %.2e d, max |dR| %.2e au, max |dra| %.2e deg" % (np.abs(c1.mjd.values - t.mjd.values).max(), np.abs(c1[["Rx", "Ry", "Rz"]].values - t[["Rx", "Ry", "Rz"]].values).max(), np.abs(c1.ra.values - t.ra.values).max())
    print(msg)
