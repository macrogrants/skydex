"""D9 step 11: joint test on archive light curves (QLP, plus aperture photometry from cubes for sectors without QLP):
BLS around the detection period on real and flipped flux; per-epoch depths at the joint ephemeris.
Usage: 11_joint_lc.py <tic> <P> <t0> <dur> <qlp sectors> <cube sectors or -> [halfwidth_frac]"""
import sys, numpy as np, lcm, d9lib, warnings
warnings.filterwarnings("ignore")
from astropy.timeseries import BoxLeastSquares
tic, P0, t00, dur = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]); hw = float(sys.argv[7]) if len(sys.argv) > 7 else 0.003
T, Y, S = [], [], []
for s in [int(x) for x in sys.argv[5].split(",") if x != "-"]:
    z = np.load(f"lc/{tic}_QLP_{s}.npz"); t, y = lcm.detrend(z["t"], z["f"].astype(float)); T.append(t); Y.append(y); S.append(np.full(len(t), s))
for s in [int(x) for x in sys.argv[6].split(",") if x != "-"]:
    z = np.load(f"cube/{tic}_s{s}.npz"); t, f, bg = d9lib.aper_lc(z["t"], z["F"].astype(float), z["xy"]); t, y = lcm.detrend(t, f); T.append(t); Y.append(y); S.append(np.full(len(t), s))
t = np.concatenate(T); y = np.concatenate(Y); sc = np.concatenate(S); o = np.argsort(t); t, y, sc = t[o], y[o], sc[o]
k = np.abs(y - np.median(y)) < 6 * lcm.rsig(y); print("clipped", (~k).sum(), "points beyond 6 sigma (both signs)"); t, y, sc = t[k], y[k], sc[k]; sig = lcm.rsig(y)
span = t[-1] - t[0]; g = np.arange(P0 * (1 - hw), P0 * (1 + hw), 0.05 * dur * P0 / span); durs = np.array([0.7, 1.0, 1.4]) * dur
res = {}
for nm, yy in (("real", y), ("flipped", -y)):
    r = BoxLeastSquares(t, yy, dy=np.full(len(t), sig)).power(g, durs, objective="likelihood"); i = int(np.argmax(r.power)); pw = np.array(r.power)
    res[nm] = (float(r.period[i]), float(r.transit_time[i]), float(r.duration[i]), float(r.depth_snr[i]), float(r.depth[i]), float((pw[i] - np.median(pw)) / (1.4826 * np.median(np.abs(pw - np.median(pw))))))
    print(nm, "best P=%.5f t0=%.4f dur=%.3f bls_snr=%.1f depth=%.2f ppt SDE(local grid)=%.1f  grid n=%d" % (res[nm][0], res[nm][1], res[nm][2], res[nm][3], 1e3 * res[nm][4], res[nm][5], len(g)))
P, t0, d_ = res["real"][:3]; ep = np.round((t - t0) / P).astype(int)
print("joint box: %.2f +- %.2f ppt" % tuple(1e3 * x for x in lcm.box(t, y, P, t0, d_)[:2]))
for s in np.unique(sc): print("  sector", s, "%.2f +- %.2f ppt (n=%d)" % tuple([1e3 * x for x in lcm.box(t, y, P, t0, d_, sc == s)[:2]] + [lcm.box(t, y, P, t0, d_, sc == s)[2]]))
for n in np.unique(ep):
    d, e, m = lcm.box(t, y, P, t0, d_, ep == n)
    if d == d and m >= 3: print("   epoch %d  %.3f  s%d  %.2f +- %.2f  n=%d" % (n, t0 + n * P, sc[ep == n][0], 1e3 * d, 1e3 * e, m))
# leave-one-sector-out: ephemeris from the other sectors, depth in the held-out sector
for s in np.unique(sc):
    m = sc != s; r = BoxLeastSquares(t[m], y[m], dy=np.full(m.sum(), sig)).power(g, durs, objective="likelihood"); i = int(np.argmax(r.power))
    d, e, n_ = lcm.box(t, y, float(r.period[i]), float(r.transit_time[i]), float(r.duration[i]), sc == s)
    print("  hold out s%d: P=%.5f from the rest -> depth in s%d = %.2f +- %.2f ppt (%.1f sigma)" % (s, r.period[i], s, 1e3 * d, 1e3 * e, d / e))
np.savez_compressed(f"joint_{tic}.npz", t=t, y=y.astype("f4"), sc=sc, eph=np.array([P, t0, d_]))
