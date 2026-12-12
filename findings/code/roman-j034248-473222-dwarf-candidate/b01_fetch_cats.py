"""Channel B step 1: fetch the L4 visit-coadd source catalogues (one per sky cell and filter) of the given visits, keep the
columns needed for star selection, keep only sources in each cell's unique core (pixels 100..4900; neighbouring cells overlap
by 200 pixels), and write one compact parquet per visit. usage: b01_fetch_cats.py <prog> <tag> <visit> [<visit> ...]"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[v] = "1"
import sys, io, numpy as np, pandas as pd, requests, pyarrow.parquet as pq, pyarrow as pa
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "code/dwarfgal"); import dwlib
KEEP = ["ra_centroid", "dec_centroid", "ra_psf", "dec_psf", "x_centroid", "y_centroid", "psf_flux", "psf_flux_err", "aper01_flux", "aper02_flux", "aper02_flux_err", "aper04_flux", "aper04_flux_err", "aper08_flux", "kron_flux", "kron_flux_err", "segment_flux",
        "sharpness", "roundness1", "is_extended", "fluxfrac_radius_50", "fwhm", "semimajor", "semiminor", "ellipticity", "segment_area", "kron_radius", "nn_distance", "det_significance", "warning_flags", "image_flags", "psf_flags", "psf_gof", "dust_ebv"]
prog, tag = sys.argv[1], sys.argv[2]; O = dwlib.W + "/" + tag + "/cat"; os.makedirs(O, exist_ok=True)
C = dwlib.cells(prog); S = requests.Session(); S.headers.update(dwlib.UA)
def get(k):
    for t in range(5):
        try:
            r = S.get(dwlib.B + k, timeout=180)
            if r.status_code == 200: return r.content
            if r.status_code == 404: return None
        except Exception: pass
    return None
for vis in sys.argv[3:]:
    out = O + "/v%s.parquet" % vis
    if os.path.exists(out): continue
    c = C[C.visit == vis]; keys = [k.replace("/L3/", "/L4/").replace("_coadd.asdf", "_cat.parquet") for k in c.key]; parts = []; nmiss = 0; exptime = {}
    with ThreadPoolExecutor(8) as ex: blobs = list(ex.map(get, keys))
    for (i, r), b in zip(c.iterrows(), blobs):
        if b is None: nmiss += 1; continue
        t = pq.read_table(io.BytesIO(b)); md = t.schema.metadata or {}
        d = t.select([k for k in KEEP if k in t.column_names]).to_pandas()
        core = (d.x_centroid >= 100) & (d.x_centroid < 4900) & (d.y_centroid >= 100) & (d.y_centroid < 4900)
        d = d[core].copy(); d["cell"] = r.cell; d["filt"] = r.filt; d["cell_exptime"] = float(md.get(b"roman.meta.coadd_info.exposure_time", b"nan")); parts.append(d)
    D = pd.concat(parts, ignore_index=True); D.to_parquet(out)
    print(vis, c.filt.iloc[0], "cells", len(c), "missing", nmiss, "rows", len(D), flush=True)
