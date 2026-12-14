"""muse_1007gain 00_pilot: mechanics check BEFORE the census (RULES 'Pilot').

Validates the reuse path by reproducing muse_1007skyflat's PUBLISHED frozen
statistics for their near-pass group 1007 F062 wfi01 from the SAME stored
grids with THEIR exact aggregation code (fgrid / arcmin_map with the
>=8-of-16 rule / >=ceil(2n/3) group validity / half-valid >=2 /
chronological split, copied from code/muse_1007skyflat/03_analyze.py).
PASS iff |A8 - 14.759149e-3| < 5e-5 AND |r_split - 0.659358| < 0.01.
Their values are QUOTED, not re-measured for any claim; bit-level
mechanics verification. (wfi01 F062 passed skyflat gates 1+2 only; it is
NOT a reproducible pattern there — dilation failed.)
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gain1007_lib as L

W = "work/muse_1007gain"
KSW = "work/muse_1007skyflat"
PROG, FILT, DET = 1007, "F062", "wfi01"
A8_PUB = 14.75914905256524e-3     # their maps_summary.csv A8_1e3
RS_PUB = 0.6593581961380994       # their r_split
ASH_PUB = 4.33348053277322e-3     # their A8_shuffle_med_1e3
RSH_PUB = 0.17777756150793209     # their r_shuffle_p95


def arcmin_map(f32):  # verbatim from muse_1007skyflat 03_analyze.py (>=8 of 16)
    out = np.full((8, 8), np.nan)
    for I in range(8):
        for J in range(8):
            sub = f32[4 * I:4 * I + 4, 4 * J:4 * J + 4]
            if int(np.isfinite(sub).sum()) >= 8:
                out[I, J] = float(np.nanmedian(sub))
    return out


def need(n):  # verbatim
    return int(np.ceil(2 * n / 3))


def aggregate(A8s):  # verbatim from muse_1007skyflat 03_analyze.py
    n = A8s.shape[0]
    cnt = np.isfinite(A8s).sum(axis=0)
    valid = cnt >= need(n)
    mean8 = np.full((8, 8), np.nan)
    if valid.any():
        mean8 = np.nanmean(A8s, axis=0)
        mean8[~valid] = np.nan
    ne = int(np.ceil(n / 2))
    halves, hvalids = [], []
    for sl in (slice(0, ne), slice(ne, n)):
        h = A8s[sl]
        hv = np.isfinite(h).sum(axis=0) >= min(2, h.shape[0])
        hm = np.full((8, 8), np.nan)
        if hv.any():
            hm = np.nanmean(h, axis=0)
            hm[~hv] = np.nan
        halves.append(hm); hvalids.append(hv)
    both = hvalids[0] & hvalids[1] & valid
    r_split = pear(halves[0][both], halves[1][both]) if both.sum() >= 8 else np.nan
    return dict(valid=valid, mean8=mean8, early8=halves[0], late8=halves[1],
                r_split=r_split, A8=rms(mean8), n_valid=int(valid.sum()),
                n_both=int(both.sum()))


def pear(a, b):  # verbatim
    m = np.isfinite(a) & np.isfinite(b)
    if m.sum() < 8:
        return np.nan
    aa, bb = a[m], b[m]
    if aa.std() <= 0 or bb.std() <= 0:
        return np.nan
    return float(np.corrcoef(aa, bb)[0, 1])


def rms(a):  # verbatim
    m = np.isfinite(a)
    return float(np.sqrt(np.mean(a[m] ** 2))) if m.sum() >= 8 else np.nan


def main():
    os.makedirs(W, exist_ok=True)
    fr = pd.read_csv(f"{KSW}/frames_new.csv", dtype={"exp": str})
    F = fr[fr["status"] == "OK"].copy()
    F["badq_s"] = F["badq"].fillna("").astype(str).str.strip()
    F = F[F["badq_s"] != "BADQ"]
    g = F[(F["filt"] == FILT) & (F["det"] == DET)].sort_values(["start", "exp"]).reset_index(drop=True)
    assert len(g) == 8, f"expected 8 frames for {FILT} {DET}, got {len(g)}"
    A8maps = []
    for r in g.to_dict("records"):
        z = np.load(f"{L.KSG}/{r['exp']}_{r['det']}_{FILT.lower()}.npz")
        A8maps.append(arcmin_map(L.fgrid(z["G"])))
    A8 = np.stack(A8maps)
    agg = aggregate(A8)
    a8 = agg["A8"]
    r_split = agg["r_split"]
    rolls = g["roll_ref"].to_numpy(float)
    lines = [f"pilot group {PROG} {FILT} {DET}: {len(g)} exposures, pointings "
             f"{sorted(g['pointing_idx'].unique().tolist())}, repeats {sorted(g['repeat'].unique().tolist())}, "
             f"roll span {rolls.max()-rolls.min():.3f} deg",
             f"recomputed A8 = {a8:.6e} (1007skyflat published {A8_PUB:.6e}); "
             f"group-valid bins {agg['n_valid']}/64",
             f"recomputed r_split = {r_split:.6f} (published {RS_PUB:.6f})",
             f"quoted shuffle context: median A8_sh {ASH_PUB:.3e}, r_sh p95 {RSH_PUB:.3f} (not recomputed here)"]
    ok = abs(a8 - A8_PUB) < 5e-5 and abs(r_split - RS_PUB) < 0.01
    lines.append(f"PILOT {'PASS' if ok else 'FAIL'} (frozen tolerances 5e-5 / 0.01)")
    open(f"{W}/pilot_report.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
