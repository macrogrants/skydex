"""How the tables here were made from the public files. Not needed to check the numbers; it needs the raw data.

usage: python assemble.py SDSS_DIR XSHOOTER_DIR GAIA_FILE ZTF_FILE
  SDSS_DIR      the 12 files spec-015199-<MJD>-4588979658.fits of SDSS DR20 (the full versions, with single exposures)
  XSHOOTER_DIR  the 12 reduced UVB and VIS spectra of ESO programme 105.20ET.001 (archive.eso.org, object WDJ132145.14-130146.47)
  GAIA_FILE     Gaia DR4 epoch photometry of source 3609325691894053376 (parquet)
  ZTF_FILE      ZTF light curves as given by the SNAD viewer (json); its times are already corrected to the Sun"""
import sys, glob, json, os
import numpy as np, pandas as pd
from astropy.io import fits
from astropy.time import Time
from astropy.coordinates import SkyCoord, EarthLocation
import astropy.units as u
from astropy.utils import iers
iers.conf.auto_download = False; iers.conf.iers_degraded_accuracy = 'ignore'
SD, XS, GA, ZT = sys.argv[1:5]; OUT = os.path.dirname(os.path.abspath(__file__)) + '/'
STAR = SkyCoord(200.438088*u.deg, -13.029575*u.deg)          # J2000
APO = EarthLocation.from_geodetic(-105.82*u.deg, 32.78*u.deg, 2788*u.m); VLT = EarthLocation.from_geodetic(-70.4045*u.deg, -24.6272*u.deg, 2635*u.m)
C0 = 299792.458

def mid(mjd_utc, loc):
    t = Time(mjd_utc, format='mjd', scale='utc', location=loc); return (t.tdb + t.light_travel_time(STAR)).mjd
def vac(a):                                                   # air to vacuum (Morton 2000 inverse, as used by VALD)
    s = 1e4/a; return a*(1 + 8.336624212083e-5 + 2.408926869968e-2/(130.1065924522 - s*s) + 1.599740894897e-4/(38.92568793293 - s*s))
def rebin(w, f, iv, edges):                                   # inverse-variance average of the pixels whose centre falls in each bin
    i = np.digitize(w, edges) - 1; k = (i >= 0) & (i < len(edges)-1) & (iv > 0) & np.isfinite(f)
    a = np.bincount(i[k], iv[k], len(edges)-1); b = np.bincount(i[k], iv[k]*f[k], len(edges)-1); return b/np.maximum(a, 1e-30), a

# --- SDSS: stack of the 12 visits on the original grid, and every single exposure in 6 A bins
L = np.arange(3.5500, 4.0200, 1e-4); A = np.zeros(len(L)); B = A.copy(); E6 = np.arange(4000, 7902, 6.); exp = []
for fn in sorted(glob.glob(SD + '/spec-*.fits')):
    h = fits.open(fn); d = h[1].data; i = np.round((d['LOGLAM'] - L[0])/1e-4).astype(int); iv = np.where(d['AND_MASK'] & (1 << 23), 0, d['IVAR']).astype(float); np.add.at(A, i, iv); np.add.at(B, i, iv*d['FLUX'])
    for x in h[1:]:
        if x.name.startswith('MJD_EXP'):
            t = x.header['TAI-BEG']/86400 + x.header['EXPTIME']/172800 - 37/86400; d = x.data; w = 10**d['LOGLAM'].astype(float); f = d['FLUX'].astype(float); iv = np.where(np.isfinite(d['IVAR']), d['IVAR'], 0).astype(float)
            from scipy.ndimage import median_filter
            iv[abs(f - median_filter(f, 25))*np.sqrt(iv) > 6] = 0  # cosmic rays
            exp.append(('SDSS', mid(t, APO), x.header['EXPTIME'], *rebin(w, f, iv, E6)))
k = A > 0; w = 10**L[k]; pd.DataFrame(dict(wave_vac=w.round(2), flux=(B[k]/A[k]).round(3), err=(A[k]**-.5).round(3))).to_csv(OUT + 'spectrum_sdss.csv', index=False); print('SDSS visits', len(glob.glob(SD + '/spec-*.fits')), 'exposures', len(exp))

# --- X-shooter: air to vacuum, observatory to solar-system barycentre, 1.2 A bins
E1 = np.arange(3700, 7900.1, 1.2); ab = np.zeros(len(E1)-1); bb = ab.copy(); arms = {}
for fn in sorted(glob.glob(XS + '/ADP*.fits')):
    h = fits.open(fn); p = h[0].header; d = h[1].data; t = p['MJD-OBS'] + p['EXPTIME']/172800; T = Time(t, format='mjd', scale='utc'); v = STAR.radial_velocity_correction(obstime=T, location=VLT).to(u.km/u.s).value
    w = vac(d['WAVE'][0].astype(float)*10)*(1 + v/C0); f = d['FLUX'][0].astype(float)*1e17; e = d['ERR'][0].astype(float)*1e17; ok = (d['QUAL'][0] == 0) & (e > 0) & np.isfinite(f); ok &= (w < 5560) if w[0] < 4000 else (w > 5600); iv = np.where(ok, 1/np.where(e > 0, e, 1)**2, 0)
    a, b = rebin(w, f, iv, E1); ab += b; bb += a*b; r6 = rebin(w, f, iv, E6); key = round(p['MJD-OBS'], 2); arms.setdefault(key, []).append((t, p['EXPTIME'], *r6)); print(os.path.basename(fn), p['DISPELEM'], 'MJD %.4f, velocity correction %+.1f km/s' % (t, v))
k = ab > 0; pd.DataFrame(dict(wave_vac=((E1[1:]+E1[:-1])/2)[k].round(1), flux=(bb[k]/ab[k]).round(3), err=(ab[k]**-.5).round(3))).to_csv(OUT + 'spectrum_vlt.csv', index=False)
for key, q in sorted(arms.items()): a = q[0][3] + q[1][3]; exp.append(('VLT', mid(np.mean([x[0] for x in q]), VLT), np.mean([x[1] for x in q]), (q[0][2]*q[0][3] + q[1][2]*q[1][3])/np.maximum(a, 1e-30), a))

# --- single exposures, one row each: flux and error in 6 A bins
c = [f'{x:.0f}' for x in (E6[1:]+E6[:-1])/2]; rows = []
for tel, t, x, f, a in exp:
    m = np.median(f[a > 0]); rows.append([tel, f'{t:.5f}', f'{x:.0f}', 'flux'] + [f'{q/m:.3f}' if z > 0 else '' for q, z in zip(f, a)]); rows.append([tel, f'{t:.5f}', f'{x:.0f}', 'err'] + [f'{z**-.5/m:.3f}' if z > 0 else '' for z in a])
pd.DataFrame(rows, columns=['telescope', 'bmjd_mid', 'exptime_s', 'what'] + c).to_csv(OUT + 'exposures.csv', index=False)

# --- light curves
g = pd.read_parquet(GA); g = g[g.source_id == 3609325691894053376].drop_duplicates('transit_id'); jd = g.g_obs_time.to_numpy(float) + 2455197.5; jd -= 1.550519768e-8*(jd - 2443144.5003725); f = g.g_flux.to_numpy(float); s = g.g_flux_over_error.to_numpy(float); k = np.isfinite(f) & (f > 0) & (s > 0); R = [('Gaia G', jd[k] - 2400000.5, -2.5*np.log10(f[k]/np.median(f[k])), 1.0857/s[k])]
for q in json.load(open(ZT)).values():
    b = q['meta']['filter']
    if b not in ('zg', 'zr') or len(q['lc']) < 15: continue
    m = np.array([x['mag'] for x in q['lc']]); R.append(('ZTF ' + b[1], np.array([x['mjd'] for x in q['lc']]) + 69.184/86400, m - np.median(m), np.array([x['magerr'] for x in q['lc']])))
o = pd.concat([pd.DataFrame(dict(band=b, bmjd=t, dmag=m, err=e)) for b, t, m, e in R]).sort_values(['band', 'bmjd'])
o = pd.concat([q[abs(q.dmag) < max(5*1.4826*np.median(abs(q.dmag)), .05)] for _, q in o.groupby('band')]); o['bmjd'] = o.bmjd.round(5); o['dmag'] = o.dmag.round(4); o['err'] = o.err.round(4); o.to_csv(OUT + 'epochs.csv', index=False); print(o.band.value_counts().to_dict())
