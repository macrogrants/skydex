"""Fetch the per-exposure L4 catalogues of program 1054 that the earlier agent did not keep (F184, F062 outside
its field 0; optionally others), as compact npz with the same column names.  Raw parquet is deleted after use.
Usage: 01_fetch.py FILTER [NPROC=6]   (resumable)"""
import os, sys, time, warnings, numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import s3util, pyarrow.parquet as pq
warnings.simplefilter("ignore")
FILT = sys.argv[1]; NPROC = int(sys.argv[2]) if len(sys.argv) > 2 else 6
F32 = ["x_psf", "y_psf", "psf_flux", "psf_flux_err", "aper02_flux", "aper02_flux_err", "aper04_flux", "aper04_flux_err",
       "aper_bkg_flux", "sharpness", "roundness1", "nn_distance", "psf_gof"]
F64 = ["ra_psf", "dec_psf"]
I32 = ["warning_flags", "image_flags", "psf_flags"]


def one(job):
    exp, det = job
    stem = f"{exp}_{det}_{FILT.lower()}"
    if catpath(exp, det, FILT):
        return stem, 0, "skip"
    out = os.path.join(CAT, FILT.lower(), stem + ".npz")
    raw = os.path.join(TMP, stem + "_cat.parquet")
    try:
        s3util.get(f"roman/public/1054/L4/{stem}_cat.parquet", raw)
        t = pq.read_table(raw, columns=F32 + F64 + I32)
        md = t.schema.metadata
        d = {c: t[c].to_numpy().astype(np.float32) for c in F32}
        d.update({c: t[c].to_numpy().astype(np.float64) for c in F64})
        d.update({c: t[c].to_numpy().astype(np.int32) for c in I32})
        d["t_start"] = md[b"roman.meta.exposure.start_time"].decode()
        d["t_end"] = md[b"roman.meta.exposure.end_time"].decode()
        d["s_region"] = md.get(b"roman.meta.wcsinfo.s_region", b"").decode()
        os.makedirs(os.path.dirname(out), exist_ok=True)
        np.savez(out + ".tmp.npz", **d)
        os.replace(out + ".tmp.npz", out)
        os.remove(raw)
        return stem, t.num_rows, "ok"
    except Exception as e:
        for p in (raw, raw + ".part"):
            if os.path.exists(p):
                os.remove(p)
        return stem, -1, "ERR " + repr(e)[:200]


if __name__ == "__main__":
    ex = exposures(); ex = ex[ex.filt == FILT]
    jobs = [(e, d) for e in ex.exp for d in DETS]
    t0 = time.time(); n = 0; bad = 0
    with Pool(NPROC) as p:
        for stem, nr, st in p.imap_unordered(one, jobs, chunksize=4):
            n += 1
            if st.startswith("ERR"):
                bad += 1; print(stem, st, flush=True)
            if n % 200 == 0:
                print(f"{n}/{len(jobs)} done, {bad} errors, {time.time()-t0:.0f}s", flush=True)
    print(f"FINISHED {n} jobs, {bad} errors, {time.time()-t0:.0f}s", flush=True)
