"""Euclid Q1 MER catalogue (IRSA TAP, table euclid_q1_mer_catalogue) over the Roman cells of program 1062 (Euclid Deep Field South).
One cone query per family-L cell (radius 0.056 deg about the cell centre), at most 4 at a time, anonymous, generic client name.
Fluxes are microjansky.  output: work/highz/ext/euclid/<cell>.parquet and a log with the number of rows per cell.
Control: the first cell must return more than 500 rows, otherwise the script stops."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, io, time, datetime, requests, pandas as pd
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "code/highz"); import cellwcs
prog = sys.argv[1] if len(sys.argv) > 1 else "1062"
URL = "https://irsa.ipac.caltech.edu/TAP/sync"; O = "work/highz/ext/euclid"; os.makedirs(O, exist_ok=True)
bands = ["vis", "y", "j", "h", "g_ext_decam", "r_ext_decam", "i_ext_decam", "z_ext_decam"]
cols = ["object_id", "ra", "dec", "vis_det", "flux_vis_psf", "fluxerr_vis_psf", "flux_y_templfit", "fluxerr_y_templfit", "flux_j_templfit", "fluxerr_j_templfit",
        "flux_h_templfit", "fluxerr_h_templfit", "flux_detection_total", "fluxerr_detection_total", "flag_vis", "flag_y", "flag_j", "flag_h", "spurious_flag",
        "det_quality_flag", "point_like_prob", "mumax_minus_mag", "fwhm", "segmentation_area"]
for b in bands: cols += ["flux_%s_1fwhm_aper" % b, "fluxerr_%s_1fwhm_aper" % b, "flux_%s_2fwhm_aper" % b, "fluxerr_%s_2fwhm_aper" % b]
def one(a):
    cell, ra, dec = a; fn = "%s/%s.parquet" % (O, cell)
    if os.path.exists(fn): return cell, -1
    q = "SELECT %s FROM euclid_q1_mer_catalogue WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.6f,%.6f,0.056))=1" % (",".join(cols), ra, dec)
    for t in range(4):
        try:
            r = requests.post(URL, data=dict(QUERY=q, LANG="ADQL", FORMAT="csv"), headers={"User-Agent": "python-requests"}, timeout=300)
            if r.status_code == 200 and r.text.startswith("object_id"):
                d = pd.read_csv(io.StringIO(r.text)); d.to_parquet(fn + ".tmp", index=False); os.replace(fn + ".tmp", fn); return cell, len(d)
        except Exception as e: pass
        time.sleep(5 * (t + 1))
    return cell, -2
C = cellwcs.cells(prog); todo = [(c, r.ra_c, r.dec_c) for c, r in C.iterrows()]
c0, n0 = one(todo[0]); n0 = len(pd.read_parquet("%s/%s.parquet" % (O, c0))) if n0 == -1 else n0
print("control cell", c0, "rows", n0, flush=True); assert n0 > 500, "control failed"
with ThreadPoolExecutor(4) as ex: res = list(ex.map(one, todo[1:]))
fail = [c for c, n in res if n == -2]
with open(O + "/log_%s.txt" % prog, "a") as f: f.write("%s cells %d failed %d %s\n" % (datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), len(todo), len(fail), " ".join(fail)))
print("cells", len(todo), "failed", len(fail), flush=True)
