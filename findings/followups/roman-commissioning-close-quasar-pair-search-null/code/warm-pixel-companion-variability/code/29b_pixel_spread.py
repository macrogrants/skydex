"""Rule FA4, second part (written with FA4, before running): for companions the detector test cannot reach (one detector
per filter), the search detections of the companion (sel/detections.parquet, within 0.08 arcsec of the confirmed offset)
are joined to the cutout metadata (detector, predicted pixel of the primary). A fixed bad pixel stays at one detector
pixel, so it cannot be detected at the same sky offset in exposures whose pointing differs by >= 2 pixels. Reported per
companion: number of detections, detectors, and the largest pixel spread of the primary among detections on one detector.
usage: 29b_pixel_spread.py -> work/qsopair/sel/open_cases/pixel_spread.csv"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import json, numpy as np, pandas as pd
W = "work/qsopair"; OUT = W + "/sel/open_cases"
V = pd.read_csv(W + "/sel/checks/verdicts.csv"); D = pd.read_parquet(W + "/sel/detections.parquet")
D["file"] = D.cid.str.rsplit(":", n=1).str[0]; D["row"] = D.cid.str.rsplit(":", n=1).str[1].astype(int)
meta = {}
def getmeta(f):
    if f not in meta: meta[f] = pd.read_parquet(W + "/" + f + ".parquet")
    return meta[f]
# offsets of the companion relative to the primary: from the dossier position file
rows = []
for t in V.itertuples():
    pj = W + "/cand/%s/pos.json" % t.tag
    if not os.path.exists(pj): rows.append(dict(tag=t.tag, result="NOT CHECKED: no pos.json")); continue
    p = json.load(open(pj)); oE, oN = p["oE"], p["oN"]
    # candidate detections: same offset within 0.08 arcsec; restrict to cutouts of this object
    d = D[np.hypot(D.dE - oE, D.dN - oN) < 0.08]
    recs = []
    for r in d.itertuples():
        m = getmeta(r.file)
        if r.row >= len(m): continue
        x = m.iloc[r.row]
        if x.oid != t.oid: continue
        recs.append(dict(exp=x.exp, det=x.det, filt=x.filt, x=x.xpred, y=x.ypred, start=x.start))
    R = pd.DataFrame(recs)
    if R.empty: rows.append(dict(tag=t.tag, open="unclassified" in t.outcome, n_det=0, result="no search detection found by the join")); continue
    R = R.drop_duplicates("exp")
    spread = max(float(np.hypot(g.x.max() - g.x.min(), g.y.max() - g.y.min())) for _, g in R.groupby("det"))
    rows.append(dict(tag=t.tag, open="unclassified" in t.outcome, n_det=len(R), detectors=" ".join(sorted(R.det.unique())), filters=" ".join(sorted(R.filt.unique())),
                     max_pixel_spread_one_detector=round(spread, 2),
                     result="fixed pixel excluded (detections >= 2 px apart on one detector)" if spread >= 2 else ("several detectors" if R.det.nunique() > 1 else "fixed pixel NOT excluded")))
S = pd.DataFrame(rows); S.to_csv(OUT + "/pixel_spread.csv", index=False)
pd.set_option("display.width", 250)
print(S.groupby(["open", "result"]).size()); print(S[S.open == True].to_string(index=False))
