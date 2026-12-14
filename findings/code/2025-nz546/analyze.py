import sys, glob, numpy as np
files = sorted(glob.glob(sys.argv[1])); win = float(sys.argv[2])
D = [np.load(f) for f in files]
ids = np.concatenate([d['ids'] for d in D]); o = np.argsort(ids)
def cat(k): return np.concatenate([d[k] for d in D], axis=1)[:, o]
a, e, i = cat('a'), cat('e'), cat('i'); pmin, pmax, pmean = cat('phimin'), cat('phimax'), cat('phimean'); circ = cat('circ')
tesc = np.concatenate([d['t_esc'] for d in D])[o]
nw = a.shape[0]; T = (np.arange(nw) + 0.5) * win
n = a.shape[1]
alive = np.isfinite(a)
# a clone is 'Trojan' in a window if phi never leaves 0-360 circulation and stays on one side: L5 if 180<phi<360 throughout
L5 = (pmin > 180) & (pmax < 360) & ~circ
L4 = (pmin > 0) & (pmax < 180) & ~circ
first_exit = np.array([ (np.argmax(~L5[:, j]) if (~L5[:, j]).any() else nw) for j in range(n)])
print(f'files {len(files)} clones {n} windows {nw} x {win/1e6:.3f} Myr = {nw*win/1e6:.0f} Myr')
print('nominal: <phi> %.2f, full range %.1f-%.1f (half-amp %.1f), <a> %.4f, <e> %.4f, <i> %.3f' % (
    np.degrees(np.angle(np.mean(np.exp(1j*np.radians(pmean[:,0]))))) % 360, np.nanmin(pmin[:,0]), np.nanmax(pmax[:,0]), (np.nanmax(pmax[:,0])-np.nanmin(pmin[:,0]))/2, np.nanmean(a[:,0]), np.nanmean(e[:,0]), np.nanmean(i[:,0])))
half = (np.nanmax(pmax, 0) - np.nanmin(pmin, 0)) / 2
cen = np.degrees(np.angle(np.nanmean(np.exp(1j*np.radians(pmean)), 0))) % 360
print('clones: half-amplitude median %.1f (16-84%%: %.1f-%.1f), max %.1f; centre median %.2f' % (np.median(half), *np.percentile(half, [16, 84]), half.max(), np.median(cen)))
print('L5 throughout all windows: %d/%d ; escaped (a>1000 or unbound): %d' % ((first_exit == nw).sum(), n, np.isfinite(tesc).sum()))
for frac in (0.1, 0.25, 0.5, 1.0):
    k = int(nw * frac) - 1
    print(f'  at {T[k]/1e6:.0f} Myr: still L5 since start {(first_exit > k).sum()}/{n}')
if (first_exit < nw).any():
    print('  first exit times (Myr):', np.sort(T[first_exit[first_exit < nw]] / 1e6)[:20])
print('<a> range over time (nominal): %.4f-%.4f; <e> %.4f-%.4f; <i> %.3f-%.3f' % (np.nanmin(a[:,0]), np.nanmax(a[:,0]), np.nanmin(e[:,0]), np.nanmax(e[:,0]), np.nanmin(i[:,0]), np.nanmax(i[:,0])))
np.savez(sys.argv[3], T=T, half=half, cen=cen, first_exit=first_exit, tesc=tesc, a=a, e=e, i=i, pmin=pmin, pmax=pmax, pmean=pmean)
