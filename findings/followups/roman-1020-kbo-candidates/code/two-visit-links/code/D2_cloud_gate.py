"""D2 (RULES_D_2026-12-12.txt): cloud gate. For every object X of field r141 with orbit clouds (C1 sets T and B) and every track Y
found on the other date (SH objects and, by amendment D-1, the two unpublished 10-24 movers tracklets), X's samples are propagated
two-body (clib.predict, light time) to the mean time of Y's positions, seen from Roman (state from Y's exposure metadata, moved
linearly to that time). Reported: smallest separation of any sample from Y's attributable position; among samples within 10 arcsec
the smallest rate difference (max of the two axes); GATE PASS if some sample is within 2.0 arcsec and 0.05 arcsec/h in each axis.
-> work/satellite/D/D2_gate.csv, D2_gate.txt"""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, "code/satellite")
import numpy as np, pandas as pd, clib
A = ["048", "054", "055", "056", "057", "061", "S5_004", "S5_020"]; B = ["049", "050", "051", "053", "058", "059", "060"]
def obsf(k):
    if k.startswith("S5"): return "work/satellite/D/1020_1024_r141_%s_obs.csv" % k
    c = "work/satellite/C/SH-R1020-%s_obs.csv" % k; return c if os.path.exists(c) else "work/satellite/D/SH-R1020-%s_obs.csv" % k
def attr(k):
    o = pd.read_csv(obsf(k)); t0 = o.mjd.mean(); ra0, de0 = o.ra.mean(), o.dec.mean(); x, y = clib.tangent(o.ra.values, o.dec.values, ra0, de0); dt = (o.mjd.values - t0) * 24
    cx = np.polyfit(dt, x * 3600, 1); cy = np.polyfit(dt, y * 3600, 1); i = int(np.argmin(np.abs(o.mjd.values - t0)))
    R = o[["Rx", "Ry", "Rz"]].values[i] + o[["Vx", "Vy", "Vz"]].values[i] * (t0 - o.mjd.values[i]); V = o[["Vx", "Vy", "Vz"]].values[i]
    return dict(t0=t0, ra0=ra0, de0=de0, x=cx[1], y=cy[1], rE=cx[0], rN=cy[0], R=R, V=V, mag=o.mag.median())
rows = []
for X in A + B:
    if X.startswith("S5") or not os.path.exists("work/satellite/C/SH-R1020-%s_cloud_B.npz" % X): rows.append(dict(X=X, note="no cloud")); continue
    Ys = B if X in A else A
    for Y in Ys:
        y = attr(Y); r = dict(X=X, Y=Y)
        for fam in ("T", "B"):
            z = np.load("work/satellite/C/SH-R1020-%s_cloud_%s.npz" % (X, fam)); ra, dec, rE, rN, _, _ = clib.predict(z["r"], z["v"], z["temit"], y["t0"], y["R"], y["V"])
            px, py = clib.tangent(ra, dec, y["ra0"], y["de0"]); d = np.hypot(px * 3600 - y["x"], py * 3600 - y["y"]); dr = np.maximum(np.abs(rE - y["rE"]), np.abs(rN - y["rN"]))
            near = d < 10; r["%s_min_sep" % fam] = d.min(); r["%s_n_within10" % fam] = int(near.sum()); r["%s_min_drate_within10" % fam] = dr[near].min() if near.any() else np.nan
            r["%s_pass" % fam] = bool(((d < 2.0) & (np.abs(rE - y["rE"]) < 0.05) & (np.abs(rN - y["rN"]) < 0.05)).any())
        r["gate"] = r["T_pass"] or r["B_pass"]; rows.append(r)
G = pd.DataFrame(rows); G.to_csv("work/satellite/D/D2_gate.csv", index=False)
txt = "D2 cloud gate (two-body, catalogue only; pass = a sample of T or B within 2 arcsec and 0.05 arcsec/h of the other-date track)\n" + G.to_string(index=False, float_format=lambda v: "%.3f" % v) + "\n"
txt += "\npairs passing: %d of %d tested\n" % (int(G.gate.fillna(False).sum()), int(G.gate.notna().sum()))
open("work/satellite/D/D2_gate.txt", "w").write(txt); print(txt)
