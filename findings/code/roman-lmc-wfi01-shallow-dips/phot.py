"""Roman WFI01 native-frame ePSF photometry, one atomic checkpoint per exposure."""

import os
import sys
import time
from pathlib import Path

import asdf
import numpy as np

DATA = Path("../roman_lmc_car1661_wfi01_l2")
N = 4088
dy, dx = np.mgrid[-3:4, -3:4].reshape(2, -1).astype("i4")
ref = dict(np.load("ref.npz"))
cat = dict(np.load("stars.npz"))
lut = np.load("lut.npy").reshape(-1)
x0, y0 = cat["x"], cat["y"]


def basis(x, y):
    a, b = x / 2044 - 1, y / 2044 - 1
    return np.column_stack((np.ones_like(a), a, b, a * a, a * b, b * b))


def profile(x, y, ix, iy):
    # Bilinear interpolation between the four 5x5 field nodes and in pixel phase.
    u, v = [np.clip((q + 0.5) / 1022, 0, 3.99999).astype("f4")[:, None] for q in (x, y)]
    i, j = u.astype("i4"), v.astype("i4")
    a, b = [((k - q + 4) * 32)[:, None] for k, q in [(ix, x), (iy, y)]]
    l, m = a.astype("i4"), b.astype("i4")
    t, s = (a - l).astype("f4"), (b - m).astype("f4")
    idx = (5 * j + i) * 257**2 + (m + 32 * dy) * 257 + l + 32 * dx
    p = np.zeros(idx.shape, "f4")
    u -= i
    v -= j
    for h, w in [
        (0, (1 - u) * (1 - v)),
        (1, u * (1 - v)),
        (5, (1 - u) * v),
        (6, u * v),
    ]:
        z = idx + h * 257**2
        p += w * (
            (1 - s) * ((1 - t) * lut[z] + t * lut[z + 1])
            + s * ((1 - t) * lut[z + 257] + t * lut[z + 258])
        )
    return p


def stamps(x, y):
    ix, iy = np.rint(x).astype("i4"), np.rint(y).astype("i4")
    xx, yy = ix[:, None] + dx, iy[:, None] + dy
    pix = np.where((xx >= 0) & (xx < N) & (yy >= 0) & (yy < N), yy * N + xx, N * N)
    return pix, profile(x, y, ix, iy)


def register(w, image, ivar):
    grid = ref["grid"]
    pos = np.array(w.invert(*ref["world"], with_bounding_box=False))
    mat = basis(*grid)
    coef = np.linalg.lstsq(mat, (pos - grid).T, rcond=None)[0]
    approx = np.max(np.abs((pos - grid).T - mat @ coef))
    assert approx < 0.12, approx
    k = ref["align"]
    # Severe motion can cause jump flags across nearly all bright cores.
    xa, ya = np.rint(np.array([x0[k], y0[k]]) + (basis(x0[k], y0[k]) @ coef).T).astype(
        int
    )
    if (ivar[(ya * N + xa).clip(0, N * N)] > 0).sum() < 600:
        k = np.flatnonzero(
            (cat["nn_distance"] > 5)
            & (cat["catalog_psf_flux"] > 9000)
            & (cat["catalog_psf_flux"] < 50000)
            & ~cat["centroid_fallback"]
            & (cat["psf_flags"] == 0)
        )[::2]
        print("using fainter alignment sources", len(k))
    B = basis(x0[k], y0[k])
    # Fit translation and smooth residual distortion from isolated catalog stars.
    for it in range(5):
        x, y = np.array([x0[k], y0[k]]) + (B @ coef).T
        pix, p = stamps(x, y)
        f = image[pix]
        weight = ivar[pix]
        if it < 2:
            light = np.maximum(f - np.median(f, axis=1, keepdims=True), 0) * (
                weight > 0
            )
            shift = (light @ np.array([dx, dy]).T) / np.maximum(
                light.sum(1, keepdims=True), 1
            )
            shift -= np.stack([x - np.rint(x), y - np.rint(y)], 1)
        else:
            ix, iy = np.rint(x).astype("i4"), np.rint(y).astype("i4")
            deriv = [
                (profile(x + da, y + db, ix, iy) - profile(x - da, y - db, ix, iy))
                / 0.04
                for da, db in [(0.02, 0), (0, 0.02)]
            ]
            H = np.stack([p, np.ones_like(p), *deriv], 2).astype(float)
            A = (H * weight[:, :, None]).transpose(0, 2, 1)
            c = np.linalg.solve(A @ H + np.eye(4) * 1e-9, A @ f[:, :, None])[:, :, 0]
            shift = c[:, 2:] / np.maximum(c[:, 0:1], 1)
        ok = (weight[:, 24] > 0) & ((weight > 0).sum(1) > 40)
        for _ in range(3):
            fit = np.linalg.lstsq(B[ok], shift[ok], rcond=None)[0]
            res = np.linalg.norm(shift - B @ fit, axis=1)
            ok &= res < max(0.035, 3 * np.median(res[ok]))
        assert ok.sum() > 100, (it, ok.sum())
        coef += fit
    scatter = np.median(res[ok])
    print("align", coef[0], approx, scatter, ok.sum())
    assert scatter < 0.12
    return coef, scatter


def solve(f, w, p):
    sumw = np.maximum(w.sum(1), 1e-12)
    mp = (w * p).sum(1) / sumw
    mf = (w * f).sum(1) / sumw
    q = p - mp[:, None]
    info = (w * q * q).sum(1)
    flux = (w * q * f).sum(1) / np.maximum(info, 1e-12)
    return flux, mf - mp * flux, info


def measure(image, ivar, dq, x, y):
    pix, p = stamps(x, y)
    f, w = image[pix], ivar[pix]
    flags = dq[pix[:, 24]]
    valid = w > 0
    n = valid.sum(1)
    coverage = (p * p * valid).sum(1) / (p * p).sum(1)
    ok = (
        (coverage > 0.0001)
        & (n >= 13)
        & (x >= -0.5)
        & (x < N - 0.5)
        & (y >= -0.5)
        & (y < N - 0.5)
    )
    flux, sky, info = solve(f, w, p)
    # Two Jacobi iterations, subtract nearby sources and downweight residual outliers.
    for it in range(2):
        model = p * np.where(ok, np.maximum(flux, 0), 0)[:, None]
        scene = np.bincount(
            pix.ravel(), weights=model.ravel(), minlength=N * N + 1
        ).astype("f4")
        scene[-1] = 0
        clean = f - scene[pix] + model
        flux, sky, info = solve(clean, w, p)
        residual = clean - p * flux[:, None] - sky[:, None]
        limit = 36 * (1 / np.maximum(w, 1e-10) + (0.025 * p * flux[:, None]) ** 2)
        wt = w * np.minimum(1, limit / np.maximum(residual**2, 1e-10))
        flux, sky, info = solve(clean, wt, p)
    residual = clean - p * flux[:, None] - sky[:, None]
    chi2 = (w * residual**2).sum(1) / np.maximum(n - 2, 1)
    core = residual[:, 24] * np.sqrt(w[:, 24])
    ok &= info > 1e-9
    print(
        "measured",
        ok.sum(),
        np.percentile(flux[ok], [10, 50, 95]),
        np.percentile(chi2[ok], [10, 50, 90]),
    )
    # For stars with saturated inner stamps, try the outer 17x17 wings.
    wing = (~ok) & (x >= -0.5) & (x < N - 0.5) & (y >= -0.5) & (y < N - 0.5)
    if wing.any():
        from astropy.io import fits
        from scipy.ndimage import map_coordinates

        psfs = fits.getdata("STDPSF_RST_B146_WFI01_5x5_101x101.fits")
        xx, yy = x[wing, None], y[wing, None]
        by, bx = np.mgrid[-8:9, -8:9].reshape(2, -1)
        X, Y = np.rint(xx).astype(int) + bx, np.rint(yy).astype(int) + by
        z = np.where((X >= 0) & (X < N) & (Y >= 0) & (Y < N), Y * N + X, N * N)
        wt = ivar[z]
        sig = image[z] - scene[z]
        # The previously excluded stars contributed no model to scene.
        grid = np.array([50 + 4 * (Y - yy), 50 + 4 * (X - xx)])
        node = np.rint(xx[:, 0] / 1022) + 5 * np.rint(yy[:, 0] / 1022)
        prof = np.empty_like(sig)
        for k, ps in enumerate(psfs):
            group = node == k
            if group.any():
                prof[group] = map_coordinates(ps, grid[:, group], order=3)
        for _ in range(3):
            amp, bg, inf = solve(sig, wt, prof)
            res = sig - bg[:, None] - prof * amp[:, None]
            wt = ivar[z] * np.minimum(
                1,
                36
                * (1 / np.maximum(ivar[z], 1e-10) + (0.04 * prof * amp[:, None]) ** 2)
                / np.maximum(res**2, 1e-10),
            )
        flux[wing], sky[wing], info[wing] = amp, bg, inf
        count = (wt > 0).sum(1)
        chi2[wing] = (res**2 * ivar[z]).sum(1) / np.maximum(count - 2, 1)
        ok[wing] = (inf > 1e-12) & (count >= 40)
    return {
        "wing": wing,
        "flux": np.where(ok, flux, np.nan),
        "err": np.where(ok, 1 / np.sqrt(np.maximum(info, 1e-12)), np.nan),
        "sky": sky,
        "chi2": chi2.astype("f4"),
        "core": core,
        "coverage": coverage,
        "dq": flags,
        "nvalid": n.astype("u1"),
    }


def run(idx):
    out = Path(f"series/{idx:04}.npz")
    if out.exists():
        return
    start = time.monotonic()
    name = str(ref["names"][idx])
    print(idx, name)
    with asdf.open(DATA / name, ignore_unrecognized_tag=True) as f:
        r = f["roman"]
        meta = r["meta"]
        assert (
            meta["instrument"]["detector"] == "WFI01"
            and meta["instrument"]["optical_element"] == "F146"
        )
        e = meta["exposure"]
        mjd = (e["start_time"].utc.mjd + e["end_time"].utc.mjd) / 2
        assert r["data"].shape == r["dumo"].shape == (N, N)
        image = np.append(
            np.asarray(r["data"], dtype="f4") + np.asarray(r["dumo"], dtype="f4"),
            np.float32(0),
        )
        err = np.append(np.asarray(r["err"], dtype="f4"), np.float32(0))
        dq = np.append(np.asarray(r["dq"], dtype="u4"), np.uint32(1))
        good = (
            np.isfinite(image)
            & np.isfinite(err)
            & (err > 0)
            & ((dq & np.uint32(0xFFFFEFFF)) == 0)
        )
        image[~good] = 0
        ivar = np.where(good, 1 / np.maximum(err, 0.03) ** 2, 0)
        coef, scatter = register(meta["wcs"], image, ivar)
        x, y = np.array([x0, y0]) + (basis(x0, y0) @ coef).T
        results = measure(image, ivar, dq, x, y)
        temp = out.with_suffix(f".{os.getpid()}.npz")
        np.savez(
            temp,
            **results,
            coef=coef,
            scatter=scatter,
            mjd=mjd,
            duration=e["effective_exposure_time"],
            jitter=meta["guide_star"]["jitter_major"],
            name=name,
        )
        temp.replace(out)
    print("seconds", time.monotonic() - start)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for idx in sys.argv[1:]:
            run(int(idx))
    else:
        import traceback

        errors = []
        for i in range(
            int(os.environ["SLURM_ARRAY_TASK_ID"]),
            len(ref["names"]),
            int(os.environ["SLURM_ARRAY_TASK_COUNT"]),
        ):
            try:
                run(i)
            except Exception:  # noqa: BLE001 - isolate failures, then fail the array task
                traceback.print_exc()
                errors.append(i)
        if errors:
            raise RuntimeError(errors)
