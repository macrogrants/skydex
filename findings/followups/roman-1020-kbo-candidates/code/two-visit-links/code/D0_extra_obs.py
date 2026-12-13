"""D-1: observation tables (same form as C1's <obj>_obs.csv) for unpublished movers tracklets of field r141, read only from
work/movers/search/*_survivor_dets.csv; Roman's heliocentric state from each exposure's public L2 wcs file (clib, as C1).
usage: D0_extra_obs.py 1020_1024_r141_S5_004 1020_1024_r141_S5_020 -> work/satellite/D/<sid>_obs.csv"""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, "code"); sys.path.insert(0, "code/satellite")
import numpy as np, pandas as pd, clib, s3util
AB = lambda f: 31.4 - 2.5 * np.log10(f)
for sid in sys.argv[1:]:
    st = sid.rsplit("_S5", 1)[0]; d = pd.read_csv("work/movers/search/%s_S5_survivor_dets.csv" % st); d = d[d.sid == sid]; rows = []
    for r in d.itertuples():
        base = "%s_wfi%02d_%s_wcs.asdf" % (r.exp, int(r.det), r.filt.lower()); f = "work/satellite/C/wcs/" + base
        if not os.path.exists(f): f = s3util.get("roman/public/1020/L2/" + base, f)
        m = clib.wcs_meta(f); R, V = clib.roman_helio(m, m["mid"])
        rows.append(dict(exp=r.exp, det=int(r.det), filt=m["filt"], mjd=m["mid"], ra=r.ra_psf, dec=r.dec_psf, mag=AB(r.psf_flux) if r.psf_flux > 0 else np.nan, Rx=R[0], Ry=R[1], Rz=R[2], Vx=V[0], Vy=V[1], Vz=V[2]))
    o = pd.DataFrame(rows).sort_values("mjd"); o.to_csv("work/satellite/D/%s_obs.csv" % sid, index=False); print(sid, len(o), "positions, median AB %.2f" % o.mag.median())
