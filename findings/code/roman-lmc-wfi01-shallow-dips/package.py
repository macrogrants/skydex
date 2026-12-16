"""Save supplementary measurements and a searchable index for all catalog rows."""

import csv
import sys
from pathlib import Path

import h5py
import numpy as np


def pack(folder):
    with h5py.File("lmc.h5") as h, h5py.File("screen.h5") as g:
        s = h["stars"]
        order = h["epochs/index"][:]
        with np.load(folder / "0000.npz") as a:
            rows = a["extra_rows"]
        extra = {}
        for j, idx in enumerate(order):
            with np.load(folder / f"{idx:04}.npz") as a:
                assert np.array_equal(rows, a["extra_rows"])
                for name in a.files:
                    if not name.startswith("extra_"):
                        continue
                    key = name[6:]
                    v = a[name]
                    if key == "rows":
                        continue
                    if not j:
                        extra[key] = np.empty((len(rows), len(order)), v.dtype)
                    extra[key][:, j] = v
        with h5py.File("supplement.h5", "w") as out:
            out["row"] = rows
            out["label"] = s["label"][:][rows]
            out["mjd"] = h["epochs/mjd"][:]
            for k, v in extra.items():
                out.create_dataset(
                    k, data=v, compression="lzf", fletcher32=True, shuffle=True
                )
        n = s["n_finite"][:]
        ne = np.zeros(len(n), int)
        ne[rows] = np.isfinite(extra["flux"]).sum(1)
        tied = (n == 0) & (ne == 0)
        print(
            "supplement",
            len(rows),
            "recovered",
            np.sum((n == 0) & (ne > 0)),
            "none",
            tied.sum(),
        )
        print("unmeasured labels", s["label"][:][tied])
        use = (g["stars/nobs"][:] >= 50) & (g["stars/baseline"][:] > 0)
        cols = {"row": np.arange(len(n))}
        for k in [
            "label",
            "ra",
            "dec",
            "x",
            "y",
            "nn_distance",
            "nn_label",
            "centroid_fallback",
            "position_revised",
            "is_extended",
            "psf_flags",
            "n_finite",
        ]:
            cols[k] = s[k][:]
        cols["n_supplement"] = ne
        for k in ["nobs", "baseline", "mad", "noise", "score"]:
            cols[k] = g["stars/" + k][:]
        cols["eligible"] = use
        with open("sources.csv", "w") as stream:
            w = csv.writer(stream)
            w.writerow(cols.keys())
            w.writerows(zip(*cols.values()))


if __name__ == "__main__":
    pack(Path(sys.argv[1] if len(sys.argv) > 1 else "refits"))
