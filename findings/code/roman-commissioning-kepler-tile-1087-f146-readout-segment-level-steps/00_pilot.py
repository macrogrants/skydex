"""muse_kepgain 00_pilot: mechanics check BEFORE the census (RULES 'Pilot').

Validates the reuse path by reproducing muse_kepskyflat's PUBLISHED frozen
statistics for their finalist 1087 F146 wfi18 from the SAME stored grids
with THEIR exact aggregation code (fgrid / arcmin_map with the >=4-of-16
K1 rule / >=80% cross-valid aggregate / chronological exposure split,
copied verbatim from code/muse_kepskyflat/03_analyze.py). PASS iff
|A8 - 30.983e-3| < 5e-5 AND |r_split - 0.83299| < 0.01. Their values are
QUOTED, not re-measured for any claim; bit-level mechanics verification.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kepgain_lib as L

W = "work/muse_kepgain"
KSW = "work/muse_kepskyflat"
PROG, FILT, DET = 1087, "F146", "wfi18"
A8_PUB = 30.98328248165297e-3      # their maps_summary.csv A8_1e3
RS_PUB = 0.832986440226793         # their r_split
RE_PUB = 0.832986440226793         # their r_epoch (identical by construction)
ASH_PUB = 14.873487211550174e-3    # their A8_shuffle_med_1e3
RSH_PUB = 0.2337422995215978       # their r_shuffle_p95


def arcmin_map(f32):  # verbatim from muse_kepskyflat 03_analyze.py (K1: >=4 of 16)
    out = np.full((8, 8), np.nan)
    for I in range(8):
        for J in range(8):
            sub = f32[4 * I:4 * I + 4, 4 * J:4 * J + 4]
            if int(np.isfinite(sub).sum()) >= 4:
                out[I, J] = float(np.nanmedian(sub))
    return out


def aggregate(A8, epochs):  # verbatim (>=80% cross-valid, chronological halves)
    n = len(A8)
    vfrac = np.mean(np.isfinite(A8), axis=0)
    valid = vfrac >= 0.80

    def meanmap(idx):
        if len(idx) == 0:
            return np.full((8, 8), np.nan)
        m = np.nanmean(A8[idx], axis=0)
        m[~valid] = np.nan
        return m

    ne = int(np.ceil(n / 2))
    idx = np.arange(n)
    eA = idx[epochs == "A"]
    eB = idx[epochs == "B"]
    return dict(valid=valid, n_valid=int(valid.sum()), mean8=meanmap(idx),
                early8=meanmap(idx[:ne]), late8=meanmap(idx[ne:]),
                epochA8=meanmap(eA), epochB8=meanmap(eB),
                nA=int(len(eA)), nB=int(len(eB)))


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
    g = F[F["det"] == DET].sort_values(["start", "exp"]).reset_index(drop=True)
    assert len(g) == 36, f"expected 36 frames for {DET}, got {len(g)}"
    A8maps, epochs = [], []
    for r in g.to_dict("records"):
        z = np.load(f"{L.KSG}/{r['exp']}_{r['det']}_f146.npz")
        A8maps.append(arcmin_map(L.fgrid(z["G"])))
        epochs.append(str(r["epoch"]))
    A8 = np.stack(A8maps)
    agg = aggregate(A8, np.array(epochs))
    a8 = rms(agg["mean8"])
    r_split = pear(agg["early8"], agg["late8"])
    r_epoch = pear(agg["epochA8"], agg["epochB8"])
    lines = [f"pilot group {PROG} {FILT} {DET}: {len(g)} exposures, epochs A {agg['nA']} / B {agg['nB']}",
             f"recomputed A8 = {a8:.6e} (kepskyflat published {A8_PUB:.6e}); "
             f"cross-valid bins {agg['n_valid']}/64",
             f"recomputed r_split = {r_split:.6f} (published {RS_PUB:.6f})",
             f"recomputed r_epoch = {r_epoch:.6f} (published {RE_PUB:.6f})",
             f"quoted shuffle context: median A8_sh {ASH_PUB:.3e}, r_sh p95 {RSH_PUB:.3f} (not recomputed here)"]
    ok = abs(a8 - A8_PUB) < 5e-5 and abs(r_split - RS_PUB) < 0.01
    lines.append(f"PILOT {'PASS' if ok else 'FAIL'} (frozen tolerances 5e-5 / 0.01)")
    open(f"{W}/pilot_report.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
