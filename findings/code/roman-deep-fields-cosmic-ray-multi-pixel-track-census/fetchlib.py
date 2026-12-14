import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys
import time
import warnings

warnings.filterwarnings("ignore")

import numpy as np

sys.path.insert(0, "code")
from s3util import get  # noqa: E402

WORK = "work/muse_deepcosmictracks"


def load1():
    try:
        return float(open("/proc/loadavg").read().split()[0])
    except OSError:
        return float(os.getloadavg()[0])


def gate_wait(tag=""):
    while True:
        L = load1()
        os.makedirs(WORK, exist_ok=True)
        with open(f"{WORK}/load_log.txt", "a") as fh:
            fh.write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} gate {tag} load1={L:.2f}\n")
        if L < 40.0:
            return L
        print(f"[gate] load1={L:.2f} waiting (>=40)", flush=True)
        time.sleep(20)


def fetch_detexp(prog, exp, det, filt):
    """Fetch one L2 detector-exposure (range reads via asdf URL;
    full-file fallback parsed then deleted). filt lower-case."""
    import asdf

    key = f"roman/public/{prog}/L2/{exp}_wfi{det:02d}_{filt}_cal.asdf"
    url = "https://stpubdata.s3.amazonaws.com/" + key
    try:
        with asdf.open(url) as af:
            r = af.tree["roman"]
            sci = np.asarray(r["data"], dtype=np.float32)
            err = np.asarray(r["err"], dtype=np.float32)
            dq = np.asarray(r["dq"])
            exptime = float(r["meta"]["exposure"]["effective_exposure_time"])
        return sci, err, dq, exptime, "remote"
    except Exception as e:
        print("remote failed", key, type(e).__name__, str(e)[:200], "fallback full download", flush=True)
        dest = f"{WORK}/cal_tmp.asdf"
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        if os.path.exists(dest):
            os.remove(dest)
        get(key, dest)
        with asdf.open(dest, memmap=True) as af:
            r = af.tree["roman"]
            sci = np.asarray(r["data"], dtype=np.float32)
            err = np.asarray(r["err"], dtype=np.float32)
            dq = np.asarray(r["dq"])
            exptime = float(r["meta"]["exposure"]["effective_exposure_time"])
        os.remove(dest)
        return sci, err, dq, exptime, "full"


def fetch_cat(prog, exp, det, filt):
    """Fetch one L4 catalogue parquet (full download via s3util, deleted after read)."""
    import io
    import pyarrow.parquet as pq

    key = f"roman/public/{prog}/L4/{exp}_wfi{det:02d}_{filt}_cat.parquet"
    dest = f"{WORK}/cat_tmp.parquet"
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    if os.path.exists(dest):
        os.remove(dest)
    get(key, dest)
    t = pq.read_table(dest, columns=["psf_flux", "x_psf", "y_psf"])
    os.remove(dest)
    return t.column("psf_flux").to_numpy(), t.column("x_psf").to_numpy(), t.column("y_psf").to_numpy()
