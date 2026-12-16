"""Validate and transpose frame checkpoints into source-major time series."""

import sys
from pathlib import Path

import h5py
import numpy as np


def assemble(folder, dest, refits):
    cat = dict(np.load("revised.npz"))
    rows = np.load("region.npz")["rows"]
    names = np.load("ref.npz")["names"]
    n = len(cat["label"])
    assert len(set(cat["label"])) == n
    matrices = {}
    meta = {}
    for j, name in enumerate(names):
        with np.load(folder / f"{j:04}.npz") as f:
            assert name == str(f["name"])
            for k, z in f.items():
                if z.shape == (n,):
                    if j == 0:
                        matrices[k] = np.empty((len(names), n), z.dtype)
                    matrices[k][j] = z
                else:
                    meta.setdefault(k, []).append(z)
        with np.load(refits / f"{j:04}.npz") as patch:
            for k, array in matrices.items():
                array[j, rows] = patch[k]
    order = np.argsort(meta["mjd"])
    t = np.array(meta["mjd"])[order]
    assert np.all(np.diff(t) > 0)
    print("times", t[[0, -1]], np.percentile(np.diff(t) * 86400, [0, 50, 95, 100]))
    print("registration", np.percentile(meta["scatter"], [0, 50, 95, 100]))
    finite = np.isfinite(matrices["flux"])
    assert np.array_equal(finite, np.isfinite(matrices["err"]))
    assert (matrices["err"][finite] > 0).all()
    print(
        "measurements",
        finite.sum(),
        np.percentile(finite.sum(0), [0, 1, 10, 50, 100]),
        np.sum(~finite.any(0)),
    )
    tmp = dest.with_suffix(".partial")
    with h5py.File(tmp, "w") as h:
        h.attrs.update(
            detector="WFI01",
            band="F146",
            image="DATA + DUMO",
            units="DN/s, Anderson ePSF normalization",
            time="UTC MJD midpoint of exposure start and end",
            catalog=str(names[0]).replace("cal.asdf", "cat.parquet"),
            axes="source, epoch",
            psf="STDPSF_RST_B146_WFI01_5x5_101x101.fits",
        )
        for k, v in cat.items():
            h["stars/" + k] = v
        for k, v in meta.items():
            arr = np.array(v)[order]
            h["epochs/" + k] = arr.astype("S") if k == "name" else arr
        h["epochs/index"] = order
        for k, arr in matrices.items():
            d = h.create_dataset(
                "phot/" + k,
                (n, len(names)),
                dtype=arr.dtype,
                chunks=(256, len(names)),
                compression="lzf",
                shuffle=True,
                fletcher32=True,
            )
            for i in range(0, n, 4096):
                d[i : i + 4096] = arr[order, i : i + 4096].T
        h["stars/n_finite"] = finite.sum(0).astype("u2")
    with h5py.File(tmp) as h:
        for k, arr in matrices.items():
            for i in [0, n // 2, n - 1]:
                np.testing.assert_equal(h["phot/" + k][i], arr[order, i])
    tmp.replace(dest)


if __name__ == "__main__":
    assemble(
        Path(sys.argv[1] if len(sys.argv) > 1 else "series"),
        Path("lmc.h5"),
        Path(sys.argv[2] if len(sys.argv) > 2 else "refits"),
    )
