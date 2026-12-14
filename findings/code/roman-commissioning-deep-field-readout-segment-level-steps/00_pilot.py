"""muse_deepgain 00_pilot: mechanics check BEFORE the census (RULES Amendment
P1, dated 2026-12-14, mechanics only; no threshold, sample or estimator of
this search is changed).

Validates the shared f-grid path by reproducing muse_skyflat's PUBLISHED
frozen statistics (A8, r_split; PR1428 HANDOFF table) for their finalist
group 1049 F062 wfi18 from the SAME stored grids with THEIR exact
aggregation code (arcmin_map + date-mean + split-half, copied verbatim from
code/muse_skyflat/03_analyze.py). PASS iff |A8_mine - 9.49e-3| < 0.05e-3
AND |r_split - 0.88| < 0.01. Their values are QUOTED, not re-measured for
any claim; this is a bit-level mechanics verification of the reuse path.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deepgain_lib as L

W = "work/muse_deepgain"
SF = "work/muse_skyflat"
UU = (np.arange(32) * 128.0 + 64.0 - 2043.5) / 2043.5
VV = (np.arange(32) * 128.0 + 64.0 - 2043.5) / 2043.5
Ug, Vg = np.meshgrid(UU, VV)


def arcmin_map(f32):  # verbatim from muse_skyflat 03_analyze.py
    out = np.full((8, 8), np.nan)
    for I in range(8):
        for J in range(8):
            sub = f32[4 * I:4 * I + 4, 4 * J:4 * J + 4]
            if int(np.isfinite(sub).sum()) >= 8:
                out[I, J] = float(np.nanmedian(sub))
    return out


def rms(a):  # verbatim
    m = np.isfinite(a)
    return float(np.sqrt(np.mean(a[m] ** 2))) if m.sum() >= 8 else np.nan


def pear(a, b):  # verbatim
    m = np.isfinite(a) & np.isfinite(b)
    if m.sum() < 8:
        return np.nan
    aa, bb = a[m], b[m]
    if aa.std() <= 0 or bb.std() <= 0:
        return np.nan
    return float(np.corrcoef(aa, bb)[0, 1])


def main():
    prog, filt, det = 1049, "F062", "wfi18"
    fr = pd.read_csv(f"{SF}/frames_reuse.csv", dtype={"exp": str})
    fn = pd.read_csv(f"{SF}/frames_new.csv", dtype={"exp": str})
    frames = pd.concat([fr, fn], ignore_index=True)
    g = frames[(frames["prog"] == prog) & (frames["filt"] == filt) &
               (frames["det"] == det) & (frames["status"] == "OK")].sort_values("date")
    assert len(g) >= 2, "pilot group frames missing"
    fmaps, dates = [], []
    for r in g.to_dict("records"):
        src = "reuse_grids" if r["source"] == "reuse" else "grids"
        z = np.load(f"{SF}/{src}/{r['exp']}_{r['det']}_{r['filt'].lower()}.npz")
        fmaps.append(arcmin_map(L.fgrid(z["G"])))
        dates.append(r["date"])
    A8 = np.stack(fmaps)
    valid = np.all(np.isfinite(A8), axis=0)
    nd = len(dates)
    ne = int(np.ceil(nd / 2))
    mean8 = np.nanmean(A8, axis=0); mean8[~valid] = np.nan
    e8 = np.nanmean(A8[:ne], axis=0); e8[~valid] = np.nan
    l8 = np.nanmean(A8[ne:], axis=0); l8[~valid] = np.nan
    a8 = rms(mean8)
    r_split = pear(e8, l8)
    lines = [f"pilot group {prog} {filt} {det}: dates {dates}",
             f"recomputed A8 = {a8:.4e} (PR1428 quoted 9.49e-3); "
             f"n_valid bins {int(valid.sum())}/64",
             f"recomputed r_split = {r_split:.3f} (PR1428 quoted 0.88)"]
    ok = abs(a8 - 9.49e-3) < 0.05e-3 and abs(r_split - 0.88) < 0.01
    lines.append(f"PILOT {'PASS' if ok else 'FAIL'} (frozen tolerances 5e-5 / 0.01)")
    open(f"{W}/pilot_report.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
