import os
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1"); os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
"""Download program 1043 F062/F158 per-exposure L4 catalogues, keep compact columns,
delete raw after each file. 1 worker, sequential. Resume: skip existing compact files.
Load gate (brief): start only while 1-min load < 40; abort batch if >= 48."""
import sys, re, time, warnings
sys.path.insert(0, "code")
warnings.simplefilter("ignore")
import numpy as np, pandas as pd, requests
import pyarrow as pa, pyarrow.parquet as pq
from astropy.time import Time
from s3util import ls, B

OUT = "work/muse_1043deepvar/cache/catcompact"
TMP = "work/muse_1043deepvar/cache/rawtmp"
os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)
UA = {"User-Agent": "deepvar1043/1.0"}
COLS = ["ra_psf", "dec_psf", "x_psf", "y_psf", "psf_flux", "psf_flux_err",
        "aper02_flux", "aper02_flux_err", "sharpness", "is_extended",
        "image_flags", "psf_flags", "label", "nn_distance"]

def load1():
    try: return float(open("/proc/loadavg").read().split()[0])
    except Exception: return float(os.getloadavg()[0])

def gate(tag):
    L = load1()
    if L >= 48:
        print(f"LOAD {L:.1f} >=48 abort at {tag}", flush=True); sys.exit(3)
    while L >= 40:
        print(f"load {L:.1f} >=40 waiting ({tag})", flush=True); time.sleep(15); L = load1()
        if L >= 48: print(f"LOAD {L:.1f} >=48 abort", flush=True); sys.exit(3)
    return L

_, keys = ls("roman/public/1043/L4/")
pat = re.compile(r"roman/public/1043/L4/(r01043\d+_\d{4})_wfi(\d\d)_(f062|f158)_cat\.parquet$")
sel = []
for k, m, s in keys:
    mm = pat.match(k)
    if mm: sel.append((k, mm.group(1), int(mm.group(2)), mm.group(3)))
sel.sort()
print("files", len(sel), flush=True)
# group by (exp, filt)
groups = {}
for k, exp, det, filt in sel: groups.setdefault((exp, filt), []).append((k, det))
print("exposure-filters", len(groups), flush=True)

meta_rows = []
for gi, ((exp, filt), items) in enumerate(sorted(groups.items())):
    dest = f"{OUT}/{exp}_{filt}.parquet"
    edest = f"{OUT}/{exp}_{filt}.meta.json"
    if os.path.exists(dest) and os.path.exists(edest):
        continue
    if gi % 10 == 0: gate(f"group {gi}")
    tabs = []
    mjd_mid = None; t0s = None
    for k, det in sorted(items, key=lambda x: x[1]):
        b = os.path.basename(k); raw = os.path.join(TMP, b)
        for attempt in range(4):
            try:
                with requests.get(B + k, headers=UA, timeout=300, stream=True) as r:
                    r.raise_for_status()
                    with open(raw, "wb") as f:
                        for ch in r.iter_content(1 << 20): f.write(ch)
                break
            except Exception as e:
                if attempt == 3: raise
        t = pq.read_table(raw)
        md = t.schema.metadata
        if mjd_mid is None:
            t0 = Time(md[b"roman.meta.exposure.start_time"].decode()); t1 = Time(md[b"roman.meta.exposure.end_time"].decode())
            mjd_mid = 0.5 * (t0.mjd + t1.mjd); t0s = str(t0.isot)
        t = t.select(COLS)
        n = t.num_rows
        t = t.append_column("det", pa.array(np.full(n, det, np.int16)))
        tabs.append(t)
        os.remove(raw)
    tt = pa.concat_tables(tabs) if len(tabs) > 1 else tabs[0]
    pq.write_table(tt, dest + ".part", compression="zstd"); os.replace(dest + ".part", dest)
    import json
    json.dump(dict(exp=exp, filt=filt, mjd_mid=float(mjd_mid), start=t0s, ndet=len(items), nrows=int(tt.num_rows)), open(edest, "w"))
    if gi % 10 == 0: print(gi, exp, filt, tt.num_rows, flush=True)
print("done", len(groups))
