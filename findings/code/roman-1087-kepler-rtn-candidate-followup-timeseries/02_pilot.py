import os
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[v] = '1'
import warnings; warnings.filterwarnings('ignore')
import sys, json, time
import numpy as np, pandas as pd, asdf
sys.path.insert(0, 'code'); sys.path.insert(0, 'code/muse_rtnkep')
import stamplib

def load1():
    try: return float(open("/proc/loadavg").read().split()[0])
    except Exception:
        import subprocess
        return float(subprocess.check_output(["sysctl", "-n", "vm.loadavg"]).decode().split()[1])

def main():
    L = load1()
    if L >= 48: print("GATE>=48", L, flush=True); sys.exit(4)
    if L >= 40: print("GATE>=40", L, "exit3", flush=True); sys.exit(3)
    sel = pd.read_csv("work/muse_rtnkep/selected_pixels.csv")
    exps = pd.read_csv("work/muse_rtnkep/selected_exposures.csv")
    exps = exps[exps.keep == 1].sort_values("start")
    exp = str(exps.iloc[0].exp); det = 1
    sub = sel[sel.det == det]
    ys = sub.y.values; xs = sub.x.values
    url = f"https://stpubdata.s3.amazonaws.com/roman/public/1087/L2/{exp}_wfi{det:02d}_f146_cal.asdf"
    # (a) slice reads: 3x3 stamps for this detector's tracked pixels
    t0 = time.time()
    try:
        with asdf.open(url) as af:
            r = af.tree["roman"]
            stamps = []
            for y, x in zip(ys, xs):
                stamps.append((np.asarray(r["data"][y-1:y+2, x-1:x+2]),
                               np.asarray(r["err"][y-1:y+2, x-1:x+2]),
                               np.asarray(r["dq"][y-1:y+2, x-1:x+2])))
        t_slice = time.time() - t0; slice_ok = True
    except Exception as e:
        print("slice path failed", type(e).__name__, str(e)[:200], flush=True)
        t_slice = float("nan"); slice_ok = False; stamps = None
    # (b) full fetch
    t0 = time.time()
    with asdf.open(url) as af:
        r = af.tree["roman"]
        sci = np.asarray(r["data"], dtype=np.float32)
        err = np.asarray(r["err"], dtype=np.float32)
        dq = np.asarray(r["dq"])
    t_full = time.time() - t0
    st = stamplib.stamp_extract(sci, err, dq, ys, xs)
    agree = None
    if slice_ok:
        # compare centre sig from stamps vs full-frame stamp sig
        sigs = []
        for (sd, se, sq), y, x in zip(stamps, ys, xs):
            neigh = np.array([sd[0,0], sd[0,1], sd[0,2], sd[1,0], sd[1,2], sd[2,0], sd[2,1], sd[2,2]], dtype=np.float64)
            sigs.append((float(sd[1,1]) - np.nanmedian(neigh)) / float(se[1,1]))
        sigs = np.array(sigs)
        both = np.isfinite(sigs) & np.isfinite(st["sig"])
        agree = float(np.nanmax(np.abs(sigs[both] - st["sig"][both]))) if both.any() else None
    n_detexp = len(exps) * 18
    proj_full_h = t_full * n_detexp / 3600.0
    proj_slice_h = (t_slice * n_detexp / 3600.0) if slice_ok else float("nan")
    mode = "slice" if (slice_ok and t_slice < t_full / 3.0) else "full"
    out = dict(exp=exp, det=det, n_tracked_det=len(sub), t_slice_s=t_slice,
               t_full_s=t_full, slice_ok=slice_ok, max_abs_sig_diff_slice_vs_full=agree,
               n_selected_exposures=len(exps), n_detexp=n_detexp,
               proj_full_h=proj_full_h, proj_slice_h=proj_slice_h, mode=mode)
    print(out, flush=True)
    with open("work/muse_rtnkep/pilot.json", "w") as f:
        json.dump(out, f, indent=2)
    print("PILOT DONE mode", mode, flush=True)

if __name__ == "__main__":
    main()
