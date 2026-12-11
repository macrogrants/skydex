
import os, sys, time, urllib.request, glob
import numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dipfinder as dfm

SECTOR = int(sys.argv[1]); CACHE = sys.argv[2]; CHUNK = 2000
out = f"{CACHE}/ffi{SECTOR}/chunks"; tmp = f"{CACHE}/ffi{SECTOR}/tmp"
os.makedirs(out, exist_ok=True); os.makedirs(tmp, exist_ok=True)

def url(tic):
    t = f"{int(tic):016d}"
    return (f"https://archive.stsci.edu/hlsps/tess-spoc/s{SECTOR:04d}/target/{t[0:4]}/{t[4:8]}/{t[8:12]}/{t[12:16]}/"
            f"hlsp_tess-spoc_tess_phot_{t}-s{SECTOR:04d}_tess_v1_lc.fits")

def get(tic):
    p = f"{tmp}/{int(tic)}.fits"
    for attempt in range(3):
        try:
            if not os.path.exists(p):
                data = urllib.request.urlopen(url(tic), timeout=60).read()
                open(p + ".part", "wb").write(data); os.replace(p + ".part", p)
            return p
        except Exception as e:
            err = repr(e)[:120]; time.sleep(2)
    return "ERR:" + err

def work(item):
    tic, p = item
    if p.startswith("ERR:"): return dict(tic=int(tic), error=p[4:])
    try:
        r = dfm.analyse(p); r["tic"] = int(tic); return r
    except Exception as e:
        return dict(tic=int(tic), error="analyse: " + repr(e)[:100])
    finally:
        try: os.remove(p)
        except OSError: pass

if __name__ == "__main__":
    tl = pd.read_csv(f"{CACHE}/ffi{SECTOR}/targets_s{SECTOR:04d}.csv")
    tics = tl.iloc[:, 0].astype(int).values
    nch = int(np.ceil(len(tics) / CHUNK)); t0 = time.time()
    with ThreadPoolExecutor(32) as tp, ProcessPoolExecutor(2) as pp:
        for i in range(nch):
            fn = f"{out}/chunk_{i:03d}.csv"
            if os.path.exists(fn): continue
            ids = tics[i*CHUNK:(i+1)*CHUNK]
            paths = list(tp.map(get, ids))
            rows = list(pp.map(work, zip(ids, paths), chunksize=20))
            pd.DataFrame(rows).to_csv(fn + ".part", index=False); os.replace(fn + ".part", fn)
            done = len(glob.glob(f"{out}/chunk_*.csv"))
            print(f"chunk {i+1}/{nch} done ({done} on disk), {(time.time()-t0)/60:.1f} min", flush=True)
    print("ALL DONE", flush=True)
