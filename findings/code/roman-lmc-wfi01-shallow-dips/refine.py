"""Use finite on-detector PSF positions, recompute nearby blends and stripe fits."""

import os
import sys
from pathlib import Path

import asdf
import numpy as np

import phot
from phot import DATA, N, basis, ref


def prepare():
    import pyarrow.parquet as pq
    from scipy.spatial import cKDTree

    table = pq.read_table(str(ref["names"][0]).replace("cal.asdf", "cat.parquet"))
    cat = dict(np.load("stars.npz"))
    old = np.array([cat["x"], cat["y"]]).T
    xy = np.array([table[k].to_numpy() for k in ("x_psf", "y_psf")], float).T
    use = (~np.isfinite(xy).all(1)) | (xy < -0.5).any(1) | (xy >= N - 0.5).any(1)
    xy[use] = old[use]
    changed = (old != xy).any(1)
    tree = cKDTree(xy)
    dist, inds = tree.query(xy, k=2)
    d = cKDTree(np.vstack([xy[changed], old[changed]])).query(xy, p=np.inf)[0]
    rows = np.flatnonzero(d <= 7)
    with asdf.open(DATA / str(ref["names"][0]), ignore_unrecognized_tag=True) as f:
        ra, dec = f["roman"]["meta"]["wcs"](*xy.T, with_bounding_box=False)
    cat.update(
        x=xy[:, 0],
        y=xy[:, 1],
        ra=ra,
        dec=dec,
        nn_distance=dist[:, 1],
        nn_label=cat["label"][inds[:, 1]],
        centroid_fallback=use,
        position_revised=changed,
    )
    np.savez("revised.npz", **cat)
    np.savez("region.npz", rows=rows)
    print(
        "positions",
        changed.sum(),
        "fallback",
        use.sum(),
        "neighbors included",
        len(rows),
    )


def process(j):
    out = Path(f"refits/{j:04}.npz")
    if out.exists():
        return
    with np.load(f"series/{j:04}.npz") as a:
        trans = a["coef"]
        assert str(a["name"]) == ref["names"][j]
    x, y = np.array([phot.x0, phot.y0]) + (B @ trans).T
    with asdf.open(DATA / str(ref["names"][j]), ignore_unrecognized_tag=True) as f:
        r = f["roman"]
        im = np.append(
            np.asarray(r["data"], dtype="f4") + np.asarray(r["dumo"], dtype="f4"),
            np.float32(0),
        )
        err = np.append(np.asarray(r["err"], dtype="f4"), np.float32(0))
        dq = np.append(np.asarray(r["dq"], dtype="u4"), np.uint32(1))
        # Refit all sources so the local Jacobi subtraction has full support.
        extra = supplement.fit(x[supplement.zone], y[supplement.zone], im, err, dq)
        good = (
            np.isfinite(im)
            & np.isfinite(err)
            & (err > 0)
            & ((dq & np.uint32(0xFFFFEFFF)) == 0)
        )
        im[~good] = 0
        ivar = np.where(good, 1 / np.maximum(err, 0.03) ** 2, 0)
        result = phot.measure(im, ivar, dq, x, y)
        tmp = out.with_suffix(".tmp.npz")
        np.savez(
            tmp,
            **{k: v[rows] for k, v in result.items()},
            **{"extra_" + k: v for k, v in extra.items()},
        )
        tmp.replace(out)
        print("done", j)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "prepare":
        prepare()
    else:
        phot.cat = dict(np.load("revised.npz"))
        phot.x0, phot.y0 = phot.cat["x"], phot.cat["y"]
        import stripe as supplement

        rows = np.load("region.npz")["rows"]
        B = basis(phot.x0, phot.y0)
        if len(sys.argv) > 1:
            for arg in sys.argv[1:]:
                process(int(arg))
        else:
            for j in range(
                int(os.environ["SLURM_ARRAY_TASK_ID"]),
                len(ref["names"]),
                int(os.environ["SLURM_ARRAY_TASK_COUNT"]),
            ):
                process(j)
