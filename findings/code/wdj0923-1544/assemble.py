"""How epochs.csv, atlas.csv, exposures.csv and spectra.csv were made. Needs the public raw files (not attached), all in one folder:
  gaia_epoch.parquet   the star's rows of the Gaia DR4 epoch photometry
  ztf.json             the star's ZTF light curves from the SNAD viewer (its times are already heliocentric)
  ps1.csv              the star's Pan-STARRS1 DR2 detections
  atlas.txt            ATLAS forced photometry on difference images at the star's position (fallingstar-data.com/forcedphot)
  spec-5310-55983-FFFF.fits            SDSS DR17 full spectra of plate 5310: the star (fibre 0560) and 37 comparison stars
  spec-102037-60374-63050394819071160.fits   the SDSS DR20 spectrum of 2024
usage: uv run --with numpy,astropy,duckdb,pandas python assemble.py FOLDER"""
import sys, json, glob, re, csv, numpy as np, pandas as pd, duckdb, astropy.units as u
from astropy.io import fits
from astropy.time import Time
from astropy.coordinates import SkyCoord, EarthLocation, get_body_barycentric
D = sys.argv[1].rstrip('/'); RA, DE = 140.8865365, 15.7344951; C = SkyCoord(RA*u.deg, DE*u.deg); X = C.cartesian.xyz.value
def bary(t): return (t.tdb + t.light_travel_time(C, kind='barycentric')).mjd
rows = []
# Gaia: barycentric TCB, days from 2010.0 (JD 2455197.5) -> TDB; 0.003 mag added to the errors
g = duckdb.sql(f"select g_obs_time t, g_mag m, g_flux f, g_flux_error e from '{D}/gaia_epoch.parquet' where g_flux is not null order by 1").df()
jd = g.t + 2455197.5; t = jd - 1.550519768e-8*(jd - 2443144.5003725) - 2400000.5
rows += [('Gaia_G', a, b, c) for a, b, c in zip(t, g.m, np.hypot(1.0857*g.e/g.f, .003))]
# ZTF: heliocentric UTC -> TDB (+69.184 s) -> barycentre
for k, v in json.load(open(f'{D}/ztf.json')).items():
    b = v['meta']['filter']
    if b not in ('zg', 'zr'): continue
    a = np.array([(x['mjd'], x['mag'], x['magerr']) for x in v['lc']]); t = a[:, 0] + 69.184/86400
    s = get_body_barycentric('sun', Time(t, format='mjd', scale='tdb'), ephemeris='builtin').xyz.to_value(u.AU); t = t + (s.T @ X)*499.00478384/86400
    rows += [(f"ZTF_{b[1]}_{v['meta']['fieldid']}", *q) for q in zip(t, a[:, 1], a[:, 2])]
# Pan-STARRS1: UTC at the telescope
p = pd.read_csv(f'{D}/ps1.csv'); p = p[(p.psfFlux > 0) & (p.psfQfPerfect > .85)]
t = bary(Time(p.obsTime.values, format='mjd', scale='utc', location=EarthLocation.from_geodetic(-156.256*u.deg, 20.708*u.deg, 3055*u.m)))
rows += [(f"PS1_{'grizy'[i-1]}", a, 8.9 - 2.5*np.log10(f), 1.0857*e/f) for i, a, f, e in zip(p.filterID, t, p.psfFlux, p.psfFluxErr)]
pd.DataFrame(rows, columns=['band', 'bmjd_tdb', 'mag', 'err']).sort_values(['band', 'bmjd_tdb']).to_csv('epochs.csv', index=False, float_format='%.6f')
# ATLAS: start of the 30 s exposure, UTC at the telescope (place set to Hawaii; the choice matters less than 0.05 s)
a = pd.read_csv(f'{D}/atlas.txt', sep=r'\s+'); a = a[(a.err == 0) & (a['chi/N'] < 3) & (a.duJy < 40) & a.F.isin(['o', 'c'])]
t = bary(Time(a['###MJD'].values + 15/86400, format='mjd', scale='utc', location=EarthLocation.from_geodetic(-156.256*u.deg, 20.708*u.deg, 3055*u.m)))
pd.DataFrame(dict(band=a.F.values, bmjd_tdb=t.round(6), ujy=a.uJy.values, err=a.duJy.values)).to_csv('atlas.csv', index=False)
# spectra
site = EarthLocation.from_geodetic(-105.82*u.deg, 32.78*u.deg, 2788*u.m); S = []; E = {}
def col(d, n): return d[[q for q in d.names if q.lower() == n][0]].astype(float)
def add(name, h, cam):
    d = h.data; w = 10**col(d, 'loglam'); f, iv = col(d, 'flux'), col(d, 'ivar'); k = ((w > 3850) & (w < 5300)) | ((w > 5780) & (w < 5980)) if cam == 'blue' else ((w > 6300) & (w < 7200))
    c = f/col(d, 'calib') if 'calib' in [q.lower() for q in d.names] else np.full(len(f), np.nan)
    S.append(pd.DataFrame(dict(exposure=name, camera=cam, wave=w[k].round(2), flux=f[k].round(3), ivar=iv[k].round(4), counts=c[k].round(1))))
    if h.header.get('TAI-BEG'): t = Time(h.header['TAI-BEG']/86400 + h.header['EXPTIME']/2/86400, format='mjd', scale='tai', location=site); E[name] = (name, round(bary(t), 6), h.header['EXPTIME'])
h = fits.open(f'{D}/spec-5310-55983-0560.fits'); ids = sorted({int(x.name.split('-')[1]) for x in h[4:]})
for x in h[4:]: add(f"2012-{ids.index(int(x.name.split('-')[1]))+1}", x, 'blue' if x.name[0] == 'B' else 'red')
S.append(pd.DataFrame(dict(exposure='2012-coadd', camera='both', wave=(10**col(h[1].data, 'loglam')).round(2), flux=col(h[1].data, 'flux').round(3), ivar=col(h[1].data, 'ivar').round(4), counts=np.nan)).query('(wave>3850 and wave<5300) or (wave>5780 and wave<5980) or (wave>6300 and wave<7200)'))
v = fits.open(f'{D}/spec-102037-60374-63050394819071160.fits')
for x in v[4:]:
    if x.header.get('TAI-BEG'): add('2024', x, 'blue'); add('2024', x, 'red'); break
pd.concat(S).to_csv('spectra.csv', index=False); pd.DataFrame(sorted(E.values()), columns=['exposure', 'bmjd_tdb_middle', 'seconds']).to_csv('exposures.csv', index=False)
