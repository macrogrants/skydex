"""Optional raw check. Supply target and control EpochImageGoldenSample Parquet paths."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.signal import find_peaks

HERE = Path(__file__).resolve().parent
AXIS = -9.635689   # catalog RVS axis in degrees, applied to both stars
COLUMNS = ["source_id", "transit_id", "g_class", "ccd_row", "scan_pos_angle",
           "sample_size_al", "gates", "af19_samples"]


def measure(path, sid):
    data = pd.read_parquet(path, columns=COLUMNS, filters=[("source_id", "==", sid)])
    rows, frames = [], {}
    for r in data.sort_values("transit_id").itertuples():
        t = (r.transit_id >> 17) * .0002048 / 86400 + 1396.8438
        if t <= 1700 or r.g_class >= 2:
            continue
        for j, samples in enumerate(r.af19_samples, 1):
            if j == 1 or samples is None or len(samples) != 216:
                continue
            angle = r.scan_pos_angle[j]
            if not (np.isfinite(angle) and np.isfinite(samples).all() and 0 <= r.gates[j] <= 12):
                continue
            im = samples.astype(float).reshape(18, 12)
            y = im.sum(axis=1)
            background = np.median(y[[0, 1, -2, -1]])
            y -= background
            if y.sum() < 1e4 or not 4 <= y.argmax() <= 13:
                continue
            y /= y.sum()
            if j == 5:
                frames[r.transit_id] = im - background / 12
            c = np.cos(np.deg2rad(angle - AXIS))
            oriented = y if c >= 0 else y[::-1]
            peaks = find_peaks(oriented, prominence=.02 * y.max(), distance=2)[0]
            split = any(3 <= k <= 14 and oriented[k] > .18 * y.max()
                        and k != oriented.argmax() for k in peaks)
            h = np.fft.rfft(y)[1:5]
            phase = np.angle(h[1:] * h[0].conj() ** np.arange(2, 5))
            rows.append([r.transit_id, j, t, r.ccd_row, (r.transit_id >> 15) & 3,
                         angle, r.sample_size_al[j], abs(c), float(split), *abs(h), *phase])
    cols = "transit_id strip t row fov angle pitch proj mult h1 h2 h3 h4 p2 p3 p4".split()
    d = pd.DataFrame(rows, columns=cols)
    d["visit"] = (d.t.diff() * 86400 > 300).cumsum()
    return d[d.groupby("visit").t.transform("size") >= 3], frames


def check(label, path, sid, out):
    d, frames = measure(path, sid)
    peaks = pd.read_csv(HERE / "peaks.csv")
    visits = d.groupby("visit")
    a = visits[["t", "proj"]].median()
    a["mult"] = visits.mult.mean()
    np.testing.assert_allclose(a, peaks.loc[peaks["sample"] == label, a.columns], atol=1e-7)
    print(label, len(d), "windows,", len(a), "visit peak fractions verified")
    if label != "target":
        return
    response = pd.read_csv(HERE / "response.csv")
    assert len(response) == len(d)
    d = d.merge(response, on=["transit_id", "strip"], validate="one_to_one")
    assert len(d) == len(response)
    for k in range(1, 5):
        d[f"h{k}"] /= d[f"scale{k}"]
        if k > 1:
            d[f"p{k}"] -= d[f"offset{k}"]
    cols = "t row fov angle pitch h1 h2 h3 h4 p2 p3 p4".split()
    by_id = d.groupby("transit_id")
    table = by_id[cols].median()
    table["n_ccd"] = by_id.size()
    expected = pd.read_csv(HERE / "visits.csv", index_col="transit_id")
    np.testing.assert_array_equal(table.index, expected.index)
    np.testing.assert_allclose(table, expected[table.columns], rtol=2e-7, atol=1e-8)
    print("Calibrated target profiles verified")
    if out is not None:
        import matplotlib.pyplot as plt

        out.mkdir(exist_ok=True, parents=True)
        projection = by_id.proj.median()
        for name, tid in [("along", projection.idxmax()), ("across", projection.idxmin())]:
            # Central six across-scan samples span the same angle as 18 along scan.
            # Nearest native bin at each display coordinate, detector axes retained.
            frame = frames[tid][:, 3:9].T
            p = (np.arange(512) + .5) / 512
            values = frame[np.ix_((6*p).astype(int), (18*p).astype(int))]
            plt.imsave(out / (name + ".png"), values, cmap="inferno",
                       vmin=0, vmax=frame.max(), origin="lower")
            print(name, tid, float(expected.loc[tid, "angle"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target")
    parser.add_argument("control")
    parser.add_argument("--plots", type=Path)
    args = parser.parse_args()
    check("target", args.target, 5295355102973449984, args.plots)
    check("control", args.control, 5294336714686915072, None)
