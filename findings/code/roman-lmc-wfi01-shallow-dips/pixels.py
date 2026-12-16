"""Localize the lost flux using the original DATA+DUMO pixels and a phase-dependent reference."""

import h5py
import numpy as np
import pandas as pd
from scipy.ndimage import map_coordinates
from scipy.optimize import least_squares

from binning import hours, mad, out, root
from refit import profile


def measure(im, valid, xy, box, keep, psf):
    # Work in native pixels with a time-varying subpixel phase.
    yy, xx = np.mgrid[-4:5, -4:5].reshape(2, -1)
    cx, cy = np.rint(xy).astype(int).T
    ix = (np.arange(len(xy))[:, None], cy[:, None] + yy, cx[:, None] + xx)
    f = im[ix].astype(float)
    ok = valid[ix] & np.isfinite(f) & keep[:, None]
    f[~ok] = np.nan
    sky = np.nanmedian(f[:, np.hypot(xx, yy) > 3.5], axis=1)
    f -= sky[:, None]
    dx, dy = (xy - np.rint(xy)).T
    X = np.column_stack(
        [(dx * 2) ** i * (dy * 2) ** (j - i) for j in range(5) for i in range(j + 1)]
        + [(hours - 10) / 10]
    )
    ref = ok & (box[:, None] == 0)
    for _ in range(4):
        gram = np.einsum("ni,nj,nk->kij", X, X, ref, optimize=True)
        inv = np.linalg.inv(gram + np.eye(X.shape[1]) * 1.0e-6)
        coef = (inv @ ((np.where(ref, f, 0).T @ X)[:, :, None]))[:, :, 0]
        diff = X @ coef.T - f
        scatter = mad(np.where(ref, diff, np.nan).T)
        ref &= abs(diff) < 4.5 * np.maximum(0.06, scatter)
    r = np.isfinite(diff) & (box[:, None] > 0.01) & (ref.sum(0) > 100)
    j, k = np.where(r)
    R = diff[r]
    sig = np.maximum(0.07, scatter[k])
    ux = xx[k] - dx[j]
    uy = yy[k] - dy[j]

    def delta(p):
        x, y, amp = p
        P = map_coordinates(
            psf, [(uy - y) * 32 + 128, (ux - x) * 32 + 128], order=1, mode="constant"
        )
        return (R - amp * P * box[j]) / sig

    # Fit position and amplitude. Allow the lost light to be offset from the catalog star.
    fixed = least_squares(
        lambda p: delta([0.0, 0.0, p[0]]), [1.0], loss="huber", f_scale=2.5
    )
    seed = max(0.1, fixed.x[0])
    fit = least_squares(
        delta,
        [0, 0, seed],
        bounds=([-2, -2, 0], [2, 2, np.inf]),
        loss="huber",
        f_scale=2.5,
    )
    loss = 2 * (fixed.cost - fit.cost)
    mat = np.linalg.pinv(fit.jac.T @ fit.jac)
    centered = fixed.x[0] * np.linalg.norm(fixed.jac)
    # Stack robustly in target-centered coordinates for inspection.
    A = np.array(
        [
            map_coordinates(
                a.reshape(9, 9),
                [yy + 4 + y, xx + 4 + x],
                order=1,
                mode="constant",
                cval=np.nan,
            )
            for a, x, y in zip(diff, dx, dy)
        ]
    )
    stack = np.nanmedian(A[keep & (box > 0.7)], 0) - np.nanmedian(
        A[keep & (box == 0)], 0
    )
    return dict(
        px_dx=fit.x[0],
        px_dy=fit.x[1],
        px_offset=np.linalg.norm(fit.x[:2]),
        px_loss_delta=loss,
        px_amp=fixed.x[0],
        px_score=centered,
        px_pos_err=np.sqrt(mat[0, 0] + mat[1, 1]),
    ), stack.reshape(9, 9)[1:-1, 1:-1]


def batch(folder):
    parts = [dict(np.load(x)) for x in sorted((out / folder).glob("b*.npz"))]
    order = np.argsort(np.concatenate([p["indices"] for p in parts]))
    assert np.array_equal(
        np.sort(np.concatenate([p["indices"] for p in parts])), np.arange(579)
    )
    labels = parts[0]["ids"]
    data = {
        k: np.concatenate([p[k] for p in parts])[order]
        for k in ["data", "dumo", "dq", "err", "names"]
    }
    v = pd.read_csv(out / "native_fits.csv")
    lut = np.load(root / "lut.npy").astype(float)
    result = []
    stacks = []
    with h5py.File(root / "lmc.h5") as h, h5py.File(root / "screen.h5") as g:
        idx = h["epochs/index"][:]
        assert np.array_equal(
            h["epochs/name"][:].astype(str), data["names"][idx].astype(str)
        )
        for a in v[v.label.isin(labels) & v.kind.isin(["single", "pair"])].itertuples():
            l = np.flatnonzero(labels == a.label).item()
            xy0 = np.array([h["stars/x"][a.row], h["stars/y"][a.row]])
            u, v = xy0 / 2044 - 1
            xy = (
                xy0
                + np.array([1, u, v, u * u, u * v, v * v]) @ h["epochs/coef"][:]
                - parts[0]["xy"][l]
                + 8
            )
            im = data["data"][idx, l] + data["dumo"][idx, l]
            good = ((data["dq"][idx, l] & np.uint32(0xFFFFEFFF)) == 0) & (
                data["err"][idx, l] > 0
            )
            keep = np.isfinite(g["flux"][a.row])
            box = profile(hours, a.t1, a.duration, a.ingress_frac)
            if np.isfinite(a.t2):
                box += profile(hours, a.t2, a.duration, a.ingress_frac)
            u, v = (xy0 + 0.5) / 1022
            i, j = int(u), int(v)
            u -= i
            v -= j
            p = 5 * j + i
            psf = (
                (1 - u) * (1 - v) * lut[p]
                + u * (1 - v) * lut[p + 1]
                + (1 - u) * v * lut[p + 5]
                + u * v * lut[p + 6]
            )
            rec, stack = measure(im, good, xy, box, keep, psf)
            rec.update(
                label=a.label,
                kind=a.kind,
                px_ratio=rec["px_amp"] / (a.amplitude * a.baseline),
            )
            result.append(rec)
            stacks.append(stack)
    return result, stacks


def main():
    result, stacks = batch("pixels")
    other, img = batch("remaining")
    result.extend(other)
    stacks.extend(img)
    pd.DataFrame(result).to_csv(
        out / "pixel_checks.csv", index=False, float_format="%.7g"
    )
    np.savez(
        out / "difference.npz",
        images=np.array(stacks),
        label=[v["label"] for v in result],
        kind=[v["kind"] for v in result],
    )


if __name__ == "__main__":
    main()
