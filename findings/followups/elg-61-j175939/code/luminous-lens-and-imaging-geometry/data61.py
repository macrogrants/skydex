import numpy as np, csv, json
from pathlib import Path
from astropy.coordinates import get_body_barycentric_posvel
from astropy.time import Time

root = Path(__file__).resolve().parent
B = json.loads((root / "inputs.json").read_text())


def rows(k):
    return list(csv.DictReader(open(root / (k + ".csv"), encoding="utf-8-sig")))


t0 = B["t0_par_hjd"] - 2455197.5
ra, de = np.deg2rad([B["ra_deg"], B["dec_deg"]])
NE = np.array(
    [
        [-np.sin(de) * np.cos(ra), -np.sin(de) * np.sin(ra), np.cos(de)],
        [-np.sin(ra), np.cos(ra), 0],
    ]
)


def pos(t):
    dt = Time(t + 2455197.5, format="jd", scale="tdb")
    return [NE @ z.xyz.value for z in get_body_barycentric_posvel("earth", dt)]


def sun(t):
    x, v = pos(t0)
    return -(pos(t)[0] - x[:, None] - v[:, None] * (t - t0))


def raw(k, source=None):
    D = []
    for r in rows("ASTROMETRY") if source is None else source:

        def arr(n):
            return np.fromstring(r[n].strip("()"), sep=",")

        y = arr("centroid_pos_al")
        e = arr("centroid_pos_error_al")
        f = arr("ccd_proc_flags").astype(int)
        tf = int(r["transit_proc_flags"])
        ok = np.array(
            [i.strip() == "true" for i in r["used_by_agis_al"].strip("()").split(",")]
        )
        if k == "strict":
            ok &= (f & 528) == 0
        if k in ["mad", "paper"]:
            if (
                tf & (1 << 15)
                or ((tf >> 4) & 7) == 0
                or "true" in (r["multipeak"] + r["blended"])
                or not r["obs_time_bary_corr"]
            ):
                continue
            ok = (
                np.isin(f & 15, [0, 4, 9])
                & ((f & 1056) == 0)
                & np.isfinite(y + e)
                & (e > 0)
            )
            ok[0] = False
            if sum(ok) < 5:
                continue
            if k == "mad":
                yy = y[ok]
                ok &= abs(y - np.median(yy)) <= 3 * 1.4826 * np.median(
                    abs(yy - np.median(yy))
                )
            else:
                ok &= abs(y - np.median(y[ok])) < 5 * e
            if sum(ok) < 5:
                continue
        if not ok.any():
            continue
        wt = e[ok] ** -2

        def avg(x):
            return np.average(x[ok], weights=wt)

        D.append(
            [
                avg(arr("obs_time_tcb")) / 8.64e13
                + float(r["obs_time_bary_corr"]) / 8.64e13,
                avg(arr("scan_pos_angle")),
                float(r["parallax_factor_al"]),
                avg(y),
                1 / np.sqrt(sum(wt)),
                sum(ok),
                tf,
                avg(arr("colour_factor_al")),
            ]
        )
    return np.array(sorted(D))


def compact_controls():
    data = rows("controls")
    with (root / "comparison.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow("source_id t angle pf al err".split())
        for src in sorted(set(x["source_id"] for x in data)):
            D = raw("strict", [r for r in data if r["source_id"] == src])
            for row in D:
                writer.writerow([src, *row[:5]])


def compact_ogle():
    data = np.loadtxt(root / "ogle.dat")
    data[:, 0] -= 2450000
    np.savetxt(
        root / "lightcurve.csv",
        np.rint(data * [1e5, 1000, 1000, 100, 10]),
        fmt="%d",
        delimiter=",",
        header="HJD_minus_2450000_x1e5,I_mmag,error_mmag,width_x100,sky_x10",
    )


def full_ogle():
    data = np.loadtxt(root / "lightcurve.csv", delimiter=",") / [
        1e5,
        1000,
        1000,
        100,
        10,
    ]
    data[:, 0] += 2450000
    return data


def ogle(width):
    d = full_ogle()
    t, m, e = d[:, :3].T
    ok = np.isfinite(t + m + e) & (e > 0) & (e < 0.05) & (abs(m - 16.55) < 0.35)
    t, m, e = t[ok], m[ok], e[ok]
    idx = np.floor(t / width)
    return np.array(
        [
            [
                np.median(t[idx == j]) - 2455197.5,
                np.median(m[idx == j]),
                max(0.0085, np.median(e[idx == j]) / np.sqrt(sum(idx == j))),
            ]
            for j in np.unique(idx)
        ]
    )


def gaia():
    return np.array(
        sorted(
            [
                [float(r[k]) for k in ["g_obs_time", "g_flux", "g_flux_error"]]
                for r in rows("PHOTOMETRY")
                if r["g_flux"]
            ]
        )
    )


if __name__ == "__main__":
    for k in ["strict", "all", "mad", "paper"]:
        d = raw(k)
        print(k, len(d), d[:, 5].sum(), np.unique(d[:, 6], return_counts=True))
        if k == "all":
            q = np.array(sorted(B["transits_all"]))
            print(
                "diff",
                np.median(abs(d[:, :6] - q[:, :6]), axis=0),
                np.max(abs(d[:, :6] - q[:, :6]), axis=0),
            )
    for name in ["transits_strict", "gaia_g", "ogle_10d"]:
        data = np.array(B[name])
        t = data[:, 0] - (5197.5 if name.startswith("ogle") else 0)
        z = sun(t)
        print(
            name,
            "parent minus sun",
            np.std(data[:, -2:].T - z, axis=1),
            np.std(data[:, -2:].T + z, axis=1),
        )
        if name == "transits_strict":
            s = np.deg2rad(data[:, 1])
            X = pos(t)[0]
            print("PF check", np.std(data[:, 2] + X[0] * np.cos(s) + X[1] * np.sin(s)))
    print("G ogle", gaia().shape, ogle(10).shape)
