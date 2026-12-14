"""muse_lmcgain 00_pilot: mechanics check BEFORE census (RULES 'Pilot').

Reproduces muse_lmcskyflat PUBLISHED frozen statistics for (1006,F062,wfi01)
from the SAME stored grids with THEIR exact aggregation (arcmin_map >=8-of-16
median rule; group-valid >=ceil(2n/3); half-mean valid >=2 exposures of the
half; r_split over bins valid in both halves AND group-valid; chronological
split). PASS iff |A8-27.97958149068648e-3|<5e-5 and |r_split-0.0581672351684201|<0.01.
Quoted mechanics verification only; no segment statistic here.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lmcgain_lib as L

W = "work/muse_lmcgain"
LSW = "work/muse_lmcskyflat"
PROG, FILT, DET = 1006, "F062", "wfi01"
A8_PUB = 27.97958149068648e-3
RS_PUB = 0.0581672351684201


def arcmin_map(f32):  # verbatim muse_lmcskyflat 03_analyze (>=8 of 16)
    out = np.full((8, 8), np.nan)
    for I in range(8):
        for J in range(8):
            sub = f32[4 * I:4 * I + 4, 4 * J:4 * J + 4]
            if int(np.isfinite(sub).sum()) >= 8:
                out[I, J] = float(np.nanmedian(sub))
    return out


def need(n):
    return int(np.ceil(2 * n / 3))


def aggregate(A8s):  # verbatim lmcskyflat aggregate()
    n = A8s.shape[0]
    cnt = np.isfinite(A8s).sum(axis=0)
    valid = cnt >= need(n)
    mean8 = np.full((8, 8), np.nan)
    if valid.any():
        mean8 = np.nanmean(A8s, axis=0); mean8[~valid] = np.nan
    ne = int(np.ceil(n / 2))
    halves, hvalids = [], []
    for sl in (slice(0, ne), slice(ne, n)):
        h = A8s[sl]
        hv = np.isfinite(h).sum(axis=0) >= min(2, h.shape[0])
        hm = np.full((8, 8), np.nan)
        if hv.any():
            hm = np.nanmean(h, axis=0); hm[~hv] = np.nan
        halves.append(hm); hvalids.append(hv)
    both = hvalids[0] & hvalids[1] & valid
    r_split = L.pear(halves[0][both], halves[1][both]) if both.sum() >= 8 else np.nan
    return dict(valid=valid, mean8=mean8, r_split=r_split,
                A8=L.rms(mean8), n_valid=int(valid.sum()), n_both=int(both.sum()))


def main():
    os.makedirs(W, exist_ok=True)
    fr = pd.read_csv(f"{LSW}/frames_new.csv", dtype={"exp": str})
    F = fr[fr["status"] == "OK"].copy()
    F["badq_s"] = F["badq"].fillna("").astype(str).str.strip()
    F = F[F["badq_s"] != "BADQ"]
    g = F[(F["prog"] == PROG) & (F["filt"] == FILT) & (F["det"] == DET)].sort_values(["start", "exp"]).reset_index(drop=True)
    A8maps = []
    for r in g.to_dict("records"):
        z = np.load(f"{L.LSG}/{r['exp']}_{r['det']}_{FILT.lower()}.npz")
        A8maps.append(arcmin_map(L.fgrid(z["G"])))
    A8s = np.stack(A8maps)
    agg = aggregate(A8s)
    lines = [f"pilot group {PROG} {FILT} {DET}: {len(g)} exposures, dates {sorted(g['date'].unique())}",
             f"recomputed A8 = {agg['A8']:.9e} (lmcskyflat published {A8_PUB:.9e}); cross-valid bins {agg['n_valid']}/64 (both-halves {agg['n_both']})",
             f"recomputed r_split = {agg['r_split']:.9f} (published {RS_PUB:.9f})"]
    ok = abs(agg["A8"] - A8_PUB) < 5e-5 and abs(agg["r_split"] - RS_PUB) < 0.01
    lines.append(f"PILOT {'PASS' if ok else 'FAIL'} (frozen tolerances 5e-5 / 0.01)")
    open(f"{W}/pilot_report.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
