from pathlib import Path
import numpy as np, pandas as pd
from search import visits, arr
import sys


def make(raw):
    sid = "4487324209581137152"
    u = pd.concat(
        [visits(raw, sid, k).assign(test=k == "test") for k in ["train", "test"]],
        ignore_index=True,
    )
    a = (
        pd.read_csv(raw, dtype={"transit_id": str, "source_id": str})
        .set_index("transit_id")
        .loc[u.transit_id]
    )
    print("Input transits, retained", len(pd.read_csv(raw)), len(u))
    y, e, angle, t, ag = [
        np.stack(list(a[k].map(arr)))
        for k in [
            "centroid_pos_al",
            "centroid_pos_error_al",
            "scan_pos_angle",
            "obs_time_tcb",
            "used_by_agis_al",
        ]
    ]
    valid = np.isfinite(y + e + angle + t) & (e > 0) & (e < 5) & (np.arange(10) > 0)
    keep = valid & ((ag == 1) | (((ag == 1) & valid).sum(1) < 3)[:, None])
    keep &= (
        abs(y - np.nanmedian(np.where(keep, y, np.nan), axis=1)[:, None]) < 5 * e + 0.4
    )
    wt = np.where(keep, e**-2, 0)
    assert np.allclose((wt * np.nan_to_num(y)).sum(1) / wt.sum(1), u.y)
    for i, label in enumerate(["even", "odd"]):
        mask = np.arange(10) % 2 == i
        q = wt[:, mask]
        assert ((q > 0).sum(1) >= 3).all()
        u[label] = (np.nan_to_num(y[:, mask]) * q).sum(axis=1) / q.sum(axis=1)
        u[label + "Var"] = 1 / q.sum(axis=1)
    return u


if __name__ == "__main__":
    u = make(sys.argv[1])
    ref = pd.read_csv(
        Path(__file__).with_name("transits.csv"), dtype={"transit_id": str}
    )
    pd.testing.assert_frame_equal(u, ref, rtol=1e-10, atol=1e-9)
    print("Both detector means and combined observations reproduced")
