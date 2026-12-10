"""Step 3: streamed search. One QLP sector-97 light curve per star is fetched into memory, searched on the flux
(real) and on the sign-flipped flux (control), and dropped. Nothing but results.jsonl and small .npz files for
detections is written. Stops if free disk falls below 1.5 GB. Usage: 03_search.py [nproc]"""
import sys, os, json, time, csv, shutil, numpy as np, requests
from multiprocessing import Pool
import lcm
SECTOR = int(os.environ.get("SECTOR", "97")); OUT = "results.jsonl"; LCDIR = "lcs"; MAXLC_MB = 200; MINFREE_GB = 1.5
_s = None
def work(row):
    global _s
    if _s is None: _s = requests.Session()
    res = dict(tic=row["ID"], Tmag=row["Tmag"])
    try:
        raw = lcm.fetch(_s, lcm.url(row["ID"], SECTOR))
        if raw is None: res["status"] = "nodata"; return res
        r = lcm.read_lc(raw); del raw
        if r is None: res["status"] = "nodata"; return res
        t, y = lcm.detrend(*r)
        if len(t) < 500: res["status"] = "short"; return res
        sig = float(lcm.rsig(y)); res.update(n=int(len(t)), sig=sig, span=float(t[-1] - t[0]))
        res["real"] = lcm.stats(t, y, sig); res["inv"] = lcm.stats(t, -y, sig); res["status"] = "ok"
        for k in ("real", "inv"):
            s = res[k]
            if s and s["sde"] >= 9 and s["snr"] >= 10 and s["nep3"] >= 2: res["_save"] = (t.astype("f8"), y.astype("f4")); break
    except Exception as e:
        res["status"] = "error"; res["err"] = repr(e)[:200]
    return res

def dir_mb(d): return sum(os.path.getsize(os.path.join(d, f)) for f in os.listdir(d)) / 2 ** 20

if __name__ == "__main__":
    nproc = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    os.makedirs(LCDIR, exist_ok=True)
    done = set()
    if os.path.exists(OUT):
        for l in open(OUT):
            try: done.add(json.loads(l)["tic"])
            except Exception: pass
    rows = {}
    for r in csv.DictReader(open("sample.csv")):
        if r["ID"] not in done and r["ID"] not in rows and r["Tmag"] not in ("", "None"): rows[r["ID"]] = r
    jobs = sorted(rows.values(), key=lambda r: float(r["Tmag"]))
    print(time.strftime("%F %T"), "start; todo", len(jobs), "done", len(done), flush=True)
    t0 = time.time(); n = 0; save = True
    with Pool(nproc, maxtasksperchild=500) as p, open(OUT, "a") as fh:
        for res in p.imap(work, jobs, chunksize=2):
            sv = res.pop("_save", None)
            if sv is not None and save: np.savez_compressed(f"{LCDIR}/{res['tic']}.npz", t=sv[0], y=sv[1])
            fh.write(json.dumps(res) + "\n"); n += 1
            if n % 100 == 0:
                fh.flush(); free = shutil.disk_usage(".").free / 2 ** 30; mb = dir_mb(LCDIR)
                if mb > MAXLC_MB: save = False
                print(time.strftime("%F %T"), n, "/", len(jobs), f"{n/(time.time()-t0):.2f} stars/s; Tmag {res['Tmag']}; free {free:.2f} GB; lcs {mb:.0f} MB", flush=True)
                if free < MINFREE_GB:
                    print("STOP: free disk below limit", flush=True); p.terminate(); break
    print(time.strftime("%F %T"), "pass finished", n, flush=True)
