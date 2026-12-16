# Template flux of the faint Legacy Survey source 0.49" S of the alert, and a two-source fit of the difference image
import numpy as np, json
from astropy.io import fits
from astropy.wcs import WCS
from scipy.optimize import least_squares
from scipy.ndimage import map_coordinates
LS = (302.2995159523049, -27.96740417311302); AL = (302.2995258712, -27.9672674665)
res = {}
for kind in ['Template', 'Difference', 'Science']:
    H = fits.open(f'./work/fink/alert_{kind}.fits'); img = H[0].data.astype(float); sig = np.sqrt(H[1].data.astype(float))
    psf = H[2].data.astype(float); psf /= psf.sum(); c = psf.shape[0] // 2
    w = WCS(H[0].header); (xa, ya), (xl, yl) = w.world_to_pixel_values(*AL), w.world_to_pixel_values(*LS)
    ny, nx = img.shape; yy, xx = np.mgrid[0:ny, 0:nx]; good = np.isfinite(img) & (sig > 0)
    P = lambda x0, y0: map_coordinates(psf, [yy - y0 + c, xx - x0 + c], order=3, mode='constant')
    # fixed-position linear fits: background + PSF at alert + PSF at LS source
    A = np.stack([np.ones_like(img), P(xa, ya), P(xl, yl)], -1)[good] / sig[good][:, None]; b = img[good] / sig[good]
    coef, *_ = np.linalg.lstsq(A, b, rcond=None); cov = np.linalg.inv(A.T @ A); err = np.sqrt(np.diag(cov))
    print(f'{kind:10s} fixed positions: flux at alert {coef[1]:7.0f} ± {err[1]:4.0f} nJy | flux at LS source (0.49" S) {coef[2]:6.0f} ± {err[2]:4.0f} nJy')
    res[kind] = dict(alert=[float(coef[1]), float(err[1])], ls=[float(coef[2]), float(err[2])], alert_pix=[float(xa), float(ya)], ls_pix=[float(xl), float(yl)])
    if kind == 'Difference':
        # free single-PSF centroid vs alert catalogue position
        r = least_squares(lambda p: ((img - p[0] * P(p[1], p[2]) - p[3]) / sig)[good], [coef[1], xa, ya, 0])
        J = r.jac; C = np.linalg.inv(J.T @ J); e = np.sqrt(np.diag(C))
        sc = np.sqrt(abs(np.linalg.det(w.pixel_scale_matrix))) * 3600
        print(f'   free PSF centroid offset from catalogue position: dx {(r.x[1]-xa)*sc:+.3f}" dy {(r.x[2]-ya)*sc:+.3f}" (±{e[1]*sc:.3f}", ±{e[2]*sc:.3f}")  flux {r.x[0]:.0f}')
        res['diff_centroid_offset_arcsec'] = [float((r.x[1]-xa)*sc), float((r.x[2]-ya)*sc), float(e[1]*sc), float(e[2]*sc)]
json.dump(res, open('./work/blend_check.json', 'w'), indent=1)
# single free PSF on the template (where and how bright is the static source?)
H = fits.open('./work/fink/alert_Template.fits'); img = H[0].data.astype(float); sig = np.sqrt(H[1].data.astype(float))
psf = H[2].data.astype(float); psf /= psf.sum(); c = psf.shape[0] // 2; w = WCS(H[0].header)
ny, nx = img.shape; yy, xx = np.mgrid[0:ny, 0:nx]; good = np.isfinite(img) & (sig > 0)
P = lambda x0, y0: map_coordinates(psf, [yy - y0 + c, xx - x0 + c], order=3, mode='constant')
(xa, ya) = w.world_to_pixel_values(*AL); (xl, yl) = w.world_to_pixel_values(*LS)
r = least_squares(lambda p: ((img - p[0] * P(p[1], p[2]) - p[3]) / sig)[good], [1500, xl, yl, 0])
C = np.linalg.inv(r.jac.T @ r.jac); e = np.sqrt(np.diag(C))
ra_, de_ = w.pixel_to_world_values(r.x[1], r.x[2])
d = lambda a, b: (np.hypot((a[0]-b[0])*np.cos(np.radians(b[1])), a[1]-b[1])*3600)
print(f'Template single free PSF: flux {r.x[0]:.0f} ± {e[0]:.0f} nJy at {ra_:.6f} {de_:.6f}: {d((ra_,de_),AL):.2f}" from alert, {d((ra_,de_),LS):.2f}" from LS source; pix err {e[1]:.2f},{e[2]:.2f}')
res['template_free'] = dict(flux=float(r.x[0]), err=float(e[0]), ra=float(ra_), dec=float(de_), sep_alert=float(d((ra_,de_),AL)), sep_ls=float(d((ra_,de_),LS)))
json.dump(res, open('./work/blend_check.json', 'w'), indent=1)
