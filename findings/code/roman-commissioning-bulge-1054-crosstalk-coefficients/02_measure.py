"""muse_bulgecrosstalk 02_measure: victim/control measurement on the frozen sample.
L2 data+dq and L4 catalogue per detector-exposure are read in memory only
(calio range reads; catalogue via parallel ranged fetch). Nothing retained
except the measurement rows (one row per usable victim point) and frame log.
Resumable on (exp, det)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, io, time, traceback, csv as csvm
sys.path.insert(0, "code/muse_bulgecrosstalk")
import numpy as np, pandas as pd, requests, pyarrow.parquet as pq
import calio, l3io
from xtalk_lib import catalogue_arrays, measure_frame

BUCKET = "https://stpubdata.s3.amazonaws.com/"
_s = requests.Session()
_s.headers["User-Agent"] = "python-requests"
W = "work/muse_bulgecrosstalk"


def load_cat(exp, det, filt):
    fl = filt.lower()
    ckey = f"roman/public/1054/L4/{exp}_{det}_{fl}_cat.parquet"
    try:
        sz = int(_s.head(BUCKET + ckey, timeout=60).headers["Content-Length"])
        content = l3io._par(ckey, 0, sz - 1)
        return pq.read_table(io.BytesIO(content))
    except Exception:
        r = _s.get(BUCKET + ckey, timeout=300); r.raise_for_status()
        return pq.read_table(io.BytesIO(r.content))


def measure_one(exp, det, filt, date):
    fl = filt.lower()
    key = f"roman/public/1054/L2/{exp}_{det}_{fl}_cal.asdf"
    arr, meta = calio.read_cal(key, names=("data", "dq"), nchunk=4)
    img = arr["data"].astype(np.float64) * float(meta["njy_per_pix"])
    dq = arr["dq"]
    cat = load_cat(exp, det, filt)
    x, y, pf, tree, ok = catalogue_arrays(cat)
    meta2 = dict(exp=exp, det=det, filt=filt, date=date)
    rows, diag = measure_frame(img, dq, x, y, pf, tree, ok, meta2)
    diag.update(dict(exp=exp, det=det, filt=filt, date=date, status="OK",
                     njy_per_pix=float(meta["njy_per_pix"])))
    return rows, diag


def main():
    man = pd.read_csv(f"{W}/sample_detexp.csv", dtype={"exp": str})
    outp = f"{W}/measurements.csv"
    logp = f"{W}/frames_log.csv"
    done = set()
    if os.path.exists(logp) and os.path.getsize(logp) > 0:
        old = pd.read_csv(logp, dtype={"exp": str})
        done = set(zip(old.exp, old.det))
        print(f"resume: {len(done)} detector-exposures already logged", flush=True)
    fout = open(outp, "a", buffering=1, newline="")
    lout = open(logp, "a", buffering=1, newline="")
    w = l = None
    t0 = time.time()
    for i, r in enumerate(man.itertuples()):
        kk = (str(r.exp), str(r.det))
        if kk in done:
            continue
        try:
            rows, diag = measure_one(str(r.exp), str(r.det), str(r.filt), str(r.date))
            st = "OK"
        except Exception as e:
            traceback.print_exc()
            rows, diag, st = [], dict(exp=str(r.exp), det=str(r.det), filt=str(r.filt), date=str(r.date),
                                      status="ERROR", error=f"{type(e).__name__}: {str(e)[:180]}"), "ERROR"
        if rows:
            if w is None:
                hdr = os.path.exists(outp) and os.path.getsize(outp) > 0
                w = csvm.DictWriter(fout, fieldnames=list(rows[0].keys()), extrasaction="ignore")
                if not hdr:
                    w.writeheader()
            for row in rows:
                w.writerow({c: row.get(c, "") for c in w.fieldnames})
        if l is None:
            hdr = os.path.exists(logp) and os.path.getsize(logp) > 0
            cols = list(diag.keys())
            if hdr:
                cols = pd.read_csv(logp, nrows=0).columns.tolist()
            l = csvm.DictWriter(lout, fieldnames=cols, extrasaction="ignore")
            if not hdr:
                l.writeheader()
        l.writerow({c: diag.get(c, "") for c in l.fieldnames})
        print(f"[{i+1}/{len(man)}] {kk} {st} rows={len(rows)} {round(time.time()-t0)}s", flush=True)
    fout.close(); lout.close()
    print("DONE", round(time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
