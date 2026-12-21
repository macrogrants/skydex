import numpy as np, csv, json
from pathlib import Path
from astropy.coordinates import get_body_barycentric_posvel
from astropy.time import Time

root = Path(__file__).resolve().parent
B = json.loads((root / "elg65_bundle.json").read_text())


def rows(k):
    return list(csv.DictReader(open(root / (k + ".csv"), encoding="utf-8-sig")))


t0 = 2458005.32 - 2455197.5
ra, de = np.deg2rad([272.545288, -26.857825])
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
