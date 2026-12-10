"""Step 3: batch search. For every star in sample.csv (ordered by Gaia period) download up to NSEC QLP
sectors, detrend, and run the same search on the flux (real) and on the sign-flipped flux (control).
Appends one JSON line per star to results.jsonl; resumable. Usage: 03_search.py [nproc]"""
import sys, os, json, time, numpy as np, requests, csv, collections
from multiprocessing import Pool
from concurrent.futures import ThreadPoolExecutor
import lc
NSEC = 6
OUT = "results.jsonl"
SAVE_SNR = 7.0
os.makedirs("lcs", exist_ok=True)
_sess = None
def work(job):
    global _sess
    if _sess is None: _sess = requests.Session()
    row, uris = job
    tic = row["tic"]; res = dict(tic=tic, source_id=row["source_id"], Pg=float(row["period"]), type=row["nss_solution_type"])
    try:
        uris = sorted(uris)[:NSEC]
        with ThreadPoolExecutor(2) as ex:
            raws = list(ex.map(lambda u: lc.fetch(_sess, u), [u for s, u in uris]))
        T, Y, used = [], [], []
        for (s, u), raw in zip(uris, raws):
            if raw is None: continue
            r = lc.read_lc(raw)
            if r is None: continue
            t, y = lc.detrend(r[0], r[1])
            if len(t) < 100: continue
            T.append(t); Y.append(y); used.append(s)
        res["sectors"] = used
        if not T:
            res["status"] = "nodata"; return res
        t = np.concatenate(T); y = np.concatenate(Y); o = np.argsort(t); t, y = t[o], y[o]
        res["n"] = int(len(t))
        Perr = float(row["period_error"]) if row["period_error"] not in ("", "--") else np.nan
        res["real"] = lc.search_one(t, y, res["Pg"], Perr)
        res["inv"] = lc.search_one(t, -y, res["Pg"], Perr)
        res["status"] = "ok"
        m = max([res["real"][k]["snr"] for k in ("bls", "gaia") if res["real"][k]] + [0])
        if m >= SAVE_SNR:
            np.savez_compressed(f"lcs/{tic}.npz", t=t.astype("f8"), y=y.astype("f4"))
    except Exception as e:
        res["status"] = "error"; res["err"] = repr(e)[:200]
    return res

if __name__ == "__main__":
    nproc = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    while True:
        done = set()
        if os.path.exists(OUT):
            for l in open(OUT):
                try: done.add(json.loads(l)["tic"])
                except Exception: pass
        prod = collections.defaultdict(list)
        for r in csv.DictReader(open("products.csv")):
            if r["provenance"] == "QLP": prod[r["tic"]].append((int(r["sector"]), r["uri"]))
        listed = {r["tic"] for r in csv.DictReader(open("products_done.csv"))}   # product list fetched
        rows = [r for r in csv.DictReader(open("sample.csv")) if r["tic"] in listed and r["tic"] not in done]
        seen = set(); jobs = []
        for r in rows:
            if r["tic"] in seen: continue
            seen.add(r["tic"]); jobs.append((r, prod.get(r["tic"], [])))
        print(time.strftime("%F %T"), "start; todo", len(jobs), "done", len(done), flush=True)
        t0 = time.time(); n = 0
        with Pool(nproc) as p, open(OUT, "a") as fh:
            for res in p.imap(work, jobs, chunksize=4):
                fh.write(json.dumps(res) + "\n"); n += 1
                if n % 50 == 0:
                    fh.flush()
                    print(time.strftime("%F %T"), n, "/", len(jobs), f"{n/(time.time()-t0):.2f} stars/s; last Pg {res['Pg']:.3f}", flush=True)
        print(time.strftime("%F %T"), "pass finished", n, flush=True)
        if n == 0:
            if os.path.exists("STOP_WHEN_IDLE"): break
            time.sleep(300)     # wait for the feeder (02_products.py) to add targets
