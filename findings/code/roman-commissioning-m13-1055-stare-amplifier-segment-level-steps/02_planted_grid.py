"""muse_m13gain 02_planted_grid: Stage A planted recovery through the IDENTICAL
pipeline (RULES.md frozen 2026-12-14T15:18Z).

Target: first MEASURABLE PRIMARY group in sorted (filt, det) order
(expected F087 wfi01). Plants added to the f grids of ALL its dates
(post-plane, pre-profile): A alternating delta(j) = 4e-3 * (-1)^j
(expected steps +-8e-3); B single pedestal delta(16) = 8e-3 (expected
+8e-3 at boundary 15, -8e-3 at 16); null plant delta = 0 on the next
measurable primary group (differential RMS ~ 0 by construction).
Amplitudes are 2x the deepgain values (frozen in RULES: larger residual
scales + fewer dates in this field). PASS iff corr >= 0.9 AND RMS ratio
in [0.5, 2.0]. Planted failure voids any STEP-PATTERN claim.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m13gain_lib as L

W = "work/muse_m13gain"
PA = 4e-3   # alternating per-channel amplitude (frozen)
PB = 8e-3   # pedestal amplitude (frozen)


def run_group(recs):
    keys, G_list, f_list, fb_list, fc_list, gfi_list = L.load_group_arrays(recs)
    df_f = {}
    for k, f in zip(keys, f_list):
        df_f.setdefault(k, []).append(f)
    return L.group_pipeline(df_f, "col")


def main():
    cen = pd.read_csv(f"{W}/census.csv")
    frames = L.load_frames()
    prim = cen[(cen["group_class"] == "primary") & (cen["measurable"])]
    prim = prim.sort_values(["filt", "det"])
    if not len(prim):
        print("no measurable primary group: planted test cannot run", flush=True)
        sys.exit(1)
    tgt = prim.iloc[0]
    nullg = prim.iloc[1] if len(prim) > 1 else None

    def group_recs(filt, det):
        g = frames[(frames["filt"] == filt) & (frames["det"] == det)]
        return g.sort_values(["date", "start", "exp"]).to_dict("records")

    recs = group_recs(tgt["filt"], tgt["det"])
    base = run_group(recs)
    out = dict(target=f"{tgt['filt']}_{tgt['det']}", n_dates=base["n_dates"],
               n_bound=base["n_bound"])

    # Plant A: alternating +-PA per channel (block column j ~ channel j)
    deltaA = PA * (-1.0) ** np.arange(32)
    recs_sorted = sorted(recs, key=lambda r: (str(r["date"]), str(r["start"])))
    date_of = [str(r["date"]) for r in recs_sorted]
    _, _, f_list, _, _, _ = L.load_group_arrays(recs_sorted)
    fA = []
    for f in f_list:
        fA.append(f + deltaA[None, :])
    dA = {}
    for k, f in zip(date_of, fA):
        dA.setdefault(k, []).append(f)
    plA = L.group_pipeline(dA, "col")
    expA = np.array([PA * ((-1.0) ** (c + 1) - (-1.0) ** c) for c in range(31)])
    diffA = plA["SL"] - base["SL"]
    m = base["valid_b"]
    out["A_corr"] = L.pear(np.where(m, diffA, np.nan), np.where(m, expA, np.nan))
    out["A_ratio"] = L.rms(np.where(m, diffA, np.nan)) / L.rms(np.where(m, expA, np.nan))
    out["A_pass"] = bool(out["A_corr"] >= 0.9 and 0.5 <= out["A_ratio"] <= 2.0)

    # Plant B: single pedestal +PB at channel 16
    deltaB = np.zeros(32)
    deltaB[16] = PB
    fB = [f + deltaB[None, :] for f in f_list]
    dB = {}
    for k, f in zip(date_of, fB):
        dB.setdefault(k, []).append(f)
    plB = L.group_pipeline(dB, "col")
    expB = np.zeros(31)
    expB[15] = PB
    expB[16] = -PB
    diffB = plB["SL"] - base["SL"]
    out["B_corr"] = L.pear(np.where(m, diffB, np.nan), np.where(m, expB, np.nan))
    out["B_ratio"] = L.rms(np.where(m, diffB, np.nan)) / L.rms(np.where(m, expB, np.nan))
    out["B_pass"] = bool(out["B_corr"] >= 0.9 and 0.5 <= out["B_ratio"] <= 2.0)

    # Null plant: delta = 0 on the next measurable primary group
    out["null_group"] = ""
    out["null_rms"] = np.nan
    out["null_pass"] = False
    if nullg is not None:
        recsN = group_recs(nullg["filt"], nullg["det"])
        baseN = run_group(recsN)
        plN = run_group(recsN)  # identical to baseN by construction
        mN = baseN["valid_b"]
        out["null_group"] = f"{nullg['filt']}_{nullg['det']}"
        out["null_rms"] = L.rms(np.where(mN, plN["SL"] - baseN["SL"], np.nan))
        out["null_pass"] = bool(out["null_rms"] == 0.0)

    out["all_pass"] = bool(out["A_pass"] and out["B_pass"] and out["null_pass"])
    pd.DataFrame([out]).to_csv(f"{W}/planted_grid.csv", index=False)
    lines = [f"planted target group {out['target']} (n_dates {out['n_dates']}, "
             f"{out['n_bound']} boundaries)",
             f"Plant A alternating +-{PA:.0e} per channel: corr {out['A_corr']:.3f}, "
             f"RMS ratio {out['A_ratio']:.3f} -> {'PASS' if out['A_pass'] else 'FAIL'} "
             f"(frozen corr>=0.9, ratio [0.5,2])",
             f"Plant B pedestal {PB:.0e} at channel 16: corr {out['B_corr']:.3f}, "
             f"RMS ratio {out['B_ratio']:.3f} -> {'PASS' if out['B_pass'] else 'FAIL'}",
             f"Null plant on {out['null_group']}: differential RMS {out['null_rms']:.3e} "
             f"-> {'PASS' if out['null_pass'] else 'FAIL'} (expected exactly 0)",
             f"ALL GRID PLANTS {'PASS' if out['all_pass'] else 'FAIL'}"]
    txt = "\n".join(lines)
    open(f"{W}/planted_grid_report.txt", "w").write(txt + "\n")
    print(txt, flush=True)
    if not out["all_pass"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
