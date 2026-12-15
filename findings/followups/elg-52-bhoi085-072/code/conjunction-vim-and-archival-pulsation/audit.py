"""Run offline with numpy, scipy, matplotlib. --live refreshes tables (requests)."""

from pathlib import Path
import argparse, io, csv, zipfile, html, re, json
import numpy as np
from scipy.optimize import brentq
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
ids = {"85": "5241913370370766848", "72": "4060423843624457728"}
variables = {
    "85": "744543aa-37d5-5bfb-9390-73c53b6b90d0",
    "72": "8f62366d-9042-576f-9255-159bd1f9947c",
}


def fetch(name, url, data=None):
    import requests

    r = requests.request("POST" if data else "GET", url, data=data, timeout=600)
    r.raise_for_status()
    return r.content


def rows(content):
    return list(csv.DictReader(io.StringIO(content.decode("utf-8-sig"))))


def get(k):
    data = dict(
        ID=",".join(ids.values()),
        RETRIEVAL_TYPE="EPOCH_" + k,
        RELEASE="Gaia DR4",
        DATA_STRUCTURE="DATAMODEL_GAIA",
        FORMAT="csv",
        USE_ZIP_ALWAYS="true",
    )
    with zipfile.ZipFile(
        io.BytesIO(
            fetch(
                "EPOCH_" + k + "52.zip",
                "https://gea.esac.esa.int/data-server/data",
                data,
            )
        )
    ) as z:
        return rows(z.read(z.namelist()[0]))


def compress(row):
    def arr(k):
        return np.fromstring(row[k].strip("()"), sep=",")

    ok = np.array(
        [x.strip() == "true" for x in row["used_by_agis_al"].strip("()").split(",")]
    )
    if not ok.any():
        return
    t = np.mean(arr("obs_time_tcb")[ok]) / 8.64e13 - 2739.375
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


def fit(x, y):
    b = np.linalg.lstsq(x, y, rcond=None)[0]
    return b, y - x @ b


def amp(b):
    return 2 * np.hypot(*b[-2:]), np.degrees(np.arctan2(b[-1], b[-2])) % 360


def ellipse(t, P, e, T, w):
    M = (t - T) * 2 * np.pi / P
    E = M.copy()
    for _ in range(10):
        E -= (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    X, Y = np.cos(E) - e, np.sin(E) * np.sqrt(1 - e * e)
    return X, Y, np.arctan2(Y, X) + np.radians(w)


def group(x, gap=0.5):
    x = x[np.argsort(x[:, 0])]
    return np.array(
        [i.mean(0) for i in np.split(x, np.flatnonzero(np.diff(x[:, 0]) > gap) + 1)]
    )


def sem(b):
    A, B, F, G = b[5:9]
    p, m = np.hypot(A + G, B - F), np.hypot(A - G, B + F)
    return (p + m) / 2, np.degrees(np.arccos((p - m) / (p + m)))


def shape(t, P):
    return np.array([np.cos(2 * np.pi * t / P), np.sin(2 * np.pi * t / P)]).T


def refresh():
    obs, phot, vel = map(get, ["ASTROMETRY", "PHOTOMETRY", "PARAMETERS_RVS_SINGLE"])
    query = (
        "select * from gaiadr4.bh_two_body_orbit where source_id in ("
        + ",".join(ids.values())
        + ")"
    )
    stars = rows(
        fetch(
            "bh_two_body_orbit52.csv",
            "https://gea.esac.esa.int/tap-server/tap/sync",
            dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=query),
        )
    )
    for k, sid in ids.items():

        def save(name, data, header):
            np.savetxt(
                root / (name + k + ".csv"),
                np.array(data),
                fmt="%.13g",
                delimiter=",",
                header=header,
            )

        star = next(r for r in stars if r["source_id"] == sid)
        fields = "period,eccentricity,t_periastron,arg_periastron,inclination,semi_major_axis,parallax,tentative_parallax_bias"
        save("orbit", [[float(star[j]) for j in fields.split(",")]], fields)
        p = {r["transit_id"]: r for r in phot if r["source_id"] == sid}
        al = []
        for r in obs:
            if r["source_id"] != sid or r["transit_id"] not in p:
                continue
            a = compress(r)
            if a:
                al.append((*a, float(p[r["transit_id"]]["g_mag"])))
        save(
            "scan",
            sorted(al),
            "day,bc_day,sin,cos,parallax_factor,median_AL_mas,n_ccd,G",
        )
        save(
            "rv",
            sorted(
                [
                    [
                        float(r["obs_time_rv"]) - 2739.375,
                        float(r["radial_velocity"]),
                        float(r["radial_velocity_error"]),
                    ]
                    for r in vel
                    if r["source_id"] == sid
                ]
            ),
            "day,km_s,err",
        )
        g = group(
            np.array(
                [
                    [float(r["g_obs_time"]) - 2739.375, float(r["g_mag"])]
                    for r in p.values()
                ]
            )
        )
        x = fetch(
            "as" + k + "v", "https://asas-sn.osu.edu/variables/" + variables[k]
        ).decode()
        asas = json.loads(html.unescape(re.search("__lightCurveData = '(.*?)';", x)[1]))
        data = [[t, m, 0] for t, m in g]
        for i in asas:
            if float(i["mag_err"]) < 0.1:
                data.append(
                    [
                        float(i["hjd"]) - 2457936.875,
                        float(i["mag"]),
                        {"be": 1, "bf": 2}[i["camera"]],
                    ]
                )
        if k == "72":
            url = "https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?POS=CIRCLE%20264.2801857%20-28.389807%200.00055&FORMAT=CSV"
            z = [
                i
                for i in rows(fetch("ztf72.csv", url))
                if i["oid"] == "233116200021938"
                and i["catflags"] == "0"
                and i["filtercode"] == "zg"
            ]
            print(
                "ZTF median separation arcsec",
                np.median(
                    [
                        3600
                        * np.hypot(
                            (float(i["ra"]) - 264.2801857) * 0.88,
                            float(i["dec"]) + 28.389807,
                        )
                        for i in z
                    ]
                ),
            )
            data.extend(
                [[float(i["hjd"]) - 2457936.875, float(i["mag"]), 3] for i in z]
            )
        data = np.array(sorted(data))
        for cams in [[0], [1, 2], [3]]:
            ix = np.isin(data[:, 2], cams)
            if ix.any():
                data[ix, 1] -= data[ix, 1].mean()
        save("light", data, "day,relative_mag,band_0G_1Vbe_2Vbf_3g")


def cv(D, t, y, gap):
    folds = np.split(np.arange(len(t)), np.where(np.diff(t) > gap)[0] + 1)
    coefs = np.array([fit(np.delete(D, i, 0), np.delete(y, i))[0] for i in folds])
    pred = np.concatenate([D[i] @ b for i, b in zip(folds, coefs)])
    return np.mean((pred - y) ** 2) ** 0.5, coefs


def wave(t, p):
    return np.c_[shape(t, p), shape(t, p / 2)]


def run():
    fig, ax = plt.subplots(2, 2, figsize=(11, 7), layout="constrained")
    colors = ["#1267a0", "#c75520", "#157b66"]
    for k in ids:

        def read(name):
            return np.loadtxt(root / (name + k + ".csv"), delimiter=",").T

        P, e, T, w, inc, a0, plx, bias = read("orbit")
        pars = P, e, T, w

        def speed(a, i, pi):
            return (
                2
                * np.pi
                * 4.74047
                * a
                / (pi - bias)
                * np.sin(np.radians(i))
                / (P / 365.25)
                / np.sqrt(1 - e * e)
            )

        print(k, "catalog predicted K", speed(a0, inc, plx))
        t, dt, s, c, par, y, n, g = read("scan")
        X, Y, _ = ellipse(t + dt, *pars)
        D = np.c_[s, c, s * t / 365.25, c * t / 365.25, par, c * X, s * X, c * Y, s * Y]
        h = 10 ** (0.4 * (g - np.median(g))) - 1
        axes = []
        for design in [D, np.c_[D, s * h, c * h]]:
            b, r = fit(design, y)
            a, i = sem(b)
            axes.append(a)
            print(
                "AL",
                len(t),
                n.sum(),
                "a,i,pi,K",
                a,
                i,
                b[4],
                speed(a, i, b[4]),
                "RMS",
                r.std(),
                "CV",
                *[cv(design, t, y, gap)[0] for gap in [0.5, 4, 20]],
            )
        # Constant light at a fixed location in the barycentric frame dilutes
        # the orbital displacement by 1-F_constant/F_total at each transit.
        for fraction in [0.05, 0.10, 0.20, 0.30]:
            dilution = 1 - fraction * (1 + h)
            assert dilution.min() > 0
            L = D.copy()
            L[:, 5:9] *= dilution[:, None]
            for design in [L, np.c_[L, s * h, c * h]]:
                b, r = fit(design, y)
                print(
                    "dilution",
                    fraction,
                    design.shape[1],
                    sem(b),
                    cv(design, t, y, 4)[0],
                )
        days, mag, cam = read("light")
        panel = ax[0, int(k == "72")]
        for j, label in enumerate(["Gaia G", "ASAS-SN V", "ZTF g"]):
            mask = np.isin(cam, [[0], [1, 2], [3]][j])
            if not mask.any():
                continue
            t, m = days[mask], mag[mask]
            M = np.ones((len(t), 1))
            if j == 1:
                M = np.c_[M, cam[mask] == 1]
            print(label, len(t), t.min(), t.max())
            if k == "85":
                u = ellipse(t, *pars)[2]
                x = np.degrees(u) % 360
                for pp in [0, 27.13, 26.179, 54.22]:
                    L = M if not pp else np.c_[M, wave(t, pp)]
                    b, r = fit(np.c_[L, np.cos(u), np.sin(u)], m)
                    print(
                        "u",
                        pp,
                        amp(b),
                        "nominal p" if not pp else "rms",
                        (r.var() / fit(M, m)[1].var())
                        ** ((len(t) - M.shape[1] - 2) / 2)
                        if not pp
                        else r.std(),
                    )
                    if not pp:
                        _, delete = cv(np.c_[L, np.cos(u), np.sin(u)], t, m, 4)
                        print(
                            "delete group phase range",
                            np.percentile([amp(d)[1] for d in delete], [0, 100]),
                        )
                        plotm = m - M @ b[:-2]
                        grid = np.linspace(0, 360, 361)
                        curve = shape(grid, 360) @ b[-2:]
                if j == 0:
                    b, r = fit(np.c_[M, shape(t, P)], m)
                    print(
                        "time",
                        amp(b),
                        1 - r.var() / m.var(),
                        (r.var() / m.var()) ** ((len(t) - 3) / 2),
                    )
            else:
                x = t / 78.43 % 1
                for p in [30.26, 60.53, 78.43]:
                    b, r = fit(np.c_[M, wave(t, p)], m)
                    print(
                        p, "partial R2", 1 - r.var() / fit(M, m)[1].var(), amp(b[-4:-2])
                    )
                    if j == 0:
                        if p == 30.26:
                            templates = {}
                        templates[p] = b[-4:]
                    if j == 2:
                        model = wave(t, p) @ templates[p]
                        parfit, res = fit(np.c_[M, model], m)
                        print(
                            "Gaia to ZTF",
                            p,
                            parfit,
                            1 - res.var() / m.var(),
                            1 - (m - model).var() / m.var(),
                        )
                plotm = m - M @ b[:-4]
                grid = np.linspace(0, 1, 301)
                curve = wave(grid, 1) @ b[-4:]
                print(
                    "local minimum",
                    min(
                        (fit(np.c_[M, wave(t, p)], m)[1].std(), p)
                        for p in np.arange(75, 82, 0.005)
                    ),
                )
            panel.scatter(
                x,
                plotm,
                color=colors[j],
                s=[21, 9, 18][j],
                alpha=[0.86, 0.36, 0.78][j],
                label=label,
                zorder=4 - j,
            )
            panel.plot(grid, curve, color=colors[j], lw=2)
        panel.invert_yaxis()
        panel.set_ylabel("Relative magnitude")
        panel.legend(ncol=3, fontsize=8, loc="upper center", frameon=False)
        panel.margins(y=0.18)
        t, v, err = read("rv")
        q = np.cos(ellipse(t, *pars)[2]) + e * np.cos(np.radians(w))

        def rvfit(periods):
            L = np.c_[q * 0 + 1, q]
            for p in periods:
                L = np.c_[L, shape(t, p)]
            b, r = fit(L, v)
            rms, bc = cv(L, t, v, 0.5)
            se = np.sqrt(np.linalg.inv(L.T @ L)[1, 1] * (r @ r) / (len(v) - len(b)))
            return b[1], se, bc[:, 1].min(), bc[:, 1].max(), rms, len(bc)

        tests = (
            [[], [27.13], [26.179]]
            if k == "85"
            else [[], [30.26], [78.43], [39.215], [78.43, 39.215]]
        )
        values = np.array([rvfit(ps) for ps in tests])
        print("N", len(t), "K,SE,delete min/max,CV,groups", values)
        if k == "85":
            K = values[0, 0]
            a1 = K * a0 / speed(a0, inc, plx)
            mf = (
                1.03615e-7 * K**3 * P * (1 - e**2) ** 1.5 / np.sin(np.radians(inc)) ** 3
            )
            for mass in [0.6, 4.44]:
                print(
                    "M1,M2",
                    mass,
                    brentq(lambda m: m**3 / (m + mass) ** 2 - mf, 0.01, 100),
                )
            print("a1", a1)
            ax[1, 0].barh(
                ["RV equivalent", "Orbit + VIM", "Orbit"],
                [a1, *axes[::-1]],
                color=[colors[1], colors[2], colors[0]],
                height=0.58,
            )
            for row, val in enumerate([a1, *axes[::-1]]):
                ax[1, 0].text(val + 0.008, row, f"{val:.3f}", va="center")
        else:
            print(
                "K sensitivity",
                np.percentile(
                    [rvfit([p, p / 2])[0] for p in np.arange(78.15, 78.615, 0.005)],
                    [0, 100],
                ),
            )
            for row, (val, se, lo, hi, *_) in enumerate(values):
                ax[1, 1].plot([lo, hi], [row, row], color=colors[0], lw=2)
                ax[1, 1].scatter(val, row, color=colors[1], zorder=4)
            ax[1, 1].set_yticks(
                range(5),
                [
                    "Orbit only",
                    "+ 30.26 d",
                    "+ 78.43 d",
                    "+ 39.215 d",
                    "+ 78.43 & 39.215 d",
                ],
            )
            ax[1, 1].axvline(
                speed(a0, inc, plx), ls="--", color="gray", label="Catalog prediction"
            )
            ax[1, 1].invert_yaxis()
    ax[0, 0].axvline(270, ls="--", color="gray")
    ax[0, 0].set(xlabel="Argument of latitude (degrees)", xticks=[0, 90, 180, 270, 360])
    ax[0, 1].set_xlabel("Phase at 78.43 days from J2017.5")
    ax[1, 0].set(xlabel="Semimajor axis (mas)", xlim=(0, 0.63))
    ax[1, 1].set_xlabel("Signed K (km/s)   •   lines show visit deletion ranges")
    for a, title in zip(
        ax.flat,
        [
            "FY Car   /   minimum near 270°",
            "BHOI-072   /   a shared double wave",
            "FY Car   /   the size discrepancy persists",
            "BHOI-072   /   ten velocities, eight visits",
        ],
    ):
        a.set_title(title, loc="left", weight="bold", pad=10)
        a.spines[["top", "right"]].set_visible(False)
        a.grid(axis="x", alpha=0.16)
        a.set_axisbelow(True)
    out = root.parents[1] / "assets" / root.name
    out.mkdir(exist_ok=True, parents=True)
    fig.savefig(out / "audit.webp", dpi=125, pil_kwargs={"quality":92})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    if parser.parse_args().live:
        refresh()
    run()
