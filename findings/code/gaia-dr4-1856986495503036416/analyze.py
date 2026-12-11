"""Period of Gaia DR4 1856986495503036416 from Gaia DR4, ATLAS forced photometry, ZTF and Pan-STARRS1.

Run from the repo root: python3 findings/code/gaia-dr4-1856986495503036416/analyze.py
Needs numpy and pandas. Reads the attached Gaia, ATLAS and PS1 files; downloads ZTF from IRSA on first run.

Method: the eclipse profile (depth against time from minimum) is read off the Gaia eclipse of 2015-07-29.
ATLAS exposures are grouped by night; a night with every o exposure more than 0.6 mag down is an eclipse. The Gaia minimum and the
two deep ATLAS nights are 3038.5 d and 3798.4 d apart, so the period is 759.6/k d for some whole k. For each k up to
40 the script counts normal points (Gaia, ZTF, PS1, ATLAS nights) that the profile would put more than 0.15 mag
down. Only a period with zero conflicts survives.
"""
import pathlib
import urllib.request
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

RA, DEC = 306.697376, 27.370681
HERE = pathlib.Path(__file__).parent
IRSA = ("https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves?"
        "POS=CIRCLE%20{ra}%20{dec}%200.0028&BANDNAME={b}&FORMAT=csv")
XP = [0, 0.074, 0.18, 0.25, 0.324, 0.574, 0.75]
FP = [0.92, 0.85, 0.78, 0.62, 0.44, 0.14, 0.0]
# Star's own flux in ATLAS bands (uJy), from ZTF r 16.45 for o and 17.0 for c.
FLUX = {"o": 10 ** (-0.4 * (16.45 - 23.9)), "c": 10 ** (-0.4 * (17.0 - 23.9))}


def depth(dt: np.ndarray) -> np.ndarray:
    return np.interp(np.abs(dt), XP, FP, right=0)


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
    z = z[sep < 1.0]
    z = z[z.groupby(["filtercode", "oid"]).mag.transform("size") >= 30].copy()
    z["dm"] = z.mag - z.groupby(["filtercode", "oid"]).mag.transform("median")
    return z


def atlas_nights() -> pd.DataFrame:
    a = pd.read_csv(HERE / "atlas_forced.csv")
    a = a[(a.duJy < 60) & (a.mag5sig > 18.0)].copy()
    a["night"] = np.floor(a.MJD - 0.5).astype(int)
    n = a.groupby(["night", "F"]).agg(k=("uJy", "size"), med=("uJy", "median"), hi=("uJy", "max"),
                                       t=("MJD", "mean")).reset_index()
    n = n[n.k >= 3].copy()
    n["base"] = n.groupby("F").med.transform("median")
    n["dm"] = -2.5 * np.log10(np.clip(1 + (n.med - n.base) / n.F.map(FLUX), 0.05, None))
    n["dm_least"] = -2.5 * np.log10(np.clip(1 + (n.hi - n.base) / n.F.map(FLUX), 0.05, None))
    n["jd"] = n.t + 2400000.5
    return n


def date(jd: float) -> str:
    return (datetime(1858, 11, 17) + timedelta(days=jd - 2400000.5)).strftime("%Y-%m-%d %H:%M")


def main() -> None:
    g = pd.read_csv(HERE / "gaia_dr4_g.csv")
    gt, gd = g.bjd_tcb.values, (g.g_mag - g.g_mag.median()).values
    t0 = 2457233.27  # Gaia minimum, from the symmetric fit of the 6 eclipse visits
    z = ztf()
    p = pd.read_csv(HERE / "ps1_dr2.csv")
    p = p[p.psfFlux > 0].copy()
    p["dm"] = -2.5 * np.log10(p.psfFlux) - (-2.5 * np.log10(p.psfFlux)).groupby(p.filterID).transform("median")
    n = atlas_nights()
    deep = n[(n.F == "o") & (n.dm_least > 0.6)]  # every exposure of the night more than 0.6 mag down
    print("deep ATLAS o nights:", ", ".join(f"{date(j)} ({d:.2f} mag)" for j, d in zip(deep.jd, deep.dm)))
    normal = np.r_[gt[gd < 0.1], z.hjd.values[z.dm < 0.15], p.obsTime.values[p.dm < 0.15] + 2400000.5,
                   n.jd.values[n.dm < 0.10]]
    label = np.array(["Gaia"] * (gd < 0.1).sum() + ["ZTF"] * (z.dm < 0.15).sum()
                     + ["PS1"] * (p.dm < 0.15).sum() + ["ATLAS"] * (n.dm < 0.10).sum())
    print(f"normal points: {len(normal)} ({', '.join(f'{s} {(label == s).sum()}' for s in dict.fromkeys(label))})")
    rows = []
    for k in range(1, 41):
        for per in np.arange(759.2 / k, 760.2 / k, 0.0002 / k):
            ph = lambda t: (((t - t0) / per + 0.5) % 1 - 0.5) * per
            if depth(ph(deep.jd.values)).min() < 0.5:
                continue
            bad = depth(ph(normal)) > 0.15
            rows.append((k, per, int(bad.sum()), ",".join(sorted(set(label[bad])))))
    r = pd.DataFrame(rows, columns=["k", "P", "conflicts", "by"])
    best = r.loc[r.groupby("k").conflicts.idxmin()]
    print("fewest conflicts per alias k (P = 759.66/k):")
    print(best.round(3).to_string(index=False))
    ok = r[r.conflicts == 0]
    print(f"zero-conflict periods: k = {sorted(int(x) for x in ok.k.unique())}, P = {ok.P.min():.2f} to {ok.P.max():.2f} d")
    per = ok.P.mean()
    print(f"ephemeris: Min I = BJD {t0} + {per:.2f} E")
    for e in (-1, 0, 4, 5, 6, 7):
        print(f"  E = {e:2d}: {date(t0 + e * per)} UT")


if __name__ == "__main__":
    main()
