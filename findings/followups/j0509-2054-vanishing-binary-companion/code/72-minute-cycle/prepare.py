"""Builds measurements.csv and atlas.csv from the public tables. Needs the raw data, which are not attached:
  gaia.csv         Gaia DR4 epoch photometry of source 2962800420831260288 (the star that switched off)
  gaia_partner.csv the same for 2962800420833120768 (its partner)
  ps1.csv          Pan-STARRS1 DR2 detections of object 82900773778448112 (MAST), column `partner` = the partner's constant flux (Jy) in that band
  wise.csv         AllWISE multi-epoch and NEOWISE single exposures within 2.5 arcsec, quality cuts below, profile-fit fluxes in counts
  decam.csv        our two-star fits on DECam frames (microJy): fA = the star, fB = the partner
  atlas.txt        answer of the ATLAS forced photometry server (difference images) for 77.37786 -20.910144, MJD 57200 to 61398
usage: python prepare.py <folder with those six files>"""
import sys, warnings, numpy as np, pandas as pd
warnings.filterwarnings('ignore')
from astropy.time import Time
from astropy.coordinates import SkyCoord, EarthLocation
import astropy.units as u
D = sys.argv[1].rstrip('/') + '/'
STAR = SkyCoord(77.377744 * u.deg, -20.910059 * u.deg)
SITE = dict(ps1=EarthLocation.from_geodetic(-156.2559, 20.7071, 3055), ctio=EarthLocation.from_geodetic(-70.8065, -30.1691, 2207), earth=EarthLocation.from_geocentric(0, 0, 0, unit='m'),
            a01=EarthLocation.from_geodetic(-155.576, 19.536, 3397), a02=EarthLocation.from_geodetic(-156.257, 20.708, 3055), a03=EarthLocation.from_geodetic(20.811, -32.378, 1766), a04=EarthLocation.from_geodetic(-70.765, -30.471, 1575), a05=EarthLocation.from_geodetic(-16.51, 28.30, 2390))

def bjd(mjd, scale, site):
    t = Time(np.asarray(mjd, float), format='mjd', scale=scale, location=SITE[site])
    return (t.tdb + t.light_travel_time(STAR)).jd

def gaia(name, label):   # Gaia times are barycentric already, on the TCB scale
    g = pd.read_csv(D + name).dropna(subset=['g_flux']).sort_values('g_obs_time')
    return pd.DataFrame(dict(survey=label, band='G', bjd_tdb=Time(g.g_obs_time.values + 2455197.5, format='jd', scale='tcb').tdb.jd, flux=g.g_flux, flux_err=g.g_flux_error, group=0, unit='electrons/s'))

p = pd.read_csv(D + 'ps1.csv'); p = p[p.psfQfPerfect > .85]   # times are mid-exposure, TAI
w = pd.read_csv(D + 'wise.csv').sort_values('mjd')            # kept: qual_frame > 0, qi_fact > 0, saa_sep > 0, no moon flag, nb = 1, w1rchi2 < 4
d = pd.read_csv(D + 'decam.csv'); d = d[d.mjd < 58050]
a = pd.read_csv(D + 'atlas.txt', sep=r'\s+').rename(columns={'###MJD': 'mjd', 'chi/N': 'chi'}); a = a[(a.err == 0) & (a.chi < 3) & (a.duJy < 60)].sort_values('mjd')
a['bjd_tdb'] = 0.0; site = 'a' + a.Obs.str[:2]                 # times are exposure starts, UTC; exposures last 30 s
for s in site.unique(): a.loc[site == s, 'bjd_tdb'] = bjd(a.mjd[site == s] + 15 / 86400, 'utc', s)
a['era'] = np.digitize(a.mjd, [58417, 58882])                 # ATLAS changed its reference images on these days
zero = a[a.mjd > 58028].groupby(['F', 'era']).apply(lambda q: np.average(q.uJy, weights=1 / q.duJy ** 2)); a['f'] = a.uJy - [zero[k] for k in zip(a.F, a.era)]
pd.DataFrame(dict(mjd_start_utc=a.mjd.map('{:.6f}'.format), bjd_tdb=a.bjd_tdb.map('{:.6f}'.format), band=a.F, flux_uJy=a.f.round(1), flux_err_uJy=a.duJy)).to_csv('atlas.csv', index=False)
a = a[a.mjd < 58024]
out = pd.concat([
    gaia('gaia.csv', 'Gaia'), gaia('gaia_partner.csv', 'Gaia partner'),
    pd.DataFrame(dict(survey='Pan-STARRS', band=p.band, bjd_tdb=bjd(p.obsTime, 'tai', 'ps1'), flux=(p.apFlux - p.partner) * 1e6, flux_err=p.apFluxErr * 1e6, group=0, unit='microJy')),
    pd.DataFrame(dict(survey='DECam', band=d.band, bjd_tdb=bjd(d.mjd, 'utc', 'ctio'), flux=d.fA, flux_err=np.hypot(d.eA, d.floor.fillna(0)), group=0, unit='microJy')),
    pd.DataFrame(dict(survey='WISE pair', band='W1', bjd_tdb=bjd(w.mjd, 'utc', 'earth'), flux=w.f, flux_err=w.s, group=np.r_[0, np.cumsum(np.diff(w.mjd) > 20)], unit='W1 counts')),
    pd.DataFrame(dict(survey='ATLAS', band=a.F, bjd_tdb=a.bjd_tdb, flux=a.f.round(1), flux_err=a.duJy, group=0, unit='microJy')),
], ignore_index=True)
out['bjd_tdb'] = out.bjd_tdb.round(6); out['flux'] = out.flux.round(3); out['flux_err'] = out.flux_err.round(3)
out.to_csv('measurements.csv', index=False)
print(out.groupby('survey').agg(n=('flux', 'size'), first=('bjd_tdb', 'min'), last=('bjd_tdb', 'max'), mean=('flux', 'mean')))
