# Run the search (and injections) over every downloaded cutout. 9 worker processes, resumable.
import os, sys, glob, json, time, traceback, zlib
import numpy as np, pandas as pd
from multiprocessing import Pool
sys.path.insert(0, "/root/kilonova")
import knpipe as K

ROOT = "/root/kilonova"
T = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else f"{ROOT}/targets.csv")
OUT = sys.argv[2] if len(sys.argv) > 2 else f"{ROOT}/results"
NINJ = 1  # random draws per magnitude per cutout
MAGS = (-14.0, -15.0, -16.0)
os.makedirs(OUT, exist_ok=True)
CUT = sys.argv[3] if len(sys.argv) > 3 else f"{ROOT}/cut"
LOG = f"{ROOT}/run_v2.log"


def log(*a):
    with open(LOG, "a") as fh:
        fh.write(time.strftime("%Y-%m-%d %H:%M:%S ") + " ".join(map(str, a)) + "\n")


def clean(d):
    return {k: (v.item() if hasattr(v, "item") else v) for k, v in d.items() if not k.startswith("_")}


def work(args):
    path, row = args
    key = os.path.basename(path).replace(".fits", "")
    of = f"{OUT}/{row['name'].replace(' ', '_')}__{key}.json"
    if os.path.exists(of):
        return of
    try:
        data = K.load(path)
        s, tr = K.process(path, row["ra"], row["dec"], row["dist_mpc"], data=data)
        s.update(name=row["name"], ra=row["ra"], dec=row["dec"], dist_mpc=row["dist_mpc"], mstar=row["mstar_1e10"])
        for x in tr:
            x.update(name=row["name"], ra=row["ra"], dec=row["dec"], dist_mpc=row["dist_mpc"], path=path)
        inj = []
        if s.get("status") == "ok":
            rng = np.random.default_rng(zlib.crc32((key + '_v2').encode()))
            t = data[0]
            for M in MAGS:
                for k in range(NINJ):
                    # inject inside the data span, peak not within 1 d of the ends
                    t0 = rng.uniform(t[0] + 0.5, t[-1] - 3.0)
                    r = rng.uniform(0.5, 3.5); ph = rng.uniform(0, 2 * np.pi)
                    ij = dict(t0=float(t0), dx=float(r * np.cos(ph)), dy=float(r * np.sin(ph)), M=M)
                    si, _ = K.process(path, row["ra"], row["dec"], row["dist_mpc"], inject=ij, data=data)
                    d = {k2: si.get(k2) for k2 in si if (k2.startswith("inj_") or k2.startswith("lim5_")) and k2 != "inj_hit"}
                    d["inj_hit"] = si.get("inj_hit")
                    d.update(ij, offset_px=float(r), name=row["name"], dist_mpc=row["dist_mpc"],
                             sector=s["sector"], cad_min=s["cad_min"])
                    inj.append(d)
        json.dump(dict(summary=clean(s), triggers=[clean(x) for x in tr], injections=inj), open(of, "w"), default=float)
    except Exception as e:
        log("ERROR", path, repr(e), traceback.format_exc()[-400:])
    return of


if __name__ == "__main__":
    jobs = []
    for r in T.to_dict("records"):
        for p in sorted(glob.glob(f"{CUT}/{r['name'].replace(' ', '_')}/*.fits")):
            jobs.append((p, r))
    log("START", len(jobs), "cutouts")
    t0 = time.time()
    with Pool(9) as pool:
        for i, _ in enumerate(pool.imap_unordered(work, jobs, chunksize=2)):
            if i % 50 == 0:
                log(f"PROGRESS {i+1}/{len(jobs)} in {time.time()-t0:.0f}s")
    log("DONE", len(jobs), f"{time.time()-t0:.0f}s")
