"""Pixel-level check of the positive controls: forced photometry (06_forced.py) of every 2026 OGLE/KMTNet event with a
predicted same-filter change above 0.1 mag, compared with the survey prediction (unblended point-lens model) for each
date pair.  'seen' = same sign as predicted and >= 3 sigma in the 0.4" aperture (which also holds neighbours, so
amplitudes are diluted for faint, blended sources).
Output: work/bulge2/known_pixel.csv"""
import os, sys, importlib, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
S34 = importlib.import_module("15_s3s4")
K = pd.read_csv(os.path.join(WORK, "known_events.csv"))
# one row per event: OGLE and KMTNet listings of the same event are grouped and the group counted by the mean |prediction|, as in 11_recover.py
K["gpred"] = K.groupby("group").pred_dm_max.transform(lambda x: np.mean(np.abs(x))); K = K[K.gpred > 0.1].sort_values("pred_dm_max", key=np.abs, ascending=False).drop_duplicates("group")
R = pd.read_csv(os.path.join(WORK, "known_recovery.csv")).drop_duplicates("group").set_index("group")
rows = []
for k in K.itertuples():
    tid = k.name.replace("-2026-BLG-", "26_"); p = os.path.join(WORK, "forced", tid + "_epoch.csv")
    r = dict(name=k.name, Ibase=k.Ibase, tE=k.tE, u0=k.u0, in_master=bool(R.in_master.get(k.group, False)), ref_F213=R.ref_F213.get(k.group, np.nan), catalogue_recovered=bool(R.recovered.get(k.group, False)))
    if not os.path.exists(p):
        r["pixel"] = "no data"; r["gpred"] = k.gpred; rows.append(r); continue
    E = pd.read_csv(p); seen = []
    for f, e1, e2 in (("F213", "E3", "E5"), ("F184", "E3", "E5"), ("F213", "E2", "E3"), ("F213", "E2", "E5"), ("F146", "E1", "E2"), ("F213", "E1", "E2")):
        pred = -2.5 * np.log10(getattr(k, "A_" + e2) / getattr(k, "A_" + e1))
        a = E[(E.filt == f) & (E.ep == e1)]; b = E[(E.filt == f) & (E.ep == e2)]
        if not len(a) or not len(b):
            continue
        fa, fb, ea, eb = a.f04.iloc[0], b.f04.iloc[0], a.e04.iloc[0], b.e04.iloc[0]
        if not (fa > 0 and fb > 0):
            continue
        d = -2.5 * np.log10(fb / fa); e = 1.0857 * np.hypot(ea / fa, eb / fb)
        r[f"pred_{f}_{e1}{e2}"] = pred; r[f"pix_{f}_{e1}{e2}"] = d; r[f"err_{f}_{e1}{e2}"] = e
        if abs(pred) > 0.1:
            seen.append(bool(np.sign(d) == np.sign(pred) and abs(d) > 3 * e))
    r["n_pairs_pred_gt_0.1"] = len(seen); r["n_pairs_seen"] = int(sum(seen)); r["pixel"] = "seen" if seen and sum(seen) >= max(1, len(seen) // 2) and sum(seen) > 0 else ("not seen" if seen else "no covered pair")
    r["pred_dm_max"] = k.pred_dm_max; r["gpred"] = k.gpred
    rows.append(r)
T = pd.DataFrame(rows); T.to_csv(os.path.join(WORK, "known_pixel.csv"), index=False)
pd.set_option("display.width", 260); pd.set_option("display.max_columns", 40)
c = ["name", "Ibase", "pred_dm_max", "in_master", "ref_F213", "catalogue_recovered", "pixel", "n_pairs_pred_gt_0.1", "n_pairs_seen", "pred_F213_E3E5", "pix_F213_E3E5", "err_F213_E3E5", "pix_F184_E3E5", "pred_F146_E1E2", "pix_F146_E1E2", "err_F146_E1E2"]
print(T[[x for x in c if x in T]].round(3).to_string(index=False))
print(T.pixel.value_counts().to_dict())
for thr in (0.1, 0.3, 1.0):
    s = T[T.gpred > thr]; print(f"predicted > {thr}: {len(s)} events; seen at pixel level {int((s.pixel == 'seen').sum())}; recovered blind by the catalogue selection {int(s.catalogue_recovered.sum())}")
