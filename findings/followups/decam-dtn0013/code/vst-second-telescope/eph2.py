"""eph2: astrometric place of a DTN object from its public orbit (barycentric state, ICRF, au and au/day, TDB), seen from Paranal.
Own Runge-Kutta-Nystroem-free integration with scipy DOP853, Sun and four giant planets from the ERFA series that astropy carries (no kernel file), light time, observer from astropy."""
import json, os, numpy as np, warnings
from astropy.time import Time
from astropy.coordinates import EarthLocation, get_body_barycentric, get_body_barycentric_posvel, solar_system_ephemeris
import astropy.units as u
from astropy.utils import iers
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
iers.conf.auto_download = False; iers.conf.iers_degraded_accuracy = 'ignore'; warnings.filterwarnings('ignore')
GMs = 0.01720209895 ** 2; M = dict(sun=1.0 + 5.9769e-6, jupiter=1 / 1047.348644, saturn=1 / 3497.9018, uranus=1 / 22902.98, neptune=1 / 19412.26); C = 173.144632674
SITE = EarthLocation.from_geodetic(-70.4028 * u.deg, -24.6272 * u.deg, 2635 * u.m)
_S = {}
def planets(t0, t1):
    k = (int(t0), int(t1))
    if k not in _S:
        T = np.arange(t0 - 20, t1 + 21, 2.0); tt = Time(T, format='jd', scale='tdb')
        with solar_system_ephemeris.set('builtin'): _S[k] = {b: CubicSpline(T, get_body_barycentric(b, tt).xyz.to(u.au).value.T) for b in M}
    return _S[k]
def orbit(k):
    """the public orbit of the object: findings/code/decam-dtnNNNN/orbit.json in the Skydex repository ($SKYDEX_DIR)"""
    q = json.load(open(os.path.join(os.environ.get('SKYDEX_DIR', '.'), 'findings/code/decam-dtn%s/orbit.json' % k))); return q['epoch_jd_tdb'], np.array(q['x'], float)
def place(k, mjd_utc):
    """RA, Dec in degrees (ICRF, astrometric) at the UTC times mjd"""
    ep, s = orbit(k); t = Time(np.atleast_1d(mjd_utc), format='mjd', scale='utc', location=SITE); tdb = t.tdb.jd; P = planets(min(ep, tdb.min()) - 5, max(ep, tdb.max()) + 5)
    def f(q, y):
        a = np.zeros(3)
        for b, m in M.items(): d = P[b](q) - y[:3]; a += GMs * m * d / np.linalg.norm(d) ** 3
        return np.r_[y[3:], a]
    end = tdb.min() - 1 if tdb.min() < ep else tdb.max() + 1; r = solve_ivp(f, (ep, end), s, method='DOP853', rtol=1e-12, atol=1e-14, dense_output=True, max_step=20)
    with solar_system_ephemeris.set('builtin'): e = get_body_barycentric('earth', t).xyz.to(u.au).value.T
    o = e + SITE.get_gcrs_posvel(t)[0].xyz.to(u.au).value.T; out = []
    for q, oo in zip(tdb, o):
        lt = 0.0
        for _ in range(5): v = r.sol(q - lt)[:3] - oo; lt = np.linalg.norm(v) / C
        v = v / np.linalg.norm(v); out.append((np.degrees(np.arctan2(v[1], v[0])) % 360, np.degrees(np.arcsin(v[2])), lt * C))
    return np.array(out)
