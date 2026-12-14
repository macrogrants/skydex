import os
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[v] = '1'
import warnings; warnings.filterwarnings('ignore')
import sys, csv
sys.path.insert(0, 'code')
from s3util import ls, get
import asdf

ORIGINAL = [("r0108701001001001001_0001", "A"), ("r0108701001001001001_0002", "A"),
            ("r0108702029001001012_0001", "B"), ("r0108702029001001012_0002", "B")]

def stride_picks(exp_ids, denom):
    n = len(exp_ids)
    idx = sorted(set(int((i + 0.5) * n / denom) for i in range(denom)))
    return [exp_ids[i] for i in idx]

def load1():
    try: return float(open("/proc/loadavg").read().split()[0])
    except Exception:
        import subprocess
        return float(subprocess.check_output(["sysctl", "-n", "vm.loadavg"]).decode().split()[1])

def main():
    denom = int(sys.argv[1]) if len(sys.argv) > 1 else 32
    L = load1()
    if L >= 48: print("GATE load>=48", L, flush=True); sys.exit(4)
    if L >= 40: print("GATE load>=40", L, "exit3", flush=True); sys.exit(3)
    _, keys = ls("roman/public/1087/L2/")
    cal = [k for k, _, _ in keys if k.endswith("_cal.asdf")]
    exp_ids = sorted(set(k.split('/')[-1].split('_wfi')[0] for k in cal))
    print("1087 L2 cal files", len(cal), "exposures", len(exp_ids), flush=True)
    picks = stride_picks(exp_ids, denom)
    orig = [e for e, _ in ORIGINAL]
    selected = sorted(set(picks) | set(orig))
    orig_epoch = dict(ORIGINAL)
    os.makedirs("work/muse_rtnkep", exist_ok=True)
    rows = []
    for exp in selected:
        dest = f"work/muse_rtnkep/cal/{exp}_wcs.asdf"
        os.makedirs("work/muse_rtnkep/cal", exist_ok=True)
        get(f"roman/public/1087/L2/{exp}_wfi01_f146_wcs.asdf", dest)
        with asdf.open(dest) as af:
            m = af["roman"]["meta"]
            r = dict(exp=exp, start=str(m["exposure"]["start_time"]),
                     exptime=float(m["exposure"]["effective_exposure_time"]),
                     filt=str(m["instrument"]["optical_element"]),
                     is_stride=int(exp in picks), is_original=int(exp in orig),
                     orig_epoch=orig_epoch.get(exp, ""))
        rows.append(r); print("SEL", r, flush=True)
        os.remove(dest)
    rows.sort(key=lambda r: r["start"])
    keep = [r for r in rows if r["filt"] == "F146" and abs(r["exptime"] - 28.46223) < 1e-4]
    dropped = [r for r in rows if r not in keep]
    with open("work/muse_rtnkep/selected_exposures.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]) + ["keep"])
        w.writeheader()
        for r in rows:
            r2 = dict(r); r2["keep"] = int(r in keep); w.writerow(r2)
    with open("work/muse_rtnkep/inventory.txt", "w") as f:
        f.write(f"1087 L2 cal files {len(cal)} exposures {len(exp_ids)} denom {denom}\n")
        f.write(f"stride picks {len(picks)} originals {len(orig)} selected {len(selected)} keep {len(keep)} dropped {len(dropped)}\n")
        for r in rows: f.write(str(r) + "\n")
    print("n_selected", len(selected), "n_keep", len(keep), "n_dropped", len(dropped), flush=True)

if __name__ == "__main__":
    main()
