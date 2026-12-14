"""muse_m13gain 00_pilot: verify the grid-reuse path against muse_m13skyflat's
PUBLISHED statistics before the census (RULES.md, frozen 2026-12-14T15:18Z).

Reproduces their frozen aggregation for their finalist F146 wfi06 (A8 and
r_xdate) from the same stored grids, with their exact 03_analyze.py code
(arcmin_map, agg, fgrid, frames dedupe) copied verbatim. Reference values
are their maps_summary.csv numbers (read-only; QUOTED, not re-measured).
PASS iff |dA8| < 0.05 (1e-3 units) AND |dr_xdate| < 0.01. The census does
not start before PASS is recorded. No network; writes work/muse_m13gain/
pilot_report.txt only.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m13gain_lib as L

W = "work/muse_m13gain"
TARGET = ("F146", "wfi06")
TOL_A8_1e3 = 0.05
TOL_R = 0.01


# ---- muse_m13skyflat 03_analyze.py aggregation, copied verbatim --------------
def arcmin_map(f32):
    out = np.full((8, 8), np.nan)
    for I in range(8):
        for J in range(8):
            sub = f32[4 * I:4 * I + 4, 4 * J:4 * J + 4]
            if int(np.isfinite(sub).sum()) >= 8:
                out[I, J] = float(np.nanmedian(sub))
    return out


def pear(a, b):
    m = np.isfinite(a) & np.isfinite(b)
    if m.sum() < 8:
        return np.nan
    aa, bb = a[m], b[m]
    if aa.std() <= 0 or bb.std() <= 0:
        return np.nan
    return float(np.corrcoef(aa, bb)[0, 1])


def nanmean_stack(maps):
    if len(maps) == 0:
        return np.full((8, 8), np.nan)
    with np.errstate(invalid="ignore"):
        return np.nanmean(np.stack(maps), axis=0)


def agg(exp_maps, exp_dates):
    dates = sorted(set(exp_dates))
    dmeans = {}
    for d in dates:
        dmeans[d] = nanmean_stack([m for m, dd in zip(exp_maps, exp_dates) if dd == d])
    grand = nanmean_stack(exp_maps)
    valid_all = np.ones((8, 8), dtype=bool)
    for d in dates:
        valid_all &= np.isfinite(dmeans[d])
    out = dict(dates=dates, grand=grand, valid_all=valid_all,
               n_valid_all=int(valid_all.sum()))
    g = grand.copy()
    g[~valid_all] = np.nan
    m = np.isfinite(g)
    out["A8"] = float(np.sqrt(np.mean(g[m] ** 2))) if m.sum() >= 8 else np.nan
    if len(dates) >= 2:
        ne = int(np.ceil(len(dates) / 2))
        e = nanmean_stack([dmeans[d] for d in dates[:ne]])
        l = nanmean_stack([dmeans[d] for d in dates[ne:]])
        e = np.where(valid_all, e, np.nan)
        l = np.where(valid_all, l, np.nan)
        out["r_xdate"] = pear(e, l)
    else:
        out["r_xdate"] = np.nan
    return out


def main():
    os.makedirs(W, exist_ok=True)
    frames = L.load_frames()
    filt, det = TARGET
    g = frames[(frames["filt"] == filt) & (frames["det"] == det)]
    g = g.sort_values(["date", "start", "exp"])
    recs = g.to_dict("records")
    exp_maps, exp_dates = [], []
    for r in recs:
        z = np.load(f"{L.GRIDS}/{r['exp']}_{r['det']}_{filt.lower()}.npz")
        exp_maps.append(arcmin_map(L.fgrid(z["G"])))
        exp_dates.append(str(r["date"]))
    A = agg(exp_maps, exp_dates)
    mine_A8_1e3 = A["A8"] * 1e3
    mine_r = A["r_xdate"]

    ref = pd.read_csv("work/muse_m13skyflat/maps_summary.csv")
    rr = ref[(ref["filt"] == filt) & (ref["det"] == det)].iloc[0]
    ref_A8_1e3 = float(rr["A8_1e3"])
    ref_r = float(rr["r_xdate"])

    dA = abs(mine_A8_1e3 - ref_A8_1e3)
    dr = abs(mine_r - ref_r)
    ok = bool(dA < TOL_A8_1e3 and dr < TOL_R)
    lines = [
        f"muse_m13gain pilot (grid-reuse path vs muse_m13skyflat published values)",
        f"target group: {filt} {det}; frames used: {len(recs)} (dates {A['dates']}, "
        f"valid bins {A['n_valid_all']}/64)",
        f"mine:  A8 = {mine_A8_1e3:.6f} x1e-3, r_xdate = {mine_r:.6f}",
        f"their maps_summary.csv: A8 = {ref_A8_1e3:.6f} x1e-3, r_xdate = {ref_r:.6f}",
        f"|dA8| = {dA:.6f} x1e-3 (tol < {TOL_A8_1e3}); |dr| = {dr:.6f} (tol < {TOL_R})",
        f"PILOT {'PASS' if ok else 'FAIL'}",
        "their values remain QUOTED, never re-measured, in all outputs",
    ]
    txt = "\n".join(lines)
    open(f"{W}/pilot_report.txt", "w").write(txt + "\n")
    print(txt, flush=True)
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
