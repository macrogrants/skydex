"""Re-extract TESS timings and test the eclipse source at predicted phases.
Run through analyze.py or directly, with a cache directory and an output directory.
"""

import io
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
import requests
from astropy.io import fits
from astropy.wcs import WCS
from bary import target_time
from scipy.ndimage import map_coordinates
from scipy.optimize import least_squares

# A is the brighter TIC 93545990, B is TIC 93546001. Gaia DR4 orbital positions.
SKY = np.array(
    [
        [129.96546296556082, -51.91858271380105],
        [129.96653586221515, -51.921452950249325],
    ]
)
Y, X = np.indices((9, 9))
SECTORS = (8, 36, 61, 62, 63, 89, 90)
# Frozen TESS prediction from the timing fit, in BTJD. Fit seeds below come from QLP.
T0, H, SECOND = 1520.2106561219, 1.3945343258, 0.0003474355
COEF = np.array([T0, H, SECOND])
OFFSETS = (0.0, -0.1, 0.1, -0.2, 0.2)
WIDTHS = (0.90, 1.15, 1.40)


def fetch(path, url):
    if not path.exists():
        resp = requests.get(url, timeout=180)
        resp.raise_for_status()
        tmp = path.with_suffix(".part")
        tmp.write_bytes(resp.content)
        tmp.replace(path)
    return path


def read(s, cache):
    url = f"https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra={SKY[0, 0]:.7f}&dec={SKY[0, 1]:.7f}&x=9&y=9&units=px&sector={s}"
    with (
        ZipFile(fetch(cache / f"93545990_{s}.zip", url)) as z,
        fits.open(io.BytesIO(z.read(z.namelist()[0]))) as h,
    ):
        hdr = h[1].header
        assert hdr["BJDREFI"] == 2457000 and hdr["TIMESYS"] == "TDB"
        assert hdr["CAMERA"] == 3 and hdr["SECTOR"] == s
        d = h[1].data
        ok = (
            (d["QUALITY"] == 0)
            & np.isfinite(d["TIME"])
            & np.isfinite(d["FLUX"]).all(axis=(1, 2))
        )
        t = target_time(d["TIME"][ok], d["TIMECORR"][ok], *SKY[1], cache)
        f = d["FLUX"][ok].astype(float)
        xy = np.array(WCS(h[2].header).world_to_pixel_values(*SKY.T)).T
        mid = xy.mean(0)
        detector = [hdr["CCD"], hdr["1CRV4P"] + mid[0], hdr["2CRV4P"] + mid[1]]
        assert (np.diff(t) > 0).all() and np.isfinite(t).all()
        return t, f, xy, detector, len(d)


def response(cache, detector):
    """Four-grid-point bilinear interpolation, then cubic intra-pixel sampling."""
    ccd, col, row = detector

    def weights(x, grid):
        i = np.clip(np.searchsorted(grid, x), 1, len(grid) - 1)
        lo, hi = grid[i - 1 : i + 1]
        p = np.clip((x - lo) / (hi - lo), 0.0, 1.0)
        return ((lo, 1 - p), (hi, p))

    prf = np.zeros((117, 117))
    base = f"https://archive.stsci.edu/missions/tess/models/prf_fitsfiles/start_s0004/cam3_ccd{ccd}/"
    for x, wx in weights(col, [45, 557, 1069, 1580, 2092]):
        for y, wy in weights(row, [1, 513, 1025, 1536, 2048]):
            name = f"tess201910718190{1 if ccd == 1 else 2}-prf-3-{ccd}-row{y:04d}-col{x:04d}.fits"
            img, h = fits.getdata(fetch(cache / name, base + name), header=True)
            assert h["CAM"] == 3 and h["CCD"] == ccd and h["NSAMP"] == 9
            assert (h["CCD_RREF"], h["CCD_CREF"]) == (y, x)
            prf += img * wx * wy

    def at(x, y):
        return np.maximum(
            0, map_coordinates(prf, [58 + 9 * (Y - y), 58 + 9 * (X - x)], order=3)
        )

    return at


def valid(x, cad):
    return min(
        (x < -0.08).sum(),
        (x > 0.08).sum(),
        ((x > 0) & (x < 0.05)).sum(),
        ((x < 0) & (x > -0.05)).sum(),
    ) >= 2 and np.max(np.diff(x)) <= max(0.025, cad * 1.5)


def profile(x, cad, sig=0.028):
    dt = x[:, None] + np.linspace(-0.45, 0.45, 10) * cad
    return np.exp(-0.5 * (dt / sig) ** 2).mean(1)


def remove_sky(f, sky):
    return f - np.median(f.reshape(len(f), -1)[:, sky], axis=1)[:, None, None]


def timing(t, f, r, cad, s):
    # Reproduce the TESS timing extraction, separate from source localization.
    img = f - np.median(f[:, r > 3.75], axis=1)[:, None, None]
    sky = np.argsort(np.median(img, axis=0).ravel())[:12]
    y = remove_sky(img, sky)[:, r < 1.6].sum(1)
    y /= np.median(y)
    for n in range(
        int(np.ceil((t[0] - 1520.21068) / 1.39453430)),
        int((t[-1] - 1520.21068) / 1.39453430) + 1,
    ):
        center = 1520.21068 + n * 1.39453430
        m = abs(t - center) < 0.17
        x = t[m] - center
        if not valid(x, cad):
            continue
        design = np.vander(x / 0.17, 3, increasing=True)

        def resid(p, a=y[m], d=design, u=x):
            return a - d @ p[3:] + p[1] * profile(u - p[0], cad, p[2])

        opt = least_squares(
            resid,
            [0, 0.07, 0.027, np.median(y[m]), 0, 0],
            bounds=(
                [-0.025, 0, 0.015] + [-np.inf] * 3,
                [0.025, 0.35, 0.045] + [np.inf] * 3,
            ),
            loss="soft_l1",
            f_scale=0.003,
        )
        assert opt.success
        dt, depth, sig, base = opt.x[:4]
        yield (s, n, center + dt, depth / base, sig, len(x), np.std(opt.fun))


def measure(x, cad, f, sky, r, mid, axis):
    # Neither the chosen host nor the detector response is passed to this estimator.
    z = remove_sky(f, sky)
    design = np.column_stack(
        [np.ones(len(x)), x / 0.17, (x / 0.17) ** 2, -profile(x, cad)]
    )
    fit = np.linalg.lstsq(design, z.reshape(len(z), -1), rcond=None)[0]
    baseline, missing = fit[[0, 3]].reshape(2, 9, 9)
    b = baseline[r < 1.6].sum()
    depth = missing[r < 1.6].sum() / b
    shifts = []
    proj = (X - mid[0]) * axis[0] + (Y - mid[1]) * axis[1]
    for width in WIDTHS:
        weights = np.exp(-0.5 * (r / width) ** 2)

        def centroid(image, w=weights):
            if (w * image).sum() <= 0:
                return np.nan
            return (w * image * proj).sum() / (w * image).sum()

        shifts.append(
            centroid(missing) - centroid(baseline) if depth > 0.03 and b > 0 else np.nan
        )
    return depth, shifts, missing


def stack_fit(diffs, prf, xy, r):
    img = np.median(diffs, axis=0)
    mask = r < 3

    def resid(p):
        return (p[2] * prf(*p[:2]) + p[3] - img)[mask]

    fit = least_squares(
        resid,
        [*xy.mean(0), img[mask].sum(), 0],
        bounds=([1, 1, 0, -np.inf], [8, 8, np.inf, np.inf]),
    )
    assert fit.success
    pos = fit.x[:2]
    return [*pos, *np.linalg.norm(xy - pos, axis=1), np.std(fit.fun) / img.max()]


def run(cache, out):
    cache.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    times = []
    rows = []
    stacks = []
    windows = []
    for s in SECTORS:
        t, f, xy, det, nraw = read(s, cache)
        mid = xy.mean(0)
        r = np.hypot(X - mid[0], Y - mid[1])
        sep = np.linalg.norm(xy[1] - xy[0])
        axis = (xy[1] - xy[0]) / sep
        cad = np.median(np.diff(t))
        times.extend(timing(t, f, r, cad, s))
        sky = np.argsort(np.median(f, axis=0).ravel())[:12]
        prf = response(cache, det)
        patterns = {}
        for lab, src in zip(("A", "B"), xy):
            for off in OFFSETS:
                p = prf(*(src + axis * off))
                patterns[lab, off] = p / p[r < 1.6].sum()
        diffs = []
        for n in range(
            int(np.floor((t[0] - T0) / H)) - 1, int(np.ceil((t[-1] - T0) / H)) + 2
        ):
            for lag in (0.0, -0.45, 0.45):
                center = T0 + H * n + SECOND * (n % 2) + lag
                if not t[0] <= center <= t[-1]:
                    continue
                m = abs(t - center) < 0.17
                x = t[m] - center
                ok = valid(x, cad)
                windows.append([s, n, lag, center, len(x), ok])
                if not ok:
                    continue
                cube = f[m]
                depth, shifts, diff = measure(x, cad, cube, sky, r, mid, axis)
                rows.append(
                    [s, n, lag, "real" if not lag else "blank", 0.0, depth, *shifts]
                )
                if not lag:
                    diffs.append(diff)
                    continue
                # Calibration uses the untouched window only to set the injected loss.
                base = np.median(remove_sky(cube, sky)[:, r < 1.6].sum(1))
                amp = base * (0.055 if n % 2 else 0.065)
                shape = amp * profile(x, cad)[:, None, None]
                for (lab, off), p in patterns.items():
                    injected = cube - shape * p
                    depth, shifts, _ = measure(x, cad, injected, sky, r, mid, axis)
                    rows.append([s, n, lag, lab, off, depth, *shifts])
        stack = stack_fit(diffs, prf, xy, r)
        print(
            "sector",
            s,
            "real windows",
            len(diffs),
            "distances (pix)",
            np.round(stack[2:4], 3),
            flush=True,
        )
        stacks.append([s, nraw, len(t), det[0], *xy.ravel(), sep, *stack])
    for name, cols, data in [
        ("events", "sector cycle btjd depth sigma_d npoints rms", times),
        (
            "trials",
            "sector cycle lag_d source offset_px depth shift090 shift115 shift140",
            rows,
        ),
        ("windows", "sector cycle lag_d btjd npoints usable", windows),
        (
            "stacks",
            "sector nraw nkept ccd ax ay bx by separation fitx fity distance_A distance_B residual_over_peak",
            stacks,
        ),
    ]:
        d = pd.DataFrame(data, columns=cols.split())
        d.to_csv(out / (name + ".csv"), index=False, float_format="%.9f")
    d = pd.read_csv(out / "trials.csv")
    for k, a in d.groupby(["source", "offset_px"]):
        print(
            k,
            len(a),
            "A/B/missed",
            sum(a.shift115 < 0),
            sum(a.shift115 > 0),
            a.shift115.isna().sum(),
            "median",
            round(a.shift115.median(), 4) if a.shift115.notna().any() else "---",
        )
    print(
        d[d.source == "real"]
        .groupby("sector")
        .shift115.agg(["size", "min", "median", "max"])
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
