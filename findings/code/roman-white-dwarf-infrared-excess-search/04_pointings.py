"""Exact pointing of every imaging exposure: first 12 kB of the WFI01 (or lowest available detector) _wcs.asdf header via HTTP range request.
-> work/wd/pointings.csv (prog, visit, exp, filt, det, ra_ref, dec_ref, roll_ref, start, end, exptime, ma_table, s_region). Resumable."""
import sys; sys.path.insert(0, "code/wd")
from wdlib import *
import pandas as pd, re, csv, threading
from concurrent.futures import ThreadPoolExecutor
e = pd.read_parquet(W + "/exposures.parquet"); first = e.sort_values("det").groupby("exp").first().reset_index()
out = W + "/pointings.csv"; done = set()
if os.path.exists(out): done = set(pd.read_csv(out).exp)
todo = first[~first.exp.isin(done)]; print("exposures", len(first), "todo", len(todo), flush=True)
tls = threading.local(); lock = threading.Lock()
def sess():
    if not hasattr(tls, "s"): tls.s = requests.Session(); tls.s.headers["User-Agent"] = "python-requests"
    return tls.s
def num(k, t):
    m = re.search(k + r":\s*([-+0-9.eE]+)", t); return float(m.group(1)) if m else np.nan
def one(r):
    key = "roman/public/%d/L2/%s_wfi%02d_%s_wcs.asdf" % (r.prog, r.exp, r.det, r.filt)
    for a in range(5):
        try:
            x = sess().get(BUCKET + key, headers={"Range": "bytes=0-11999"}, timeout=60)
            if x.status_code not in (200, 206): raise IOError(x.status_code)
            t = x.content.decode("latin1"); break
        except Exception as ex:
            if a == 4: return (r.prog, r.visit, r.exp, r.filt, r.det) + ("FAILED",) * 8
    sr = re.search(r"s_region:\s*(POLYGON ICRS[-+0-9.\s]+?),", t); st = re.search(r"start_time: \S+ (\S+)", t); en = re.search(r"end_time: \S+ (\S+)", t); ma = re.search(r"ma_table_name: (\S+)", t)
    return (r.prog, r.visit, r.exp, r.filt, r.det, num("ra_ref", t), num("dec_ref", t), num("roll_ref", t), st.group(1) if st else "", en.group(1) if en else "", num("effective_exposure_time", t), ma.group(1) if ma else "",
            " ".join(sr.group(1).split()) if sr else "")
new = not os.path.exists(out)
with open(out, "a", newline="") as fh, ThreadPoolExecutor(3) as ex:
    w = csv.writer(fh)
    if new: w.writerow(["prog", "visit", "exp", "filt", "det", "ra_ref", "dec_ref", "roll_ref", "start", "end", "exptime", "ma_table", "s_region"])
    for i, row in enumerate(ex.map(one, list(todo.itertuples()))):
        w.writerow(row)
        if i % 1000 == 0: print(i, row[:8], flush=True); fh.flush()
p = pd.read_csv(out); print("rows", len(p), "failed", (p.ra_ref.astype(str) == "FAILED").sum(), "missing ra", p.ra_ref.isna().sum())
