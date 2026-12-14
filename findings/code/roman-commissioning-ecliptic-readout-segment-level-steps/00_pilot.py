"""muse_eclipticgain 00_pilot: mechanics check BEFORE the census (RULES
'Pilot'). Reproduces muse_eclipticskyflat's PUBLISHED frozen statistics
for their first measurable group (1020, P1020_T120, F062, wfi01: A8
10.659873e-3, r_split 0.955605) from the SAME stored grids with THEIR
exact aggregation (fgrid; arcmin_map >=8-of-16; cross-unit-valid = all
units; split ceil(3/2)=2 vs 1). PASS iff |dA8|<5e-5 and |dr|<0.01.
Their values are QUOTED, not re-measured for any claim.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eclipticgain_lib as L

W = "work/muse_eclipticgain"
PROG, TEXP, FILT, DET = 1020, "P1020_T120", "F062", "wfi01"
A8_PUB = 10.65987280708043e-3
RS_PUB = 0.9556047236929426


def arcmin_map(f32):  # verbatim muse_eclipticskyflat 03_analyze (>=8 of 16)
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


def rms(a):
    m = np.isfinite(a)
    return float(np.sqrt(np.mean(a[m] ** 2))) if m.sum() >= 8 else np.nan


def main():
    os.makedirs(W, exist_ok=True)
    fr = L.load_frames_ok()
    g = fr[(fr["prog"] == PROG) & (fr["texp_class"] == TEXP) &
           (fr["filt"] == FILT) & (fr["det"] == DET)].sort_values("unit_id")
    assert len(g) == 3, f"expected 3 units, got {len(g)}"
    A8 = np.stack([arcmin_map(L.fgrid(np.load(
        f"{L.ESG}/{r['exp']}_{r['det']}_{FILT.lower()}.npz")["G"])) for r in g.to_dict("records")])
    valid = np.all(np.isfinite(A8), axis=0)
    mean8 = np.nanmean(A8, axis=0); mean8[~valid] = np.nan
    ne = int(np.ceil(3 / 2))
    e8 = np.nanmean(A8[:ne], axis=0); e8[~valid] = np.nan
    l8 = np.nanmean(A8[ne:], axis=0); l8[~valid] = np.nan
    a8 = rms(mean8)
    r_split = pear(e8, l8)
    lines = [f"pilot group {PROG} {TEXP} {FILT} {DET}: {len(g)} strip units {list(g['unit_id'])}",
             f"recomputed A8 = {a8:.6e} (eclipticskyflat published {A8_PUB:.6e}); cross-valid bins {int(valid.sum())}/64 (published 52)",
             f"recomputed r_split = {r_split:.6f} (published {RS_PUB:.6f})"]
    ok = abs(a8 - A8_PUB) < 5e-5 and abs(r_split - RS_PUB) < 0.01
    lines.append(f"PILOT {'PASS' if ok else 'FAIL'} (frozen tolerances 5e-5 / 0.01)")
    open(f"{W}/pilot_report.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
