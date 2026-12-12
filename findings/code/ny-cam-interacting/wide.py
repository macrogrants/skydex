"""Rebuild field comparisons using the same exposure triples as NY Cam."""

from pathlib import Path
import numpy as np, pandas as pd, requests
from measure import objects
from check import triples
from astropy.io import fits
from io import BytesIO

ra, dec = objects[0][1:]
from calibration import values
from astropy.wcs import WCS
from astropy import log

log.setLevel("ERROR")
catalog = pd.read_csv("field.csv", dtype={"cc_flags": str})
catalog["target"] = catalog.designation == "J032752.22+561418.4"
catalog.loc[catalog.target, ["ra", "dec"]] = ra, dec
assert catalog.target.sum() == 1


def image(obs):
    path = Path("stamps") / (obs + ".fits")
    if not path.exists():
        index = pd.read_csv("manifest.csv")
        key = index[(index.name == "target") & (index.obs == obs)]
        assert len(key) == 1
        r = requests.get(
            "https://irsacloud.ipac.caltech.edu/ibe/cutout",
            params={"ra": ra, "dec": dec, "size": 0.4, "path": key.iloc[0].path},
            timeout=120,
        )
        r.raise_for_status()
        path = BytesIO(r.content)
    with fits.open(path) as f:
        h = f["IMAGE"].header
        wc = WCS(h, f)
        pts = catalog[["ra", "dec"]].values
        xy = wc.all_world2pix(pts, 0)
        x, y = xy.T
        d = 5 if obs in set(pd.read_csv("d5.csv").obs) else 6
        lam = values(d, x + 1 - h["CRPIX1A"], y + 1 - h["CRPIX2A"])[0]
        scale = []
        for d in [[0.5, 0], [0, 0.5]]:
            scale.append(
                np.deg2rad(
                    wc.all_pix2world(xy + d, 0) - wc.all_pix2world(xy - np.array(d), 0)
                )
            )
        area = (
            abs(np.linalg.det(np.stack(scale, axis=1)))
            * np.cos(np.deg2rad(pts[:, 1]))
            * 1.0e9
        )
        arr = f["IMAGE"].data.astype(float)
        flags = f["FLAGS"].data.astype(int) & ~((1 << 21) | (1 << 12))
        ok = (flags == 0) & np.isfinite(arr)
        out = []
        for i, (cx, cy) in enumerate(xy):
            k, l = round(cx), round(cy)
            if min(k, l, arr.shape[1] - k, arr.shape[0] - l) < 12:
                continue
            sl = np.s_[l - 11 : l + 12, k - 11 : k + 12]
            dy, dx = np.mgrid[-11:12, -11:12]
            r = np.hypot(dx + k - cx, dy + l - cy)
            bg = (r >= 6) & (r <= 11) & ok[sl]
            inner = (abs(dx) <= 1) & (abs(dy) <= 1)
            if bg.sum() < 20 or not np.all(ok[sl][inner]):
                continue
            y0 = np.median(arr[sl][bg])
            F = (arr[sl][inner] - y0).sum() * area[i]
            if F > 0:
                out.append([i, obs, lam[i], F, cx, cy])
    return pd.DataFrame(out, columns="id obs wave F x y".split()).set_index("id")


def run():
    combos = []
    for d, line in [(5, 4.05226), (6, 4.65378)]:
        b = pd.read_csv(f"d{d}.csv")
        for u in triples(b, dt=2).itertuples():
            if u.star == "target" and abs(u.wave - line) < b.width[u.i] / 2:
                combos.append((d, b.obs[u.j], u.obs, b.obs[u.k]))
    allrows = []
    for band, left, obs, right in combos:
        m, n, o = [image(s) for s in (left, obs, right)]
        p = (n.wave - m.wave) / (o.wave - m.wave)
        E = n.F / ((1 - p) * m.F + p * o.F)
        t = catalog.join(n).assign(left=m.F, right=o.F, p=p, excess=100 * (E - 1))
        t["band"] = band
        t = t[(t.p > 0) & (t.p < 1) & np.isfinite(t.excess)]
        t["delta"] = t.wave - t[t.target].wave.iloc[0]
        allrows.append(t)
    return pd.concat(allrows).reset_index(drop=True)


if __name__ == "__main__":
    z = run()
    print(z[z.target][["obs", "band", "excess"]])
    z.to_csv("field-results.csv", index=False)
