"""muse_deepgain 02_planted_grid: Stage A planted recovery (RULES frozen section
'Stage A planted tests'). Plants go into the f grids of ALL dates of the
target group (post-plane, pre-profile) and through the IDENTICAL
group_pipeline. Target: first MEASURABLE group in sorted (prog, filt, det)
order. Null plant on (1049, F062, wfi07) if measurable, else the next
group after the target. No network access.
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


def group_frames(prog, filt, det):
    fr = pd.read_csv(f"{SF}/frames_reuse.csv", dtype={"exp": str})
    fn = pd.read_csv(f"{SF}/frames_new.csv", dtype={"exp": str})
    frames = pd.concat([fr, fn], ignore_index=True)
    frames = frames[(frames["status"] == "OK") & (frames["badq"].isna() | (frames["badq"] == ""))]
    return frames[(frames["prog"] == prog) & (frames["filt"] == filt) &
                  (frames["det"] == det)].sort_values("date")


def run_with_plant(recs, delta):
    """delta: array(32) added to every f grid column j (post-plane)."""
    df_f, _, _ = L.load_group_frames(recs)
    dfp = {}
    for d, grids in df_f.items():
        dfp[d] = [g + delta[None, :] for g in grids]
    return L.group_pipeline(dfp, "col")


def main():
    cen = pd.read_csv(f"{W}/census.csv")
    meas = cen[cen["measurable"]].sort_values(["prog", "filt", "det"])
    assert len(meas) > 0
    t = meas.iloc[0]
    prog, filt, det = int(t["prog"]), str(t["filt"]), str(t["det"])
    recs = group_frames(prog, filt, det).to_dict("records")
    base = L.group_pipeline(L.load_group_frames(recs)[0], "col")
    rows = []
    # Plant A: alternating +-2e-3
    dA = 2e-3 * (-1.0) ** np.arange(32)
    expA = dA[1:] - dA[:-1]
    pA = run_with_plant(recs, dA)
    rec_SL = pA["SL"] - base["SL"]
    ok = np.isfinite(rec_SL) & np.isfinite(expA)
    corrA = float(np.corrcoef(rec_SL[ok], expA[ok])[0, 1])
    ratA = float(L.rms(rec_SL) / L.rms(expA))
    rows.append(dict(plant="A_alternating_2e-3", group=f"{prog}_{filt}_{det}",
                     corr=corrA, rms_ratio=ratA,
                     passed=bool(corrA >= 0.9 and 0.5 <= ratA <= 2.0)))
    # Plant B: single pedestal 4e-3 at channel 16
    dB = np.zeros(32); dB[16] = 4e-3
    expB = dB[1:] - dB[:-1]
    pB = run_with_plant(recs, dB)
    rec_SL = pB["SL"] - base["SL"]
    ok = np.isfinite(rec_SL) & np.isfinite(expB)
    corrB = float(np.corrcoef(rec_SL[ok], expB[ok])[0, 1])
    ratB = float(L.rms(rec_SL) / L.rms(expB))
    rows.append(dict(plant="B_pedestal_4e-3_ch16", group=f"{prog}_{filt}_{det}",
                     corr=corrB, rms_ratio=ratB,
                     passed=bool(corrB >= 0.9 and 0.5 <= ratB <= 2.0)))
    # Null plant on (1049, F062, wfi07) if measurable, else next after target
    null_g = None
    cand = cen[(cen["prog"] == 1049) & (cen["filt"] == "F062") & (cen["det"] == "wfi07")]
    if len(cand) and bool(cand.iloc[0]["measurable"]):
        null_g = (1049, "F062", "wfi07")
    else:
        for _, r in meas.iterrows():
            k = (int(r["prog"]), str(r["filt"]), str(r["det"]))
            if k != (prog, filt, det):
                null_g = k
                break
    recs_n = group_frames(*null_g).to_dict("records")
    base_n = L.group_pipeline(L.load_group_frames(recs_n)[0], "col")
    pN = run_with_plant(recs_n, np.zeros(32))
    dRMS = float(L.rms(pN["SL"] - base_n["SL"]))
    rows.append(dict(plant="null_zero", group=f"{null_g[0]}_{null_g[1]}_{null_g[2]}",
                     corr=np.nan, rms_ratio=np.nan, differential_rms=dRMS,
                     passed=bool(dRMS < 1e-12)))
    df = pd.DataFrame(rows)
    df.to_csv(f"{W}/planted_grid.csv", index=False)
    lines = [f"planted target group: {prog} {filt} {det} (first measurable, sorted)",
             f"Plant A alternating 2e-3: corr {corrA:.3f}, rms ratio {ratA:.3f} -> "
             f"{'PASS' if rows[0]['passed'] else 'FAIL'} (frozen: corr>=0.9, ratio [0.5,2])",
             f"Plant B pedestal 4e-3 ch16: corr {corrB:.3f}, rms ratio {ratB:.3f} -> "
             f"{'PASS' if rows[1]['passed'] else 'FAIL'}",
             f"Null plant on {null_g}: differential rms {dRMS:.3e} -> "
             f"{'PASS' if rows[2]['passed'] else 'FAIL'} (~0 by construction)"]
    txt = "\n".join(lines)
    open(f"{W}/planted_grid_report.txt", "w").write(txt + "\n")
    print(txt)
    sys.exit(0 if all(r["passed"] for r in rows) else 1)


if __name__ == "__main__":
    main()
