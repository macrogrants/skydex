#!/usr/bin/env python3
"""Pilot (excluded from all rates, RULES.md): fetch pilot det-exp (first F062
exposure, wfi01), timing, and the catalogue-star sharpness control
(psf_flux>2e4 rows with sigB>=12 at rounded psf pos: sum3/sum5 pass fractions).
Calibration only."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import io
import json
import sys
import time
import warnings

warnings.filterwarnings("ignore")
import numpy as np
import pyarrow.parquet as pq
import requests

sys.path.insert(0, "code")
sys.path.insert(0, "code/muse_edfcosmic")
import detect_fast as dm  # noqa: E402
from fetchlib import fetch_detexp, gate_wait  # noqa: E402

WORK = "work/muse_edfcosmic"
info = json.load(open(f"{WORK}/l2_keys.json"))
exp = info["pilot"]; filt = "f062"; det = 1
gate_wait("pilot")
t0 = time.time()
sci, err, dq, exptime, mode = fetch_detexp(exp, det, filt)
print(f"fetch {mode} {time.time()-t0:.1f}s exptime={exptime} shape={sci.shape}", flush=True)
t1 = time.time(); both = dm.detect_both(sci, err, dq); tp = time.time() - t1
print(f"detect_both real_raw={len(both['real'])} inv_raw={len(both['inv'])} "
      f"seeds={len(both['seed_y'])} detect={tp:.1f}s (pilot counts enter no rate)", flush=True)
# catalogue-star control
key = f"roman/public/1062/L4/{exp}_wfi01_f062_cat.parquet"
sess = requests.Session()
r = sess.get("https://stpubdata.s3.amazonaws.com/" + key, timeout=180); r.raise_for_status()
df = pq.read_table(io.BytesIO(r.content)).to_pandas(); del r
print("cat rows", len(df), "cols ok", all(c in df.columns for c in ("psf_flux", "x_psf", "y_psf")), flush=True)
a = sci.astype(np.float32); e = err.astype(np.float32)
bg = dm.block_median(a, 128); af_arr = np.where(np.isfinite(a), a, bg).astype(np.float64); bg64 = bg.astype(np.float64)
ii = np.zeros((af_arr.shape[0] + 1, af_arr.shape[1] + 1)); ii[1:, 1:] = np.cumsum(np.cumsum(af_arr, axis=0), axis=1)


def box(k):
    rr = k // 2; h, w = af_arr.shape
    y0 = np.clip(np.arange(h) - rr, 0, h); y1 = np.clip(np.arange(h) + rr + 1, 0, h)
    x0 = np.clip(np.arange(w) - rr, 0, w); x1 = np.clip(np.arange(w) + rr + 1, 0, w)
    return ii[np.ix_(y1, x1)] - ii[np.ix_(y0, x1)] - ii[np.ix_(y1, x0)] + ii[np.ix_(y0, x0)]


excB = af_arr - bg64
with np.errstate(invalid="ignore", divide="ignore"):
    s3r = (box(3) - 9 * bg64) / excB; s5r = (box(5) - 25 * bg64) / excB; sigB = excB / e.astype(np.float64)
sel = df[df["psf_flux"] > 2e4]
vals = []
for _, row in sel.iterrows():
    x = int(round(float(row["x_psf"]))); y = int(round(float(row["y_psf"])))
    if 3 <= x < 4085 and 3 <= y < 4085 and np.isfinite(sigB[y, x]) and sigB[y, x] >= 12:
        vals.append((s3r[y, x], s5r[y, x]))
vals = np.array(vals) if vals else np.zeros((0, 2))
lines = [f"pilot {exp} wfi01 f062 exptime={exptime:.5f} fetch_mode={mode} detect_sec={tp:.1f} "
         f"real_raw={len(both['real'])} inv_raw={len(both['inv'])} seeds={len(both['seed_y'])} (excluded, no rate)",
         f"cat rows {len(df)} psf_flux>2e4 {len(sel)} sigB>=12 at rounded pos {len(vals)}"]
if len(vals):
    lines.append(f"sum3 median {np.median(vals[:,0]):.3f} 5pct {np.percentile(vals[:,0],5):.3f} "
                 f"frac<=1.90 {np.mean(vals[:,0]<=1.90):.4f} n<= {int((vals[:,0]<=1.90).sum())}")
    lines.append(f"sum5 median {np.median(vals[:,1]):.3f} frac<=2.40 {np.mean(vals[:,1]<=2.40):.4f} "
                 f"n<= {int((vals[:,1]<=2.40).sum())}")
with open(f"{WORK}/pilot.txt", "w") as fh:
    fh.write("\n".join(lines) + "\n")
print("\n".join(lines), flush=True)
print("PILOT_DONE", flush=True)
