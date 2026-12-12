"""Rule FA4 (RULES_followup, 2026-12-12T15:10Z): is a grade-1 companion bound to one detector?
usage: 29_detector_check.py  -> work/qsopair/sel/open_cases/detector_check.csv, detector_check_cells.csv"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd
W = "work/qsopair"; OUT = W + "/sel/open_cases"
V = pd.read_csv(W + "/sel/checks/verdicts.csv")
rows = []; cells = []
for t in V.itertuples():
    oid = t.oid; fn = W + "/cand/var_%s/phot.csv" % oid; src = "var"
    if not os.path.exists(fn): fn = W + "/cand/%s/phot.csv" % t.tag; src = "g1"
    r = dict(tag=t.tag, outcome=t.outcome, open="unclassified" in t.outcome, source=src)
    if not os.path.exists(fn): r["result"] = "NOT CHECKED: no per-exposure fit"; rows.append(r); continue
    P = pd.read_csv(fn); P = P[P.ok & P.f2.notna() & (P.nbad_core == 0)]
    C = []
    for (filt, det), x in P.groupby(["filt", "det"]):
        f = x.f2.mean(); e = max(np.sqrt((x.e2 ** 2).sum()) / len(x), x.f2.std() / np.sqrt(len(x)) if len(x) > 1 else 0)
        C.append(dict(tag=t.tag, filt=filt, det=det, n=len(x), f2=f, e2=e, snr=f / e if e > 0 else np.nan))
    C = pd.DataFrame(C); cells += C.to_dict("records")
    r["n_exp"] = len(P); r["n_detectors"] = int(P.det.nunique()); flagged = []; multi = False
    for filt, g in C.groupby("filt"):
        if len(g) < 2: continue
        multi = True
        for a in g.itertuples():
            for b in g.itertuples():
                if a.det == b.det or a.snr < 5: continue
                if b.f2 < a.f2 / 3 and (a.f2 - b.f2) / np.hypot(a.e2, b.e2) >= 5:
                    flagged.append("%s: %s %.0f+-%.0f vs %s %.0f+-%.0f" % (filt, a.det, a.f2, a.e2, b.det, b.f2, b.e2))
    r["detail"] = "; ".join(flagged)
    r["result"] = "DETECTOR-BOUND" if flagged else ("consistent across detectors" if multi else "not testable: one detector per filter")
    rows.append(r)
R = pd.DataFrame(rows); R.to_csv(OUT + "/detector_check.csv", index=False); pd.DataFrame(cells).round(3).to_csv(OUT + "/detector_check_cells.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 140)
print(R.groupby(["open", "result"]).size())
print(R[R.result != "consistent across detectors"][["tag", "open", "n_exp", "n_detectors", "result", "detail"]].to_string(index=False))
