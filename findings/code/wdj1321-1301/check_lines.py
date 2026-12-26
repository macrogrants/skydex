"""Where the computed hydrogen lines lie, where the peaks are, and what is left of the lines that move fast with field.

usage: python check_lines.py   (a few seconds; needs hydrogen_lines.csv, spectrum_sdss.csv, spectrum_vlt.csv, exposures.csv)

1. All computed lines above a strength of 0.05 between 3,960 and 7,560 A at 61 million gauss, and how fast each moves with field.
2. The two lines that hardly move: the reddest place they reach between 5 and 150 million gauss.
3. The ten clearest peaks: centre of the part above half height, minus the computed place.
4. The broad excess from 4,920 to 5,310 A, for several choices of the smooth curve.
5. On how many of the 12 SDSS nights each peak lies above zero (from the single exposures; these start at 4,000 A, so the peak at 3,805 A is not covered)."""
import numpy as np, pandas as pd
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
B = 61.; H = pd.read_csv('hydrogen_lines.csv'); C, F = {}, {}
for k, g in H.groupby(['low', 'q', 'up']): g = g.sort_values('field_MG'); u = np.log(g.field_MG); C[k], F[k] = CubicSpline(u, g.wave_vac), CubicSpline(u, g.f)
S = {n.upper(): pd.read_csv(f'spectrum_{n}.csv').to_numpy() for n in ('sdss', 'vlt')}

print('1. Lines at %.0f million gauss (strength; movement in A per million gauss; * = marked in black in the figure)' % B)
for w, k in sorted((float(C[k](np.log(B))), k) for k in C):
    f, d = float(F[k](np.log(B))), float(C[k](np.log(B), 1))/B
    if 3960 < w < 7560 and (f > .05 or k == ('2s0', -1, 2)): print('  %7.1f A  strength %.2f  %+6.1f %s' % (w, f, d, '*' if abs(d) < 12 else ''))

print('\n2. Reddest place between 5 and 150 million gauss')
b = np.linspace(5, 150, 29001)
for k, n in ((('2s0', -1, 2), 'H-beta '), (('2s0', -1, 1), 'H-alpha')): w = C[k](np.log(b)); print('  %s %.1f A, at %.1f million gauss' % (n, w.max(), b[w.argmax()]))

print('\n3. Peaks minus computed places (A)')
P = {4653: (('2s0', 0, 2), 4625, 4685), 4851: (('2p0', -1, 1), 4825, 4880), 5124: (('2s0', -1, 2), 5112, 5135), 6273: (('2p-1', 0, 0), 6240, 6300), 6321: (('2s0', 0, 1), 6300, 6347), 6372: (('2p0', 0, 2), 6350, 6400), 6971: (('2p+1', -1, 3), 6945, 6995), 7096: (('2s0', -1, 1), 7075, 7125), 7325: (('2p-1', -1, 0), 7285, 7365), 7499: (('2p0', -1, 0), 7450, 7550)}
for n, (k, lo, hi) in P.items():
    o = []
    for t, s in S.items():
        if t == 'VLT' and n == 6372: o.append('VLT no data'); continue
        x = np.arange(lo - 60, hi + 60, .5); y = gaussian_filter1d(np.interp(x, s[:, 0], s[:, 1]), 5.1); q = (x > lo) & (x < hi); r = y[q]/np.interp(x[q], [lo, hi], [y[q][0], y[q][-1]]) - 1; m = r > .5*r.max(); o.append('%s %+.1f' % (t, (x[q][m]*r[m]).sum()/r[m].sum() - float(C[k](np.log(B)))))
    print('  %d computed %.1f:  %s' % (n, float(C[k](np.log(B))), ',  '.join(o)))

print('\n4. Broad excess, 4,920 to 5,310 A without the narrow peak at 5,124 (mean height; area; area per unit of computed strength)')
fast = sum(float(F[k](np.log(B))) for k in C if 4920 < float(C[k](np.log(B))) < 5310 and float(C[k](np.log(B), 1))/B < -12)
for t, s in S.items():
    w, f, e = s.T; m = np.zeros(len(w), bool); q = (w > 4920) & (w < 5310) & ~((w > 5112) & (w < 5135)); g = np.gradient(w)
    for a, z in ((4700, 4800), (4885, 4910), (5320, 5420), (5760, 6200), (6450, 6850)): m |= (w > a) & (w < z)
    for deg in (2, 3, 4): r = f/np.polyval(np.polyfit((w[m] - 5700)/1000, f[m], deg, w=1/e[m]), (w - 5700)/1000) - 1; print('  %-4s smooth curve of degree %d: %.1f %%, %.1f A, %.1f A' % (t, deg, 100*r[q].mean(), (r*g)[q].sum(), (r*g)[q].sum()/fast))
    a = ((w > 6130) & (w < 6215)) | ((w > 6430) & (w < 6530)); q = (w > 6225) & (w < 6420); r = f/np.polyval(np.polyfit(w[a] - 6300, f[a], 1), w - 6300) - 1; z = sum(float(F[k](np.log(B))) for k in C if 6225 < float(C[k](np.log(B))) < 6420); print('  %-4s for comparison, the three H-alpha peaks at 6,263 to 6,367 A: %.1f A, %.1f A per unit of strength' % (t, (r*g)[q].sum(), (r*g)[q].sum()/z))

    q = (w > 5430) & (w < 5525); a = ((w > 5370) & (w < 5425)) | ((w > 5530) & (w < 5558)); r = f/np.polyval(np.polyfit(w[a] - 5470, f[a], 1), w - 5470) - 1; print('  %-4s the low peak beside the fast line at 5,453 A: centre %.0f A, %.1f A' % (t, (w*r)[q].sum()/r[q].sum(), (r*g)[q].sum()))

print('\n5. Nights above zero, of 12')
E = pd.read_csv('exposures.csv'); E = E[E.telescope == 'SDSS']; wl = np.array([float(c) for c in E.columns[4:]]); n = E[E.what == 'flux'].bmjd_mid.astype(int).to_numpy(); f, s = (E[E.what == x].iloc[:, 4:].to_numpy(float) for x in ('flux', 'err')); iv = np.where(np.isfinite(f) & np.isfinite(s), 1/np.nan_to_num(s, nan=1)**2, 0); f = np.nan_to_num(f)
V = np.array([iv[n == k].sum(0) for k in np.unique(n)]); A = np.array([(f*iv)[n == k].sum(0) for k in np.unique(n)])/np.maximum(V, 1e-9); Q = (4034, 4058, 4213, 4309, 4543, 4653, 4851, 5124, 5471, 6273, 6321, 6372, 6971, 7096, 7325, 7499); o = []
for p in Q:
    h = 6 if p == 5124 else 9; d = abs(wl - p); side = (d > h + 6) & (d < 90)
    for q in Q + (4460, 4590): side &= abs(wl - q) >= 20
    R = []
    for a, v in zip(A, V): g = side & (v > 0); k = d <= h; R.append((v*(a/np.polyval(np.polyfit(wl[g] - p, a[g], 1, w=np.sqrt(v[g])), wl - p) - 1))[k].sum())
    o.append('%d: %d' % (p, (np.array(R) > 0).sum()))
print('  ' + ', '.join(o))
