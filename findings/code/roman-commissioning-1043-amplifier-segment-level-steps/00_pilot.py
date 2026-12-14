"""muse_1043gain 00_pilot: mechanics check BEFORE the census (RULES 'Pilot').

Validates the reuse path by reproducing muse_1043skyflat's PUBLISHED frozen
statistics for 1043 F062 wfi01 from the SAME stored grids with THEIR exact
aggregation code (fgrid / arcmin_map >=8-of-16 / aggregate_epoch copied
verbatim from code/muse_1043skyflat/03_analyze.py). PASS iff
|A8_pooled - 12.475698848108996e-3| < 5e-5 AND |r_within_median -
0.4883025445617225| < 0.01 AND |r_cross_min - (-0.2086333285890845)| < 0.01.
Their values are QUOTED, not re-measured for any claim; bit-level mechanics
verification of the reuse path.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gain1043_lib as L

W = "work/muse_1043gain"
KSW = "work/muse_1043skyflat"
PROG, FILT, DET = 1043, "F062", "wfi01"
A8_PUB = 12.475698848108996e-3     # their maps_summary.csv A8_1e3 / 1e3
RW_PUB = 0.4883025445617225        # their r_within_median
RC_PUB = -0.2086333285890845       # their r_cross_min
EPOCH_ORDER = ["E1", "E2", "E3"]


def arcmin_map(f32):  # verbatim from muse_1043skyflat 03_analyze.py (>=8 of 16)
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


def rms(a):  # verbatim (>=8 finite)
    m = np.isfinite(a)
    return float(np.sqrt(np.mean(a[m] ** 2))) if m.sum() >= 8 else np.nan


def aggregate_epoch(A8s, epochs, slots):  # verbatim from muse_1043skyflat 03_analyze.py
    epochs = list(epochs); slots = list(slots)
    uniq = [e for e in EPOCH_ORDER if e in epochs]
    emaps, evals = {}, {}
    for e in uniq:
        idx = [i for i, x in enumerate(epochs) if x == e]
        cnt = np.isfinite(A8s[idx]).sum(axis=0)
        v = cnt >= max(1, int(np.ceil(2 * len(idx) / 3)))
        m = np.full((8, 8), np.nan)
        if v.any():
            m = np.nanmean(A8s[idx], axis=0); m[~v] = np.nan
        emaps[e] = m; evals[e] = v
    if uniq:
        cross = np.logical_and.reduce([evals[e] for e in uniq])
    else:
        cross = np.zeros((8, 8), dtype=bool)
    pooled = np.full((8, 8), np.nan)
    if uniq:
        pooled = np.nanmean(np.stack([emaps[e] for e in uniq]), axis=0)
        pooled[~cross] = np.nan
    r_within = {}
    for e in uniq:
        halves = []
        for s in (0, 1):
            idx = [i for i in range(len(epochs)) if epochs[i] == e and slots[i] == s]
            if idx:
                hm = np.nanmean(A8s[idx], axis=0)
            else:
                hm = np.full((8, 8), np.nan)
            halves.append(hm)
        r_within[e] = pear(halves[0][cross], halves[1][cross]) if cross.sum() >= 8 else np.nan
    r_cross = {}
    for i in range(len(uniq)):
        for j in range(i + 1, len(uniq)):
            r_cross[f"{uniq[i]}{uniq[j]}"] = pear(emaps[uniq[i]][cross], emaps[uniq[j]][cross]) if cross.sum() >= 8 else np.nan
    rw_vals = [v for v in r_within.values() if np.isfinite(v)]
    rc_vals = [v for v in r_cross.values() if np.isfinite(v)]
    return dict(epoch_maps=emaps, epoch_valid=evals, cross_valid=cross, pooled=pooled,
                n_cross=int(cross.sum()),
                A8_epoch={e: rms(emaps[e][cross]) if cross.sum() >= 8 else np.nan for e in uniq},
                A8_pooled=rms(pooled), r_within=r_within, r_cross=r_cross,
                r_within_median=float(np.median(rw_vals)) if rw_vals else np.nan,
                r_cross_min=float(np.min(rc_vals)) if rc_vals else np.nan,
                epochs_present=uniq)


def main():
    os.makedirs(W, exist_ok=True)
    fr = pd.read_csv(f"{KSW}/frames_new.csv", dtype={"exp": str})
    F = fr[fr["status"] == "OK"].copy()
    F["badq_s"] = F["badq"].fillna("").astype(str).str.strip()
    F = F[F["badq_s"] != "BADQ"]
    g = F[(F["prog"] == PROG) & (F["filt"] == FILT) & (F["det"] == DET)].sort_values(
        ["start", "exp"]).reset_index(drop=True)
    assert len(g) == 12, f"expected 12 frames for {FILT} {DET}, got {len(g)}"
    fl = FILT.lower()
    A8maps, epochs, slots = [], [], []
    for r in g.to_dict("records"):
        z = np.load(f"{L.KSG}/{r['exp']}_{r['det']}_{fl}.npz")
        A8maps.append(arcmin_map(L.fgrid(z["G"])))
        epochs.append(str(r["epoch"]))
        slots.append(int(r["date_slot"]))
    ae = aggregate_epoch(np.stack(A8maps), epochs, slots)
    a8 = ae["A8_pooled"]
    rw = ae["r_within_median"]
    rc = ae["r_cross_min"]
    lines = [f"pilot group {PROG} {FILT} {DET}: {len(g)} exposures, epochs "
             f"{[epochs.count(e) for e in EPOCH_ORDER]} (E1/E2/E3), cross-valid bins {ae['n_cross']}/64",
             f"recomputed A8_pooled = {a8:.6e} (1043skyflat published {A8_PUB:.6e})",
             f"recomputed r_within_median = {rw:.6f} (published {RW_PUB:.6f}); "
             f"per-epoch r_within = {ae['r_within']}",
             f"recomputed r_cross_min = {rc:.6f} (published {RC_PUB:.6f}); "
             f"pairs = {ae['r_cross']}"]
    ok = (abs(a8 - A8_PUB) < 5e-5 and abs(rw - RW_PUB) < 0.01
          and abs(rc - RC_PUB) < 0.01)
    lines.append(f"PILOT {'PASS' if ok else 'FAIL'} (frozen tolerances "
                 f"A8 5e-5, r 0.01 each)")
    open(f"{W}/pilot_report.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
