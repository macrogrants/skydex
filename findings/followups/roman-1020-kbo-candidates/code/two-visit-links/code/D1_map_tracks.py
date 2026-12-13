"""D1 (RULES_D_2026-12-12.txt): map the SH-R1020 ids of field r141 to the movers search's tracklet ids (read only).
-> work/satellite/D/D1_map.csv, D1_map.txt"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
import numpy as np, pandas as pd
from astropy.time import Time
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
D = pd.read_csv("skydex_repo/findings/code/roman-1020-kbo-candidates/detections.csv")
ids = ["SH-R1020-%03d" % i for i in (48, 49, 50, 51, 53, 54, 55, 56, 57, 58, 59, 60, 61)]
D = D[D.id.isin(ids)].copy(); D["mjd_start"] = Time(list(D.exposure_start_utc), scale="utc").mjd
S = pd.concat([pd.read_csv("work/movers/search/1020_%s_r141_S5_survivor_dets.csv" % s) for s in ("1024", "1101")])
rows = []; L = []
for i in ids:
    d = D[D.id == i]; hit = []
    for r in d.itertuples():
        c = S[(np.abs(S.mjd - r.mjd_start) < 0.01) & (S.filt.str.upper() == r.filter)]
        sep = np.hypot((c.ra_psf - r.ra_deg) * np.cos(np.radians(r.dec_deg)), c.dec_psf - r.dec_deg) * 3600
        hit.append(c.sid.values[np.argmin(sep)] if len(c) and sep.min() < 0.1 else None)
    h = pd.Series([x for x in hit if x]); best = h.value_counts().index[0] if len(h) else ""; nb = int((h == best).sum()) if len(h) else 0
    rows.append(dict(id=i, date=d.exposure_start_utc.min()[:10], n=len(d), sid=best, n_match=nb, frac=nb / len(d), holds=nb / len(d) >= 0.8, mag=d.kron_ab_mag.median()))
R = pd.DataFrame(rows); R.to_csv("work/satellite/D/D1_map.csv", index=False)
open("work/satellite/D/D1_map.txt", "w").write("D1 mapping of SH ids to movers tracklets (same exposure and filter, within 0.1 arcsec; holds if >= 80%% of detections)\n" + R.to_string(index=False) + "\n")
print(R.to_string(index=False))
