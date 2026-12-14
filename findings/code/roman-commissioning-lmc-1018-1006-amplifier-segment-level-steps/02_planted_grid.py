"""muse_lmcgain 02_planted_grid: Stage A planted recovery (RULES frozen).
Target first MEASURABLE sorted (prog,filt,det) (expected 1006 F062 wfi01).
Null on next measurable group after target in sorted order. Identical pipeline.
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


def group_frames(prog, filt, det):
    fr = pd.read_csv(f"{LSW}/frames_new.csv", dtype={"exp": str})
    fr = fr[fr["status"] == "OK"].copy()
    fr["badq_s"] = fr["badq"].fillna("").astype(str).str.strip()
    fr = fr[fr["badq_s"] != "BADQ"]
    return fr[(fr["prog"] == prog) & (fr["filt"] == filt) &
              (fr["det"] == det)].sort_values(["date", "start", "exp"])


def run_with_plant(recs, delta):
    df_f, _, _ = L.load_group_frames(recs)
    dfp = {d: [g + delta[None, :] for g in grids] for d, grids in df_f.items()}
    return L.group_pipeline(dfp, "col")


def main():
    cen = pd.read_csv(f"{W}/census.csv")
    meas = cen[cen["measurable"]].sort_values(["prog", "filt", "det"]).reset_index(drop=True)
    assert len(meas) > 0
    t = meas.iloc[0]
    prog, filt, det = int(t["prog"]), str(t["filt"]), str(t["det"])
    recs = group_frames(prog, filt, det).to_dict("records")
    base = L.group_pipeline(L.load_group_frames(recs)[0], "col")
    rows = []
    dA = 2e-3 * (-1.0) ** np.arange(32); expA = dA[1:] - dA[:-1]
    pA = run_with_plant(recs, dA)
    rec_SL = pA["SL"] - base["SL"]
    ok = np.isfinite(rec_SL) & np.isfinite(expA)
    corrA = float(np.corrcoef(rec_SL[ok], expA[ok])[0, 1]); ratA = float(L.rms(rec_SL) / L.rms(expA))
    rows.append(dict(plant="A_alternating_2e-3", group=f"{prog}_{filt}_{det}", corr=corrA, rms_ratio=ratA,
                     passed=bool(corrA >= 0.9 and 0.5 <= ratA <= 2.0)))
    dB = np.zeros(32); dB[16] = 4e-3; expB = dB[1:] - dB[:-1]
    pB = run_with_plant(recs, dB)
    rec_SL = pB["SL"] - base["SL"]
    ok = np.isfinite(rec_SL) & np.isfinite(expB)
    corrB = float(np.corrcoef(rec_SL[ok], expB[ok])[0, 1]); ratB = float(L.rms(rec_SL) / L.rms(expB))
    rows.append(dict(plant="B_pedestal_4e-3_ch16", group=f"{prog}_{filt}_{det}", corr=corrB, rms_ratio=ratB,
                     passed=bool(corrB >= 0.9 and 0.5 <= ratB <= 2.0)))
    t2 = meas.iloc[1]
    prog2, filt2, det2 = int(t2["prog"]), str(t2["filt"]), str(t2["det"])
    recs_n = group_frames(prog2, filt2, det2).to_dict("records")
    base_n = L.group_pipeline(L.load_group_frames(recs_n)[0], "col")
    pN = run_with_plant(recs_n, np.zeros(32))
    dRMS = float(L.rms(pN["SL"] - base_n["SL"]))
    rows.append(dict(plant="null_zero", group=f"{prog2}_{filt2}_{det2}", corr=np.nan, rms_ratio=np.nan,
                     differential_rms=dRMS, passed=bool(dRMS < 1e-12)))
    df = pd.DataFrame(rows); df.to_csv(f"{W}/planted_grid.csv", index=False)
    lines = [f"planted target group: {prog} {filt} {det} (first measurable, sorted)",
             f"Plant A alternating 2e-3: corr {corrA:.3f}, rms ratio {ratA:.3f} -> {'PASS' if rows[0]['passed'] else 'FAIL'} (frozen corr>=0.9, ratio [0.5,2])",
             f"Plant B pedestal 4e-3 ch16: corr {corrB:.3f}, rms ratio {ratB:.3f} -> {'PASS' if rows[1]['passed'] else 'FAIL'}",
             f"Null plant on {prog2} {filt2} {det2}: differential rms {dRMS:.3e} -> {'PASS' if rows[2]['passed'] else 'FAIL'} (~0 by construction)"]
    txt = "\n".join(lines)
    open(f"{W}/planted_grid_report.txt", "w").write(txt + "\n")
    print(txt)
    sys.exit(0 if all(r["passed"] for r in rows) else 1)


if __name__ == "__main__":
    main()
