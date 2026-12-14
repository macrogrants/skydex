"""muse_1007gain 02_planted_grid: Stage A planted recovery (RULES frozen section
'Stage A planted tests'). Plants go into the f grids of ALL pointings of the
target group (post-plane, pre-profile) and through the IDENTICAL
group_pipeline. Target: first MEASURABLE group in sorted (filt, det) order.
Null plant on (target filt, wfi07) if measurable, else the next group after
the target. No network access.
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
PROG = 1007


def group_frames(filt, det):
    fr = pd.read_csv(f"{KSW}/frames_new.csv", dtype={"exp": str})
    fr = fr[fr["status"] == "OK"].copy()
    fr["badq_s"] = fr["badq"].fillna("").astype(str).str.strip()
    fr = fr[fr["badq_s"] != "BADQ"]
    return fr[(fr["prog"] == PROG) & (fr["filt"] == filt) &
              (fr["det"] == det)].sort_values(["pointing_idx", "start", "exp"])


def run_with_plant(recs, delta):
    """delta: array(32) added to every f grid column j (post-plane)."""
    df_f, _, _ = L.load_group_frames(recs)
    dfp = {}
    for d, grids in df_f.items():
        dfp[d] = [g + delta[None, :] for g in grids]
    return L.group_pipeline(dfp, "col")


def main():
    cen = pd.read_csv(f"{W}/census.csv")
    meas = cen[cen["measurable"]].sort_values(["filt", "det"]).reset_index(drop=True)
    assert len(meas) > 0
    t = meas.iloc[0]
    tfilt, tdet = str(t["filt"]), str(t["det"])
    recs = group_frames(tfilt, tdet).to_dict("records")
    base = L.group_pipeline(L.load_group_frames(recs)[0], "col")
    rows = []
    dA = 2e-3 * (-1.0) ** np.arange(32)
    expA = dA[1:] - dA[:-1]
    pA = run_with_plant(recs, dA)
    rec_SL = pA["SL"] - base["SL"]
    ok = np.isfinite(rec_SL) & np.isfinite(expA)
    corrA = float(np.corrcoef(rec_SL[ok], expA[ok])[0, 1])
    ratA = float(L.rms(rec_SL) / L.rms(expA))
    rows.append(dict(plant="A_alternating_2e-3", group=f"{PROG}_{tfilt}_{tdet}",
                     corr=corrA, rms_ratio=ratA,
                     passed=bool(corrA >= 0.9 and 0.5 <= ratA <= 2.0)))
    dB = np.zeros(32); dB[16] = 4e-3
    expB = dB[1:] - dB[:-1]
    pB = run_with_plant(recs, dB)
    rec_SL = pB["SL"] - base["SL"]
    ok = np.isfinite(rec_SL) & np.isfinite(expB)
    corrB = float(np.corrcoef(rec_SL[ok], expB[ok])[0, 1])
    ratB = float(L.rms(rec_SL) / L.rms(expB))
    rows.append(dict(plant="B_pedestal_4e-3_ch16", group=f"{PROG}_{tfilt}_{tdet}",
                     corr=corrB, rms_ratio=ratB,
                     passed=bool(corrB >= 0.9 and 0.5 <= ratB <= 2.0)))
    cand = cen[(cen["filt"] == tfilt) & (cen["det"] == "wfi07")]
    if len(cand) and bool(cand.iloc[0]["measurable"]):
        nfilt, ndet = tfilt, "wfi07"
    else:
        r2 = meas.iloc[1]
        nfilt, ndet = str(r2["filt"]), str(r2["det"])
    recs_n = group_frames(nfilt, ndet).to_dict("records")
    base_n = L.group_pipeline(L.load_group_frames(recs_n)[0], "col")
    pN = run_with_plant(recs_n, np.zeros(32))
    dRMS = float(L.rms(pN["SL"] - base_n["SL"]))
    rows.append(dict(plant="null_zero", group=f"{PROG}_{nfilt}_{ndet}",
                     corr=np.nan, rms_ratio=np.nan, differential_rms=dRMS,
                     passed=bool(dRMS < 1e-12)))
    df = pd.DataFrame(rows)
    df.to_csv(f"{W}/planted_grid.csv", index=False)
    lines = [f"planted target group: {PROG} {tfilt} {tdet} (first measurable, sorted)",
             f"Plant A alternating 2e-3: corr {corrA:.3f}, rms ratio {ratA:.3f} -> "
             f"{'PASS' if rows[0]['passed'] else 'FAIL'} (frozen: corr>=0.9, ratio [0.5,2])",
             f"Plant B pedestal 4e-3 ch16: corr {corrB:.3f}, rms ratio {ratB:.3f} -> "
             f"{'PASS' if rows[1]['passed'] else 'FAIL'}",
             f"Null plant on {nfilt} {ndet}: differential rms {dRMS:.3e} -> "
             f"{'PASS' if rows[2]['passed'] else 'FAIL'} (~0 by construction)"]
    txt = "\n".join(lines)
    open(f"{W}/planted_grid_report.txt", "w").write(txt + "\n")
    print(txt)
    sys.exit(0 if all(r["passed"] for r in rows) else 1)


if __name__ == "__main__":
    main()
