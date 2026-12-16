# Best-fit extra Gaussian broadening (pix) of the alert PSF model needed to fit each difference-image source
import json, sys, numpy as np, requests, os
from astropy.io import fits
from scipy.optimize import least_squares, minimize_scalar
from scipy.ndimage import gaussian_filter, map_coordinates
def get(dsid):
    f = f'./work/fink/cut_{dsid}.fits'
    if not os.path.exists(f):
        r = requests.post('https://api.lsst.fink-portal.org/api/v1/cutouts', json={'diaSourceId': str(dsid), 'kind': 'Difference', 'output-format': 'FITS'}, timeout=120)
        open(f, 'wb').write(r.content)
    return fits.open(f)
def analyse(dsid):
    H = get(dsid); img = H[0].data.astype(float); sig = np.sqrt(H[1].data.astype(float)); psf = H[2].data.astype(float); psf /= psf.sum()
    ny, nx = img.shape; c = psf.shape[0] // 2; yy, xx = np.mgrid[0:ny, 0:nx]
    good = np.isfinite(img) & np.isfinite(sig) & (sig > 0)
    def model(p, es):
        P = gaussian_filter(psf, es) if es > 0 else psf; P = P / P.sum()
        return p[0] * map_coordinates(P, [yy - p[2] + c, xx - p[1] + c], order=3, mode='constant') + p[3]
    j = np.unravel_index(np.nanargmax(np.where(good, gaussian_filter(np.nan_to_num(img), 1), -1e9)), img.shape)
    p0 = [np.nansum(img[max(0,j[0]-3):j[0]+4, max(0,j[1]-3):j[1]+4]), j[1], j[0], 0.0]
    def chi(es, ret=False):
        r = least_squares(lambda p: ((img - model(p, es)) / sig)[good], p0)
        return (r, (r.fun**2).sum()) if ret else (r.fun**2).sum()
    es_grid = np.arange(0, 3.01, 0.25); ch = np.array([chi(e) for e in es_grid])
    k = np.argmin(ch); best = es_grid[k]
    # 1-sigma interval from delta chi2 = 1 on the grid (interpolated)
    fine = np.linspace(0, 3, 301); chf = np.interp(fine, es_grid, ch); ok = fine[chf <= ch.min() + 1]
    psf_fwhm_pix = 2.355 * np.sqrt((psf * (np.arange(psf.shape[0]) - c)[None, :]**2).sum())
    return dict(id=str(dsid), best_sigma_pix=float(best), lo=float(ok.min()), hi=float(ok.max()), dchi2_vs_psf=float(ch[0] - ch.min()), psf_fwhm_pix=float(psf_fwhm_pix))
if __name__ == '__main__':
    V = json.load(open('./work/fink/visit_sso.json'))
    C = json.load(open('./work/fink/visit_cone.json'))
    targets = [('NZ546 alert', 170631102050336863, 11.0, None)]
    for a in C:
        if a['r:diaSourceId'] in (170631102050861240, 170631102049289131, 170631102049289195):
            targets.append(('unassoc. no-template', a['r:diaSourceId'], a['r:snr'], None))
    for a in V: targets.append(('known asteroid ' + a['f:sso_name'], a['r:diaSourceId'], a['r:snr'], a['r:trailLength']))
    out = []
    for lab, d, snr, tl in targets:
        r = analyse(d); r.update(label=lab, snr=snr); out.append(r)
        print(f"{lab:28s} snr {snr:6.1f}  extra sigma {r['best_sigma_pix']:.2f} pix ({r['lo']:.2f}-{r['hi']:.2f})  dchi2 {r['dchi2_vs_psf']:.1f}  psf fwhm {r['psf_fwhm_pix']:.2f} pix", flush=True)
    json.dump(out, open('./work/broaden.json', 'w'), indent=1)
