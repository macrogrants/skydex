"""Rebuild from ESA Gaia DR4 with Albireo a549a772196e6b94a390a1e38336acdc3aa057d0.
BOSZ 2024, Meszaros et al. A&A 688 A197, CC BY 4.0. ESA/Gaia/DPAC and MIT QLP.
"""

import numpy as np
from pathlib import Path
import io, csv, zipfile, requests
from tempfile import TemporaryDirectory
from scipy.ndimage import gaussian_filter1d
from astropy.io import fits
from albireo import gaia_dr4 as ga, rvorbit
from albireo.grids import air_to_vacuum
from albireo.library import _bosz_url, _bosz_wave_url, _BOSZ_FIXED, _read_bosz_shard
from types import SimpleNamespace

root = Path(__file__).resolve().parent
sid = 5160970764598067968


def dl(key):
    return ga._datalink_request([sid], key, timeout=900)


def fetch(url):
    r = requests.get(url, timeout=240)
    r.raise_for_status()
    return r.content


def rows(key):
    with zipfile.ZipFile(io.BytesIO(dl(key))) as z:
        return list(
            csv.DictReader(io.StringIO(z.read(z.namelist()[0]).decode("utf-8-sig")))
        )


def save(name, cols, data):
    np.savetxt(
        root / (name + ".csv"),
        sorted(map(tuple, data)),
        fmt="%.13g",
        delimiter=",",
        header=cols,
    )


def scans():
    phot = {r["transit_id"]: r for r in rows("EPOCH_PHOTOMETRY")}
    scans, light = [], []
    for r in rows("EPOCH_ASTROMETRY"):

        def arr(k):
            return np.fromstring(r[k].strip("()"), sep=",")

        ok = np.array(
            [v.strip() == "true" for v in r["used_by_agis_al"].strip("()").split(",")]
        )
        if not ok.any():
            continue
        t = arr("obs_time_tcb")[ok].mean() / 8.64e13
        ang = np.radians(arr("scan_pos_angle")[ok])
        s, c = np.sin(ang).mean(), np.cos(ang).mean()
        y = arr("centroid_pos_al")[ok]
        err = arr("centroid_pos_error_al")[ok]
        wt = err**-2
        flags = arr("ccd_proc_flags")[ok].astype(int)
        tid = r["transit_id"]
        scans.append(
            [
                t,
                float(r["obs_time_bary_corr"]) / 8.64e13,
                s,
                c,
                float(r["parallax_factor_al"]),
                np.median(y),
                len(y),
                1 + ((int(tid) >> 15) & 3),
                np.average(y, weights=wt),
                1 / np.sqrt(wt.sum()),
                int(not np.any(flags & (16 + 512))),
            ]
        )
        if tid in phot:
            a = phot[tid]
            light.append([float(a["g_obs_time"]), float(a["g_mag"]), s, c])
    save("al", "day,dt,s,c,pf,median_mas,n,fov,weighted_mas,se,clean", scans)
    save("g", "day,G,s,c", light)


def correlate(z, v, f):
    c = 299792.458
    g = gaussian_filter1d(f - 1, 10 / (c * np.diff(np.log(v)).mean()))
    mask = (z.wave > 8480) & (z.wave < 8680)
    w = z.wave[mask]
    grid = np.arange(-80, 81)
    model = np.array([np.interp(w / (1 + u / c), v, g) for u in grid])
    D = np.vander((w - 8580) / 100, 3)
    for y, e in zip(z.flux[:, mask], z.flux_error[:, mask]):
        ok = np.isfinite(y) & np.isfinite(e) & (e > 0)
        weight = 1 / e[ok]
        Q = np.linalg.qr(D[ok] * weight[:, None])[0]
        m = model[:, ok] * weight
        m -= (m @ Q) @ Q.T
        score = m @ (y[ok] * weight) / np.linalg.norm(m, axis=1)
        i = np.argmax(score)
        a, b, d = score[i - 1 : i + 2]
        yield (
            grid[i] + 0.5 * (a - d) / (a + d - 2 * b),
            1 / np.sqrt(b * (2 * b - a - d)),
            b,
        )


def lighttest(z, tw, tf):
    # Relative to a common empirical primary in its rest frame. Unit template
    # projections can be rescaled for any injected secondary continuum fraction.
    c = 299792.458
    ix = np.argsort(z.obs_time_rv)
    t = z.obs_time_rv[ix]
    v = 22.45 * np.cos(2 * np.pi * (t - 2739.375) / 196.22 + 1.689)
    w = z.wave[(z.wave > 8480) & (z.wave < 8680)]
    obs = np.array(
        [np.interp(w * (1 + (u - 3) / c), z.wave, y) for u, y in zip(v, z.flux[ix])]
    )
    good = (z.deblended_ccds[ix] == 0) & (np.isfinite(obs).mean(1) > 0.95)
    use = np.isfinite(obs[good]).all(0)
    w = w[use]
    obs = obs[good][:, use]
    primary = gaussian_filter1d(np.median(obs, axis=0), 1.25)
    basis = np.c_[np.vander((w - 8580) / 100, 3), primary, np.gradient(primary, w)]
    Q = np.linalg.qr(basis)[0]

    def proj(x):
        a = x - (x @ Q) @ Q.T
        return a - a.mean(0)

    output = []
    dv = c * np.diff(np.log(tw)).mean()
    groups = np.split(np.arange(good.sum()), np.where(np.diff(t[good]) > 4)[0] + 1)
    for width in [20, 100, 200]:
        x = np.arange(-int(width / dv), int(width / dv) + 1) * dv / width
        rot = 0.8 * np.sqrt(1 - x * x) + 0.3 * np.pi * (1 - x * x)
        f = np.convolve(gaussian_filter1d(tf - 1, 10 / dv), rot / rot.sum(), "same")
        for q in [0.4, 0.8]:
            model = np.array(
                [np.interp(w / (1 - u * (1 + q) / c), tw, f) for u in v[good]]
            )

            def measure(a, m):
                d = proj(m)
                return (proj(a) * d).sum() / (d * d).sum()

            estimates = [
                measure(np.delete(obs, g, 0), np.delete(model, g, 0)) for g in groups
            ]
            val = measure(obs, model)
            error = np.std(estimates) * np.sqrt(len(groups) - 1)
            output.append(
                [
                    width,
                    q,
                    len(obs),
                    len(groups),
                    len(w),
                    val,
                    error,
                    measure(obs + 0.08 * model, model) - val,
                ]
            )
    save(
        "secondary",
        "vsini,m1_over_m2,n,n_groups,n_pix,fraction,group_se,injected_change",
        output,
    )


def rv():
    z = ga.read_epoch_spectra(dl("EPOCH_SPECTRUM_RVS"))[sid]
    cat = sorted(
        (
            float(r["obs_time_rv"]),
            float(r["radial_velocity"]),
            float(r["radial_velocity_error"]),
        )
        for r in rows("EPOCH_PARAMETERS_RVS_SINGLE")
        if r["rv_validity_flag"] == "true"
    )
    tx, vx, ex = np.array(cat).T
    ix = np.argsort(z.obs_time_rv)
    assert np.allclose(z.obs_time_rv[ix], tx, atol=0.00001, rtol=0)
    cols = [tx, vx, ex, z.deblended_ccds[ix]]
    with TemporaryDirectory() as tmp:

        def get(url):
            p = Path(tmp) / url.split("/")[-1]
            p.write_bytes(fetch(url))
            return p

        w = np.loadtxt(get(_bosz_wave_url(20000)))
        keep = (w > 8400) & (w < 8750)
        vv = np.array(air_to_vacuum(w[keep]))
        for params in [(8000, 2.0, -0.5), (8500, 2.5, -1.0), (9000, 3.0, 0.0)]:
            f, _ = _read_bosz_shard(get(_bosz_url(*params, **_BOSZ_FIXED)), keep)
            cc = np.array(list(correlate(z, vv, f)))[ix]
            cols.extend(cc.T)
        secondary, _ = _read_bosz_shard(
            get(_bosz_url(9000, 4.0, 0.0, **_BOSZ_FIXED)), keep
        )
        lighttest(z, vv, secondary)
    save(
        "rv",
        "day,rv,err,deblended,v8,s8,score8,v85,s85,score85,v9,s9,score9",
        np.array(cols).T,
    )
    fits_out = []
    for i in [1, 4, 7, 10]:
        table = SimpleNamespace(
            names=["primary"],
            bjd=tx,
            velocity=cols[i][None, :],
            sigma=cols[i + 1][None, :],
            absolute=[True],
            blended=np.zeros(len(tx), bool),
            at_edge=False,
        )
        best = rvorbit.find_period(table, period_range=(2, 2000), n_frequencies=50000)[
            "period"
        ]
        for circ in [True, False]:
            fit = rvorbit.fit_rv_orbit(table, period=best, circular=circ)
            print(
                i,
                circ,
                fit.period,
                fit.k,
                fit.gamma,
                fit.ecc,
                fit.chi2,
                fit.errors,
                flush=True,
            )
            fits_out.append(
                [
                    i,
                    int(circ),
                    best,
                    fit.period,
                    fit.errors["period"],
                    fit.k[0],
                    fit.errors["k"][0],
                    fit.gamma[0],
                    fit.ecc,
                    fit.chi2,
                ]
            )
    save(
        "orbits",
        "vcolumn,circular,grid_period,period,se_period,K,se_K,gamma,e,chi2",
        fits_out,
    )


def photometry():
    path = "https://archive.stsci.edu/hlsps/qlp/s0031/0000/0004/2513/9482/hlsp_qlp_tess_ffi_s0031-0000000425139482_tess_v01_llc.fits"
    with fits.open(io.BytesIO(fetch(path))) as h:
        d = h[1].data
        d = d[d["QUALITY"] == 0]
        save("tess", "BTJD,KSPSAP,SAP", zip(d["TIME"], d["KSPSAP_FLUX"], d["SAP_FLUX"]))


def ultraviolet():
    from astropy.io.votable import parse_single_table

    obs = parse_single_table(
        io.BytesIO(
            fetch("https://svo2.cab.inta-csic.es/theory/fps/fps.php?ID=GALEX/GALEX.FUV")
        )
    ).array
    w = np.loadtxt(io.BytesIO(fetch(_bosz_wave_url(20000))))
    tr = np.interp(w, obs["Wavelength"], obs["Transmission"], left=0, right=0)
    import gzip

    output = []
    for te, radius in [(12000, 2.3), (13000, 2.5), (14000, 2.7), (15000, 3.0)]:
        flux = np.loadtxt(
            io.BytesIO(gzip.decompress(fetch(_bosz_url(te, 4.0, 0.0, **_BOSZ_FIXED))))
        )[:, 0]
        norm = 5.670374419e-5 * te**4 / np.trapezoid(flux, w)
        fnu = (
            np.trapezoid(flux * w * tr, w)
            / np.trapezoid(tr / w, w)
            / 2.99792458e18
            * norm
            * (radius * 6.957e10 / (2897 * 3.08567758e18)) ** 2
        )
        output.append([te, radius, -2.5 * np.log10(fnu) - 48.6])
    save("uv", "Teff,Rsolar,FUV_AB_unextinguished_at_2897pc", output)


if __name__ == "__main__":
    ultraviolet()
    scans()
    photometry()
    rv()
