"""Gaia supplementary epoch audit. Run offline, or --live to rebuild the derived tables.
Live requires albireo at a549a772196e6b94a390a1e38336acdc3aa057d0 and Python 3.12+.
BOSZ 2024, Meszaros et al., A&A 688 A197, CC BY 4.0. Gaia DR4, ESA/DPAC.
"""

import csv
import io
import sys
import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlretrieve
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import least_squares, brentq
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

here = Path(__file__).resolve().parent
out = here.parents[1] / "assets" / here.name if here.parent.name == "code" else here
out.mkdir(exist_ok=True, parents=True)
ids = [3541072618542895232, 5923041483554674048, 4081817797222262528]
ref = 2451545 + 17.5 * 365.25 - 2455197.5
grid = np.arange(-120, 121)


def compress(row):
    def arr(k):
        return np.fromstring(row[k].strip("()"), sep=",")

    ok = np.array(
        [x.strip() == "true" for x in row["used_by_agis_al"].strip("()").split(",")]
    )
    if not ok.any():
        return None
    t = np.mean(arr("obs_time_tcb")[ok]) / 8.64e13 - ref
    ang = np.radians(arr("scan_pos_angle")[ok])
    return (
        t,
        float(row["obs_time_bary_corr"]) / 8.64e13,
        np.sin(ang).mean(),
        np.cos(ang).mean(),
        float(row["parallax_factor_al"]),
        np.median(arr("centroid_pos_al")[ok]),
        ok.sum(),
    )


def correlate(z, wave, flux):
    c = 299792.458
    g = gaussian_filter1d(flux - 1, 10 / (c * np.diff(np.log(wave)).mean()))
    mask = (z.wave > 8480) & (z.wave < 8680)
    w = z.wave[mask]
    model = np.array([np.interp(w / (1 + u / c), wave, g) for u in grid])
    D = np.vander((w - 8580) / 100, 3)
    for y, err in zip(z.flux[:, mask], z.flux_error[:, mask]):
        ok = np.isfinite(y) & np.isfinite(err) & (err > 0)
        if ok.sum() < 100:
            yield np.zeros_like(grid)
            continue
        wt = 1 / err[ok]
        Q = np.linalg.qr(D[ok] * wt[:, None])[0]
        temp = model[:, ok] * wt
        temp -= (temp @ Q) @ Q.T
        yield temp @ (y[ok] * wt) / np.linalg.norm(temp, axis=1)


def rebuild():
    import requests

    for table, cols in [
        (
            "nss_masses_supp",
            "source_id,m1,m2,m2_lower,m2_upper,fluxratio,fluxratio_lower,fluxratio_upper,combination_method,flag,correlations",
        ),
        (
            "nss_masses",
            "source_id,m1,m2,m2_lower,m2_upper,fluxratio,fluxratio_lower,fluxratio_upper,combination_method,flag,correlations",
        ),
        (
            "nss_two_body_orbit_supp",
            "source_id,period,eccentricity,t_periastron,arg_periastron,inclination,semi_major_axis,parallax,semi_amplitude_primary,center_of_mass_velocity",
        ),
        ("ap_xp", "source_id,teff_gspphot,logg_gspphot,radius_flame,mass_flame"),
        ("ap_rvs", "source_id,teff_gspspec_calib,logg_gspspec_calib,radius_flame_spec"),
        ("gaia_source", "source_id,tentative_parallax_bias"),
    ]:
        query = (
            f"select {cols} from gaiadr4.{table} where source_id in ("
            + ",".join(map(str, ids))
            + ")"
        )
        result = requests.post(
            "https://gea.esac.esa.int/tap-server/tap/sync",
            data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=query),
            timeout=180,
        )
        result.raise_for_status()
        (here / (table + ".csv")).write_bytes(result.content)
    from albireo import gaia_dr4 as ga
    from albireo.grids import air_to_vacuum
    from albireo.library import _bosz_wave_url, _bosz_url, _BOSZ_FIXED, _read_bosz_shard

    def rows(key, targets):
        payload = ga._datalink_request(targets, key, timeout=1200)
        with zipfile.ZipFile(io.BytesIO(payload)) as archive:
            for path in archive.namelist():
                if path.endswith(".csv"):
                    yield from csv.DictReader(
                        io.StringIO(archive.read(path).decode("utf-8-sig"))
                    )

    scans = sorted(
        (ids.index(int(r["source_id"])), *x)
        for r in rows("EPOCH_ASTROMETRY", ids)
        if (x := compress(r))
    )
    np.savetxt(
        here / "scans.csv",
        scans,
        fmt="%.12g",
        delimiter=",",
        comments="",
        header="star,t_tcb,bary_days,sin_theta,cos_theta,parallax_factor,al_mas,n",
    )
    rv = sorted(
        (
            ids.index(int(r["source_id"])),
            float(r["obs_time_rv"]) - ref,
            float(r["radial_velocity"]),
            float(r["radial_velocity_error"]),
            int(r["outlier_status"]),
        )
        for r in rows("EPOCH_PARAMETERS_RVS_SINGLE", ids)
        if r["rv_validity_flag"] == "true"
    )
    np.savetxt(
        here / "rv.csv",
        rv,
        fmt="%.12g",
        delimiter=",",
        comments="",
        header="star,t_bary,rv_kms,sigma_kms,outlier_status",
    )
    spectra = ga.read_epoch_spectra(
        ga._datalink_request(ids, ga.EPOCH_SPECTRUM, timeout=1200)
    )
    lines = []
    alt = []
    with TemporaryDirectory() as tmp:

        def get(url):
            p = Path(tmp) / url.split("/")[-1]
            urlretrieve(url, p)
            return p

        w = np.loadtxt(get(_bosz_wave_url(20000)))
        keep = (w > 8440) & (w < 8720)
        v = np.asarray(air_to_vacuum(w[keep]))
        for j, teff in enumerate([5500, 5500, 5000]):
            z = spectra[ids[j]]
            model = get(_bosz_url(teff, 4.5, -0.25 if j < 2 else 0.25, **_BOSZ_FIXED))
            flux, _ = _read_bosz_shard(model, keep)
            for k, score in enumerate(correlate(z, v, flux)):
                lines.append([j, z.obs_time_rv[k] - ref, z.deblended_ccds[k], *score])
            if j < 2:
                f, _ = _read_bosz_shard(
                    get(_bosz_url(6000, 4.5, 0.0, **_BOSZ_FIXED)), keep
                )
                velocities = center(np.array(list(correlate(z, v, f))))
                alt.extend(zip([j] * len(z), z.obs_time_rv - ref, velocities))
    np.savetxt(
        here / "alt.csv",
        alt,
        delimiter=",",
        fmt="%.10g",
        comments="",
        header="star,t_bary,v6000",
    )
    np.savetxt(
        here / "ccf.csv",
        lines,
        delimiter=",",
        fmt="%.8g",
        comments="",
        header="star,t_bary,deblended_ccds," + ",".join(f"v{x}" for x in grid),
    )


def load(name):
    return np.loadtxt(here / (name + ".csv"), delimiter=",", skiprows=1)


def ellipse(t, par):
    P, e, T = par
    M = (t - T) * 2 * np.pi / P
    E = M.copy()
    for _ in range(10):
        E -= (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return np.cos(E) - e, np.sqrt(1 - e * e) * np.sin(E)


def orbit(t, par, w):
    X, Y = ellipse(t, par)
    return np.cos(np.arctan2(Y, X) + np.radians(w)) + par[1] * np.cos(np.radians(w))


def astro(data, init):
    t, dt, s, c, p, y, n = data.T

    def solve(par):
        X, Y = ellipse(t + dt, par)
        D = np.c_[s, c, s * t / 365.25, c * t / 365.25, p, c * X, s * X, c * Y, s * Y]
        b = np.linalg.lstsq(D, y, rcond=None)[0]
        return b, y - D @ b

    par = least_squares(
        lambda x: solve(x)[1],
        init,
        bounds=([0.94 * init[0], 0, -np.inf], [1.06 * init[0], 0.85, np.inf]),
    ).x
    b, r = solve(par)
    A, B, F, G = b[5:]
    plus, minus = np.hypot(A + G, B - F), np.hypot(A - G, B + F)
    i = np.arccos((plus - minus) / (plus + minus))
    node = (np.arctan2(B - F, A + G) + np.arctan2(B + F, A - G)) / 2 % np.pi
    w = np.arctan2(
        -F * np.cos(node) - G * np.sin(node), A * np.cos(node) + B * np.sin(node)
    )
    return np.r_[par, b[4], (plus + minus) / 2, np.degrees(i), np.degrees(w) % 360], r


def linear(t, y, err, q):
    D = np.c_[np.ones(len(t)), q]
    b = np.linalg.lstsq(D / err[:, None], y / err, rcond=None)[0]
    return b, (y - D @ b) / err


def center(cc):
    j = np.clip(cc.argmax(axis=1), 1, len(grid) - 2)
    l, p, h = cc[np.arange(len(j))[:, None], j[:, None] + [-1, 0, 1]].T
    return grid[j] + 0.5 * (l - h) / (l + h - 2 * p + 1e-20)


def msolve(f, m):
    return brentq(lambda x: x**3 / (m + x) ** 2 - f, 0.01, 50)


def mass(par, K, m, bias):
    P, e, T, pi, a, i, w = par
    ma = msolve((a / (pi - bias)) ** 3 / (P / 365.25) ** 2, m)
    if not K:
        return ma
    mr = msolve(
        1.03615e-7 * P * (1 - e**2) ** 1.5 * (abs(K) / np.sin(np.radians(i))) ** 3, m
    )
    beta = mr / (mr + m) - a / (pi - bias) / ((mr + m) * (P / 365.25) ** 2) ** (1 / 3)
    return np.array([ma, mr, beta / (1 - beta)])


def rows(name, j):
    d = load(name)
    return d[d[:, 0] == j, 1:]


def table(name):
    with (here / (name + ".csv")).open(encoding="utf-8-sig") as file:
        return {int(r["source_id"]): r for r in csv.DictReader(file)}


def blocks(t):
    ix = np.argsort(t)
    return np.split(ix, np.where(np.diff(t[ix]) > 4)[0] + 1)


def ccf_stack(t, score, q):
    # Coherently add normalized spectral correlations. Both nodes allowed.
    kk = np.arange(-45, 46)
    gg = np.arange(-45, 61)
    trial = gg[None, :] + kk[:, None] * q[:, None, None]
    values = np.array([np.interp(u, grid, row) for u, row in zip(trial, score)])
    ix = np.isfinite(values).all((1, 2))
    total = values[ix].sum(0)
    profile = total.max(1)
    i = profile.argmax()
    print(
        "stack K,gamma,score / sqrt(N)",
        kk[i],
        gg[total[i].argmax()],
        profile[i] / np.sqrt(len(t)),
    )
    print(
        "fixed K profile",
        list(zip(kk[::5].tolist(), (profile[::5] / np.sqrt(len(t))).round(2).tolist())),
    )
    best = []
    for ix in blocks(t):
        trial_delete = total - values[ix].sum(0)
        best.append(kk[trial_delete.max(1).argmax()])
    print("stack K after group deletions", min(best), max(best))
    return kk, profile / np.sqrt(len(t))


def extrema(P, e, T, w, K, g):
    for theta in [0, 180]:
        nu = np.radians(theta - w)
        E = 2 * np.arctan2(
            np.sqrt(1 - e) * np.sin(nu / 2), np.sqrt(1 + e) * np.cos(nu / 2)
        )
        t = T + (E - e * np.sin(E)) * P / (2 * np.pi) + 2457936.875
        jd = t + np.ceil((2461406.5 - t) / P) * P
        print(
            "2027",
            np.datetime64("2000-01-01")
            + np.timedelta64(int(np.floor(jd - 2451544.5)), "D"),
            g + K * (np.cos(np.radians(theta)) + e * np.cos(np.radians(w))),
        )


if "--live" in sys.argv:
    rebuild()

fig, axes = plt.subplots(2, 3, figsize=(12, 6.5), layout="constrained")
blue, red, green = "#185d91", "#c95325", "#168171"
for j, sid in enumerate(ids):
    star = table("nss_two_body_orbit_supp")[sid]
    P, e, T, w, inc, a, pi = [
        float(star[k])
        for k in [
            "period",
            "eccentricity",
            "t_periastron",
            "arg_periastron",
            "inclination",
            "semi_major_axis",
            "parallax",
        ]
    ]
    mrow = table("nss_masses_supp")[sid]
    print("XP, RVS", table("ap_xp")[sid], table("ap_rvs").get(sid))
    print(sid, mrow, table("nss_masses").get(sid))
    m = float(mrow["m1"])
    bias = float(table("gaia_source")[sid]["tentative_parallax_bias"])
    al = rows("scans", j)
    par, r = astro(al, [P, e, T])
    print(
        "AL", len(al), al[:, -1].sum(), par, r.std(), "dark mass", mass(par, 0, m, bias)
    )
    t, dt, s, c, p, y, n = al.T
    base = np.c_[s, c, s * t / 365.25, c * t / 365.25, p]

    def residual(D):
        return y - D @ np.linalg.lstsq(D, y, rcond=None)[0]

    print(
        "no orbit and orbit RMS",
        np.mean(residual(base) ** 2) ** 0.5,
        np.mean(r**2) ** 0.5,
    )
    # Test sensitivity to removing extreme residuals by a single 4-MAD cut.
    keep = np.abs(r - np.median(r)) < 4 * 1.4826 * np.median(np.abs(r - np.median(r)))
    print("clip sensitivity", sum(keep), astro(al[keep], par[:3])[0])
    cc = rows("ccf", j)
    tt, blend = cc[:, :2].T
    score = cc[:, 2:]
    yy = center(score)
    print("stack gamma at K=0", center(score.sum(0)[None, :]))
    qq = orbit(tt, [P, e, T], w)
    if j < 2:
        extrema(
            P,
            e,
            T,
            w,
            float(star["semi_amplitude_primary"]),
            float(star["center_of_mass_velocity"]),
        )
        t1, v, err, flag = rows("rv", j).T
        for label, tx, z, dy in [
            ("Gaia", t1, v, err),
            ("clean", tt[blend == 0], yy[blend == 0], np.ones(sum(blend == 0))),
            ("CCF", tt, yy, np.ones(len(tt))),
        ]:
            b, rr = linear(tx, z, dy, orbit(tx, [P, e, T], w))
            print(label, len(tx), b, "resid std", rr.std())
            if label == "CCF":

                def fn(x):
                    return linear(tx, z, dy, orbit(tx, x[:3], x[3]))

                a1 = least_squares(
                    lambda x: fn(x)[1],
                    [P, e, T, w],
                    bounds=(
                        [P * 0.94, 0, -np.inf, -np.inf],
                        [P * 1.06, 0.85, np.inf, np.inf],
                    ),
                ).x
                print("free CCF", a1, fn(a1)[0])
                print(
                    "masses/ratio",
                    mass(par, b[1], m, bias),
                    "XP primary",
                    mass(par, b[1], float(table("ap_xp")[sid]["mass_flame"]), bias),
                )
                ta, va = rows("alt", j).T
                print(
                    "hotter K",
                    linear(ta, va, np.ones(len(ta)), orbit(ta, [P, e, T], w))[0],
                )
                print(
                    "AL-only shape K",
                    linear(tt, yy, np.ones(len(tt)), orbit(tt, par[:3], par[-1] + 180))[
                        0
                    ],
                )
                print(
                    "free-shape K with AL i, M2",
                    mass(np.r_[a1[:3], par[3:]], fn(a1)[0][1], m, bias),
                )
    # Delete the same 4-day-gap group in the AL and spectral samples.
    values = []
    for block in blocks(np.r_[t + dt, tt]):
        aa = astro(np.delete(al, block[block < len(t)], axis=0), par[:3])[0]
        take = np.delete(np.arange(len(tt)), block[block >= len(t)] - len(t))
        K = (
            linear(tt[take], yy[take], np.ones(len(take)), qq[take])[0][1]
            if j < 2
            else 0
        )
        values.append(
            [aa[0], aa[5], len(tt) - len(take), K, *np.atleast_1d(mass(aa, K, m, bias))]
        )
    print(
        "groups",
        len(values),
        "min/max",
        np.round(np.percentile(values, [0, 100], axis=0), 4),
    )
    print(
        "group jackknife scatter",
        np.round(np.std(values, axis=0) * np.sqrt(len(values) - 1), 4),
    )
    print("densest", np.round(max(values, key=lambda v: v[2]), 4))
    top, bot = axes[:, j]
    # Plot the orbital AL displacement after removal of the five nuisance terms.
    X, Y = ellipse(t + dt, par[:3])
    D = np.c_[base, c * X, s * X, c * Y, s * Y]
    fit = D @ np.linalg.lstsq(D, y, rcond=None)[0]
    pred = fit - base @ np.linalg.lstsq(D, y, rcond=None)[0][:5]
    top.scatter(pred, pred + r, color=blue, s=15, alpha=0.76)
    span = max(abs(pred).max(), abs(pred + r).max()) * 1.08
    top.plot([-span, span], [-span, span], color=red, lw=1.6)
    top.set(xlabel="Fitted orbital signal (mas)", ylabel="Observed AL orbit (mas)")
    top.set_title(f"{str(sid)[:4]}…  /  {par[0]:.3f} d", weight="bold", loc="left")
    if j < 2:
        u = np.linspace(0, 1, 501)
        bot.plot(u, b[0] + b[1] * orbit(T + P * u, [P, e, T], w), color=red)
        for mask, col, lab in [
            (blend > 0, green, "Deblended"),
            (blend == 0, blue, "Other"),
        ]:
            bot.scatter(
                ((tt[mask] - T) / P) % 1, yy[mask], c=col, label=lab, s=21, alpha=0.8
            )
        bot.set(xlabel="Phase from catalog periastron", ylabel="RVS velocity (km/s)")
        bot.set_title(
            f"{len(tt)} spectra  /  K = {b[1]:.1f} km/s", loc="left", weight="bold"
        )
        if j == 0:
            bot.legend(frameon=False, fontsize=8, ncol=2, loc="lower center")
    else:
        kk, profile = ccf_stack(tt, score, qq)
        kd = (
            2
            * np.pi
            * 4.74047
            * a
            / (pi - bias)
            * np.sin(np.radians(inc))
            / (P / 365.25)
            / np.sqrt(1 - e * e)
        )
        print("predicted dark K", kd)
        bot.plot(kk, profile, color=blue, lw=2)
        for sign in [-1, 1]:
            bot.axvline(sign * kd, ls="--", color=red)
        bot.set(xlabel="Signed trial K (km/s)", ylabel="Stack score / sqrt(N)")
        bot.set_title("31 spectra  /  both node signs", loc="left", weight="bold")
for ax in axes.flat:
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(alpha=0.15)
    ax.set_axisbelow(True)
fig.savefig(out / "orbits.webp", dpi=132, pil_kwargs={"quality": 92})
