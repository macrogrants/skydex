import os
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[v] = '1'
import glob
import numpy as np, pandas as pd

H, W = 4088, 4088

def evenly(df, n_want):
    df = df.sort_values(["y", "x"]).reset_index(drop=True)
    n = len(df)
    if n == 0: return df
    if n <= n_want: return df
    idx = sorted(set(int((j + 0.5) * n / n_want) for j in range(n_want)))
    return df.iloc[idx].reset_index(drop=True)

PARENT = "work/muse_rtnkep/parent" if os.path.exists("work/muse_rtnkep/parent/rtn_candidates.csv") else "work/muse_kephotpix"

def main():
    rtn = pd.read_csv(f"{PARENT}/rtn_candidates.csv")
    static = pd.read_csv(f"{PARENT}/static_pixels.csv")
    print("rtn input", len(rtn), "static input", len(static), flush=True)
    rows = []
    # RTN candidates: det x pattern strata, up to 20 evenly spaced
    for (d, pat), g in rtn.groupby(["det", "pattern"]):
        s = evenly(g, 20)
        for r in s.itertuples():
            rows.append(dict(group="rtn_candidate", det=int(d), y=int(r.y), x=int(r.x),
                             pattern=str(pat), hotcnt_orig=int(r.hotcnt),
                             warmcnt_orig=int(r.warmcnt), k_orig=2))
        print(f"rtn det{d} {pat}: {len(g)} -> {len(s)}", flush=True)
    # static controls: up to 10 per detector
    for d, g in static.groupby("det"):
        s = evenly(g, 10)
        for r in s.itertuples():
            rows.append(dict(group="static_control", det=int(d), y=int(r.y), x=int(r.x),
                             pattern=f"k{int(r.k)}", hotcnt_orig=int(r.hotcnt),
                             warmcnt_orig=int(r.warmcnt), k_orig=int(r.k)))
    # quiet + inverted controls from kephotpix chunks (4-exposure counts)
    main_rows = pd.read_csv(f"{PARENT}/main_sample.csv")
    order = list(main_rows.exp)
    files = sorted(glob.glob(f"{PARENT}/chunks/*.npz"))
    assert len(files) == 72, f"expected 72 chunks, got {len(files)}"
    by_det = {}
    for f in files:
        z = np.load(f)
        by_det.setdefault(int(z["det"]), []).append((str(z["exp"]), z))
    for d in range(1, 19):
        items = sorted(by_det[d], key=lambda t: order.index(t[0]))
        seedcnt = np.zeros((H, W), np.uint8); invcnt = np.zeros((H, W), np.uint8)
        hotcnt = np.zeros((H, W), np.uint8); warmcnt = np.zeros((H, W), np.uint8)
        dnucnt = np.zeros((H, W), np.uint8)
        for exp, z in items:
            for arr, ky, kx in [(seedcnt, "ry", "rx"), (invcnt, "iy", "ix"),
                                (hotcnt, "hy", "hx"), (warmcnt, "wy", "wx"), (dnucnt, "ny", "nx")]:
                if len(z[ky]):
                    tmp = np.zeros((H, W), bool); tmp[z[ky], z[kx]] = True; arr += tmp
        quiet = (seedcnt == 0) & (invcnt == 0) & (hotcnt == 0) & (warmcnt == 0) & (dnucnt == 0)
        quiet[:2, :] = False; quiet[-2:, :] = False; quiet[:, :2] = False; quiet[:, -2:] = False
        qy, qx = np.nonzero(quiet)
        qdf = pd.DataFrame(dict(y=qy, x=qx))
        s = evenly(qdf, 10)
        for r in s.itertuples():
            rows.append(dict(group="quiet_control", det=d, y=int(r.y), x=int(r.x),
                             pattern="quiet4", hotcnt_orig=0, warmcnt_orig=0, k_orig=0))
        iy, ix = np.nonzero(invcnt >= 3)
        idf = pd.DataFrame(dict(y=iy, x=ix))
        s = evenly(idf, 5)
        for r in s.itertuples():
            rows.append(dict(group="inverted_control", det=d, y=int(r.y), x=int(r.x),
                             pattern="invstatic", hotcnt_orig=int(hotcnt[r.y, r.x]),
                             warmcnt_orig=int(warmcnt[r.y, r.x]), k_orig=0))
        print(f"det{d}: quiet pool {len(qdf)} -> {min(10, len(qdf))}; inv pool {len(idf)} -> {len(s)}", flush=True)
    df = pd.DataFrame(rows)
    gorder = {"rtn_candidate": 0, "static_control": 1, "quiet_control": 2, "inverted_control": 3}
    df["gord"] = df.group.map(gorder)
    df = df.sort_values(["gord", "det", "y", "x"]).reset_index(drop=True)
    df["pixel_id"] = range(len(df))
    df = df.drop(columns=["gord"])
    # guard: no pixel selected twice in same group; groups may overlap only
    # if a static pixel were also an rtn candidate (impossible by k) - check
    dup = df.duplicated(subset=["det", "y", "x"]).sum()
    print("selected total", len(df), "det-y-x duplicates across groups", int(dup), flush=True)
    print(df.groupby("group").size(), flush=True)
    os.makedirs("work/muse_rtnkep", exist_ok=True)
    df.to_csv("work/muse_rtnkep/selected_pixels.csv", index=False)
    print("SELECT DONE", flush=True)

if __name__ == "__main__":
    main()
