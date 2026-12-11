"""Deep MIS 2011 rate of the target, and a fair two-visit comparison that carries visit 1's own error."""
import numpy as np, json, sys
from astropy.io import fits
from astropy.wcs import WCS
from astropy.coordinates import SkyCoord
D = sys.argv[1]
tgt = SkyCoord(156.444968, 27.054524, unit='deg')
def phot(cnt, rr, w, sky, rap=7.5, rin=25, rout=50):
    x, y = w.world_to_pixel(sky); ps = abs(w.pixel_scale_matrix[0,0])*3600
    yy, xx = np.indices(cnt.shape); d = np.hypot(xx-x, yy-y)*ps
    ap = d <= rap; an = (d >= rin) & (d <= rout) & (rr > 0)
    t = np.median(rr[ap]); b = cnt[an].sum()/rr[an].sum()*rr[ap].sum(); n = cnt[ap].sum()
    return float(n), float(b), float(t), float((n-b)/t), float(np.sqrt(n + b*(ap.sum()/an.sum()))/t)
c = fits.open(f'{D}/galex/MISGCSN3_11968_0214-nd-cnt.fits.gz')[0]; r = fits.open(f'{D}/galex/MISGCSN3_11968_0214-nd-rrhr.fits.gz')[0]
n, b, t, rate, err = phot(c.data.astype(float), r.data.astype(float), WCS(c.header), tgt)
res = {"MIS_2011": dict(date=c.header.get('OBS-DATE'), counts=n, bkg=b, texp=t, rate=rate, err=err, NUV_mag=float(20.08-2.5*np.log10(rate)) if rate > 0 else None)}
v = {}
for k in ('0001_', '0002_'):
    cc = fits.open(f'{D}/galex/AIS_213_{k}sg85-nd-cnt.fits.gz')[0]; rr = fits.open(f'{D}/galex/AIS_213_{k}sg85-nd-rrhr.fits.gz')[0]
    v[k] = phot(cc.data.astype(float), rr.data.astype(float), WCS(cc.header), tgt)
r1, e1 = v['0001_'][3], v['0001_'][4]; r2, e2 = v['0002_'][3], v['0002_'][4]
res["visit1_rate"] = [r1, e1]; res["visit2_rate"] = [r2, e2]
res["v1_minus_v2_sigma (both errors)"] = float((r1-r2)/np.hypot(e1, e2))
res["MIS_minus_v2_sigma"] = float((rate-r2)/np.hypot(err, e2))
res["v1_minus_MIS_sigma"] = float((r1-rate)/np.hypot(e1, err))
# Poisson test of visit 2 against the deep MIS rate (MIS rate error is small)
from scipy.stats import poisson, norm
lam = rate*v['0002_'][2] + v['0002_'][1]; p = poisson.cdf(v['0002_'][0], lam)
res["visit2_vs_MIS_expected_counts"] = float(lam); res["visit2_vs_MIS_sigma"] = float(-norm.ppf(p))
print(json.dumps(res, indent=1))
