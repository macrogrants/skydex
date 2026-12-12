"""Step 35: per-sector mid-time check with a trapezoid of the fitted duration (T14 and flat fraction from deep.csv), period held at the
fitted value: chi-square against shift on a grid of +-0.15 d, using the per-sector out-of-transit scatter. Reports the best shift,
the delta chi-square of the zero shift, and the 1-sigma interval (delta chi-square 1), and a global line through the mid-times.
Usage: 35_timing.py <tic> out.json"""
import sys, json, csv, numpy as np
tic = sys.argv[1]; F = json.load(open("deep/fit_%s.json" % tic)); D = {r["tic"]: r for r in csv.DictReader(open("deep/deep.csv"))}[tic]
P, t0 = F["P"], F["t0"]; T14, ff = float(D["trap_T14_d"]), float(D["trap_flat_fraction"]); dep = float(D["depth"])
z = np.load("deep/lc_%s.npz" % tic); T, Fx, SC = z["t"], z["f"].astype(float), z["sc"]
def model(dt, d):
    a = np.abs(dt); fl = 0.5 * T14 * ff; ed = 0.5 * T14
    return 1 - d * np.clip((ed - a) / max(ed - fl, 1e-4), 0, 1)
out = dict(tic=int(tic), P=P, t0=t0, sectors=[]); sh = np.arange(-0.15, 0.15001, 0.001)
for s in np.unique(SC):
    m = SC == s; t, f = T[m], Fx[m]; dt = ((t - t0 + 0.5 * P) % P) - 0.5 * P; k = np.abs(dt) < 0.4
    sig = np.std(f[k & (np.abs(dt) > T14)]); c2 = []
    for x in sh:
        y = f[k]; mo = model(dt[k] - x, dep); c2.append(np.sum(((y - mo) / sig) ** 2))
    c2 = np.array(c2); j = int(np.argmin(c2)); ok = sh[c2 <= c2[j] + 1]; i0 = int(np.argmin(np.abs(sh)))
    n0 = round((np.median(t) - t0) / P)
    out["sectors"].append(dict(sector=int(s), epoch=int(n0), best_shift_min=round(1440 * sh[j], 1), lo_min=round(1440 * ok.min(), 1), hi_min=round(1440 * ok.max(), 1), dchi2_zero_shift=round(float(c2[i0] - c2[j]), 1), dchi2_no_transit=round(float(np.sum(((f[k] - 1) / sig) ** 2) - c2[j]), 1)))
    print(json.dumps(out["sectors"][-1]))
E = np.array([o["epoch"] for o in out["sectors"]]); X = np.array([o["best_shift_min"] for o in out["sectors"]]); W = np.array([max((o["hi_min"] - o["lo_min"]) / 2, 1) for o in out["sectors"]])
A = np.vstack([E, np.ones(len(E))]).T; c = np.linalg.lstsq(A / W[:, None], X / W, rcond=None)[0]; r = (X - A @ c) / W
out["line"] = dict(dP_min_per_epoch=round(float(c[0]), 4), dt0_min=round(float(c[1]), 2), chi2=round(float(np.sum(r ** 2)), 1), dof=len(E) - 2)
out["zero_line_chi2"] = round(float(np.sum((X / W) ** 2)), 1)
print(json.dumps({k: v for k, v in out.items() if k != "sectors"})); json.dump(out, open(sys.argv[2], "w"), indent=1)
