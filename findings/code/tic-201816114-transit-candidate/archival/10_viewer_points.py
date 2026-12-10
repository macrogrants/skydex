"""D11 step 10: 20-minute phase bins within 6 h of mid-transit from every recovered sector (cutout photometry, 1-day running-median
detrend, native cadence), on the fitted ephemeris; mean and standard error per bin, in ppt. Usage: 10_viewer_points.py <tic>"""
import sys, json, numpy as np, lcm
from stars import STARS
tic = sys.argv[1]; C = STARS[tic]; F = json.load(open(f"fit_{tic}.json")); fp = F["density_prior"]; P, T0 = fp["P_d"][0], fp["T0_btjd"][0]; lcm.BIN = 0.0; H, Y = [], []
for src, sec in C["lcs"]:
    if sec not in F["sectors_with_recovery"]: continue
    z = np.load(f"lc/{tic}_{src}_{sec}.npz"); t, y = lcm.detrend(z["t"], z["f"].astype(float)); k = np.abs(y - np.median(y)) < 8 * lcm.rsig(y); H.append(((t[k] - T0 + 0.5 * P) % P - 0.5 * P) * 24); Y.append(1e3 * y[k])
H, Y = np.concatenate(H), np.concatenate(Y); bw = 1 / 3; pts = []
for c in np.arange(-6 + bw / 2, 6, bw):
    m = np.abs(H - c) < bw / 2
    if m.sum() >= 5: pts.append([round(float(c / 24 / P), 5), round(float(Y[m].mean()), 2), round(float(Y[m].std() / np.sqrt(m.sum())), 2)])
json.dump(pts, open(f"viewer_points_{tic}.json", "w")); print(len(pts), pts[16:20])
