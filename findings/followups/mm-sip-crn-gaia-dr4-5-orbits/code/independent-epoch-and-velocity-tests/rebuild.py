"""Rebuild small derived tables. Run with Albireo a549a772196e6b94a390a1e38336acdc3aa057d0,
requests, astropy, numpy and scipy. ESA/Gaia/DPAC, SDSS-IV APOGEE DR17 and BOSZ
2024 (Meszaros et al. A&A 688 A197, CC BY 4.0)."""

import csv, io, zipfile, requests
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter1d
from astropy.io import fits
from albireo import gaia_dr4 as ga
from albireo.library import _bosz_url, _bosz_wave_url, _BOSZ_FIXED, _read_bosz_shard
from albireo.grids import air_to_vacuum
from tempfile import TemporaryDirectory

root = Path(__file__).resolve().parent
ids = [
    5633897035266167936,
    3120434894647845504,
    5524186390660139520,
    171267357142946688,
    4052894147528113152,
]


def fetch(name, url, data=None):
    r = requests.request("POST" if data else "GET", url, data=data, timeout=300)
    r.raise_for_status()
    return r.content


def download(key):
    return ga._datalink_request(ids, key, timeout=1200)


def records(key):
    with zipfile.ZipFile(io.BytesIO(download(key))) as z:
        for f in z.namelist():
            if f.endswith(".csv"):
                yield from csv.DictReader(io.StringIO(z.read(f).decode("utf-8-sig")))


def save(name, header, rows):
    with (root / (name + ".csv")).open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header.split(","))
        w.writerows(rows)


def catalog():
    cols = {
        "gaia_source": "ra,dec,pmra,pmdec,parallax,tentative_parallax_bias,radial_velocity,ap_origin,mh,teff",
        "ap_hot": "teff_esphs,feh_esphs,vsini_esphs",
        "ap_xp": "teff_gspphot,mh_gspphot",
        "all_source_flags": "non_single_star",
    }
    star = [{} for _ in ids]
    for tab, fields in cols.items():
        query = (
            f"select source_id,{fields} from gaiadr4.{tab} where source_id in ("
            + ",".join(map(str, ids))
            + ")"
        )
        res = fetch(
            tab + "mm.csv",
            "https://gea.esac.esa.int/tap-server/tap/sync",
            dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=query),
        )
        for r in csv.DictReader(io.StringIO(res.decode("utf-8-sig"))):
            star[ids.index(int(r["source_id"]))].update(
                {k: r[k] for k in fields.split(",")}
            )
    names = ",".join(cols.values())
    save(
        "catalog",
        "source_id," + names,
        [[sid, *[r[k] for k in names.split(",")]] for sid, r in zip(ids, star)],
    )
    matches = []
    tables = [
        "nss_two_body_orbit",
        "nss_two_body_orbit_supp",
        "nss_acceleration_astro",
        "nss_resolved_pair",
        "bh_two_body_orbit",
        "rvs_two_body_orbit",
    ]
    for tab in tables:
        query = (
            f"select source_id from gaiadr4.{tab} where source_id in ("
            + ",".join(map(str, ids))
            + ")"
        )
        res = fetch(
            tab + "mm.csv",
            "https://gea.esac.esa.int/tap-server/tap/sync",
            dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=query),
        )
        assert res.decode("utf-8-sig").startswith("source_id")
        matches.append(
            [tab, len(list(csv.DictReader(io.StringIO(res.decode("utf-8-sig")))))]
        )
    save("matches", "table,total_matches", matches)
    scans = []
    for r in records("EPOCH_ASTROMETRY"):

        def a(k):
            return np.fromstring(r[k].strip("()"), sep=",")

        ok = np.array(
            [x.strip() == "true" for x in r["used_by_agis_al"].strip("()").split(",")]
        )
        if not ok.any():
            continue
        angle = np.radians(a("scan_pos_angle")[ok])
        scans.append(
            [
                ids.index(int(r["source_id"])),
                a("obs_time_tcb")[ok].mean() / 8.64e13,
                float(r["obs_time_bary_corr"]) / 8.64e13,
                np.sin(angle).mean(),
                np.cos(angle).mean(),
                float(r["parallax_factor_al"]),
                np.median(a("centroid_pos_al")[ok]),
                sum(ok),
                1 + ((int(r["transit_id"]) >> 15) & 3),
            ]
        )
    save("al", "star,day,dt,sin,cos,pf,al_mas,n,fov", sorted(scans))
    save(
        "gaia",
        "star,day,rv,err",
        sorted(
            [
                ids.index(int(r["source_id"])),
                float(r["obs_time_rv"]),
                float(r["radial_velocity"]),
                float(r["radial_velocity_error"]),
            ]
            for r in records("EPOCH_PARAMETERS_RVS_SINGLE")
            if r["rv_validity_flag"] == "true"
        ),
    )


C = 299792.458
grid = np.arange(-150, 151, 2)


def template(wave, flux, width, sigma):
    dv = C * np.diff(np.log(wave)).mean()
    x = np.arange(-int(width / dv), int(width / dv) + 1) * dv / width
    rot = 0.8 * np.sqrt(1 - x * x) + 0.3 * np.pi * (1 - x * x)
    return np.convolve(gaussian_filter1d(flux - 1, sigma / dv), rot / rot.sum(), "same")


def score(w, y, err, model):
    # Profile out quadratic continuum and scale. Return matched-filter SNR.
    ok = np.isfinite(y) & np.isfinite(err) & (err > 0)
    w = w[ok]
    weight = 1 / np.maximum(err[ok], 0.5 * np.median(err[ok]))
    D = np.vander((w - w.mean()) / np.ptp(w), 3)
    Q = np.linalg.qr(D * weight[:, None])[0]
    m = model[:, ok] * weight
    m -= (m @ Q) @ Q.T
    return m @ (y[ok] * weight) / np.linalg.norm(m, axis=1)


def peak(v):
    i = np.clip(np.argmax(v), 1, len(v) - 2)
    a, b, c = v[i - 1 : i + 2]
    return grid[i] + (a - c) / (a + c - 2 * b)


def spectra():
    with TemporaryDirectory() as tmp:

        def get(url):
            p = Path(tmp) / url.split("/")[-1]
            if not p.exists():
                p.write_bytes(fetch(p.name, url))
            return p

        wave = np.loadtxt(get(_bosz_wave_url(20000)))

        def bosz(te, lo, hi):
            keep = (wave > lo) & (wave < hi)
            f, _ = _read_bosz_shard(get(_bosz_url(te, 4.0, 0.0, **_BOSZ_FIXED)), keep)
            return np.array(air_to_vacuum(wave[keep])), f

        rvs = ga.read_epoch_spectra(download("EPOCH_SPECTRUM_RVS"))
        rv = []
        for j, sid in enumerate(ids):
            z = rvs[sid]
            mask = (z.wave > 8480) & (z.wave < 8680)
            w = z.wave[mask]
            profiles = []
            for te, width in [
                ([10000, 9000, 12000, 10000, 12000][j], [90, 150, 235, 60, 130][j]),
                (10000, [110, 85, 180, 80, 100][j]),
            ]:
                tw, tf = bosz(te, 8400, 8750)
                g = template(tw, tf, width, 10)
                models = np.array([np.interp(w / (1 + u / C), tw, g) for u in grid])
                profiles.append(
                    np.array(
                        [
                            score(w, y[mask], e[mask], models)
                            for y, e in zip(z.flux, z.flux_error)
                        ]
                    )
                )
            for i, t in enumerate(z.obs_time_rv):
                rv.append(
                    [
                        j,
                        t,
                        z.deblended_ccds[i],
                        peak(profiles[0][i]),
                        peak(profiles[1][i]),
                        *profiles[0][i].round(5),
                    ]
                )
        save(
            "rvs",
            "star,day,deblended,v,alt," + ",".join("v" + str(i) for i in grid),
            sorted(rv),
        )
        apo = []
        for j, x, y, width in [
            (1, 98.484431, 0.122749, 150),
            (3, 67.343113, 31.122628, 60),
        ]:
            sql = f"select top 100 * from apogeeVisit where ra between {x - 0.002} and {x + 0.002} and dec between {y - 0.002} and {y + 0.002}"
            from urllib.parse import urlencode

            url = (
                "https://skyserver.sdss.org/dr17/SkyServerWS/SearchTools/SqlSearch?"
                + urlencode(dict(cmd=sql, format="csv"))
            )
            rows = csv.DictReader(
                fetch("sdss" + ("29" if j == 1 else "28"), url)
                .decode()
                .splitlines()[1:]
            )
            tw, tf = bosz(10000, 15000, 17100)
            g = template(tw, tf, width, 4)
            for r in rows:
                url = "https://data.sdss.org/sas/dr17/apogee/spectro/redux/dr17/visit/apo25m/{field}/{plate}/{mjd}/{file}".format(
                    **r
                )
                with fits.open(get(url), memmap=False) as h:
                    w = h[4].data.ravel() * (1 + float(r["bc"]) / C)
                    fl, er, flags = [h[k].data.ravel() for k in (1, 2, 3)]
                    good = ((flags & 255) == 0) & (fl > 0) & (er > 0) & (fl / er > 10)
                    lines = []
                    for line in [16811.1, 16411.7, 16113.7]:
                        ix = good & (abs(w - line) < 24)
                        assert ix.sum() > 50
                        models = np.array(
                            [np.interp(w[ix] / (1 + u / C), tw, g) for u in grid]
                        )
                        lines.append(peak(score(w[ix], fl[ix], er[ix], models)))
                    apo.append(
                        [
                            j,
                            float(r["jd"]) - 2455197.5,
                            r["mjd"],
                            r["vhelio"],
                            r["vrelerr"],
                            r["starflag"],
                            np.median(lines),
                            *lines,
                        ]
                    )
        save(
            "apo", "star,day,mjd,vhelio,err,starflag,median,Br11,Br12,Br13", sorted(apo)
        )


if __name__ == "__main__":
    catalog()
    spectra()
