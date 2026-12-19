"""tess_pix.py: period search at the target in TESS cut-outs next to a bright neighbour. Rules: TESS_TEST.md."""
import sys, glob, numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from astropy.timeseries import LombScargle
from scipy.ndimage import median_filter
RA, DEC = 64.16317949, 40.04256324
SIG = 0.80                      # Gaussian stand-in for the TESS point-spread function, pixels
def prep(f):
    h = fits.open(f); d = h[1].data; w = WCS(h[2].header)
    t, fl, q = d['TIME'], d['FLUX'].astype(float), d['QUALITY']; ok = (q == 0) & np.isfinite(t) & np.isfinite(fl).all(axis=(1, 2))
    t, fl = t[ok], fl[ok]; x0, y0 = [float(v) for v in w.all_world2pix([[RA, DEC]], 0)[0]]
    m = np.median(fl, axis=0); r0, c0 = np.unravel_index(np.argmax(m), m.shape)
    yy, xx = np.mgrid[0:15, 0:15]
    faint = m < np.percentile(m, 20); bkg = np.median(fl[:, faint], axis=1)
    box = (np.abs(yy-r0) <= 2) & (np.abs(xx-c0) <= 2); fb = fl[:, box] - bkg[:, None]; tot = fb.sum(1)
    cx = (fb*xx[box]).sum(1)/tot; cy = (fb*yy[box]).sum(1)/tot
    return t, fl, m, (x0, y0), (float(np.median(cx)), float(np.median(cy))), bkg, tot, cx, cy
def clean(t, fl, bkg, tot, cx, cy, win_d=0.5):
    """Per orbit: regress every pixel on the nuisance series, then subtract a running median."""
    res = np.full(fl.shape, np.nan); seg = np.concatenate([[0], np.cumsum(np.diff(t) > 0.5)]); dt = np.median(np.diff(t))
    for s in np.unique(seg):
        k = seg == s
        if k.sum() < 200: continue
        z = lambda v: (v[k]-v[k].mean())/v[k].std()
        dx, dy, b, n = z(cx), z(cy), z(bkg), z(tot); tt = z(t)
        A = np.column_stack([np.ones(k.sum()), dx, dy, dx*dx, dy*dy, dx*dy, b, n, tt, tt*tt])
        Y = fl[k].reshape(k.sum(), -1); c = np.linalg.lstsq(A, Y, rcond=None)[0]; R = Y - A@c
        R = R - median_filter(R, size=(max(5, int(win_d/dt)|1), 1), mode='nearest'); res[k] = R.reshape(k.sum(), 15, 15)
    return res
def series(res, x, y):
    yy, xx = np.mgrid[0:15, 0:15]; P = np.exp(-((xx-x)**2+(yy-y)**2)/(2*SIG**2)); P /= P.sum()
    use = ((xx-x)**2+(yy-y)**2) < 1.6**2; g = np.isfinite(res[:, 7, 7])
    var = np.nanvar(res[g][:, use], axis=0); wgt = P[use]/var
    return (res[:, use]*wgt).sum(1)/(wgt*P[use]).sum()       # e/s of a point source at (x, y)
def ls(t, y, fmax):
    g = np.isfinite(y); s = 1.4826*np.nanmedian(np.abs(y[g]-np.nanmedian(y[g]))); g &= np.abs(y-np.nanmedian(y[g])) < 5*s
    f = np.arange(3.0, fmax, 1/(8*(t[g].max()-t[g].min()))); p = LombScargle(t[g], y[g]).power(f, method='fast')
    return f, p, g
def amp(t, y, g, f0):
    A = np.column_stack([np.sin(2*np.pi*f0*t[g]), np.cos(2*np.pi*f0*t[g]), np.ones(g.sum())]); c = np.linalg.lstsq(A, y[g], rcond=None)[0]; return float(np.hypot(c[0], c[1]))
if __name__ == '__main__':
    out = {}
    for f in sorted(glob.glob('tess/s*/*.fits')):
        sec = f.split('/')[-1][6:10]; t, fl, m, (x0, y0), (nx, ny), bkg, tot, cx, cy = prep(f)
        fmax = 24.0 if sec == '0019' else 216.0; res = clean(t, fl, bkg, tot, cx, cy)
        r = np.hypot(x0-nx, y0-ny); a0 = np.arctan2(y0-ny, x0-nx)
        pos = {'target': (x0, y0)}
        for i, da in enumerate((60, 90, 120, 150, 180, 210, 240, 270, 300)): pos[f'ring{da}'] = (nx+r*np.cos(a0+np.radians(da)), ny+r*np.sin(a0+np.radians(da)))
        faintest = np.argsort(m.ravel())[:4]
        for i, j in enumerate(faintest): pos[f'blank{i}'] = (float(j % 15), float(j // 15))
        pos = {k: v for k, v in pos.items() if 1.5 < v[0] < 12.5 and 1.5 < v[1] < 12.5}
        print(f'== sector {sec}: {len(t)} frames; target ({x0:.2f},{y0:.2f}) neighbour ({nx:.2f},{ny:.2f}) sep {r:.2f} px; neighbour flux {np.median(tot):.0f} e/s, centroid rms {cx.std()*1000:.1f}, {cy.std()*1000:.1f} mpx')
        rec = {}
        for nm, (x, y) in pos.items():
            s = series(res, x, y); fq, p, g = ls(t, s, fmax); i = np.argsort(p)[::-1]
            top = []
            for j in i:
                if all(abs(fq[j]-q) > 0.3 for q, _ in top): top.append((fq[j], p[j]))
                if len(top) == 5: break
            rec[nm] = dict(t=t, s=s, g=g, f=fq, p=p, top=top, sd=float(np.nanstd(s[g])))
            a_top = amp(t, s, g, top[0][0])
            print(f"   {nm:9s} ({x:5.2f},{y:5.2f}) wing {m[int(round(y)), int(round(x))]:6.0f} e/s  rms {rec[nm]['sd']:6.2f} e/s  top: " + '  '.join(f'{q:7.3f}/d p={pp:.4f}' for q, pp in top[:4]) + f'  amp(top) {a_top:.2f} e/s' + ''.join(f'  A({nmf})={amp(t, s, g, f0):.2f}' for nmf, f0 in (('Gaia', 51.99884796), ('ZTF', 204.63832)) if f0 < fmax))
        out[sec] = rec
    np.save('tess/pix_out.npy', np.array([{s: {k: dict(top=v['top'], sd=v['sd']) for k, v in r.items()} for s, r in out.items()}], dtype=object), allow_pickle=True)
    # joint: sum of the sector-59 and sector-86 periodograms at the target, against the same sum at each control
    if '0059' in out and '0086' in out:
        fg = np.arange(3.0, 216.0, 0.005)
        def joint(nm):
            a, b = out['0059'].get(nm), out['0086'].get(nm)
            if a is None or b is None: return None
            mx = lambda r: np.array([r['p'][(r['f'] >= q-0.015) & (r['f'] < q+0.015)].max() if ((r['f'] >= q-0.015) & (r['f'] < q+0.015)).any() else 0 for q in fg])
            return mx(a)/np.median(a['p']) + mx(b)/np.median(b['p'])
        jt = joint('target'); i = np.argsort(jt)[::-1]; top = []
        for j in i:
            if all(abs(fg[j]-q) > 0.3 for q, _ in top): top.append((fg[j], jt[j]))
            if len(top) == 8: break
        print('== joint 59+86 at the target (sum of power / median power): ' + '  '.join(f'{q:.3f}/d ({1440/q:.2f} min) {v:.1f}' for q, v in top))
        for nm in out['0059']:
            if nm == 'target': continue
            jc = joint(nm)
            if jc is not None: print(f'   control {nm:9s} highest joint value {jc.max():.1f} at {fg[np.argmax(jc)]:.3f}/d')
