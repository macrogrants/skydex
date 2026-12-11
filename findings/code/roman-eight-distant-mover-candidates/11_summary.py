"""Collect the real-versus-control count tables of every searched stare.
usage: 11_summary.py [tier=S5]  -> work/movers/counts_all_<tier>.csv (one row per stare and case), counts_by_stare_<tier>.csv"""
import sys, os, json, glob, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mlib
tier = sys.argv[1] if len(sys.argv) > 1 else "S5"; CFG = mlib.stares(); rows = []; per = []
for stare, cfg in CFG.items():
    f = "%s/search/%s_%s_summary.json" % (mlib.W, stare, tier)
    if not os.path.exists(f): per.append(dict(stare=stare, status="no summary")); continue
    S = json.load(open(f)); nm = S["NMIN"]; R = S["real"]; C = pd.DataFrame(S["controls"]); ex = pd.DataFrame(cfg["exps"]); nb = nm - 1 if (nm and nm - 1 >= 4) else None
    for r in [R] + S["controls"]: rows.append(dict(stare=stare, **r))
    g = lambda d, k: d.get(k, 0) if k in d else 0
    sh = C[C.case.str.startswith("SHUF")]; di = C[C.case.str.startswith("DISP")]; mi = C[C.case == "MIRR"]
    per.append(dict(stare=stare, ecl_lat=round(cfg["ecl_lat"], 1), elong=round(cfg["elong"], 1), n_exp=len(ex), span_h=round(cfg["span_h"], 2), n_det=S["n_det"], NMIN=nm,
                    real_T=R["T"], real_TM=R["TM"], real_TMB=R["TMB"], real_n4=g(R, "n>=4"), real_nmin=g(R, "n>=%d" % nm) if nm else np.nan,
                    shuf_TMB=round(sh.TMB.mean(), 1), shuf_n4=round(sh["n>=4"].mean(), 2), shuf_nmin=round(sh["n>=%d" % nm].mean(), 2) if nm else np.nan,
                    disp_TMB=round(di.TMB.mean(), 1), disp_n4=round(di["n>=4"].mean(), 2), mirr_TMB=int(mi.TMB.iloc[0]), mirr_n4=int(mi["n>=4"].iloc[0]), mirr_nmin=int(mi["n>=%d" % nm].iloc[0]) if nm else np.nan,
                    ctrl_mean_nmin=round(C["n>=%d" % nm].mean(), 2) if nm else np.nan, gradeA=S["n_survivors"], gradeB=S.get("n_gradeB", 0), gradeB_expected_false=round(S.get("gradeB_expected_false", np.nan), 2)))
pd.DataFrame(rows).to_csv("%s/counts_all_%s.csv" % (mlib.W, tier), index=False); P = pd.DataFrame(per); P.to_csv("%s/counts_by_stare_%s.csv" % (mlib.W, tier), index=False)
pd.set_option("display.width", 320); pd.set_option("display.max_columns", 50); print(P.to_string(index=False))
