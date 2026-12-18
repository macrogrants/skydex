#!/usr/bin/env python
"""Forced photometry of a star on SkyMapper DR4 cut-outs, tied to Pan-STARRS stars in the same cut-out.

    uv run -q --with astropy --with numpy --with pandas --with requests python -I runs/vanish2/skymapper/smss_phot.py STAR RA DEC

For each image: aperture sums (radius 3 arcsec, sky from a 7 to 12 arcsec ring) at Pan-STARRS positions; zero point and a colour term
(SkyMapper minus Pan-STARRS, against g-r) from stars of magnitude 15.5 to 19.5; flux at the target's position in microjansky; the same
at 12 empty positions 20 to 40 arcsec away as a check on the error. Writes STAR_skymapper.csv (one row per image)."""
import sys, glob, time, warnings, importlib.util, numpy as np, pandas as pd
warnings.simplefilter('ignore')
from astropy.io import fits; from astropy.wcs import WCS
R = './'   # folder holding the downloaded images (not attached)
sp = importlib.util.spec_from_file_location('vc', R + 'scripts/vizier_cone.py'); vc = importlib.util.module_from_spec(sp); sp.loader.exec_module(vc)
star, ra0, dec0 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
rows, ok = vc.cone('II/349/ps1', ra0, dec0, 260, cols='RAJ2000,DEJ2000,gmag,rmag,gKmag,rKmag,Nd', nmax=3000)
P = pd.DataFrame(rows).apply(pd.to_numeric, errors='coerce'); P = P[(P.Nd >= 8) & ((P.rmag - P.rKmag) < 0.1)].dropna(subset=['gmag', 'rmag']).copy(); P['gr'] = P.gmag - P.rmag
P['sep'] = np.hypot((P.RAJ2000 - ra0) * np.cos(np.radians(dec0)), P.DEJ2000 - dec0) * 3600; TGR = float(P[P.sep < 1.5].gr.iloc[0]) if (P.sep < 1.5).any() else 0.0
def ap(img, x, y, r, r1, r2):
    n = int(r2) + 2; xi, yi = int(round(x)), int(round(y))
    if xi - n < 0 or yi - n < 0 or xi + n >= img.shape[1] or yi + n >= img.shape[0]: return np.nan, np.nan
    c = img[yi - n:yi + n + 1, xi - n:xi + n + 1].astype(float); yy, xx = np.mgrid[-n:n + 1, -n:n + 1]; d = np.hypot(xx - (x - xi), yy - (y - yi))
    sky = c[(d >= r1) & (d <= r2) & np.isfinite(c)]; k = d <= r
    if len(sky) < 30 or not np.isfinite(c[k]).all(): return np.nan, np.nan
    m = np.median(sky); s = 1.4826 * np.median(np.abs(sky - m)); return (c[k] - m).sum(), s * np.sqrt(k.sum())
M = []  # first pass: comparison-star zero points on every image, to fit one colour term per band from all images together
IM = {}
for f in sorted(glob.glob(R + f'runs/vanish2/skymapper/data/{star}_*.fits')):
    try: h = fits.getheader(f); img = fits.getdata(f).astype(float)
    except Exception as e: print(f.split('/')[-1], 'unreadable'); continue
    band = f.split('_')[-2]; w = WCS(h); sc = np.sqrt(abs(np.linalg.det(w.pixel_scale_matrix))) * 3600; r, r1, r2 = 3 / sc, 7 / sc, 12 / sc
    x, y = w.all_world2pix(P.RAJ2000.values, P.DEJ2000.values, 0); A = np.array([ap(img, a, b, r, r1, r2) for a, b in zip(x, y)]); Q = P.assign(flux=A[:, 0], ferr=A[:, 1])
    C = Q[(Q.sep > 15) & (Q[band + 'mag'] > 15.5) & (Q[band + 'mag'] < 20.0) & (Q.flux > 6 * Q.ferr)].copy(); C['zp'] = C[band + 'mag'] + 2.5 * np.log10(C.flux); C['dz'] = C.zp - C.zp.median(); C['band'] = band; C['image'] = f
    IM[f] = (h, img, w, sc, band, C); M.append(C[['band', 'gr', 'dz']])
M = pd.concat(M); CT = {}
for b, q in M.groupby('band'):
    k = np.ones(len(q), bool)
    for _ in range(4):
        co = np.polyfit(q.gr[k], q.dz[k], 1); res = q.dz - np.polyval(co, q.gr); s = 1.4826 * np.median(np.abs(res[k] - np.median(res[k]))); k = np.abs(res) < 3 * max(s, 0.03)
    CT[b] = float(co[0]); print(f'band {b}: colour term {co[0]:+.3f} mag per mag of g-r, from {k.sum()} star measurements, scatter {s:.3f}')
out = []
for f, (h, img, w, sc, band, C) in IM.items():
    if len(C) < 3: print(f.split('/')[-1], 'too few comparison stars', len(C)); continue
    r, r1, r2 = 3 / sc, 7 / sc, 12 / sc; z = C.zp - CT[band] * (C.gr - TGR); zp = float(np.median(z)); s = float(1.4826 * np.median(np.abs(z - zp))) ; k = np.ones(len(C), bool); co = [CT[band]]
    tx, ty = w.all_world2pix([ra0], [dec0], 0); tf, te = ap(img, float(tx[0]), float(ty[0]), r, r1, r2)
    ang = np.linspace(0, 2 * np.pi, 13)[:-1]; E = np.array([ap(img, float(tx[0]) + rr / sc * np.cos(a), float(ty[0]) + rr / sc * np.sin(a), r, r1, r2)[0] for a, rr in zip(ang, [22, 30, 38] * 4)])
    ujy = lambda fl: fl * 10**(-0.4 * (zp - 23.9)); mjd = h.get('MJD-OBS') or h.get('MJD_OBS')
    out.append(dict(image=f.split('_')[-1][:-5], band=band, mjd=mjd, date=str(h.get('DATE-OBS') or h.get('DATE'))[:10], n_comp=int(k.sum()), zp=round(float(zp), 3), zp_scatter=round(float(s), 3), colour_term=round(float(co[0]), 3), flux_uJy=round(float(ujy(tf)), 2), err_uJy=round(float(ujy(te)), 2), empty_scatter_uJy=round(float(ujy(np.nanstd(E))), 2), empty_mean_uJy=round(float(ujy(np.nanmean(E))), 2), fwhm=h.get('MEANFWHM') or h.get('FWHM')))
D = pd.DataFrame(out); D.to_csv(R + f'runs/vanish2/skymapper/{star}_skymapper.csv', index=False); pd.set_option('display.width', 220); print(D.to_string(index=False))
