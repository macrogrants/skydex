"""Optional rebuild from original TESS cutouts. Writes files to the current directory."""
import csv
import io
import sys
import zipfile
from pathlib import Path
from urllib.request import urlopen

import numpy as np
from astropy.io import fits
from replay import DEEP, SHALLOW, TRIGGER, PERIOD, EPOCH, X, Y, REMOVE


def read(s):
    url = ("https://mast.stsci.edu/tesscut/api/v0.1/astrocut?"
           f"ra=23.69185&dec=-1.04305&y=5&x=5&units=px&sector={s}")
    if len(sys.argv) == 2:
        data = (Path(sys.argv[1])/f"s{s}.zip").read_bytes()
    else:
        with urlopen(url, timeout=120) as resp:
            data = resp.read()
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        file = next(name for name in z.namelist() if name.endswith(".fits"))
        with fits.open(io.BytesIO(z.read(file))) as h:
            d = h[1].data
            t = d["TIME"].astype(float)
            f = d["FLUX"].astype(float).reshape(-1, 25)
            ok = (d["QUALITY"] == 0) & np.isfinite(t) & np.isfinite(f).all(axis=1)
            if s == 97:
                q = abs(t-TRIGGER-21*PERIOD) < .025
                print("S97 k=21, clean / all", sum(ok & q), sum(q))
            return t[ok], f[ok]


def images(t, f, center):
    sl = slice(*np.searchsorted(t, [center-.30, center+.30]))
    x, y = t[sl]-center, f[sl]
    core, ref = abs(x) < .025, abs(x) > .10
    if core.sum() < 2 or (x < -.10).sum() < 3 or (x > .10).sum() < 3:
        return None
    a = np.c_[np.ones(len(x)), x]
    scene = a[core].mean(0) @ np.linalg.lstsq(a[ref], y[ref], rcond=None)[0]
    return core.sum(), ref.sum(), scene, scene-y[core].mean(0)


def profiles(t, f, center):
    """Display only. No shift or phase fit to individual windows."""
    use = abs(t-center) < .30
    x, y = (t[use]-center)*24, f[use] @ REMOVE
    a = np.c_[np.ones(len(x)), x]
    ref = abs(x) > 2.4
    base = a @ np.linalg.lstsq(a[ref], y[ref], rcond=None)[0]
    return x, 100*(1 - (base*y).sum(1)/(base*base).sum(1))


def main():
    data = {s:read(s) for s, _ in SHALLOW}
    data[30] = read(30)
    with open("coverage.csv", "w", newline="") as stream:
        w = csv.writer(stream, lineterminator="\n")
        w.writerow(["divisor", "sector", "k", "btjd", "core_n", "left_n",
                    "right_n", "box_ratio", "center_ratio"])
        border = np.maximum(abs(X-2), abs(Y-2)) == 2
        for s, (t, f) in sorted(data.items()):
            y = f - np.median(f[:, border], axis=1)[:, None]
            curves = (y[:, ~border].sum(1), y[:, 12])
            for n in range(1, 11):
                for k in range(-54*n, 34*n):
                    if n > 1 and k % n == 0:
                        continue
                    pred = EPOCH + k*PERIOD/n
                    if not t[0] <= pred <= t[-1]:
                        continue
                    x = t - pred
                    core = abs(x) < .5/24
                    ref = (abs(x) > .09) & (abs(x) < .28)
                    values = [f"{np.median(v[core])/np.median(v[ref]):.7f}"
                              if core.any() and ref.any() else "nan" for v in curves]
                    w.writerow([n, s, k, f"{pred:.7f}", core.sum(),
                                sum(ref & (x < 0)), sum(ref & (x > 0)), *values])
    with open("deep.csv", "w", newline="") as stream:
        w = csv.writer(stream, lineterminator="\n")
        w.writerow(["sector", "cycle", "btjd", "cadence_h", "box_e_s", "center_e_s"])
        border = np.maximum(abs(X-2), abs(Y-2)) == 2
        for s, k, seed in DEEP:
            t, f = data[s]
            cad = np.median(np.diff(t))*24
            good = abs(t-seed) < 9/24
            y = f[good] - np.median(f[good][:, border], axis=1)[:, None]
            for time, row in zip(t[good], y):
                w.writerow([s, k, f"{time:.11f}", f"{cad:.11f}",
                            f"{row[~border].sum():.8f}", f"{row[12]:.8f}"])
    # Keep each shift only if all six windows have adequate coverage and stable scenes.
    anchors = [images(*data[s], TRIGGER+k*PERIOD) for s, k in SHALLOW]
    with open("shallow.csv", "w", newline="") as stream:
        w = csv.writer(stream, lineterminator="\n")
        w.writerow(["sector", "cycle", "shift_steps", "core_n", "ref_n"] +
                   [f"{label}{i}" for label in ["scene", "loss"] for i in range(25)])
        for j in [0] + [v for v in range(-200, 201) if abs(v) >= 10]:
            rows = []
            for (s, k), (nc, nr, b, _) in zip(SHALLOW, anchors):
                result = images(*data[s], TRIGGER+k*PERIOD+.05*j)
                if result is None:
                    break
                n, m, scene, loss = result
                ratio = np.linalg.norm(scene @ REMOVE)/np.linalg.norm(b @ REMOVE)
                if n < .8*nc or m < .8*nr or not .7 <= ratio <= 1.3:
                    break
                rows.append([s, k, j, n, m]+[f"{v:.9g}" for v in np.r_[scene, loss]])
            if len(rows) == len(SHALLOW):
                w.writerows(rows)
    with open("profiles.csv", "w", newline="") as stream:
        w = csv.writer(stream, lineterminator="\n")
        w.writerow(["series", "sector", "cycle", "hours", "loss_percent"])
        for name, events, epoch in [("deep", DEEP, 3230.53624), ("shallow", SHALLOW, 3212.21230)]:
            for s, k, *_ in events:
                x, y = profiles(*data[s], epoch+k*PERIOD)
                for h, d in zip(x, y):
                    w.writerow([name, s, k, f"{h:.7f}", f"{d:.6f}"])


if __name__ == "__main__":
    main()
