"""Field census: how often do other stars in the same Hubble images change as much as the target?

usage: python3 census.py n3621|n7250 DATA_DIR OUT_DIR      (needs numpy, scipy, astropy, photutils; run fetch.py first)

Every star within 0.75 mag of the target's bright-state F814W flux is measured at every epoch, once starting from the early images
(finds faders) and once starting from the late images (finds brighteners). Fluxes are nJy inside the aperture, not aperture corrected.
Writes <target>_sources.csv (all comparison stars) and <target>_large.csv (changes above 1 mag, before inspection by eye).
"""
import sys, os, csv
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import median_filter, minimum_filter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hstphot import Img, detect, register, forced, tan, untan

CFG = {
    'n3621': dict(pos=(169.553735, -32.828286), r=0.10, combine='mean',
                  early=[('e08', 'hst_9492_08_acs_wfc_f814w_j8d708_drc.fits'), ('e07', 'hst_9492_07_acs_wfc_f814w_j8d707_drc.fits')],
                  blue=[('v08', 'hst_9492_08_acs_wfc_f555w_j8d708_drc.fits'), ('v07', 'hst_9492_07_acs_wfc_f555w_j8d707_drc.fits')],
                  mid=[(v, 'hst_17189_%s_acs_wfc_f814w_jez2%s_drc.fits' % (v, v)) for v in ('xi', 'xs')], midname=('may2023', 'jan2025'),
                  late=[(v, 'hst_17189_%s_acs_wfc_f814w_jez2%s_drc.fits' % (v, v)) for v in ('xl', 'xp', 'xk', 'xo', 'xn', 'lu')],   # all 2023-12-28
                  wmin=dict(early=1050, blue=600, mid=600, late=600)),
    'n7250': dict(pos=(334.5835550279823, 40.54672060869576), r=0.12, combine='median',
                  early=[(v, 'hst_12880_%s_wfc3_uvis_f814w_ic13%s_drc.fits' % (v, v)) for v in ('99', '95', '0d')],
                  blue=[(b, 'hst_12880_%s_wfc3_uvis_f555w_ic13%s_drc.fits' % (v, v)) for b, v in (('b94', '94'), ('b0c', '0c'))],
                  mid=[('m03', 'hst_14149_03_wfc3_uvis_f814w_icuq03_drc.fits')], midname=('oct2015',),
                  late=[('j' + v, 'hst_17079_%s_acs_wfc_f814w_jeyr%s_drc.fits' % (v, v)) for v in ('24', '23', '25', '26')],
                  wmin=dict(early=500, blue=400, mid=400, late=2500)),
}
RED = 1.8      # F555W - F814W (AB) of the comparison sample
HALF = 0.75    # magnitude half-width around the target's bright flux


def coverage(im, ra, dec, strict):
    """Exposure weight around each position: the lowest in 5x5 pixels (strict) or the median. Images that select stars need the
    strict value, because a cosmic ray leaves a few low-weight pixels. A second epoch needs only the median, so that one
    rejected pixel does not discard a whole visit."""
    x, y = im.pix(ra, dec); ny, nx = im.wht.shape
    ok = np.isfinite(x) & (x > 3) & (y > 3) & (x < nx - 4) & (y < ny - 4)
    o = np.zeros(len(x)); m = minimum_filter(im.wht, 5) if strict else median_filter(im.wht, 5)
    o[ok] = m[y[ok].round().astype(int), x[ok].round().astype(int)]
    return o


def dedupe(ra, dec, flux, t0, tol=0.08):
    X = np.c_[tan(ra, dec, t0)]; keep = np.ones(len(ra), bool); T = cKDTree(X)
    for i in np.argsort(-flux):
        if keep[i]:
            for j in T.query_ball_point(X[i], tol):
                if j != i:
                    keep[j] = False
    return keep


def combine(F, S, ok, how):
    if how == 'median':                       # three or four equal visits: the median removes cosmic rays
        G = np.where(ok, F, np.nan); n = ok.sum(0)
        f = np.nanmedian(G, 0); e = np.sqrt(np.nanmean(np.where(ok, S, np.nan) ** 2, 0) / np.maximum(n, 1))
        return np.where(n > 0, f, np.nan), e, n
    w = np.where(ok & np.isfinite(F) & (S > 0), 1 / S ** 2, 0); n = w.sum(0); d = np.where(n > 0, n, 1)
    return np.where(n > 0, np.nansum(np.nan_to_num(F) * w, 0) / d, np.nan), np.where(n > 0, 1 / np.sqrt(d), np.nan), (w > 0).sum(0)


def main(name, data, out):
    c = CFG[name]; T0 = c['pos']; kinds = ('early', 'blue', 'mid', 'late')
    allf = [(kind, k, os.path.join(data, fn)) for kind in kinds for k, fn in c[kind]]
    first = Img(allf[0][2]); first.t0 = T0; d0 = detect(first); b0 = np.argsort(-d0[4])[50:8000]; ref = (d0[0][b0], d0[1][b0])
    regs, dets, mjd = {}, {}, {}
    for n, (kind, k, fn) in enumerate(allf):
        im = first if n == 0 else Img(fn); d = d0 if n == 0 else detect(im); mjd[k] = im.mjd
        if n:
            b = np.argsort(-d[4])[:14000]; info = register(im, ref, (d[0][b], d[1][b]), T0)
        else:
            info = (len(b0), 0.0)
        regs[k] = im.aff; x, y = tan(d[0], d[1], T0)
        if im.aff is not None:
            A = np.c_[x, y, np.ones_like(x)]; x, y = x - A @ im.aff[0], y - A @ im.aff[1]
        ra, dec = untan(x, y, T0); dets[k] = (ra, dec, np.nan_to_num(forced(im, ra, dec, c['r'])[0] * 10 ** ((31.4 - im.zp) / 2.5)))
        if kind == 'early' and n:
            b = np.argsort(-d[4])[100:8000]; ref = (np.r_[ref[0], ra[b]], np.r_[ref[1], dec[b]])
        print(k, kind, 'mjd %.2f exp %.0f detections %d registration n=%d rms=%.4f"' % (im.mjd, im.exp, len(ra), info[0], info[1]), flush=True)
    cat = []
    for s, kind in enumerate(('early', 'late')):
        q = [np.concatenate([dets[k][i] for k, _ in c[kind]]) for i in range(3)]; kp = dedupe(q[0], q[1], q[2], T0) & (q[2] > 0)
        cat.append((q[0][kp], q[1][kp], np.full(kp.sum(), s)))
    ra, dec, sel = [np.concatenate([a[i] for a in cat]) for i in range(3)]
    F, S, W, Ws = {}, {}, {}, {}
    for n, (kind, k, fn) in enumerate(allf):
        im = first if n == 0 else Img(fn); im.aff, im.t0 = regs[k], T0; s = 10 ** ((31.4 - im.zp) / 2.5); f, e, _ = forced(im, ra, dec, c['r'])
        F[k], S[k], W[k] = f * s, np.hypot(e, np.sqrt(np.clip(f, 0, None) / im.exp)) * s, coverage(im, ra, dec, kind == 'early')
        Ws[k] = coverage(im, ra, dec, True) if kind == 'late' else W[k]
    XY = np.c_[tan(ra, dec, T0)]; tree = cKDTree(XY); K = {kind: [k for k, _ in c[kind]] for kind in kinds}
    arr = lambda D, ks: np.array([D[k] for k in ks])

    def comb(kind, how=None, w=None):
        ks = K[kind]; return combine(arr(F, ks), arr(S, ks), arr(W, ks) > (c['wmin'][kind] if w is None else w), how or c['combine'])
    # put every epoch on the scale of the first early image, using isolated stars that changed by less than 0.5 mag
    base = F[K['early'][0]]
    if name == 'n3621':
        base = comb('early')[0]
    alone = np.zeros(len(ra), bool); early_tree = cKDTree(XY[sel == 0]); alone[sel == 0] = early_tree.query(XY[sel == 0], k=2)[0][:, 1] > 0.3
    g0 = alone & (base > 1200) & (base < 6e4)
    for kind in ('early', 'mid', 'late'):
        for k in K[kind]:
            ok = g0 & (W[k] > c['wmin'][kind]); q = F[k][ok] / base[ok]; q = q[(q > 0.6) & (q < 1.6)]; m = np.nanmedian(q)
            print('scale', k, 'n=%d %.4f scatter %.3f' % (len(q), m, 1.4826 * np.nanmedian(abs(q - m)))); F[k] = F[k] / m; S[k] = S[k] / m
    fe, se, ne = comb('early'); fl, sl, nl = comb('late'); fv, sv, nv = comb('blue', 'mean')
    ks = K['late']; fls, sls, nls = combine(arr(F, ks), arr(S, ks), arr(Ws, ks) > c['wmin']['late'], c['combine'])     # strict, for late-selected stars
    fea, flA = comb('early', w=100)[0], comb('late', w=100)[0]        # relaxed coverage, only used to look for moved stars
    fm = {n: np.where(W[k] > c['wmin']['mid'], F[k], np.nan) for n, k in zip(c['midname'], K['mid'])}
    t = np.argmin(np.where(sel == 0, np.hypot(*XY.T), 9)); T = fe[t]
    vi = 2.5 * np.log10(np.clip(fe, 1, None) / np.clip(fv, 1, None))
    print('TARGET index %d early %.0f+-%.0f nJy, late %.1f+-%.1f, other %s, F555W-F814W %.2f, late/early %.4f' % (t, fe[t], se[t], fl[t], sl[t], {n: round(float(v[t]), 1) for n, v in fm.items()}, vi[t], fl[t] / fe[t]))
    biggest = np.fmax(np.nan_to_num(fe), np.nan_to_num(fl)); rows = []
    steady = np.ones(len(ra), bool)
    if name == 'n7250':                       # the star must be there in all three 2013 visits (two exposures each, so cosmic rays survive)
        E3 = arr(F, K['early']); steady = (np.nanmin(E3, 0) > 0.4 * fe) & (ne == 3)
    for s, f, e, other, oa, sa in ((0, fe, se, fl, flA, fea), (1, fls, sls, fe, fea, flA)):
        cov = (ne > 0) & ((nl if s == 0 else nls) > 0); L, nL = (fl, nl) if s == 0 else (fls, nls)
        idx = np.where((sel == s) & cov & (abs(2.5 * np.log10(np.clip(f, 1, None) / T)) < HALF) & (f / e > 12) & (steady | (s == 1)))[0]
        for j in idx:
            if j != t and np.any(biggest[tree.query_ball_point(XY[j], 0.8)] > 4 * f[j]):
                continue
            mv = ''
            if other[j] < 0.5 * f[j]:         # has the star simply moved? look for its double at the other epoch
                p = [(np.hypot(*(XY[q] - XY[j])), q) for q in tree.query_ball_point(XY[j], 0.8)]
                p = [d for d, q in p if d > 0.05 and 0.5 < np.nan_to_num(oa[q]) / f[j] < 2 and np.nan_to_num(sa[q]) < 0.6 * oa[q]]
                mv = round(min(p), 2) if p else ''
            rows.append(dict(id=int(j), selected='early' if s == 0 else 'late', ra='%.6f' % ra[j], dec='%.6f' % dec[j],
                             early='%.0f' % fe[j], late='%.0f' % L[j], **{n: '%.0f' % v[j] if np.isfinite(v[j]) else '' for n, v in fm.items()},
                             n_early=int(ne[j]), n_late=int(nL[j]), color='%.2f' % vi[j] if nv[j] > 0 and fe[j] > 0 and fv[j] > 0 else '', moved_arcsec=mv, target=int(j == t)))
    os.makedirs(out, exist_ok=True)
    def large(r):
        e, l = float(r['early']), float(r['late']); m = [float(r[n]) for n in c['midname'] if r[n]]
        return r['target'] or (r['selected'] == 'early' and min([l] + m) < .4 * e) or (r['selected'] == 'late' and e < .4 * l)
    for fn, rr in ((name + '_sources.csv', rows), (name + '_large.csv', [r for r in rows if large(r)])):
        with open(os.path.join(out, fn), 'w', newline='') as h:
            w = csv.DictWriter(h, list(rows[0])); w.writeheader(); w.writerows(rr)
        print(fn, len(rr))


if __name__ == '__main__':
    main(*sys.argv[1:4])
