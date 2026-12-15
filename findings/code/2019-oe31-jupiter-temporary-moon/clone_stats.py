"""Clone statistics: per clone, episodes inside 3 R_H, Jovicentric pericentres, longest bound (E_J<0) stretch.
usage: clone_stats.py CLONES_NPZ [YEAR0 YEAR1]"""
import sys, numpy as np, json
RH = 0.35483
f = np.load(sys.argv[1]); t = f['t']; R = f['r']; RD = f['rdot']; E = f['E']
yr = 2000 + (t - 2451545) / 365.25
dt = np.median(np.diff(t)) / 365.25
lo, hi = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (yr[0], yr[-1])
w = (yr >= lo) & (yr <= hi)
res = []
for k in range(R.shape[1]):
    r = R[w, k]; rd = RD[w, k]; e = E[w, k]; y = yr[w]
    ins = r < 3 * RH
    best = None
    idx = np.nonzero(ins)[0]
    if len(idx):
        for s in np.split(idx, np.nonzero(np.diff(idx) > 1)[0] + 1):
            nper = int(np.sum((rd[s][:-1] < 0) & (rd[s][1:] >= 0)))
            bound = e[s] < 0
            # longest continuous bound stretch
            bi = np.nonzero(bound)[0]; lb = 0; b0 = b1 = np.nan
            if len(bi):
                for bs in np.split(bi, np.nonzero(np.diff(bi) > 1)[0] + 1):
                    if len(bs) * dt > lb: lb = len(bs) * dt; b0 = y[s][bs[0]]; b1 = y[s][bs[-1]]
            ep = dict(y0=y[s[0]], y1=y[s[-1]], nper=nper, rmin=float(r[s].min()), bound_yr=lb, b0=b0, b1=b1,
                      tsc_yr=float(((r[s] < RH) & bound).sum() * dt))
            if best is None or ep['bound_yr'] > best['bound_yr']: best = ep
    res.append(best)
nom = res[0]
print('nominal:', {k: (round(v, 3) if isinstance(v, float) else v) for k, v in (nom or {}).items()})
cl = [r for r in res[1:]]
n = len(cl)
tc = [r for r in cl if r and r['nper'] >= 2]
bnd = np.array([r['bound_yr'] if r else 0 for r in cl])
print(f'clones {n}: TC (>=2 pericentres inside 3RH) {len(tc)} ({100*len(tc)/n:.1f}%)')
print('bound (osc. e<1) duration yr percentiles 0,5,50,95,100:', np.percentile(bnd, [0, 5, 50, 95, 100]).round(2))
for key in ('b0', 'b1', 'rmin', 'nper', 'tsc_yr'):
    v = np.array([r[key] if r else np.nan for r in cl], dtype=float)
    print(key, np.nanpercentile(v, [0, 5, 50, 95, 100]).round(3))
