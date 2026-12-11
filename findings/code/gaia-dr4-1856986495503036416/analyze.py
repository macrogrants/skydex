"""Period windows for Gaia DR4 1856986495503036416 from Gaia DR4 G epochs plus ZTF (target object only).

Run from the repo root: python3 findings/code/gaia-dr4-1856986495503036416/analyze.py
Needs numpy and pandas. Downloads ZTF light curves from IRSA (public) on first run.
A period survives if (1) every faint Gaia visit (> 0.15 mag below median) lies within 0.45 d of a predicted
eclipse centre and (2) no normal point (Gaia or ZTF) falls inside the span Gaia itself saw faint,
-0.25 d to +0.33 d around the deepest Gaia visit.
"""
import io
import pathlib
import urllib.request

import numpy as np
import pandas as pd

RA, DEC = 306.697376, 27.370681
HERE = pathlib.Path(__file__).parent
IRSA = ("https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?"
        "POS=CIRCLE%20{ra}%20{dec}%200.0028&BANDNAME={b}&FORMAT=csv")


def ztf() -> pd.DataFrame:
    frames = []
    for b in "gr":
        cache = HERE / f".ztf_{b}.csv"
        if not cache.exists():
            cache.write_bytes(urllib.request.urlopen(IRSA.format(ra=RA, dec=DEC, b=b), timeout=600).read())
        frames.append(pd.read_csv(cache))
    z = pd.concat(frames)
    z = z[(z.catflags == 0) & (z.magerr < 0.1)]
    sep = np.hypot((z.ra - RA) * np.cos(np.radians(DEC)), z.dec - DEC) * 3600
    z = z[sep < 1.0].copy()  # target only; a G 14.9 neighbour sits 4.9" away
    z["dm"] = z.mag - z.groupby("oid").mag.transform("median")
    return z


def main() -> None:
    g = pd.read_csv(HERE / "gaia_dr4_g.csv")
    gt, gd = g.bjd_tcb.values, (g.g_mag - g.g_mag.median()).values
    t0 = gt[np.argmax(gd)]
    z = ztf()
    print(f"ZTF target points {len(z)} ({z.oid.nunique()} oids), faint ZTF points {(z.dm > 0.15).sum()}")
    tn = np.r_[z.hjd.values[z.dm.values < 0.15], gt[gd < 0.15]]
    tf = gt[gd > 0.15]
    periods = np.arange(5, 300, 0.0005)
    ok = np.ones(len(periods), bool)
    for i in range(0, len(periods), 1500):
        p = periods[i:i + 1500, None]
        d = (((tn - t0) / p + 0.5) % 1 - 0.5) * p
        ok[i:i + 1500] = ~((d > -0.25) & (d < 0.33)).any(1)
    good = np.array([p for p in periods[ok]
                     if np.all(np.abs((((tf - t0) / p + 0.5) % 1 - 0.5) * p) < 0.45)])
    groups = np.split(good, np.where(np.diff(good) > 0.002)[0] + 1) if len(good) else []
    print(f"deepest Gaia visit BJD {t0:.4f}; surviving windows (d):",
          ", ".join(f"{x.min():.3f}-{x.max():.3f}" for x in groups))


if __name__ == "__main__":
    main()
