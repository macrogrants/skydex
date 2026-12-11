"""Blind recovery of the positive controls: every OGLE/KMTNet 2026 event of work/bulge2/known_events.csv and the
published candidate S00200, looked up in the frozen catalogue-stage selection.
For each: nearest master star within 0.5", its measured changes next to the predicted ones, and the cut at which it
drops out of classes A, B, C.  Output: work/bulge2/known_recovery.csv, known_recovery_summary.txt"""
import os, sys, importlib, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
S = importlib.import_module("07_select"); F6 = importlib.import_module("06_forced"); TJ = F6.TJ
SUF = "_bright" if os.environ.get("BULGE2_CHANNEL", "") == "bright" else ""      # bright channel (amendment 3): not a blind result
K = pd.read_csv(os.path.join(WORK, "known_events.csv"))
K = pd.concat([K, pd.DataFrame([dict(name="S00200 (Skydex roman-j174700-285411)", survey="Roman", ra=266.753121, dec=-28.903165, group=-1, pred_dm_max=np.nan, pred_pair="")])], ignore_index=True)
cache = {}
rows = []
for k in K.itertuples():
    ix = int(np.floor((k.ra - TJ["RA0"]) * C0 / TJ["TS"])); iy = int(np.floor((k.dec - TJ["DEC0"]) / TJ["TS"]))
    best = None
    for dx in (0, -1, 1):
        for dy in (0, -1, 1):
            t = f"{ix+dx}_{iy+dy}"
            if t not in cache:
                d = S.load(t) if os.path.exists(os.path.join(S.TILES, t + ".npz")) else None
                cache[t] = None if d is None else (d, S.class_A(d, "real"), S.class_B(d, "E2"), S.class_C(d, "real"))
            if cache[t] is None:
                continue
            d = cache[t][0]
            sep = np.hypot((d["ra"] - k.ra) * np.cos(np.radians(k.dec)), d["dec"] - k.dec) * 3600
            i = int(sep.argmin())
            if sep[i] < 0.5 and (best is None or sep[i] < best[2]):
                best = (t, i, sep[i])
    r = dict(name=k.name, group=k.group, ra=k.ra, dec=k.dec, pred_dm_max=k.pred_dm_max, pred_pair=k.pred_pair, Ibase=getattr(k, "Ibase", np.nan), tE=getattr(k, "tE", np.nan), u0=getattr(k, "u0", np.nan),
             pred_F213_E3E5=getattr(k, "dm_F213_E3E5", np.nan), pred_F213_E2E3=getattr(k, "dm_F213_E2E3", np.nan), pred_F213_E2E5=getattr(k, "dm_F213_E2E5", np.nan), pred_E1E2=getattr(k, "dm_F146_E1E2", np.nan))
    if best is None:
        r["in_master"] = False; rows.append(r); continue
    t, i, sep = best; d, a, b, c = cache[t]
    r.update(in_master=True, tile=t, idx=i, sep=sep, ref_F213=d["ref_F213"][i], nn_d=d["nn_d"][i], in_sample=bool(S.sample(d)[i]),
             obs_F213_E3E5=a["D213"][i], obs_F184_E3E5=a["D184"][i], obs_F062_E3E5=a["D062"][i], sig213=a["s213"][i],
             obs_F213_E2E3=d["r_F213_E3"][i] - d["r_F213_E2"][i], obs_F213_E2E5=d["r_F213_E5"][i] - d["r_F213_E2"][i],
             obs_F146_E1E2=c["D146"][i], obs_F213_E1E2=d["r_F213_E2"][i] - d["r_F213_E1"][i],
             n213=f"{d['n_F213_E1'][i]}/{d['n_F213_E2'][i]}/{d['n_F213_E3'][i]}/{d['n_F213_E5'][i]}", nt213=f"{d['nt_F213_E1'][i]}/{d['nt_F213_E2'][i]}/{d['nt_F213_E3'][i]}/{d['nt_F213_E5'][i]}")
    r["A_last"] = max([s for s in ("a0", "a1", "a2", "a3", "a4", "a5", "a6") if a[s][i]], default="-")
    r["B_last"] = max([s for s in ("b0", "b1", "b2", "b3", "b4") if b[s][i]], default="-")
    r["C_last"] = max([s for s in ("c0", "c1") if c[s][i]], default="-")
    r["recovered"] = (r["A_last"] == "a6") or (r["B_last"] == "b4") or (r["C_last"] == "c1")
    rows.append(r)
R = pd.DataFrame(rows); R["recovered"] = R.recovered.fillna(False).astype(bool); R.to_csv(os.path.join(WORK, "known_recovery" + SUF + ".csv"), index=False)
pd.set_option("display.width", 260); pd.set_option("display.max_rows", 500)
E = R[R.group >= 0]
g = E.groupby("group").agg(pred=("pred_dm_max", lambda x: np.mean(np.abs(x))), pred35=("pred_F213_E3E5", lambda x: np.nanmean(np.abs(x))), in_master=("in_master", "max"), in_sample=("in_sample", lambda x: bool(np.nansum(x.astype(float)) > 0)),
                             recovered=("recovered", "max"), names=("name", lambda x: " = ".join(x)))
lines = []
for lab, col in (("largest predicted same-filter change over any covered date pair (includes the smeared 09-15/16 night)", "pred"), ("predicted F213 change 10-08 -> 10-19 (class A pair)", "pred35")):
    lines.append(lab)
    for thr in (0.1, 0.3, 1.0):
        s = g[g[col] > thr]
        lines.append(f"  > {thr} mag: {len(s)} unique events; in master list {int(s.in_master.sum())}; in sample {int(s.in_sample.sum())}; recovered blind {int(s.recovered.sum())}")
lines.append("S00200: " + R[R.group == -1][["in_master", "sep", "ref_F213", "obs_F213_E3E5", "obs_F184_E3E5", "obs_F213_E2E3", "obs_F146_E1E2", "A_last", "B_last", "C_last", "recovered"]].to_string(index=False))
open(os.path.join(WORK, "known_recovery_summary" + SUF + ".txt"), "w").write("\n".join(lines) + "\n"); print("\n".join(lines))
cols = ["name", "Ibase", "tE", "pred_dm_max", "pred_pair", "in_master", "ref_F213", "in_sample", "pred_F213_E3E5", "obs_F213_E3E5", "obs_F184_E3E5", "pred_F213_E2E3", "obs_F213_E2E3", "pred_E1E2", "obs_F146_E1E2", "n213", "A_last", "B_last", "C_last", "recovered"]
print(R[(np.abs(R.pred_dm_max) > 0.1) | (R.group == -1)][[c for c in cols if c in R]].round(3).to_string(index=False))
