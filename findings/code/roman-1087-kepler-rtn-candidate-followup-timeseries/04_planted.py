import os
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[v] = '1'
import warnings; warnings.filterwarnings('ignore')
import sys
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
                    np.asarray(r["dq"]).copy())
    except Exception:
        dest = "work/muse_rtnkep/cal/tmp_planted.asdf"
        os.makedirs("work/muse_rtnkep/cal", exist_ok=True)
        if os.path.exists(dest): os.remove(dest)
        get(f"roman/public/1087/L2/{exp}_wfi{d:02d}_f146_cal.asdf", dest)
        with asdf.open(dest, memmap=True) as af:
            r = af.tree["roman"]
            out = (np.asarray(r["data"], dtype=np.float32).copy(),
                   np.asarray(r["err"], dtype=np.float32).copy(),
                   np.asarray(r["dq"]).copy())
        os.remove(dest); return out

CELLS = ["flip_half", "flip_scatter", "static30", "static12", "null", "neg30"]
EXPECTED = dict(flip_half="two-state-flip", flip_scatter="two-state-flip",
                static30="persistent-high", null="never-seed", neg30="never-seed")

def main():
    L = load1()
    if L >= 48: print("GATE>=48", L, flush=True); sys.exit(4)
    if L >= 40: print("GATE>=40", L, "exit3", flush=True); sys.exit(3)
    exps = pd.read_csv("work/muse_rtnkep/selected_exposures.csv")
    exps = exps[exps.keep == 1].sort_values("start").reset_index(drop=True)
    sub12 = exps.iloc[:12]
    assert len(sub12) == 12, len(sub12)
    frames = [fetch_full(str(e), 1) for e in sub12.exp]
    print("fetched 12 wfi01 frames", list(sub12.exp), flush=True)
    # deterministic grid scan for quiet planted positions (baseline stamps)
    cand = [(y, x) for y in range(12, 4076, 97) for x in range(12, 4076, 97)]
    ys = np.array([c[0] for c in cand]); xs = np.array([c[1] for c in cand])
    base_sig = np.full((12, len(cand)), np.nan, dtype=np.float64)
    for k, (sci, err, dq) in enumerate(frames):
        st = stamplib.stamp_extract(sci, err, dq, ys, xs)
        base_sig[k] = st["sig"]
    quiet = np.all(np.abs(base_sig) < 3, axis=0) & np.all(np.isfinite(base_sig), axis=0)
    pos = []
    for (y, x), q in zip(cand, quiet):
        if not q: continue
        if all(abs(y-y2) + abs(x-x2) > 14 for y2, x2 in pos):
            pos.append((y, x))
        if len(pos) >= 30 * len(CELLS): break
    print("planted positions", len(pos), flush=True)
    assert len(pos) >= 30, "not enough quiet grid positions"
    rows = []
    per_cell_detail = []
    for ci, cell in enumerate(CELLS):
        cell_pos = pos[ci*30:(ci+1)*30]
        if len(cell_pos) < 30:
            print("SHORT cell", cell, len(cell_pos), flush=True)
        pys = np.array([p[0] for p in cell_pos]); pxs = np.array([p[1] for p in cell_pos])
        sigs = np.full((12, len(cell_pos)), np.nan)
        seeds = np.zeros((12, len(cell_pos)), bool)
        for k, (sci0, err, dq) in enumerate(frames):
            sci = sci0.copy()
            for (y, x) in cell_pos:
                a = float(err[y, x])
                if cell == "flip_half" and k < 6: sci[y, x] += 30 * a
                elif cell == "flip_scatter" and k in (0, 3, 6, 9): sci[y, x] += 30 * a
                elif cell == "static30": sci[y, x] += 30 * a
                elif cell == "static12": sci[y, x] += 12 * a
                elif cell == "neg30": sci[y, x] -= 30 * a
            st = stamplib.stamp_extract(sci, err, dq, pys, pxs)
            sigs[k] = st["sig"]; seeds[k] = st["seed"]
            del sci, st
        cls_counts = {}
        medseed = []
        for i in range(len(cell_pos)):
            summ = stamplib.pixel_summary(sigs[:, i], seeds[:, i])
            cls_counts[summ["cls"]] = cls_counts.get(summ["cls"], 0) + 1
            medseed.append(summ["frac_seed"])
            per_cell_detail.append(dict(cell=cell, y=int(cell_pos[i][0]), x=int(cell_pos[i][1]), **summ))
        exp_cls = EXPECTED.get(cell, "persistent-high (static12: persistent-high or near-threshold)")
        n_match = cls_counts.get(EXPECTED.get(cell, ""), 0)
        if cell == "static12":
            n_match = cls_counts.get("persistent-high", 0) + cls_counts.get("near-threshold", 0)
        rows.append(dict(cell=cell, n=len(cell_pos), median_frac_seed=float(np.nanmedian(medseed)),
                         n_expected_class=int(n_match), expected=str(exp_cls),
                         classes=";".join(f"{k}:{v}" for k, v in sorted(cls_counts.items()))))
        print(rows[-1], flush=True)
    import csv
    with open("work/muse_rtnkep/planted.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    pd.DataFrame(per_cell_detail).to_csv("work/muse_rtnkep/planted_detail.csv", index=False)
    print("PLANTED DONE", flush=True)

if __name__ == "__main__":
    main()
