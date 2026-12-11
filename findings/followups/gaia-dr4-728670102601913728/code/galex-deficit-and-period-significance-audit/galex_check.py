"""GALEX AIS_213 tile 85, NUV visits 0001 (2004-04-24) and 0002 (2005-02-16): aperture counts of the target and of
control sources at similar off-axis radius. Ratio visit2/visit1 (count rate, rrhr-normalised) for target vs controls."""
import numpy as np, json, sys
from astropy.io import fits
from astropy.wcs import WCS
from astropy.coordinates import SkyCoord
import astropy.units as u
from scipy import ndimage
D = sys.argv[1]; tgt = SkyCoord(156.444968, 27.054524, unit='deg')
def load(v):
    c = fits.open(f'{D}/galex/AIS_213_{v}sg85-nd-cnt.fits.gz')[0]; r = fits.open(f'{D}/galex/AIS_213_{v}sg85-nd-rrhr.fits.gz')[0]
    return c.data.astype(float), r.data.astype(float), WCS(c.header), c.header
def phot(cnt, rr, w, sky, rap=7.5, rin=25, rout=50):
    x, y = w.world_to_pixel(sky); ps = abs(w.wcs.cdelt[0])*3600 if w.wcs.has_cd() is False else abs(w.wcs.cd[0,0])*3600
    yy, xx = np.indices(cnt.shape); d = np.hypot(xx-x, yy-y)*ps
    ap = d <= rap; an = (d >= rin) & (d <= rout) & (rr > 0)
    texp = np.median(rr[ap]) if ap.any() else 0
    bkg_rate = cnt[an].sum()/rr[an].sum() if an.any() else 0   # counts per s per pixel
    tot = cnt[ap].sum(); exp_bkg = bkg_rate*rr[ap].sum()
    return dict(counts=float(tot), bkg=float(exp_bkg), texp=float(texp), rate=float((tot-exp_bkg)/texp) if texp > 0 else np.nan,
                err=float(np.sqrt(max(tot,1))/texp) if texp > 0 else np.nan, npix=int(ap.sum()))
out = {}
V = {v: load(v) for v in ('0001_', '0002_', '')}
for v, (c, r, w, h) in V.items():
    out[v or 'coadd'] = dict(date=h.get('OBS-DATE', h.get('DATE-OBS')), exptime=h.get('EXPTIME'), target=phot(c, r, w, tgt))
# controls: peaks in the coadd at 0.38-0.52 deg off-axis
c, r, w, h = V['']
cen = SkyCoord(h['RA_CENT'], h['DEC_CENT'], unit='deg') if 'RA_CENT' in h else SkyCoord(*w.wcs.crval, unit='deg')
out['target_offaxis_deg'] = float(tgt.separation(cen).deg)
sm = ndimage.gaussian_filter(c, 2); pk = (sm == ndimage.maximum_filter(sm, 15)) & (sm > np.percentile(sm[sm > 0], 99.7))
ys, xs = np.nonzero(pk); sk = w.pixel_to_world(xs, ys); sep = sk.separation(cen).deg
ctrl = [s for s, d in zip(sk, sep) if 0.36 < d < 0.54 and s.separation(tgt).arcsec > 60]
ratios = []
for s in ctrl:
    a = phot(*V['0001_'][:3], s); b = phot(*V['0002_'][:3], s)
    if a['rate'] > 0.05 and b['texp'] > 0 and a['texp'] > 0: ratios.append(b['rate']/a['rate'])
ratios = np.array(ratios)
t1, t2 = out['0001_']['target'], out['0002_']['target']
R = t2['rate']/t1['rate']
out['target_ratio_v2_over_v1'] = float(R)
out['controls'] = dict(n=int(len(ratios)), median=float(np.median(ratios)), p16=float(np.percentile(ratios,16)), p84=float(np.percentile(ratios,84)),
                       frac_at_or_below_target=float((ratios <= R).mean()))
# Poisson significance of the visit-2 deficit given visit-1 rate and visit-2 exposure
lam = t1['rate']*t2['texp'] + t2['bkg']; from scipy.stats import poisson, norm
p = poisson.cdf(t2['counts'], lam); out['visit2_expected_counts'] = float(lam); out['visit2_poisson_p'] = float(p); out['visit2_sigma'] = float(-norm.ppf(p))
print(json.dumps(out, indent=1, default=str))
