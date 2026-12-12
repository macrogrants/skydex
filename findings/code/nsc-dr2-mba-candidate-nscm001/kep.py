"""Two-body (Sun) utilities: vectorized universal-variable propagation, observer positions,
light-time-corrected topocentric RA/Dec.  Frame: heliocentric ICRS-aligned (equatorial), au, days.
D16 NSC DR2 linker (Skydex, Tim Lantin, AI-assisted with Claude Code)."""
import numpy as np

GM = 2.959122082855911e-4          # au^3/day^2 (Sun, k^2)
C_AUD = 173.1446326742403           # speed of light, au/day
EPS = np.radians(23.43927944)       # J2000 obliquity (ICRS->ecliptic)

def stumpff(z):
    c2 = np.empty_like(z); c3 = np.empty_like(z)
    p = z > 1e-8; n = z < -1e-8; s = ~(p | n)
    sp = np.sqrt(z[p]); c2[p] = (1 - np.cos(sp)) / z[p]; c3[p] = (sp - np.sin(sp)) / sp**3
    sn = np.sqrt(-z[n]); c2[n] = (np.cosh(sn) - 1) / (-z[n]); c3[n] = (np.sinh(sn) - sn) / sn**3
    c2[s] = 0.5 - z[s] / 24; c3[s] = 1/6 - z[s] / 120
    return c2, c3

def propagate(r0, v0, dt, mu=GM, iters=60):
    """r0,v0: (N,3); dt: (N,) days. Returns r,v (N,3). Universal variables, vectorized."""
    r0 = np.atleast_2d(r0).astype(float); v0 = np.atleast_2d(v0).astype(float)
    dt = np.broadcast_to(np.asarray(dt, float), (r0.shape[0],)).copy()
    rn = np.linalg.norm(r0, axis=1); vr = np.sum(r0 * v0, axis=1) / rn
    alpha = 2 / rn - np.sum(v0 * v0, axis=1) / mu
    sq = np.sqrt(mu)
    chi = sq * np.abs(alpha) * dt
    bad = np.abs(alpha) < 1e-6
    chi[bad] = sq * dt[bad] / rn[bad]
    for _ in range(iters):
        z = alpha * chi**2
        c2, c3 = stumpff(z)
        F = rn * vr / sq * chi**2 * c2 + (1 - alpha * rn) * chi**3 * c3 + rn * chi - sq * dt
        dF = rn * vr / sq * chi * (1 - alpha * chi**2 * c3) + (1 - alpha * rn) * chi**2 * c2 + rn
        d = F / dF
        chi = chi - d
        if np.all(np.abs(d) < 1e-12): break
    z = alpha * chi**2; c2, c3 = stumpff(z)
    f = 1 - chi**2 / rn * c2
    g = dt - chi**3 / sq * c3
    r = f[:, None] * r0 + g[:, None] * v0
    rr = np.linalg.norm(r, axis=1)
    fd = sq / (rr * rn) * (alpha * chi**3 * c3 - chi)
    gd = 1 - chi**2 / rr * c2
    v = fd[:, None] * r0 + gd[:, None] * v0
    return r, v

def radec_to_unit(ra, dec):
    ra = np.radians(ra); dec = np.radians(dec)
    return np.stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)], axis=-1)

def unit_to_radec(u):
    u = u / np.linalg.norm(u, axis=-1, keepdims=True)
    return np.degrees(np.arctan2(u[..., 1], u[..., 0])) % 360, np.degrees(np.arcsin(np.clip(u[..., 2], -1, 1)))

def observer_helio(mjd_utc, site="W84"):
    """Heliocentric ICRS position/velocity (au, au/day) of DECam/CTIO at UTC MJDs."""
    from astropy.time import Time
    from astropy.coordinates import EarthLocation, get_body_barycentric_posvel, solar_system_ephemeris
    import astropy.units as u
    t = Time(np.atleast_1d(mjd_utc), format="mjd", scale="utc")
    loc = EarthLocation.from_geodetic(lon=-70.80653 * u.deg, lat=-30.16967 * u.deg, height=2207 * u.m)
    with solar_system_ephemeris.set("builtin"):
        pe, ve = get_body_barycentric_posvel("earth", t)
        ps, vs = get_body_barycentric_posvel("sun", t)
    gp, gv = loc.get_gcrs_posvel(t)
    P = (pe.xyz - ps.xyz).to(u.au).value.T + gp.xyz.to(u.au).value.T
    V = (ve.xyz - vs.xyz).to(u.au / u.day).value.T + gv.xyz.to(u.au / u.day).value.T
    return P, V

def ephem(r0, v0, t0, t_obs, obs_pos, lt_iter=3):
    """Topocentric astrometric unit vectors for one orbit (r0,v0 at t0) at times t_obs (N,) with observer
    heliocentric positions obs_pos (N,3). Light-time corrected. Returns unit vectors (N,3), rho (N,)."""
    N = len(t_obs)
    R0 = np.repeat(np.atleast_2d(r0), N, 0); V0 = np.repeat(np.atleast_2d(v0), N, 0)
    lt = np.zeros(N)
    for _ in range(lt_iter):
        r, _ = propagate(R0, V0, t_obs - lt - t0)
        d = r - obs_pos
        rho = np.linalg.norm(d, axis=1)
        lt = rho / C_AUD
    return d / rho[:, None], rho

def state_to_elements(r, v, mu=GM):
    """Heliocentric equatorial state -> ecliptic J2000 osculating elements (a,e,i,node,peri,M) degrees."""
    ce, se = np.cos(EPS), np.sin(EPS)
    Rm = np.array([[1, 0, 0], [0, ce, se], [0, -se, ce]])
    r = Rm @ np.asarray(r, float); v = Rm @ np.asarray(v, float)
    h = np.cross(r, v); rn = np.linalg.norm(r)
    evec = np.cross(v, h) / mu - r / rn; e = np.linalg.norm(evec)
    a = 1 / (2 / rn - v @ v / mu)
    i = np.degrees(np.arccos(h[2] / np.linalg.norm(h)))
    nvec = np.array([-h[1], h[0], 0.0]); nn = np.linalg.norm(nvec)
    node = np.degrees(np.arctan2(nvec[1], nvec[0])) % 360
    peri = np.degrees(np.arccos(np.clip(nvec @ evec / (nn * e), -1, 1)))
    if evec[2] < 0: peri = 360 - peri
    nu = np.arccos(np.clip(evec @ r / (e * rn), -1, 1))
    if r @ v < 0: nu = 2 * np.pi - nu
    if e < 1:
        E = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu / 2), np.sqrt(1 + e) * np.cos(nu / 2))
        M = np.degrees(E - e * np.sin(E)) % 360
        n = np.degrees(np.sqrt(mu / a**3))
    else:
        M = np.nan; n = np.nan
    return dict(a=a, e=e, i=i, node=node, peri=peri, M=M, n=n, q=a * (1 - e))
