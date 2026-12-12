import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, time, numpy as np, pandas as pd
sys.path.insert(0, "."); import speclib as L
t0 = time.time()
exp = sys.argv[1]
L.fetch_frame(exp)
print("fetched+decoded in %.0f s" % (time.time()-t0), flush=True)
d, meta = L.load_frame(exp)
print("frame loaded", d.shape, "element", meta["element"], "exptime", meta["exptime"], "start", meta["start"], "quality", meta["quality"], flush=True)
w = L.wcs_of(exp)
M = pd.read_parquet("./imaging_sources.parquet")
xs, ys = w.invert(M.ra.values, M.dec.values)
M = M.assign(x0=xs, y0=ys)
S = M[(M.sharpness > 1.0) & (M.kron_abmag < 21.0) & (~M.is_extended) & (M.x0 > 70) & (M.x0 < 4018) & (M.y0 > 4) & (M.y0 < 4084)]
print("bright stars in frame:", len(S), flush=True)
sys.path.insert(0, "."); import tracegeom as TG
det = int(exp.split("_wfi")[1][:2])
rows = []
for r in S.itertuples():
    try:
        m = TG.measure(d - L.background(d), r.x0, r.y0, dict(m_f106=r.m_f106 if hasattr(r,'m_f106') else np.nan, m_f129=np.nan, m_f158=r.kron_abmag, m_f184=np.nan), "GRISM", det, **TG.GEO["GRISM"])
    except Exception as e:
        m = None
        print("FAILED", r.label, repr(e)[:120], flush=True)
    if m:
        m.update(label=r.label, ra=r.ra, dec=r.dec, x0=r.x0, y0=r.y0, m=r.kron_abmag)
        rows.append(m)
R = pd.DataFrame(rows)
print(R[['label','a','b','scat','t_ref','k','wrms','wedge','plateau','in_strip']].to_string(index=False))
