"""Measure trace geometry from bright stars for each grism exposure in a list.
Each exposure file: spec/geom/<exposure>.csv  (one row per star)
Usage: 03_measure.py <frame-list.txt> <out-dir=./spec> [--nthr 4]"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, time, glob, threading, numpy as np, pandas as pd
sys.path.insert(0, "."); import speclib as L
import tracegeom as TG
frames = [l.strip() for l in open(sys.argv[1]) if l.strip()]
WD = "./spec"
os.makedirs(WD + "/geom", exist_ok=True)
M = pd.read_parquet("./imaging_sources.parquet")
def load(): return float(open("/proc/loadavg").read().split()[0])
print(len(frames), "frames to measure, load %.2f" % load(), flush=True)
t_start = time.time()
for exp in frames:
    outf = WD + "/geom/%s.csv" % exp
    if os.path.exists(outf): continue
    try:
        t0 = time.time()
        L.fetch_frame(exp)
        d, meta = L.load_frame(exp)
        w = L.wcs_of(exp)
        xs, ys = w.invert(M.ra.values, M.dec.values)
        Mmm = M.assign(x0=xs, y0=ys)
        # bright compact stars on this detector, within reach of the trace
        sel = Mmm[(Mmm.sharpness > 0.8) & (Mmm.kron_abmag < 21.0) & (~Mmm.is_extended) &
                  (Mmm.x0 > 100) & (Mmm.x0 < 3988) & (Mmm.y0 > 700) & (Mmm.y0 < 3400)]
        sel = sel.sort_values("kron_abmag").head(15)
        rows = []
        for r in sel.itertuples():
            mags = dict(m_f158=float(r.kron_abmag))
            try:
                m = TG.measure(d - L.background(d), r.x0, r.y0, mags, "GRISM", int(exp.split("_wfi")[1][:2]), **TG.GEO["GRISM"])
            except Exception as e:
                continue
            if m:
                m.update(label=r.label, ra=r.ra, dec=r.dec, x0=r.x0, y0=r.y0, mag=r.kron_abmag, exposure=exp,
                         det=int(exp.split("_wfi")[1][:2]), exptime=meta["exptime"])
                rows.append(m)
        R = pd.DataFrame(rows)
        R.to_csv(outf + ".tmp.csv", index=False); os.replace(outf + ".tmp.csv", outf)
        print(exp, "stars", len(R), "%.0f s" % (time.time() - t0), flush=True)
    except Exception as e:
        print("FAILED", exp, repr(e)[:200], flush=True)
print("MEASURE DONE %.0f s" % (time.time() - t_start), flush=True)
