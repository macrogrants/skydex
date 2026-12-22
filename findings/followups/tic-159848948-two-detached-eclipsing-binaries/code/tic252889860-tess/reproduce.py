"""TIC 252889860. Check supplied tables or regenerate from MAST TESScut.
Ian King supplied the ZTF predictions. This is an exploratory scan of TESS data.
"""
import argparse
import csv
import hashlib
import io
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

import numpy as np
from astropy import units as u
from astropy.constants import c
from astropy.coordinates import SkyCoord, get_body_barycentric
from astropy.io import fits
from astropy.time import Time
from astropy.wcs import WCS

HERE = Path(__file__).resolve().parent
POS = SkyCoord(100.983188, 48.621764, unit="deg")
URL = ("https://mast.stsci.edu/tesscut/api/v0.1/astrocut?"
       "ra=100.983188&dec=48.621764&y=7&x=7&units=px&sector={}")
HASH = {
    20: "08af74b4b08926d07c788c66317ec02300246b7b844f574e89a5f012565e5dac",
    60: "f0f0f8e0fe99058d84c80e4a0669a559a9a1ea52f0605a42c53673fde465be10",
    73: "a3f21a3b2846e751a2c4dc9ce70e8b1716c640037e90cb44cb863c4f3af03970",
}
GRID = [(0.75, 0, 0), (0.60, 0, 0), (0.90, 0, 0)]
GRID += [(0.75, i, j) for i in (-2, 0, 2) for j in (-2, 0, 2) if i or j]


def read_sector(sector, directory, fetch):
    path = directory / f"tic252-s{sector}.zip"
    if fetch and not path.exists():
        directory.mkdir(exist_ok=True, parents=True)
        with urlopen(URL.format(sector), timeout=120) as request:
            payload = request.read()
    else:
        payload = path.read_bytes()
    with ZipFile(io.BytesIO(payload)) as archive:
        name, = [n for n in archive.namelist() if n.endswith(".fits")]
        with fits.open(io.BytesIO(archive.read(name))) as hdus:
            if hdus[0].header["SECTOR"] != sector:
                raise ValueError("Incorrect TESS sector")
            data = hdus[1].data
            h = hashlib.sha256()
            for col in ("TIME", "QUALITY", "FLUX"):
                h.update(np.ascontiguousarray(data[col], dtype="<f8").tobytes())
            if h.hexdigest() != HASH[sector]:
                raise ValueError(f"S{sector} input changed. Inspect the MAST release.")
            good = ((data["QUALITY"] == 0) & np.isfinite(data["TIME"])
                    & np.isfinite(data["FLUX"]).all(axis=(1, 2)))
            t = data["TIME"][good].astype(float)
            f = data["FLUX"][good].astype(float).reshape(len(t), 49)
            dt = hdus[1].header["TIMEDEL"]
            x, y = WCS(hdus[2].header).world_to_pixel(POS)
    if fetch and not path.exists():
        path.write_bytes(payload)
    return t, dt, f, x, y


def projections(f, x, y):
    iy, ix = np.indices((7, 7)).reshape(2, 49)
    kernels = []
    for w, dx, dy in GRID:
        g = np.exp(-((ix - x - dx)**2 + (iy - y - dy)**2) / (2 * w*w))
        design = np.column_stack([g/g.sum(), np.ones(49), ix - 3, iy - 3])
        kernels.append(np.linalg.pinv(design)[0])
    r = np.hypot(ix - x, iy - y)
    sky = np.median(f[:, r >= 2.5], axis=1)
    apertures = [(f[:, r <= a].sum(axis=1) - (r <= a).sum()*sky) for a in (1.25, 1.70)]
    return f @ np.array(kernels).T, np.column_stack(apertures)


def contrast(t, dt, signal, centers):
    """Wing interpolation at the actual core mean time. Left edges included."""
    values = np.column_stack([t, signal])
    cs = np.vstack([np.zeros(values.shape[1]), np.cumsum(values, axis=0)])
    ok = (centers >= t[0]) & (centers <= t[-1])
    means, counts = [], []
    for a, b in [(-6, -3), (-1, 1), (3, 6)]:
        lo = t.searchsorted(centers + a/24)
        hi = t.searchsorted(centers + b/24)
        n = hi - lo
        ok &= n >= 0.6 * (b-a) / (24*dt)
        counts.append(n)
        means.append((cs[hi] - cs[lo]) / np.maximum(n, 1)[..., None])
    left, mid, right = means
    weight = (mid-left)[..., 0] / np.where(ok, (right-left)[..., 0], 1)
    loss = left[..., 1:] + weight[..., None]*(right-left)[..., 1:] - mid[..., 1:]
    return loss, ok, np.stack(counts, axis=-1)


def scan(t, dt, filtered, sector):
    loss, ok, _ = contrast(t, dt, filtered, t)
    time = t[ok]
    print(f"S{sector}: {len(t)} usable, {len(time)} eligible centers")
    results = {}
    for j, key in enumerate(GRID):
        for sign in (1, -1):
            z = sign * loss[ok, j]
            free = np.ones(len(z), bool)
            peaks = []
            for i in np.argsort(-z, kind="stable"):
                if free[i]:
                    peaks.append((z[i], time[i], sector))
                    free[np.abs(time - time[i]) < 0.5] = False
            results[key, sign] = peaks
    return results


def clock(cycles, shifts=0):
    phase = np.where(cycles % 1 == 0, 0, 0.00128)
    hjd = 2459202.96487 + 11.679392 * (cycles + phase + shifts)
    date = Time(hjd, format="jd", scale="utc")
    corr = get_body_barycentric("sun", date).dot(POS.cartesian) / c
    return date.tdb.jd - 2457000 + corr.to_value(u.day)


def rank_table(searches):
    rows = ["sigma_px dx_px dy_px sign rank score_e_s btjd sector nearest_halfcycle offset_min match_1h".split()]
    half = np.arange(-60, 120, 0.5)
    expected = clock(half)
    for key in searches[0]:
        combined = sorted((p for s in searches for p in s[key]), reverse=True)
        for rank, (score, t, sec) in enumerate(combined, 1):
            k = np.argmin(abs(expected-t))
            offset = (t-expected[k])*1440
            rows.append([*key[0], key[1], rank, round(score, 6), round(t, 8),
                         sec, half[k], round(offset, 3), int(abs(offset) <= 60)])
    return rows


def aperture_tables(series):
    events = ["sector class cycle btjd left core right eligible loss125_e_s loss170_e_s".split()]
    shifts = ["sector class radius_px grid equal_count real_n real_mean_e_s valid max_e_s at_least_real".split()]
    grid = np.r_[0, np.linspace(.12, .38, 20), np.linspace(.12, .38, 2601)]
    for sector, (t, dt, aperture) in series.items():
        start = int(np.floor((t[0] - 2202.96487)/11.679392)) - 2
        n = np.arange(start, start + 8)
        for label, phase in (("P", 0), ("S", .5)):
            z = clock(n[None, :] + phase, grid[:, None])
            loss, ok, counts = contrast(t, dt, aperture, z)
            for j in np.flatnonzero((z[0] > t[0]) & (z[0] < t[-1])):
                values = np.round(loss[0, j], 6) if ok[0, j] else ["", ""]
                events.append([sector, label, n[j], round(z[0, j], 8), *counts[0, j],
                               int(ok[0, j]), *values])
            count = ok.sum(axis=1)
            mean = (loss*ok[..., None]).sum(axis=1) / np.maximum(count, 1)[:, None]
            for j, radius in enumerate((1.25, 1.70)):
                for group, idx in (("coarse", slice(1, 21)), ("dense", slice(21, None))):
                    for equal in (0, 1):
                        select = count[idx] == count[0] if equal else count[idx] > 0
                        control = mean[idx, j][select]
                        real = mean[0, j]
                        shifts.append([sector, label, radius, group, equal, count[0], round(real, 6),
                                       len(control), round(max(control), 6) if len(control) else "",
                                       int(sum(control >= real))])
    return [events[0]] + sorted(events[1:], key=lambda r: r[3]), shifts


def verify_table(rows, name, out):
    if out:
        out.mkdir(exist_ok=True, parents=True)
        with (out / name).open("w", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows(rows)
    else:
        with (HERE / name).open(newline="") as f:
            ref = list(csv.reader(f))
        if len(rows) != len(ref):
            raise ValueError(f"{name} row count changed")
        for line, (given, target) in enumerate(zip(rows, ref), 1):
            if len(given) != len(target):
                raise ValueError(f"{name} column count changed")
            for a, b in zip(given, target):
                if str(a) != b and abs(float(a)-float(b)) > 2e-6:
                    raise ValueError(f"{name} line {line}: {a} vs {b}")
        print(name, "reproduced")


def summarize(folder):
    with (folder / "ranked.csv").open() as f:
        ranked = list(csv.DictReader(f))
    with (folder / "windows.csv").open() as f:
        windows = list(csv.DictReader(f))
    with (folder / "shifts.csv").open() as f:
        shifts = list(csv.DictReader(f))
    top = [r for r in ranked if r["sigma_px"] == "0.75" and r["dx_px"] == r["dy_px"] == "0"
           and r["sign"] == "1"]
    half = np.arange(-60, 120, 0.5)
    ephem = clock(half)
    for rank, row in enumerate(top, 1):
        delta = (float(row["btjd"]) - ephem)*1440
        i = np.argmin(abs(delta))
        if (rank != int(row["rank"]) or half[i] != float(row["nearest_halfcycle"])
                or abs(float(row["offset_min"])-delta[i]) > 0.001
                or int(abs(delta[i]) <= 60) != int(row["match_1h"])):
            raise ValueError(f"Rank or timing inconsistency at row {rank}")
    print("Central ranks matching within 1 h:", [int(r["rank"]) for r in top if r["match_1h"] == "1"])
    for label in ("P", "S"):
        sample = [r for r in windows if r["class"] == label and r["eligible"] == "1"]
        print(label, "eligible losses at 1.25 px:", [float(r["loss125_e_s"]) for r in sample])
    for row in shifts:
        if row["grid"] == "dense" and row["sector"] == "73" and row["class"] == "S":
            print("S73 secondary", row)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--download", type=Path, help="fetch missing MAST inputs into this directory")
    source.add_argument("--raw", type=Path, help="use cached TESScut ZIP files offline")
    parser.add_argument("--out", type=Path, help="write new CSVs here instead of verifying included tables")
    args = parser.parse_args()
    if args.download or args.raw:
        searches, series = [], {}
        for s in HASH:
            t, dt, f, x, y = read_sector(s, args.download or args.raw, bool(args.download))
            filtered, aperture = projections(f, x, y)
            searches.append(scan(t, dt, filtered, s))
            series[s] = t, dt, aperture
        verify_table(rank_table(searches), "ranked.csv", args.out)
        for tab, name in zip(aperture_tables(series), ("windows.csv", "shifts.csv")):
            verify_table(tab, name, args.out)
    elif args.out:
        parser.error("--out requires --download or --raw")
    summarize(args.out or HERE)
