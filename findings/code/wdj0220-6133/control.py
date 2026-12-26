"""Control: how well do ordinary spectra match the survivor? Runs the Fit of measure.py on every SDSS spectrum in a folder and writes control.csv (attached, 358 spectra).
usage: control.py FOLDER... ; needs astropy, pandas and the SDSS DR20 files named in control.csv
Columns: survivor model and observed J1235-3752, best strength more than 300 km/s from zero, and its velocity; strength of a comb of broad Balmer lines within 400 km/s of zero, its velocity and width;
the survivor strengths again with that comb fitted at the same time; signal-to-noise per pixel."""
import sys, glob, os, numpy as np, pandas as pd
from astropy.io import fits
from measure import *
VV = np.arange(-3000, 3001, 50); FAR = np.abs(VV) > 300; COL = 'survivor_model v_model survivor_observed v_observed hydrogen v_hydrogen width_hydrogen model_with_hydrogen observed_with_hydrogen signal_to_noise'.split()

def one(w, y, i):
    F = Fit(w, y, i); h = F.hydrogen(400); r = []
    for n in SURV[::-1]: z = F.scan(n, VV); j = np.where(FAR)[0][z[FAR].argmax()]; p, e, _ = F.solve([F.star(n, VV[j]), F.balmer(h[1], h[2])]); r.append((z[j], VV[j], p[0]/e[0]))
    return [*r[0][:2], *r[1][:2], *h, r[0][2], r[1][2], np.median(F.c)]

def read(f):
    d = fits.open(f)[1].data; q = {n.lower(): n for n in d.names}; y = d[q['flux']].astype(float); i = d[q['ivar']].astype(float); ok = np.isfinite(y) & np.isfinite(i) & (i > 0)
    return 10**d[q['loglam']].astype(float), np.where(ok, y, 0), np.where(ok, i, 0)

if __name__ == '__main__':
    R = [['WDJ0220-6133', 'target', *one(*mean(S, ('60227', '60229')))]]
    for g in sys.argv[1:]:
        for f in sorted(glob.glob(g + '/*.fits')) if os.path.isdir(g) else [x.strip() for x in open(g)]:
            try: R.append([os.path.basename(f), os.path.basename(os.path.dirname(f)), *one(*read(f))])
            except Exception as e: print('skipped', os.path.basename(f), repr(e)[:80])
    R = pd.DataFrame(R, columns=['spectrum', 'group'] + COL).round(1); R.to_csv('control.csv', index=False); C0 = R[1:]; print(R[:1].T.to_string()); print(len(C0), 'control spectra'); print(C0.sort_values('survivor_model', ascending=False).head(12).to_string())
    for h in (4, 5, 6, 8, 1e9): q = C0[C0.hydrogen < h]; print('hydrogen under %g sigma: %d spectra, survivor model at most %.1f, observed at most %.1f' % (h, len(q), q.survivor_model.max(), q.survivor_observed.max()))
    print('with hydrogen fitted at the same time: model at most %.1f, observed at most %.1f' % (C0.model_with_hydrogen.max(), C0.observed_with_hydrogen.max()))
