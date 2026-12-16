# Point-source vs extended test on the Rubin alert difference image, plus injection-recovery of moments
import numpy as np, json
from astropy.io import fits
from scipy.optimize import least_squares
from scipy.ndimage import shift as ndshift, gaussian_filter
D = fits.open('./work/fink/alert_Difference.fits'); S = fits.open('./work/fink/alert_Science.fits'); T = fits.open('./work/fink/alert_Template.fits')
img = D[0].data.astype(float); var = D[1].data.astype(float)  # UNCERT plane holds the variance (nJy^2)
psf = D[2].data.astype(float); psf /= psf.sum()
print('UNCERT median', np.median(var), ' img robust std', 1.4826*np.median(np.abs(img-np.median(img))))
sig = np.sqrt(var)
print('using sigma median', np.median(sig))
ny, nx = img.shape; c = psf.shape[0] // 2
yy, xx = np.mgrid[0:ny, 0:nx]
from scipy.ndimage import map_coordinates
def model(p, extra_sigma=0.0):
    f, x0, y0, b = p[:4]
    P = gaussian_filter(psf, extra_sigma) if extra_sigma > 0 else psf
    P = P / P.sum()
    coords = [yy - y0 + c, xx - x0 + c]
    return f * map_coordinates(P, coords, order=3, mode='constant') + b
def fit(es, im=img, sg=sig, p0=None):
    p0 = p0 or [im.sum() * 0 + 4000, nx/2 - 0.5 + 0.9, ny/2 - 0.5 + 0.9, 0]
    r = least_squares(lambda p: ((im - model(p, es)) / sg).ravel(), p0)
    return r, (r.fun ** 2).sum()
# locate peak
r0, chi_psf = fit(0.0)
print('PSF fit: flux %.0f nJy, x %.2f y %.2f, bkg %.1f, chi2 %.1f for %d pix' % (*r0.x, chi_psf, img.size - 4))
best = None
for es in [0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 2.5]:
    r, ch = fit(es, p0=list(r0.x))
    print('  PSF (x) Gaussian sigma %.2f pix: flux %.0f chi2 %.1f  dchi2 %.1f' % (es, r.x[0], ch, ch - chi_psf))
# residual in central 7x7 box
res = (img - model(r0.x)) / sig
x0, y0 = r0.x[1], r0.x[2]
box = (np.abs(xx - x0) <= 4) & (np.abs(yy - y0) <= 4)
print('central 9x9 residual chi2 %.1f for %d pix' % ((res[box]**2).sum(), box.sum()))
# adaptive-ish (Gaussian-weighted) second moments, data and PSF
def moments(im, x0, y0, w=2.0, it=10):
    for _ in range(it):
        W = np.exp(-((xx-x0)**2 + (yy-y0)**2) / (2*w*w)); I = im * W; s = I.sum()
        x0, y0 = (I*xx).sum()/s, (I*yy).sum()/s
    W = np.exp(-((xx-x0)**2 + (yy-y0)**2) / (2*w*w)); I = im * W; s = I.sum()
    return ((I*(xx-x0)**2).sum()/s, (I*(yy-y0)**2).sum()/s, (I*(xx-x0)*(yy-y0)).sum()/s)
pimg = model([r0.x[0], x0, y0, 0])
mp = moments(pimg, x0, y0); md = moments(img - r0.x[3], x0, y0)
size_obs = (md[0] + md[1]) / (mp[0] + mp[1])
print('weighted moments ratio data/psf (Ixx+Iyy): %.3f   (alert: ixx/ixxPSF %.2f, iyy/iyyPSF %.2f)' % (size_obs, 0.22756281/0.1068439, 0.18006721/0.10709389))
# injection: put the fitted PSF into pure noise drawn from the UNCERT map, and into the real difference cutout background patches
rng = np.random.default_rng(7); N = 4000; ratios = []; dch = []
for k in range(N):
    noise = rng.normal(0, sig)
    sim = pimg + noise
    m = moments(sim, x0, y0); ratios.append((m[0] + m[1]) / (mp[0] + mp[1]))
ratios = np.array(ratios)
print('injection (%d point sources, same flux and noise): size ratio median %.3f, 84th %.3f, 97.5th %.3f; fraction >= observed %.3f' % (N, np.median(ratios), *np.percentile(ratios, [84, 97.5]), (ratios >= size_obs).mean()))
# also the delta-chi2 test on injections for the best extended width (1.0 pix)
for k in range(300):
    sim = pimg + r0.x[3] + rng.normal(0, sig)
    a, c0 = fit(0.0, sim, sig, list(r0.x)); b, c1 = fit(1.0, sim, sig, list(r0.x)); dch.append(c0 - c1)
dch = np.array(dch)
json.dump(dict(psf_fit=list(r0.x), chi2_psf=chi_psf, npix=int(img.size), size_ratio_obs=size_obs, inj_ratio_pct=list(np.percentile(ratios, [16, 50, 84, 97.5])), frac_ge=float((ratios >= size_obs).mean()), dchi2_inj_pct=list(np.percentile(dch, [50, 84, 97.5]))), open('./work/ext_check.json', 'w'), indent=1)
print('injected point sources: chi2(PSF) - chi2(PSF x 1pix Gaussian) median %.2f, 84th %.2f, 97.5th %.2f' % tuple(np.percentile(dch, [50, 84, 97.5])))
