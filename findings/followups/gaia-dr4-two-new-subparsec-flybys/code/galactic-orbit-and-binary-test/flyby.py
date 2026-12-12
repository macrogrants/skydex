"""Independent Gaia DR4 orbit check for both stars on the Skydex flyby page.

Python 3.12 with numpy, scipy, pandas, requests, astropy and galpy 1.12.2.
"""

import argparse
import hashlib
from functools import lru_cache
from io import BytesIO
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from astropy import constants
from astropy import units as u
from astropy.coordinates import CartesianDifferential, Galactocentric, SkyCoord
from galpy.orbit import Orbit
from galpy.potential import MiyamotoNagaiPotential, MWPotential2014, PlummerPotential
from numpy.polynomial import Polynomial
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.special import gammainc

K = (u.km / u.s).to(u.pc / u.Myr)
G = constants.G.to_value(u.pc * (u.km / u.s) ** 2 / u.Msun)
P0 = np.array([-8000.0, 0.0, 10.0])
V0 = np.array([11.1, 241.912, 7.25])
IDS = (3619192060701871872, 4202466035590247040, 4270814637616488064)
FIELDS = "source_id,ra,dec,parallax,parallax_error,pmra,pmdec,pmra_error,pmdec_error,parallax_pmra_corr,parallax_pmdec_corr,pmra_pmdec_corr,ruwe,phot_g_mean_mag,bp_rp,radial_velocity,radial_velocity_error,rv_nb_transits"
EXTRA = ",astrometry_origin,unreliable_astrometry,tentative_parallax_bias,blended,radial_velocity_origin,rv_invalid_reason,rv_renormalised_gof,has_systemic_rv,rv_assumed_sb2,phot_variable_best_class,ipd_frac_multi_peak"
URL = "https://gea.esac.esa.int/tap-server/tap/sync"
PIN = "b95598489ea5fee083df99190a6cdb8473fd6a881c838c8ad458f45edd3c4886"


def tap(folder, fetch, name, query, pin):
    if any((p / ".git").exists() for p in (folder, *folder.parents)):
        raise ValueError("Use a cache outside Git")
    path = folder / name
    if fetch and not path.exists():
        r = requests.post(
            URL,
            data={
                "REQUEST": "doQuery",
                "LANG": "ADQL",
                "FORMAT": "csv",
                "QUERY": query,
            },
            timeout=120,
        )
        r.raise_for_status()
        raw = r.content
    else:
        raw = path.read_bytes()
    if hashlib.sha256(b"\n".join(sorted(raw.splitlines()))).hexdigest() != pin:
        raise ValueError(
            f"Unexpected TAP response for {name}. Check archive status or snapshot."
        )
    if not path.exists():
        folder.mkdir(exist_ok=True, parents=True)
        path.write_bytes(raw)
    return pd.read_csv(BytesIO(raw))


def targets(folder, fetch):
    query = f"SELECT {FIELDS}{EXTRA} FROM gaiadr4.gaia_source WHERE source_id IN ({','.join(map(str, IDS))})"
    return (
        tap(folder, fetch, "flyby.csv", query, PIN)
        .set_index("source_id")
        .loc[list(IDS)]
    )


def xyz(row, values=None):
    if values is None:
        values = [row.parallax, row.pmra, row.pmdec, row.radial_velocity]
    p, ma, md, rv = values
    frame = Galactocentric(
        galcen_distance=np.linalg.norm(P0) * u.pc,
        z_sun=P0[2] * u.pc,
        galcen_v_sun=CartesianDifferential(V0 * u.km / u.s),
    )
    c = SkyCoord(
        ra=row.ra * u.deg,
        dec=row.dec * u.deg,
        distance=1000 / p * u.pc,
        pm_ra_cosdec=ma * u.mas / u.yr,
        pm_dec=md * u.mas / u.yr,
        radial_velocity=rv * u.km / u.s,
    ).transform_to(frame)
    return c.cartesian.xyz.to_value(u.pc).T, c.velocity.d_xyz.to_value(u.km / u.s).T


def straight(p, v):
    x = p - P0
    w = (v - V0) * K
    t = -np.dot(x, w) / np.dot(w, w)
    return t, np.linalg.norm(x + t * w)


def refine(t, d2):
    i = np.argmin(d2)
    if i == 0 or i == len(t) - 1:
        raise ValueError("Minimum outside integration window")
    l, m, r = d2[i - 1 : i + 2]
    return t[i] + (t[1] - t[0]) * (l - r) / (2 * (l + r - 2 * m)), np.sqrt(
        m - (l - r) ** 2 / (8 * (l + r - 2 * m))
    )


def check(p, v, pot, r0, v0, steps=6000):
    x, y, z = np.array([P0, p]).T / r0
    a, b, c = np.array([V0, v]).T / v0
    r = np.hypot(x, y)
    orb = Orbit(
        np.stack(
            [r, (x * a + y * b) / r, (x * b - y * a) / r, z, c, np.arctan2(y, x)],
            axis=1,
        )
    )
    t = np.linspace(0, np.sign(straight(p, v)[0]) * 6, steps + 1)
    h = t * K * v0 / r0
    orb.integrate(h, pot, method="dop853_c", progressbar=False)
    d2 = sum(
        (np.diff(f(h, use_physical=False), axis=0)[0] * r0) ** 2
        for f in (orb.x, orb.y, orb.z)
    )
    return refine(t, d2)


def models():
    from galpy.potential.McMillan17 import McMillan17

    amp = G / 8000 / 220**2
    bj = [
        MiyamotoNagaiPotential(amp=amp * 7.91e10, a=3500 / 8000, b=250 / 8000),
        PlummerPotential(amp=amp * 1.4e10, b=350 / 8000),
        PlummerPotential(amp=amp * 6.98e11, b=24000 / 8000),
    ]
    return {
        "BJ15": (bj, 8000, 220),
        "MW14": (MWPotential2014, 8000, 220),
        "McM17": (McMillan17, 8210, 233.1),
    }


SUN = P0
VSUN = V0 * K


def dot(a, b):
    return np.sum(a * b, axis=-1)


def acceleration(pos):
    """Miyamoto-Nagai disc plus Plummer bulge and halo, Bailer-Jones 2015."""
    r2 = dot(pos, pos)
    b = np.sqrt(pos[..., 2] ** 2 + 250**2)
    disc = (G * K**2) * 7.91e10 * (r2 + 3500**2 + 7000 * b + 250**2) ** (-1.5)
    spherical = (G * K**2) * (
        1.40e10 * (r2 + 350**2) ** (-1.5) + 6.98e11 * (r2 + 24000**2) ** (-1.5)
    )
    acc = -(spherical + disc)[..., None] * pos
    acc[..., 2] -= disc * pos[..., 2] * 3500 / b
    return acc


def linear(x, v):
    speed2 = dot(v, v)
    if np.any(speed2 <= 0):
        raise ValueError("closest time undefined at zero speed")
    t = -dot(x, v) / speed2
    return t, np.linalg.norm(x + t[..., None] * v, axis=-1)


@lru_cache
def weights(n):
    """Position weights integrate (s-u) times each basis on [0,s]."""
    nodes, vel = np.polynomial.legendre.leggauss(n)
    nodes = (nodes + 1) / 2
    s = np.append(nodes, 1.0)
    cols = []
    for i, c in enumerate(nodes):
        poly = Polynomial.fromroots(np.delete(nodes, i))
        cols.append(poly.integ(2)(s) / poly(c))
    w = np.array(cols).T
    return nodes, w[:-1], w[-1], vel / 2


def predict(x, v, n=3, passes=3, updates=2, force=acceleration):
    """Fixed-work Picard iteration at Gauss nodes with local time corrections."""
    t = linear(x, v)[0]
    nodes, w, wx, wv = weights(n)
    p0 = np.stack((np.broadcast_to(SUN, x.shape), SUN + x), axis=-2)
    v0 = np.stack((np.broadcast_to(VSUN, v.shape), VSUN + v), axis=-2)
    for update in range(updates + 1):
        h = t[..., None, None]
        base = p0[..., None, :] + h[..., None] * nodes[:, None] * v0[..., None, :]
        pos = base
        for i in range(passes):
            a = force(pos)
            if i + 1 < passes:
                pos = base + h[..., None] ** 2 * (w @ a)
        da = a[..., 1, :, :] - a[..., 0, :, :]
        dx = x + t[..., None] * v + t[..., None] ** 2 * (wx @ da)
        dv = v + t[..., None] * (wv @ da)
        if update < updates:
            t = t - dot(dx, dv) / dot(dv, dv)
    return t, np.linalg.norm(dx, axis=-1)


def integrate(x, v, force=acceleration):
    """Independent adaptive IVP and root of relative position dot velocity."""

    def ode(_, state):
        return np.r_[state[6:], force(state[:6].reshape(2, 3)).ravel()]

    t0 = linear(x, v)[0]
    if t0 == 0:
        return 0.0, np.linalg.norm(x)
    end = t0 * 1.5
    out = solve_ivp(
        ode,
        (0, end),
        np.r_[SUN, SUN + x, VSUN, VSUN + v],
        method="DOP853",
        atol=1e-11,
        rtol=1e-12,
        dense_output=True,
    )
    if not out.success:
        raise ValueError(out.message)

    def relative(t):
        p, q, u, w = out.sol(t).reshape(4, 3)
        return q - p, w - u

    t = brentq(lambda t: dot(*relative(t)), min(0, end), max(0, end))
    dx, dv = relative(t)
    p, q = out.sol(t)[:6].reshape(2, 3)
    if dot(dv, dv) + dot(dx, force(q) - force(p)) <= 0:
        raise ValueError("stationary point is not a minimum")
    return t, np.linalg.norm(dx)


def mw2014(pos, height=280.0):
    """Force for Bovy's MWPotential2014 with R0=8 kpc and vc=220 km/s."""
    r = np.linalg.norm(pos, axis=-1)
    r0 = 8000.0
    vc2 = (220 * K) ** 2

    def nfw(x):
        return np.log1p(x) - x / (1 + x)

    halo = nfw(r / 16000) / nfw(r0 / 16000)
    bulge = gammainc(0.6, (r / 1900) ** 2) / gammainc(0.6, (r0 / 1900) ** 2)
    spherical = vc2 * r0 * (0.35 * halo + 0.05 * bulge) / r**3
    z = pos[..., 2]
    b = np.hypot(z, height)
    disc = (
        0.6
        * vc2
        / r0**2
        * ((r0**2 + (3000 + height) ** 2) / (r**2 + 3000**2 + 6000 * b + height**2))
        ** 1.5
    )
    a = -(spherical + disc)[..., None] * pos
    a[..., 2] -= disc * z * 3000 / b
    return a


def draws(row, n=16384):
    names = ["parallax", "pmra", "pmdec", "radial_velocity"]
    mean = np.array([getattr(row, k) for k in names])
    scale = np.array([getattr(row, k + "_error") for k in names])
    corr = np.eye(4)
    for i, j in ((0, 1), (0, 2), (1, 2)):
        corr[i, j] = corr[j, i] = getattr(row, f"{names[i]}_{names[j]}_corr")
    z = np.random.default_rng(20261211).standard_normal((n, 4))
    return mean, mean + scale * (z @ np.linalg.cholesky(corr).T)


RV = "source_id,rv_chisq_pvalue,rv_std_dev,rv_mean_of_errors,rv_min,rv_max,rv_median,rv_single_method_used,rv_single_outlier_probability,radial_velocity_scan_angle,scan_angle_signal_significance"


def alternatives(cache, fetch):
    for name, fields, table, pin in [
        (
            "audit_prior.csv",
            FIELDS,
            "gaiadr3.gaia_source",
            "33ee548aafae09546caeafabe5e713f17bcca831aed5dcc431014d11e74f7675",
        ),
        (
            "audit_rv.csv",
            RV,
            "gaiadr4.all_source_rvs",
            "3c8c2d87886c3f887963391f6531eb985c766be900cb4638a58718a1ecdfc769",
        ),
    ]:
        q = f"SELECT {fields} FROM {table} WHERE source_id IN ({','.join(map(str, IDS))})"
        yield tap(cache, fetch, name, q, pin).set_index("source_id").loc[list(IDS)]


def relative(row, values=None):
    p, v = xyz(row, values)
    return p - P0, (v - V0) * K


def sample(row, prior, rv):
    mean, s = draws(row)
    x, v = relative(row)
    print(
        row.Index,
        "linear",
        *linear(x, v),
        "DR3 rv",
        prior.radial_velocity,
        "RV p",
        rv.rv_chisq_pvalue,
    )
    old = prior._replace(radial_velocity=row.radial_velocity)
    for force in [acceleration, mw2014]:

        def distance(values, force=force):
            return integrate(*relative(row, values), force=force)[1]

        t, nominal = integrate(x, v, force=force)
        print(
            force.__name__,
            t,
            nominal,
            "DR3 astrometry",
            integrate(*relative(old), force=force)[1],
            "bias",
            distance(mean - [row.tentative_parallax_bias, 0, 0, 0]),
        )
        if row.Index == IDS[1]:
            print(
                "RV threshold", brentq(lambda r: distance([*mean[:3], r]) - 1, -35, -20)
            )
            print(
                "extremes and scan-angle RV",
                [
                    float(distance([*mean[:3], r]))
                    for r in (rv.rv_min, rv.rv_max, rv.radial_velocity_scan_angle)
                ],
            )
        p, w = relative(row, s.T)
        _, d = predict(p, w, force=force)
        err = max(abs(integrate(p[i], w[i], force=force)[1] - d[i]) for i in range(32))
        print(
            "draws",
            np.percentile(d, [5, 50, 95]),
            sum(d < 1),
            "max error first 32",
            err,
        )


EPOCH_PIN = "10bdba829c63b20064e17a5c02ab63b30017cf964a2992f086fcdd7db070f1b6"


def epochs(folder, fetch):
    path = folder / "flyast"
    if not path.exists() and fetch:
        params = {
            "RETRIEVAL_TYPE": "EPOCH_ASTROMETRY",
            "ID": f"{IDS[1]},{IDS[0]},{IDS[2]}",
            "DATA_RELEASE": "Gaia DR4",
            "FORMAT": "csv",
            "DATA_STRUCTURE": "DATAMODEL_GAIA",
        }
        r = requests.get(
            "https://gea.esac.esa.int/data-server/data", params=params, timeout=240
        )
        r.raise_for_status()
        raw = r.content
    else:
        raw = path.read_bytes()
    if hashlib.sha256(b"\n".join(sorted(raw.splitlines()))).hexdigest() != EPOCH_PIN:
        raise ValueError("Check archive response or epoch snapshot")
    if not path.exists():
        path.write_bytes(raw)
    return pd.read_csv(BytesIO(raw))


def collapse(tab):
    def values(k):
        return np.array([v[1:-1].split(",") for v in tab[k]], float)

    ok = np.array(
        [[v.strip() == "true" for v in s[1:-1].split(",")] for s in tab.used_by_agis_al]
    )
    keep = ok.sum(1) >= 5
    w = np.where(
        ok,
        1
        / (
            values("centroid_pos_error_al") ** 2
            + tab.agis_source_excess_noise.to_numpy()[:, None] ** 2
        ),
        0,
    )

    def avg(y):
        return np.where(ok, y * w, 0).sum(1)[keep] / w.sum(1)[keep]

    a = np.deg2rad(values("scan_pos_angle"))
    dt = (
        avg(values("obs_time_tcb")) + tab.obs_time_bary_corr.to_numpy()[keep]
    ) / 1e9 / 86400 / 365.25 - 7.5
    s, c = avg(np.sin(a)), avg(np.cos(a))
    X = np.column_stack(
        [
            s,
            c,
            dt * s,
            dt * c,
            tab.parallax_factor_al.to_numpy()[keep],
            0.5 * dt**2 * s,
            0.5 * dt**2 * c,
        ]
    )
    return X, avg(values("centroid_pos_al")), 1 / np.sqrt(w.sum(1)[keep]), dt


def fit(X, y, err):
    beta, _, rank, _ = np.linalg.lstsq(X / err[:, None], y / err, rcond=None)
    if rank < X.shape[1]:
        raise ValueError("insufficient scan directions")
    return beta, np.sum(((y - X @ beta) / err) ** 2)


def motion(rows, t):
    for r in rows.itertuples():
        X, y, e, dt = collapse(t[t.source_id == r.Index])
        print(r.Index, len(y), "catalog", r.pmra, r.pmdec, r.parallax)
        for floor in [0, 0.05]:
            err = np.hypot(e, floor)
            b, chi = fit(X[:, :5], y, err)
            c, chi2 = fit(X, y, err)
            print(
                "floor",
                floor,
                b[2:],
                "chi2/dof",
                chi / (len(y) - 5),
                "acc",
                c[5:],
                "delta",
                chi - chi2,
            )
            for use in (dt <= np.median(dt), dt > np.median(dt)):
                h, _ = fit(X[use, :5], y[use], err[use])
                x, v = relative(r, [h[4], h[2], h[3], r.radial_velocity])
                print("half", sum(use), h[2:], integrate(x, v, force=mw2014)[1])


def orbit(X, dt, parallax, period, primary, companion, phase, direction=1):
    # Circular face-on orbit, dark companion. Units AU, yr, solar masses, mas.
    axis = (
        parallax
        * (period**2 * (primary + companion)) ** (1 / 3)
        * companion
        / (primary + companion)
    )
    angle = direction * 2 * np.pi * dt / period + phase[..., None]
    return axis * (np.cos(angle) * X[:, 0] + np.sin(angle) * X[:, 1])


def binary_test(row, t):
    X, y, e, dt = collapse(t[t.source_id == row.Index])
    X = X[:, :5]
    phases = np.arange(0, 360, 5)
    for floor in [0, 0.05]:
        err = np.hypot(e, floor)
        _, cost = fit(X, y, err)
        for direction in (1, -1):
            for companion in [0.01, 0.02, 0.03]:
                proj = orbit(
                    X,
                    dt,
                    row.parallax,
                    300,
                    1.0,
                    companion,
                    np.deg2rad(phases),
                    direction,
                )
                vals = []
                for delta in proj:
                    b, c = fit(X, y - delta, err)
                    x, v = relative(row, [b[4], b[2], b[3], row.radial_velocity])
                    vals.append(
                        [
                            c - cost,
                            integrate(x, v, force=acceleration)[1],
                            integrate(x, v, force=mw2014)[1],
                        ]
                    )
                a = np.array(vals)
                k = np.argmin(a[:, 1])
                print(
                    direction,
                    floor,
                    companion,
                    "min/max",
                    a.min(0),
                    a.max(0),
                    "phase",
                    phases[k],
                    a[k],
                )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args()
    pots = models()
    cache = args.cache.resolve()
    rows = targets(cache, args.fetch)
    for row in rows.itertuples():
        p, v = xyz(row)
        print(row.Index, "straight", *straight(p, v))
        for name, model in pots.items():
            t, d = check(p, v, *model)
            np.testing.assert_allclose(
                [t, d], check(p, v, *model, steps=12000), rtol=0, atol=1e-6
            )
            print(name, t, d)

    dr3, rv = alternatives(cache, args.fetch)
    for records in zip(
        rows.itertuples(), dr3.itertuples(), rv.itertuples(), strict=True
    ):
        sample(*records)
    t = epochs(cache, args.fetch)
    motion(rows, t)
    binary_test(next(rows.loc[[IDS[1]]].itertuples()), t)


if __name__ == "__main__":
    main()
