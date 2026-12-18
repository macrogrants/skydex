#!/usr/bin/env python
"""Brightness of a star on scanned sky-survey plates (Digitized Sky Survey cut-outs from STScI), against Pan-STARRS comparison stars.

    uv run -q --with astropy --with numpy --with pandas --with requests python -I runs/vanish2/plates/plate_phot.py STAR RA DEC PMRA PMDEC

RA, DEC in degrees at epoch 2017.5 (Gaia DR4), proper motion in mas/yr; the target's aperture is moved back to each plate's date.

Reads runs/vanish2/plates/data/STAR_*.fits. For each plate: aperture sums (radius 3 arcsec, sky from an 8 to 14 arcsec ring) at
the Pan-STARRS positions of every comparison star in the cut-out, a smooth curve of instrumental against catalogue magnitude
(plates are not linear), and the target's magnitude read off that curve. The error is the scatter of comparison stars within
1 mag of the target. Blue plates are tied to Pan-STARRS g, red plates to r, infrared plates to i.
Writes runs/vanish2/plates/STAR_plates.csv."""
import sys, glob, time, warnings, importlib.util, numpy as np, pandas as pd
warnings.simplefilter('ignore')
from astropy.io import fits; from astropy.wcs import WCS
R = './'   # folder holding the downloaded images (not attached)
sp = importlib.util.spec_from_file_location('vc', R + 'scripts/vizier_cone.py'); vc = importlib.util.module_from_spec(sp); sp.loader.exec_module(vc)
star, ra0, dec0 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); pmra, pmdec = (float(sys.argv[4]), float(sys.argv[5])) if len(sys.argv) > 5 else (0.0, 0.0)
BAND = {'POSSI-O': 'g', 'SERC-J': 'g', 'POSSI-E': 'r', 'AAO-SES': 'r', 'SERC-ER': 'r', 'SERC-I': 'i'}
rows, ok = vc.cone('II/349/ps1', ra0, dec0, 420, cols='RAJ2000,DEJ2000,gmag,rmag,imag,gKmag,rKmag,Nd', nmax=5000)
P = pd.DataFrame(rows).apply(pd.to_numeric, errors='coerce'); P = P[(P.Nd >= 8)].copy()
P['star'] = ((P.rmag - P.rKmag) < 0.10) & ((P.gmag - P.gKmag).fillna(0) < 0.15); P['gr'] = (P.gmag - P.rmag).clip(-0.5, 1.8)
P['sep'] = np.hypot((P.RAJ2000 - ra0) * np.cos(np.radians(dec0)), P.DEJ2000 - dec0) * 3600
print(f'{star}: {len(P)} Pan-STARRS objects within 7 arcmin; target row:', P[P.sep < 1.5][['gmag', 'rmag', 'imag', 'sep']].round(2).to_dict('records'))
def ap(img, x, y, r=3.0, r1=8.0, r2=14.0, scale=1.0):
    r, r1, r2 = r / scale, r1 / scale, r2 / scale; n = int(r2) + 2; xi, yi = int(round(x)), int(round(y))
    if xi - n < 0 or yi - n < 0 or xi + n >= img.shape[1] or yi + n >= img.shape[0]: return np.nan, np.nan
    c = img[yi - n:yi + n + 1, xi - n:xi + n + 1].astype(float); yy, xx = np.mgrid[-n:n + 1, -n:n + 1]; d = np.hypot(xx - (x - xi), yy - (y - yi))
    sky = c[(d >= r1) & (d <= r2)]; m = np.median(sky); s = 1.4826 * np.median(np.abs(sky - m)); k = d <= r
    return (c[k] - m).sum(), s * np.sqrt(k.sum())
out = []
for f in sorted(glob.glob(R + f'runs/vanish2/plates/data/{star}_*.fits')):
    h = fits.getheader(f); img = fits.getdata(f); w = WCS(h); band = BAND[h['SURVEY']]; scale = abs(h['CD1_1']) * 3600
    x, y = w.all_world2pix(P.RAJ2000.values, P.DEJ2000.values, 0); Q = P.assign(x=x, y=y, cmag=P[band + 'mag']).dropna(subset=['cmag'])
    # shift: centroid of bright stars
    dx, dy = [], []
    for _, q in Q[(Q.cmag > 15.5) & (Q.cmag < 18.5)].iterrows():
        xi, yi = int(round(q.x)), int(round(q.y)); n = 5
        if xi - n < 0 or yi - n < 0 or xi + n >= img.shape[1] or yi + n >= img.shape[0]: continue
        c = img[yi - n:yi + n + 1, xi - n:xi + n + 1].astype(float); c = c - np.median(c); c[c < 0.3 * c.max()] = 0
        if c.sum() <= 0: continue
        yy, xx = np.mgrid[-n:n + 1, -n:n + 1]; dx.append((c * xx).sum() / c.sum() + xi - q.x); dy.append((c * yy).sum() / c.sum() + yi - q.y)
    sx, sy = (np.median(dx), np.median(dy)) if len(dx) >= 5 else (0, 0)
    Q['x'] += sx; Q['y'] += sy
    # isolation: no other catalogue object brighter than (cat + 1.5) within 10 arcsec
    iso = []
    for i, q in Q.iterrows():
        d = np.hypot((Q.RAJ2000 - q.RAJ2000) * np.cos(np.radians(dec0)), Q.DEJ2000 - q.DEJ2000) * 3600; iso.append(((d > 0.5) & (d < 10) & (Q.cmag < q.cmag + 1.5)).sum() == 0)
    Q['iso'] = iso; A = np.array([ap(img, a, b, scale=scale) for a, b in zip(Q.x, Q.y)]); Q['flux'], Q['ferr'] = A[:, 0], A[:, 1]
    T = Q[Q.sep < 1.5]; C = Q[(Q.sep > 12) & Q.iso & Q.star & Q.gr.notna() & (Q.cmag > 16) & (Q.cmag < 22.3) & np.isfinite(Q.flux)].copy()
    C['det'] = C.flux > 3 * C.ferr; D = C[C.det].copy(); D['inst'] = -2.5 * np.log10(D.flux)
    # smooth curve: cat = poly2(inst), iterated clip
    k = np.ones(len(D), bool)
    for _ in range(4):
        M = np.c_[D.inst**2, D.inst, np.ones(len(D)), D.gr]; co = np.linalg.lstsq(M[k], D.cmag[k], rcond=None)[0]; res = D.cmag - M @ co; s = 1.4826 * np.median(np.abs(res[k] - np.median(res[k]))); k = np.abs(res) < 3 * max(s, 0.05)
    TGR = float(P[P.sep < 1.5].gr.iloc[0]) if len(P[P.sep < 1.5]) else 0.0
    # completeness: faintest magnitude bin where at least half of the comparison stars are detected
    lim = np.nan
    for m in np.arange(18, 22.3, 0.25):
        b = C[(C.cmag >= m) & (C.cmag < m + 0.5)]
        if len(b) >= 4 and b.det.mean() >= 0.5: lim = m + 0.5
    yr = float(str(h['DATE-OBS'])[:4]) + (float(str(h['DATE-OBS'])[5:7]) - 0.5) / 12; dt = yr - 2017.5
    rat, dect = ra0 + pmra * dt / 3.6e6 / np.cos(np.radians(dec0)), dec0 + pmdec * dt / 3.6e6
    tx, ty = w.all_world2pix([rat], [dect], 0); tf, te = ap(img, float(tx[0]) + sx, float(ty[0]) + sy, scale=scale)
    row = dict(star=star, survey=h['SURVEY'], plate=h['PLTLABEL'], date=str(h['DATE-OBS'])[:10], emulsion=h['EMULSION'], filter=h['FILTER'], tied_to='Pan-STARRS ' + band, n_comp=int(k.sum()), flux=round(float(tf), 1), flux_err=round(float(te), 1), snr=round(float(tf / te), 1), half_detected_to=lim)
    if tf > 3 * te:
        it = -2.5 * np.log10(tf); m = float(co[0] * it**2 + co[1] * it + co[2] + co[3] * TGR); near = D[k & (np.abs(D.cmag - m) < 1.0)]; e = float(np.sqrt(np.mean((near.cmag - (M[k & (np.abs(D.cmag - m) < 1.0)] @ co))**2))) if len(near) >= 4 else np.nan; row.update(colour_term=round(float(co[3]), 2), target_g_r=round(TGR, 2), mag_flux_lo=round(float(co[0] * (-2.5 * np.log10(tf + te))**2 + co[1] * (-2.5 * np.log10(tf + te)) + co[2] + co[3] * TGR), 2))
        row.update(mag=round(m, 2), err=round(e, 2), n_near=len(near))
    else:
        it = -2.5 * np.log10(max(tf, 0) + 2 * te); row.update(mag=np.nan, err=np.nan, n_near=0, fainter_than_2sigma=round(float(co[0] * it**2 + co[1] * it + co[2] + co[3] * TGR), 2))
    normal = float(sys.argv[6]) if len(sys.argv) > 6 else 20.5; S = C[np.abs(C.cmag - normal) < 0.35].copy(); fl = np.where(S.flux > 0, S.flux, np.nan); ii = -2.5 * np.log10(fl)
    S['pm'] = co[0] * ii**2 + co[1] * ii + co[2] + co[3] * S.gr; S['off'] = np.where((S.flux > 3 * S.ferr), S.pm - S.cmag, 9.0)
    toff = (row['mag'] - normal) if np.isfinite(row['mag']) else 9.0
    row.update(normal=normal, offset=round(float(toff), 2), same_mag_stars=len(S), same_mag_stars_as_faint=int((S.off >= toff).sum()), same_mag_offsets_16_50_84=' '.join(f'{v:+.2f}' for v in np.percentile(S.off, [16, 50, 84])) if len(S) else '')
    out.append(row); print({a: b for a, b in row.items() if a not in ('star', 'emulsion', 'filter')}, f'shift {sx:+.1f},{sy:+.1f} px, scale {scale:.2f}')
pd.DataFrame(out).to_csv(R + f'runs/vanish2/plates/{star}_plates.csv', index=False)
