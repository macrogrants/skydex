"""Hubble time-tag events -> light curves in 100-second steps. Usage: python -I extract_hubble.py <folder with the MAST files> <output folder>
Files needed (public, MAST), each with _tag.fits and _x1d.fits: STIS G230L, ofo501030, ofo502020, ofo502030 (programme 18100) and, for the check star GD 356,
oemw01020, 030, 040, 060 and oemw03010 to 060 (programme 16719). COS G230L, programme 14736: ld5301r7q, r9q, rdq, rfq, riq, rpq, rrq, rtq (_corrtag.fits).
STIS: the spectrum is tilted by about 14 rows, so its centre is fitted column by column and the star is summed within 15 rows of it; background from rows 35 to 85 away on both sides.
COS: stripe B (about 2,455 to 2,899 A), 6 rows on each side of its centre; background from rows 16 to 32 away on both sides.
Times: middle of each step, corrected to the solar-system barycentre (from the Earth's centre, good to 0.03 s), TDB."""
import csv, glob, os, sys
import astropy.units as u, numpy as np
from astropy.coordinates import EarthLocation, SkyCoord
from astropy.io import fits
from astropy.time import Time
src, out = sys.argv[1:3]; STEP = 100.0; GEO = EarthLocation.from_geocentric(0, 0, 0, unit='m')
BANDS = [(1750, 3100), (1750, 2000), (2000, 2300), (2300, 2600), (2600, 2900), (2900, 3100)]

def bary(mjd_utc, ra, dec):
    t = Time(mjd_utc, format='mjd', scale='utc', location=GEO)
    return t.tdb.mjd + t.light_travel_time(SkyCoord(ra, dec, unit='deg'), 'barycentric').to(u.d).value

def edges(a, b):
    return np.linspace(a, b, max(1, int(round((b-a)/STEP)))+1)

HEAD = ('exposure', 'angstrom', 'mjd_tdb', 'seconds', 'star_per_s', 'error', 'background_per_s')

def save(name, rows):
    with open(os.path.join(out, name), 'w', newline='') as o: csv.writer(o).writerows([HEAD]+rows)

def stis(f, ra, dec, bands):
    """reads the events twice, a million at a time: first the image to find the star's track, then the counts"""
    x1d = fits.getdata(f.replace('_tag', '_x1d'), 1); lam = np.array(x1d['WAVELENGTH'][0], float); h = fits.open(f, memmap=True); d = h[1].data; n = len(d); image = np.zeros(1024*1024, 'i8')
    def part(a):
        q = d[a:a+1000000]; x = (np.array(q['AXIS1'], 'i4')-1)//2; y = (np.array(q['AXIS2'], 'i4')-1)//2; ok = (x >= 0) & (x < 1024) & (y >= 0) & (y < 1024); return np.array(q['TIME'], float)[ok], x[ok], y[ok]
    for a in range(0, n, 1000000): t, x, y = part(a); image += np.bincount(y*1024+x, minlength=1024*1024)
    image = image.reshape(1024, 1024); y0 = int(np.argmax(np.convolve(image[:, 301:1000].sum(1).astype(float), np.ones(15), 'same'))); xc, yc, w = [], [], []
    for a in range(150, 1000, 50):
        c = image[y0-30:y0+31, a:a+50].sum(1).astype(float); c -= np.median(c); k = int(np.argmax(np.convolve(c, np.ones(5), 'same'))); r = np.arange(max(0, k-7), min(61, k+8))
        xc.append(a+24.5); yc.append(y0-30+(c[r]*r).sum()/c[r].sum()); w.append(np.sqrt(max(c[r].sum(), 1)))
    p = np.polyfit(xc, yc, 2, w=w); scale = 31/100; G = [edges(float(g['START']), float(g['STOP'])) for g in h['GTI'].data]; S = [np.zeros((len(bands), len(e)-1)) for e in G]; B = [np.zeros_like(v) for v in S]
    for a in range(0, n, 1000000):
        t, x, y = part(a); off = abs(y-np.polyval(p, x)); wl = lam[x]
        for i, e in enumerate(G):
            for j, (lo, hi) in enumerate(bands): q = (wl >= lo) & (wl < hi); S[i][j] += np.histogram(t[q & (off <= 15)], e)[0]; B[i][j] += np.histogram(t[q & (off > 35) & (off <= 85)], e)[0]
    rows = []
    for e, s, b in zip(G, S, B):
        dt = e[1]-e[0]; tm = bary(h[0].header['TEXPSTRT']+(e[:-1]+dt/2)/86400, ra, dec)
        for (lo, hi), si, bi in zip(bands, s, b): rows += [(os.path.basename(f)[:9], f'{lo}-{hi}', f'{tt:.7f}', f'{dt:.2f}', f'{(i-scale*j)/dt:.4f}', f'{np.sqrt(i+scale**2*j)/dt:.4f}', f'{j*scale/dt:.4f}') for tt, i, j in zip(tm, si, bi)]
    print(os.path.basename(f), h[0].header['TARGNAME'], 'rows', np.round(np.polyval(p, [200, 500, 900]), 1), 'steps', len(rows)//len(bands), flush=True); h.close()
    return rows

find = lambda p: sorted(glob.glob(os.path.join(src, '**', p), recursive=True))
save('hubble_wdj0412.csv', [r for f in find('ofo50*_tag.fits') for r in stis(f, 63.1910, 75.8286, BANDS)])
save('hubble_gd356.csv', [r for f in find('oemw01*_tag.fits')+find('oemw03*_tag.fits') for r in stis(f, 250.2368, 53.6847, BANDS)])
rows = []
for f in find('ld5301r*q_corrtag.fits'):
    h = fits.open(f, memmap=True); d = h['EVENTS'].data; hd = h['EVENTS'].header; t = np.array(d['TIME'], 'f8'); x = np.array(d['XCORR']); y = np.array(d['YCORR']); wl = np.array(d['WAVELENGTH']); k = (x > 30) & (x < 990)
    s = np.convolve(np.histogram(y[k], np.arange(1025))[0].astype(float), np.ones(9), 'same'); c = 236+int(np.argmax(s[236:330])); star = k & (abs(y-c) <= 6); sky = k & (abs(abs(y-c)-24) <= 8)
    e = np.linspace(0, hd['EXPTIME'], int(hd['EXPTIME']//STEP)+1); dt = e[1]-e[0]; scale = 13/34  # 13 rows of star, 34 of background
    tm = bary(hd['EXPSTART']+(e[:-1]+dt/2)/86400, 232.39543, 29.46718); a = np.histogram(t[star], e)[0]; b = np.histogram(t[sky], e)[0]
    rows += [(os.path.basename(f)[:9], 'stripe B', f'{tt:.7f}', f'{dt:.2f}', f'{(i-scale*j)/dt:.4f}', f'{np.sqrt(i+scale**2*j)/dt:.4f}', f'{j*scale/dt:.4f}') for tt, i, j in zip(tm, a, b)]
    print(os.path.basename(f), 'row', c, 'wavelengths', np.round(np.percentile(wl[star], [1, 99])), 'steps', len(a), flush=True); h.close()
save('hubble_j1529.csv', rows)
