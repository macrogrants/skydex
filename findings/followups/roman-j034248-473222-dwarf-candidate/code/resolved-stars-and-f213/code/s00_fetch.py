"""Fetch whole visit-coadd sky cells (data array) around a position, for the fluctuation and point-source tests.
usage: s00_fetch.py <label> <prog> <ra> <dec> <visit> [<visit> ...]
output: work/dwarfgal/sbf/<label>_<filt>_<visit>.npy (float32, MJy/sr) and .json (cell row for the WCS, pixel of the position)"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[v] = "1"
import sys, json, numpy as np
sys.path.insert(0, "code/dwarfgal"); import dwlib
lab, prog, ra, de = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]); C = dwlib.cells_new(prog); O = dwlib.W + "/sbf"
for visit in sys.argv[5:]:
    c = C[C.visit == visit].copy()
    if not len(c): print(visit, "no cells", flush=True); continue
    w0 = None; best = None
    for r in c.to_dict("records"):          # the cell in which the position is farthest from the edges
        x, y = dwlib.cellwcs(r).all_world2pix([[ra, de]], 0)[0]; m = min(x, y, 4999 - x, 4999 - y)
        if best is None or m > best[0]: best = (m, r, float(x), float(y))
    m, r, x, y = best; out = "%s/%s_%s_%s" % (O, lab, r["filt"], visit)
    if os.path.exists(out + ".npy"): print(out, "exists", flush=True); continue
    a = dwlib.read_coadd(r["key"])[0]["data"]; a = np.array(a, "f4").reshape(r["ny"], r["nx"]); np.save(out + ".npy", a)
    r = {k: (v.item() if hasattr(v, "item") else v) for k, v in r.items()}; json.dump(dict(row=r, x=x, y=y, edge=m), open(out + ".json", "w")); print(out, "cell", r["cell"], "position at pixel %.0f %.0f" % (x, y), "nmem", r["nmem"], flush=True)
