"""Validate bin membership and independent odd/even exposure depth projections."""

import h5py
import numpy as np
import pandas as pd

from binning import binflux, hours, masks, mjd, out, root
from refit import profile


def verify():
    shortlist = pd.read_csv(out / "shortlist.csv")
    catalog = pd.read_csv(out / "box_search.csv")
    records = []
    with (
        h5py.File(root / "lmc.h5") as h,
        h5py.File(root / "screen.h5") as g,
        h5py.File(out / "roman_f146_30min.h5") as b,
        h5py.File(root / "supplement.h5") as a,
    ):
        assert np.array_equal(catalog.label.to_numpy(), b["label"][:])
        assert np.array_equal(b["label"][:], h["stars/label"][:])
        assert np.array_equal(b["supplement/label"][:], a["label"][:])
        assert np.array_equal(b["supplement/row"][:], a["row"][:])
        assert (masks[::2].sum(0) == 1).all()
        for name, data in [
            ("raw", h["phot/flux"]),
            ("clean", g["flux"]),
            ("offset", g["flux"]),
            ("supplement", a["flux"]),
        ]:
            x = b[name]
            counts = x["n"][:]
            valid = counts >= 5
            assert np.array_equal(valid, np.isfinite(x["flux"][:]))
            assert np.all(np.isfinite(x["error"][:][valid]))
            assert (
                np.abs(
                    x["hours"][:]
                    - x["hours"].file[
                        "offset/center_hours" if name == "offset" else "center_hours"
                    ][:]
                )[valid]
                < 0.254
            ).all()
            assert (
                counts <= masks[1::2].sum(1)
                if name == "offset"
                else counts <= masks[::2].sum(1)
            ).all()
            sub = np.arange(0, len(data), max(1, len(data) // 40))
            select = slice(1, None, 2) if name == "offset" else slice(None, None, 2)
            fn = binflux(data[sub], True)
            for k, v in zip(["flux", "error", "hours", "n"], fn):
                np.testing.assert_allclose(
                    x[k][sub], v[:, select], equal_nan=True, rtol=1.0e-6
                )
            print(name, len(valid), valid.sum(), valid.any(1).sum(), valid.all(1).sum())
        for v in shortlist.itertuples():
            k = v.row
            assert b["label"][k] == v.label
            curve = g["flux"][k] / v.baseline - 1
            box = profile(hours, v.t1, v.duration, v.ingress_frac)
            if np.isfinite(v.t2):
                box += profile(hours, v.t2, v.duration, v.ingress_frac)
            row = {"label": v.label, "kind": v.kind}
            for parity in (0, 1):
                ok = np.isfinite(curve) & (np.arange(len(mjd)) % 2 == parity)
                X = np.column_stack([np.ones(ok.sum()), hours[ok] - 10, -box[ok]])
                y = curve[ok]
                p = np.linalg.lstsq(X, y, rcond=None)[0]
                for _ in range(5):
                    weight = np.minimum(
                        1, 2.5 * v.noise / np.maximum(abs(y - X @ p), 1.0e-10)
                    )
                    p = np.linalg.lstsq(X * weight[:, None], y * weight, rcond=None)[0]
                row[["even", "odd"][parity]] = p[2] / (1 + p[0])
            records.append(row)
    result = pd.DataFrame(records)
    result.to_csv(out / "split_check.csv", index=False)
    print(result.round(4).to_string(index=False))


if __name__ == "__main__":
    verify()
