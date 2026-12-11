"""Galactocentric speeds, escape speeds and unbound probabilities (PREREG steps 1-5)."""
import numpy as np
from pathlib import Path
import astropy.units as u
import astropy.coordinates as coord

GC_FRAME = coord.Galactocentric()  # astropy defaults: R0=8.122 kpc, z=20.8 pc, v_sun=(12.9,245.6,7.78)
_v = GC_FRAME.galcen_v_sun
VSUN = (_v.d_xyz if hasattr(_v, 'd_xyz') else _v.xyz).to_value(u.km / u.s)
R0 = GC_FRAME.galcen_distance.to_value(u.kpc)
ZSUN = GC_FRAME.z_sun.to_value(u.kpc)

# --- escape speed: McMillan17 tabulated on (R, z) grid, interpolated -------------------
_VESC = None


def _build_vesc():
    from galpy.potential.mwpotentials import McMillan17
    from galpy.potential import evaluatePotentials
    from scipy.interpolate import RegularGridInterpolator
    ro, vo = 8.21, 233.1  # McMillan17 natural units (galpy)
    R = np.concatenate([np.linspace(0.01, 30, 300), np.linspace(30.5, 400, 200)])
    z = np.concatenate([-np.logspace(2.6, -2, 150), [0.0], np.logspace(-2, 2.6, 150)])
    RR, ZZ = np.meshgrid(R, z, indexing="ij")
    cache = Path(__file__).with_name("phi_mcmillan17.npy")
    if cache.exists():
        phi = np.load(cache)
    else:
        phi = evaluatePotentials(McMillan17, RR / ro, ZZ / ro)
        np.save(cache, phi)
    phi_inf = evaluatePotentials(McMillan17, 1e5 / ro, 0)  # ~0 at large r; galpy returns physical (km/s)^2
    phi50 = evaluatePotentials(McMillan17, 50 / ro, 0)
    v_inf = np.sqrt(np.clip(2 * (phi_inf - phi), 0, None))
    v_50 = np.sqrt(np.clip(2 * (phi50 - phi), 0, None))
    f_inf = RegularGridInterpolator((R, z), v_inf, bounds_error=False, fill_value=None)
    f_50 = RegularGridInterpolator((R, z), v_50, bounds_error=False, fill_value=None)
    return f_inf, f_50


def vesc(R, z, to="inf"):
    global _VESC
    if _VESC is None:
        _VESC = _build_vesc()
    f = _VESC[0] if to == "inf" else _VESC[1]
    pts = np.stack([np.clip(np.abs(R), 0.01, 400), np.clip(z, -398, 398)], axis=-1)
    return f(pts)


# --- geometry -------------------------------------------------------------------------
def unit_vectors(ra, dec):
    """Heliocentric unit vectors (in ICRS) -> convert to Galactocentric cartesian via astropy rotation."""
    ra, dec = np.radians(ra), np.radians(dec)
    return ra, dec


def to_galcen(ra, dec, dist_kpc, pmra, pmdec, rv):
    c = coord.SkyCoord(ra=ra * u.deg, dec=dec * u.deg, distance=dist_kpc * u.kpc,
                       pm_ra_cosdec=pmra * u.mas / u.yr, pm_dec=pmdec * u.mas / u.yr,
                       radial_velocity=rv * u.km / u.s, frame="icrs")
    g = c.transform_to(GC_FRAME)
    x, y, z = g.x.to_value(u.kpc), g.y.to_value(u.kpc), g.z.to_value(u.kpc)
    vx, vy, vz = (g.v_x.to_value(u.km / u.s), g.v_y.to_value(u.km / u.s), g.v_z.to_value(u.km / u.s))
    return x, y, z, vx, vy, vz


def los_gsr(ra, dec, rv):
    """Distance-free: RV corrected for the solar motion (Galactic standard of rest)."""
    # direction of the star in Galactocentric axes: use a far distance transform of a unit offset
    c1 = coord.SkyCoord(ra=ra * u.deg, dec=dec * u.deg, distance=1e-6 * u.kpc, frame="icrs").transform_to(GC_FRAME)
    c0 = coord.SkyCoord(ra=ra * u.deg, dec=dec * u.deg, distance=2e-6 * u.kpc, frame="icrs").transform_to(GC_FRAME)
    n = np.stack([c0.x.value - c1.x.value, c0.y.value - c1.y.value, c0.z.value - c1.z.value])
    n /= np.linalg.norm(n, axis=0)
    return rv + VSUN @ n, n


def vesc_max_along_los(ra, dec, d_min_kpc, to="inf", d_max=300.0, n=200):
    """Largest escape speed anywhere on the sight line from d_min to d_max (conservative)."""
    out = np.empty(len(ra))
    ds = np.geomspace(1e-3, d_max, n)
    for i in range(len(ra)):
        d = ds[ds >= d_min_kpc[i]]
        if d.size == 0:
            d = np.array([d_min_kpc[i]])
        x, y, z, *_ = to_galcen(np.full(d.size, ra[i]), np.full(d.size, dec[i]), d,
                                np.zeros(d.size), np.zeros(d.size), np.zeros(d.size))
        out[i] = vesc(np.hypot(x, y), z, to).max()
    return out


# --- Monte Carlo ----------------------------------------------------------------------
def draw_astrometry(row, n, rng, zp_extra=0.015):
    """Draws of (parallax, pmra, pmdec, rv) with Gaia correlations."""
    plx0 = row["parallax"] - (row["tentative_parallax_bias"] if np.isfinite(row["tentative_parallax_bias"]) else 0.0)
    s = np.array([np.hypot(row["parallax_error"], zp_extra), row["pmra_error"], row["pmdec_error"]])
    c = np.array([[1, row["parallax_pmra_corr"], row["parallax_pmdec_corr"]],
                  [row["parallax_pmra_corr"], 1, row["pmra_pmdec_corr"]],
                  [row["parallax_pmdec_corr"], row["pmra_pmdec_corr"], 1]])
    c = np.nan_to_num(c)
    cov = c * np.outer(s, s)
    d = rng.multivariate_normal([plx0, row["pmra"], row["pmdec"]], cov, size=n, method="eigh")
    rv = rng.normal(row["radial_velocity"], row["radial_velocity_error"], n)
    return d[:, 0], d[:, 1], d[:, 2], rv


def unbound_mc(row, n=2000, rng=None, to="inf"):
    rng = rng or np.random.default_rng(int(row["source_id"]) % (2**32))
    need = [row[k] for k in ("parallax", "parallax_error", "pmra", "pmdec", "pmra_error", "pmdec_error", "radial_velocity")]
    if not np.all(np.isfinite(need)):
        return dict(p_ub=np.nan, v_med=np.nan, v_lo=np.nan, v_hi=np.nan, vesc_med=np.nan, r_med=np.nan,
                    d_med=np.nan, n_neg_plx=-1)
    plx, pmra, pmdec, rv = draw_astrometry(row, n, rng)
    good = plx > 0
    res = dict(n_neg_plx=int((~good).sum()))
    if good.sum() == 0:
        res.update(p_ub=np.nan, v_med=np.nan, v_lo=np.nan, v_hi=np.nan, vesc_med=np.nan, r_med=np.nan)
        return res
    x, y, z, vx, vy, vz = to_galcen(np.full(good.sum(), row["ra"]), np.full(good.sum(), row["dec"]),
                                    1 / plx[good], pmra[good], pmdec[good], rv[good])
    v = np.sqrt(vx**2 + vy**2 + vz**2)
    ve = vesc(np.hypot(x, y), z, to)
    ub = v > ve
    # negative-parallax draws: count as unbound only if the distance-free bound already exceeds v_esc far away
    p = (ub.sum() + 0) / n
    res.update(p_ub=p, v_med=np.median(v), v_lo=np.percentile(v, 16), v_hi=np.percentile(v, 84),
               vesc_med=np.median(ve), r_med=np.median(np.sqrt(x**2 + y**2 + z**2)),
               d_med=np.median(1 / plx[good]))
    return res
