import os
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[v] = '1'
import warnings; warnings.filterwarnings('ignore')
import sys, json, time
import numpy as np, pandas as pd, asdf
sys.path.insert(0, 'code'); sys.path.insert(0, 'code/muse_rtnkep')
from s3util import get
import stamplib

def load1():
    try: return float(open("/proc/loadavg").read().split()[0])
    except Exception:
        import subprocess
        return float(subprocess.check_output(["sysctl", "-n", "vm.loadavg"]).decode().split()[1])

def fetch_full(exp, d):
    url = f"https://stpubdata.s3.amazonaws.com/roman/public/1087/L2/{exp}_wfi{d:02d}_f146_cal.asdf"
    try:
        with asdf.open(url) as af:
            r = af.tree["roman"]
            return (np.asarray(r["data"], dtype=np.float32),
                    np.asarray(r["err"], dtype=np.float32),
                    np.asarray(r["dq"]), "remote")
    except Exception as e:
        print("remote failed", exp, d, type(e).__name__, "fallback", flush=True)
        dest = "work/muse_rtnkep/cal/tmp.asdf"
        os.makedirs("work/muse_rtnkep/cal", exist_ok=True)
        if os.path.exists(dest): os.remove(dest)
        get(f"roman/public/1087/L2/{exp}_wfi{d:02d}_f146_cal.asdf", dest)
        with asdf.open(dest, memmap=True) as af:
            r = af.tree["roman"]
            out = (np.asarray(r["data"], dtype=np.float32).copy(),
                   np.asarray(r["err"], dtype=np.float32).copy(),
                   np.asarray(r["dq"]).copy(), "full")
        os.remove(dest); return out

def fetch_stamps_slice(exp, d, ys, xs):
    url = f"https://stpubdata.s3.amazonaws.com/roman/public/1087/L2/{exp}_wfi{d:02d}_f146_cal.asdf"
    n = len(ys)
    centre = np.full(n, np.nan); ec = np.full(n, np.nan)
    dq64 = np.zeros(n, np.uint64)
    neigh = np.full((8, n), np.nan)
    offs = stamplib.OFFS
    with asdf.open(url) as af:
        r = af.tree["roman"]
        for i, (y, x) in enumerate(zip(ys, xs)):
            sd = np.asarray(r["data"][y-1:y+2, x-1:x+2], dtype=np.float64)
            se = np.asarray(r["err"][y-1:y+2, x-1:x+2], dtype=np.float64)
            sq = np.asarray(r["dq"][y-1:y+2, x-1:x+2])
            centre[i] = sd[1, 1]; ec[i] = se[1, 1]; dq64[i] = np.uint64(sq[1, 1])
            for k, (dy, dx) in enumerate(offs):
                neigh[k, i] = sd[dy+1, dx+1]
    return stamplib.stamp_from_neigh(centre, ec, dq64, neigh, ys, xs, (4088, 4088))

def main():
    pilot = json.load(open("work/muse_rtnkep/pilot.json"))
    mode = pilot.get("mode", "full")
    sel = pd.read_csv("work/muse_rtnkep/selected_pixels.csv")
    exps = pd.read_csv("work/muse_rtnkep/selected_exposures.csv")
    exps = exps[exps.keep == 1].sort_values("start").reset_index(drop=True)
    exps["exp_index"] = range(len(exps))
    os.makedirs("work/muse_rtnkep/chunks", exist_ok=True)
    os.makedirs("work/muse_rtnkep/cal", exist_ok=True)
    todo = []
    for r in exps.itertuples():
        for d in range(1, 19):
            todo.append((str(r.exp), int(r.exp_index), d, str(r.start)))
    for (exp, ei, d, start) in todo:
        out = f"work/muse_rtnkep/chunks/e{ei:03d}_wfi{d:02d}.npz"
        if os.path.exists(out):
            print("skip", out, flush=True); continue
        L = load1()
        if L >= 48: print("GATE>=48 never-start", L, flush=True); sys.exit(4)
        if L >= 40: print("GATE>=40 wait", L, "exit3 resume", flush=True); sys.exit(3)
        sub = sel[sel.det == d].sort_values("pixel_id")
        ys = sub.y.values.astype(int); xs = sub.x.values.astype(int)
        pids = sub.pixel_id.values.astype(np.int32)
        t0 = time.time()
        fetchmode = mode
        try:
            if mode == "slice":
                st = fetch_stamps_slice(exp, d, ys, xs)
            else:
                sci, err, dq, fetchmode = fetch_full(exp, d)
                st = stamplib.stamp_extract(sci, err, dq, ys, xs)
                del sci, err, dq
        except Exception as e:
            print("slice failed, falling back full", exp, d, type(e).__name__, str(e)[:160], flush=True)
            sci, err, dq, fetchmode = fetch_full(exp, d)
            st = stamplib.stamp_extract(sci, err, dq, ys, xs)
            del sci, err, dq
        np.savez_compressed(out, exp=exp, exp_index=ei, start=start, det=d,
                            pixel_id=pids, y=ys.astype(np.int32), x=xs.astype(np.int32),
                            sig=st["sig"], exc=st["exc"], sci_c=st["sci_c"],
                            err_c=st["err_c"], valid=st["valid"], localmax=st["localmax"],
                            seed=st["seed"], nfin=st["nfin"], hot=st["hot"],
                            warm=st["warm"], dnu=st["dnu"], mode=str(fetchmode),
                            sec=time.time()-t0)
        print(f"done {out} ntrack={len(sub)} seed={int(st['seed'].sum())} "
              f"valid={int(st['valid'].sum())} {time.time()-t0:.0f}s load={load1():.1f}", flush=True)
    print("CENSUS COMPLETE", flush=True)

if __name__ == "__main__":
    main()
