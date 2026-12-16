"""Bin the Roman time series without filling gaps or using event templates."""

import warnings
from pathlib import Path

import h5py
import numpy as np

warnings.filterwarnings("ignore", message="All-NaN slice encountered")
out = Path(__file__).resolve().parent
root = out
with h5py.File(root / "lmc.h5") as h:
    mjd = h["epochs/mjd"][:]
hours = (mjd - mjd[0]) * 24
step = (hours[-1] + np.median(np.diff(hours))) / 42
edge0 = -np.median(np.diff(hours)) / 2
centers = edge0 + np.arange(1, 84) * step / 2
masks = np.abs(centers[:, None] - hours) < step / 2
assert (masks[::2].sum(0) == 1).all()


def mad(x):
    return 1.4826 * np.nanmedian(
        np.abs(x - np.nanmedian(x, axis=-1, keepdims=True)), axis=-1
    )


def binflux(y, shift=True):
    # Offset windows (odd indices) share half of the primary time bins.
    noise = mad(np.diff(y, axis=1)) / np.sqrt(2.0)
    shape = (len(y), len(centers) if shift else 42)
    result = [np.full(shape, np.nan, dtype=np.float32) for _ in range(3)]
    counts = np.zeros(shape, "u1")
    for j, m in enumerate(masks if shift else masks[::2]):
        f = y[:, m]
        center = np.nanmedian(f, 1)
        dev = abs(f - center[:, None])
        width = np.fmax(1.4826 * np.nanmedian(dev, axis=1), noise)
        use = dev <= 4 * width[:, None]
        n = use.sum(1)
        counts[:, j] = n
        ok = n >= 5
        mean = np.where(use, f, 0).sum(1, dtype="f8") / np.maximum(n, 1)
        rms = np.sqrt(
            np.where(use, (f - mean[:, None]) ** 2, 0).sum(1) / np.maximum(n - 1, 1)
        )
        result[0][ok, j] = mean[ok]
        result[1][ok, j] = (np.fmax(rms, noise) / np.sqrt(np.maximum(n, 1)))[ok]
        result[2][ok, j] = ((use @ hours[m]) / np.maximum(n, 1))[ok]
    return *result, counts


def run():
    with (
        h5py.File(root / "screen.h5") as g,
        h5py.File(root / "lmc.h5") as h,
        h5py.File(root / "supplement.h5") as a,
        h5py.File(out / "binned.tmp", "w") as z,
    ):
        z.attrs.update(
            start_mjd_utc=mjd[0],
            bin_minutes=60 * step,
            units="DN/s",
            time="hours since start_mjd_utc",
            minimum_kept=5,
        )
        z["label"] = h["stars/label"][:]
        z["center_hours"] = centers[::2]
        z["offset/center_hours"] = centers[1::2]
        for kind, f in [
            ("clean", g["flux"]),
            ("raw", h["phot/flux"]),
            ("supplement", a["flux"]),
        ]:
            if kind == "supplement":
                z["supplement/label"] = a["label"][:]
                z["supplement/row"] = a["row"][:]
            for i in range(0, len(f), 4096):
                block = slice(i, i + 4096)
                data = binflux(f[block], kind == "clean")
                for key, arr in zip(["flux", "error", "hours", "n"], data):
                    for group, val in (
                        [("clean", arr[:, ::2]), ("offset", arr[:, 1::2])]
                        if kind == "clean"
                        else [(kind, arr)]
                    ):
                        path = group + "/" + key
                        if i == 0:
                            z.create_dataset(
                                path,
                                (len(f), val.shape[1]),
                                dtype=val.dtype,
                                compression="lzf",
                                shuffle=True,
                                fletcher32=True,
                                chunks=(512, val.shape[1]),
                            )
                        z[path][block] = val
                if i % 20480 == 0:
                    print(kind, i, flush=True)
    (out / "binned.tmp").replace(out / "roman_f146_30min.h5")


if __name__ == "__main__":
    print(step * 60, masks.sum(1), flush=True)
    run()
