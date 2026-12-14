"""muse_1061gain 00_pilot: mechanics check BEFORE the census (RULES Pilot).

Reproduces muse_1061skyflat PUBLISHED frozen statistics for F062 wfi06
from the SAME stored grids with THEIR exact aggregation (arcmin_map
>=8-of-16 sub-blocks, cross-pointing-valid on ALL 9 pointings,
pointing-mean map, early P01..P05 vs late P06..P09; copied from
code/muse_1061skyflat/03_analyze.py). PASS iff |A8-5.498502e-3|<5e-5
and |r_split-0.744618|<0.01 (their maps_summary.csv values, QUOTED,
not re-measured for any claim; bit-level mechanics verification).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gain1061_lib as L

W = "work/muse_1061gain"
KSW = "work/muse_1061skyflat"
PROG, FILT, DET = 1061, "F062", "wfi06"
A8_PUB = 5.498501606715531e-3     # their maps_summary.csv A8_1e3
RS_PUB = 0.7446176898298079       # their r_split


def arcmin_map(f32):  # verbatim from muse_1061skyflat 03_analyze.py (>=8 of 16)
    out = np.full((8, 8), np.nan)
    for I in range(8):
        for J in range(8):
            sub = f32[4 * I:4 * I + 4, 4 * J:4 * J + 4]
            if int(np.isfinite(sub).sum()) >= 8:
                out[I, J] = float(np.nanmedian(sub))
    return out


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
    g = F[(F["filt"] == FILT) & (F["det"] == DET)].sort_values(["date", "exp"]).reset_index(drop=True)
    assert len(g) == 9, f"expected 9 pointing frames for {FILT} {DET}, got {len(g)}"
    maps = []
    for r in g.to_dict("records"):
        z = np.load(L.KSG + "/" + r[chr(101)+chr(120)+chr(112)] + "_" + r[chr(100)+chr(101)+chr(116)] + "_f062.npz")
        maps.append(arcmin_map(L.fgrid(z["G"])))
    A8arr = np.stack(maps)
    valid = np.all(np.isfinite(A8arr), axis=0)
    mean8 = np.nanmean(A8arr, axis=0); mean8[~valid] = np.nan
    ne = int(np.ceil(len(g) / 2))
    e8 = np.nanmean(A8arr[:ne], axis=0); e8[~valid] = np.nan
    l8 = np.nanmean(A8arr[ne:], axis=0); l8[~valid] = np.nan
    a8 = rms(mean8)
    r_split = pear(e8, l8)
    lines = [f"pilot group {PROG} {FILT} {DET}: {len(g)} pointing frames, early {ne} / late {len(g)-ne}",
             f"recomputed A8 = {a8:.6e} (muse_1061skyflat published {A8_PUB:.6e}); "
             f"cross-pointing-valid bins {int(valid.sum())}/64",
             f"recomputed r_split (P01-P05 vs P06-P09) = {r_split:.6f} (published {RS_PUB:.6f})"]
    ok = abs(a8 - A8_PUB) < 5e-5 and abs(r_split - RS_PUB) < 0.01
    lines.append(f"PILOT {chr(80)+chr(65)+chr(83)+chr(83) if ok else chr(70)+chr(65)+chr(73)+chr(76)} (frozen tolerances 5e-5 / 0.01)")
    open(f"{W}/pilot_report.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
