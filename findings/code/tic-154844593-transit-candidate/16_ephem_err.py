"""D9 step 16: rough ephemeris uncertainty: half-width of the central BLS peak at half its height above the median
(a bound, not a fit error), and the mid-transit time of the last observed epoch. Usage: 16_ephem_err.py <resdir>"""
import sys, json, numpy as np, lcm
from astropy.timeseries import BoxLeastSquares
res = sys.argv[1]; C = json.load(open(res + "/candidate.json")); z = np.load(res + "/vet.npz"); t, y = z["t"], z["y"].astype(float)
P, dur = C["period_d"], C["box_duration_h"] / 24; span = t[-1] - t[0]; step = 0.01 * dur * P / span; g = np.arange(P - 400 * step, P + 400 * step, step)
r = BoxLeastSquares(t, y, dy=np.full(len(t), lcm.rsig(y))).power(g, [dur], objective="likelihood"); pw = np.array(r.power); i = int(np.argmax(pw)); half = pw[i] - 0.5 * (pw[i] - np.median(pw))
lo = i
while lo > 0 and pw[lo] >= half: lo -= 1
hi = i
while hi < len(pw) - 1 and pw[hi] >= half: hi += 1
C["period_halfwidth_d"] = float("%.2g" % (0.5 * (g[hi] - g[lo]))); n = int(np.floor((t[-1] - C["t0_btjd"]) / P)); C["last_epoch"] = n; C["t_last_btjd"] = round(C["t0_btjd"] + n * P, 4)
json.dump(C, open(res + "/candidate.json", "w"), indent=1); print(res, "P half-width", C["period_halfwidth_d"], "last epoch", n, C["t_last_btjd"])
