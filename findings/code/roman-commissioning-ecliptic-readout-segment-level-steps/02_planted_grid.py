"""muse_eclipticgain 02_planted_grid: Stage A planted recovery (RULES
'Stage A planted tests'). Plants into f grids of ALL units of the target
group (post-plane, pre-profile) through the IDENTICAL group_pipeline.
Target: first MEASURABLE group in sorted (prog,texp_class,filt,det)
order. Null: next measurable group. Amplitudes identical to kepgain.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eclipticgain_lib as L

W = "work/muse_eclipticgain"


def group_recs(prog, texp, filt, det):
    fr = L.load_frames_ok()
    return fr[(fr["prog"] == prog) & (fr["texp_class"] == texp) &
              (fr["filt"] == filt) & (fr["det"] == det)].sort_values("unit_id").to_dict("records")


def run_with_plant(recs, delta):
    df_f, _, _ = L.load_group_frames(recs)
    dfp = {u: [g + delta[None, :] for g in grids] for u, grids in df_f.items()}
    return L.group_pipeline(dfp, "col")


def main():
    cen = pd.read_csv(f"{W}/census.csv")
    meas = cen[cen["measurable"]].sort_values(["prog", "texp_class", "filt", "det"]).reset_index(drop=True)
    assert len(meas) >= 2
    t, tn = meas.iloc[0], meas.iloc[1]
    key = f"{int(t.prog)}_{t.texp_class}_{t.filt}_{t.det}"
    recs = group_recs(int(t.prog), t.texp_class, t.filt, t.det)
    base = L.group_pipeline(L.load_group_frames(recs)[0], "col")
    rows = []
    dA = 2e-3 * (-1.0) ** np.arange(32)
    expA = dA[1:] - dA[:-1]
    pA = run_with_plant(recs, dA)
    rec_SL = pA["SL"] - base["SL"]
    ok = np.isfinite(rec_SL) & np.isfinite(expA)
    corrA = float(np.corrcoef(rec_SL[ok], expA[ok])[0, 1])
    ratA = float(L.rms(rec_SL) / L.rms(expA))
    rows.append(dict(plant="A_alternating_2e-3", group=key, corr=corrA, rms_ratio=ratA,
                     passed=bool(corrA >= 0.9 and 0.5 <= ratA <= 2.0)))
    dB = np.zeros(32); dB[16] = 4e-3
    expB = dB[1:] - dB[:-1]
    pB = run_with_plant(recs, dB)
    rec_SL = pB["SL"] - base["SL"]
    ok = np.isfinite(rec_SL) & np.isfinite(expB)
    corrB = float(np.corrcoef(rec_SL[ok], expB[ok])[0, 1])
    ratB = float(L.rms(rec_SL) / L.rms(expB))
    rows.append(dict(plant="B_pedestal_4e-3_ch16", group=key, corr=corrB, rms_ratio=ratB,
                     passed=bool(corrB >= 0.9 and 0.5 <= ratB <= 2.0)))
    keyn = f"{int(tn.prog)}_{tn.texp_class}_{tn.filt}_{tn.det}"
    recs_n = group_recs(int(tn.prog), tn.texp_class, tn.filt, tn.det)
    base_n = L.group_pipeline(L.load_group_frames(recs_n)[0], "col")
    pN = run_with_plant(recs_n, np.zeros(32))
    dRMS = float(L.rms(pN["SL"] - base_n["SL"]))
    rows.append(dict(plant="null_zero", group=keyn, corr=np.nan, rms_ratio=np.nan,
                     differential_rms=dRMS, passed=bool(dRMS < 1e-12)))
    df = pd.DataFrame(rows)
    df.to_csv(f"{W}/planted_grid.csv", index=False)
    lines = [f"planted target group: {key} (first measurable, sorted); null group: {keyn}",
             f"Plant A alternating 2e-3: corr {corrA:.3f}, rms ratio {ratA:.3f} -> {'PASS' if rows[0]['passed'] else 'FAIL'} (frozen corr>=0.9, ratio [0.5,2])",
             f"Plant B pedestal 4e-3 ch16: corr {corrB:.3f}, rms ratio {ratB:.3f} -> {'PASS' if rows[1]['passed'] else 'FAIL'}",
             f"Null plant on {keyn}: differential rms {dRMS:.3e} -> {'PASS' if rows[2]['passed'] else 'FAIL'}"]
    txt = "\n".join(lines)
    open(f"{W}/planted_grid_report.txt", "w").write(txt + "\n")
    print(txt)
    sys.exit(0 if all(r["passed"] for r in rows) else 1)


if __name__ == "__main__":
    main()
