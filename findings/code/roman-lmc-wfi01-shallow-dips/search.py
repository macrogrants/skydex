"""Differential photometry and a short-duration, positive point-lens event screen."""

import os
import warnings
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import h5py
import numpy as np


def med(a):
    return np.nanmedian(a, axis=-1, keepdims=True)


def mad(a):
    return 1.4826 * med(abs(a - med(a)))


def masked(phot, s):
    f = phot["flux"][s]
    e = phot["err"][s]
    c = phot["coverage"][s]
    q = np.log1p(phot["chi2"][s])
    wing = phot["wing"][s]
    # Prefer well sampled cores, permit consistently partial or wing fits for bright stars.
    normal = (c > 0.65).sum(1, keepdims=True) >= 100
    partial = (~wing & np.isfinite(f)).sum(1, keepdims=True) >= 100
    use = np.where(normal, c > 0.65, np.where(partial, ~wing, np.isfinite(f)))
    use &= np.isfinite(f) & (q < med(q) + np.maximum(5 * mad(q), 0.45))
    use &= e < 3 * med(np.where(use, e, np.nan))
    return np.where(use, f, np.nan), np.where(use, e, np.nan)


def common(h):
    # Build detector-wide trends using only isolated, moderately bright reference stars.
    s = h["stars"]
    pick = (
        (s["nn_distance"][:] > 6)
        & ~s["centroid_fallback"][:]
        & (s["psf_flags"][:] == 0)
    )
    pick &= (s["catalog_psf_flux"][:] > 14000) & (s["catalog_psf_flux"][:] < 70000)
    rows = np.flatnonzero(pick)
    rng = np.random.default_rng(1001)
    rows = np.sort(rng.choice(rows, min(len(rows), 6000), replace=False))
    data = []
    for i in range(0, len(pick), 4096):
        chosen = rows[(rows >= i) & (rows < i + 4096)] - i
        data.append(masked(h["phot"], slice(i, i + 4096))[0][chosen])
    f = np.vstack(data)
    f = f[np.isfinite(f).sum(1) > f.shape[1] * 0.8]
    ratio = f / med(f)
    zp = np.nanmedian(ratio, 0)
    res = ratio / zp - 1
    scatter = np.nanmedian(abs(res), 0) * 1.4826
    good = (scatter < 2 * np.nanmedian(scatter)) & (
        np.isfinite(ratio).sum(0) > 0.65 * len(f)
    )
    zp[~good] = 1
    print(
        "comparison",
        len(f),
        "epoch veto",
        np.flatnonzero(~good),
        "zero point range",
        zp.min(),
        zp.max(),
    )
    res[:, ~good] = 0
    norm = np.nan_to_num(np.clip(res / np.maximum(mad(res), 0.001), -3, 3))
    val, vec = np.linalg.eigh(norm.T @ norm)
    print("eigenvalues", val[-10:] / val.sum())
    return zp, scatter, good, vec[:, -6:].astype("f4")


def correct(f, e, zp, good, U):
    y = f / zp
    y[:, ~good] = np.nan
    base = med(y)
    sig = np.maximum(mad(y), med(e))
    v = np.nan_to_num((y - base) / sig, nan=0.0, posinf=0.0, neginf=0.0)
    # Robust regression, clipping variable stars' excursions when estimating coefficients.
    coeff = np.clip(v, -3, 3) @ U
    for _ in range(3):
        coeff += np.where(np.isfinite(y), np.clip(v - coeff @ U.T, -2.5, 2.5), 0) @ U
    out = y - (coeff @ U.T) * sig
    d = mad(np.diff(out, axis=1)) / np.sqrt(2.0)
    # Account for both high-frequency noise and excess point-to-point scatter.
    noise = np.maximum(np.fmax(d, 0.65 * mad(out)), med(e))
    sigma = np.sqrt(np.maximum(0, noise**2 - med(e) ** 2) + (e / zp) ** 2)
    sigma[~np.isfinite(out)] = np.nan
    return out, sigma


def scan(t, z):
    # Multi-duration windows with contiguous time coverage. Cap each contribution.
    n, m = z.shape
    cs = np.zeros((n, m + 1), "f4")
    counts = np.zeros((n, m + 1), "i4")
    np.cumsum(np.clip(np.nan_to_num(z), -6, 6), axis=1, out=cs[:, 1:])
    np.cumsum(np.isfinite(z), axis=1, out=counts[:, 1:])
    best = np.zeros(n)
    starts = np.zeros(n, int)
    lengths = np.zeros(n, int)
    for width in [3, 5, 8, 13, 21, 34, 55, 89, 144]:
        if width > m:
            break
        amount = counts[:, width:] - counts[:, :-width]
        value = (cs[:, width:] - cs[:, :-width]) / np.sqrt(
            np.maximum(amount, 1).astype("f4")
        )
        value[amount < max(3, int(0.75 * width))] = -np.inf
        value[:, (t[width - 1 :] - t[: m - width + 1]) > width * 3] = -np.inf
        k = value.argmax(1)
        score = value[np.arange(n), k]
        wins = score > best
        best[wins], starts[wins], lengths[wins] = score[wins], k[wins], width
    return best, starts, lengths


def screen():
    with h5py.File("lmc.h5") as h, h5py.File("screen.partial", "w") as g:
        p = h["phot"]
        n, m = p["flux"].shape
        t = h["epochs/mjd"][:]
        t = (t - t[0]) * 1440
        zp, scatter, good, U = common(h)
        for k, v in {"scale": zp, "scatter": scatter, "good": good, "modes": U}.items():
            g["epochs/" + k] = v
        for k in ["flux", "sigma"]:
            g.create_dataset(
                k,
                (n, m),
                dtype="f4",
                chunks=(256, m),
                compression="lzf",
                shuffle=True,
                fletcher32=True,
            )

        def batch(i):
            s = slice(i, i + 2048)
            f, e = masked(p, s)
            out, err = correct(f, e, zp, good, U)
            nobs = np.isfinite(out).sum(1)
            center = med(out)
            z = (out - center) / err
            score, start, length = scan(t, z)
            stats = np.column_stack(
                [
                    nobs,
                    center,
                    1.4826 * med(abs(out - center)),
                    med(err),
                    score,
                    start,
                    length,
                ]
            )
            return s, out, err, stats

        stats = []
        with ThreadPoolExecutor(max_workers=int(os.getenv("LMC_WORKERS", "1"))) as pool:
            for s, out, err, block in pool.map(batch, range(0, n, 2048)):
                g["flux"][s] = out
                g["sigma"][s] = err
                stats.append(block)
                if s.start % 20480 == 0:
                    print(s.start, np.percentile(block[:, 4], [50, 95, 99, 100]))
        a = np.vstack(stats)
        for key, col in zip(
            ["nobs", "baseline", "mad", "noise", "score", "start", "length"], a.T
        ):
            g["stars/" + key] = col
        g["stars/label"] = h["stars/label"][:]
        eligible = (a[:, 0] >= 50) & (a[:, 1] > 0)
        print(
            "eligible",
            eligible.sum(),
            "window scores",
            [
                (cut, int((eligible & (a[:, 4] >= cut)).sum()))
                for cut in [7, 8, 9, 10, 12, 15, 20]
            ],
        )
    Path("screen.partial").replace("screen.h5")


if __name__ == "__main__":
    warnings.filterwarnings("ignore", message="All-NaN slice encountered")
    screen()
