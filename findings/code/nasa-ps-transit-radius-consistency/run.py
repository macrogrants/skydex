"""Run in an empty scratch directory with pandas, astropy, numpy, requests.
Downloads about 150 MB. Reuse files in this directory for repeat runs.
PS snapshot SHA256 9175d48c252951fb447d07de2f53569a6667567f42acb87e2a489f347be87f47.
"""

from pathlib import Path
import requests
from astropy.io import fits


def fetch(name, url):
    if not Path(name).exists():
        r = requests.get(url, timeout=240)
        r.raise_for_status()
        Path(name).write_bytes(r.content)


fetch(
    "full",
    "https://exoplanetarchive.ipac.caltech.edu/TAP/sync?query=select+*+from+ps&format=csv",
)
import pandas as pd, numpy as np

pars = ["pl_ratror", "pl_radj", "st_rad"]
cols = "pl_name pl_refname default_flag tran_flag pl_trandep pl_imppar tic_id ra dec gaia_dr3_id pl_orbper pl_tranmid pl_trandur".split() + [
    p + s for p in pars for s in ("", "err1", "err2", "lim")
]
a = pd.read_csv("full", usecols=cols)
a["ref"] = a.pl_refname.str.extract("/abs/([^/]+)/")
a = a[(a.tran_flag == 1) & a.ref.notna()]
for p in pars:
    a = a[(a[p] > 0) & (a[p + "lim"] == 0)]


def ratio(s, t):
    def v(p, i):
        return a[p] + 3 * a[p + "err" + i] if i else a[p]

    return v(pars[0], s) * v(pars[2], s) / (v(pars[1], t) * 71492 / 695700)


a["q"] = ratio("", "")
a["dup"] = a.groupby(["ref", "pl_ratror"]).pl_name.transform("nunique") > 1
a["strong"] = (
    (ratio("2", "1") > 1)
    & (a.pl_ratror + 3 * a.pl_ratrorerr2 > 0)
    & (a.st_rad + 3 * a.st_raderr2 > 0)
) | ((ratio("1", "2") < 1) & (a.pl_radj + 3 * a.pl_radjerr2 > 0))
a["flag"] = ~a.q.between(0.8, 1.25)
a["complete"] = np.logical_and.reduce(
    [(a[p + "err1"] > 0) & (a[p + "err2"] < 0) for p in pars]
)
a["strong"] &= a.complete & a.flag
a["radius_prediction"] = a.pl_ratror / a.q
print(
    "eligible, complete, flagged, strong, default strong",
    len(a),
    a.complete.sum(),
    a.flag.sum(),
    a.strong.sum(),
    a[a.strong].default_flag.sum(),
)
print(a[a.pl_name == "HD 209458 b"].q)
a[a.flag].drop(columns="pl_refname").sort_values("pl_name").to_csv(
    "catalog.csv", index=False
)
rng = np.random.default_rng(42)
k = a.pl_ratror.to_numpy()
g = a.radius_prediction.to_numpy()
print(
    "median random mismatches",
    np.median(
        [sum(abs(np.log(rng.permutation(k) / g)) > np.log(1.25)) for _ in range(1000)]
    ),
)


def photometry(name, key, epoch, period, width, inner, outer, count):
    fetch(key.split("/")[-1], "https://stpubdata.s3.amazonaws.com/" + key)
    d = fits.getdata(key.split("/")[-1], 1)
    t, y = d["TIME"], d["PDCSAP_FLUX"]
    ok = (d["SAP_QUALITY" if key.startswith("k2") else "QUALITY"] == 0) & np.isfinite(
        t + y
    )
    t, y = t[ok], y[ok].astype(float)

    def events(phase):
        out = []
        for mid in np.arange(epoch + phase * period, t[-1] + 1, period):
            if mid < t[0] - 1:
                continue
            h = (t - mid) * 24
            l, c, r = [
                y[(h >= i) & (h <= j)]
                for i, j in [(-outer, -inner), (-width, width), (inner, outer)]
            ]
            if min(map(len, [l, c, r])) >= count:
                out.append(1e6 * (1 - 2 * np.median(c) / (np.median(l) + np.median(r))))
        if phase == 0:
            print(name, "event depths ppm", out)
        return np.median(out) if out else np.nan

    z = events(0)
    n = np.array([events(p / 1000) for p in range(150, 851)])
    print(
        name,
        "ppm, null p99, >=, valid",
        z,
        np.nanpercentile(n, 99),
        sum(n >= z),
        sum(np.isfinite(n)),
    )


photometry(
    "TOI-2049 b",
    "tess/public/tid/s0057/0000/0003/1483/5525/tess2022273165103-s0057-0000000314835525-0245-s_lc.fits",
    1768.846,
    5.303468,
    1.5,
    4,
    9,
    30,
)
photometry(
    "TOI-4427 b",
    "tess/public/tid/s0074/0000/0002/0733/9000/tess2024003055635-s0074-0000000207339000-0269-s_lc.fits",
    2598.712954,
    4.6182621,
    0.75,
    3,
    6,
    15,
)
photometry(
    "GJ 3929 b",
    "tess/public/tid/s0078/0000/0001/8858/9164/tess2024114025118-s0078-0000000188589164-0273-s_lc.fits",
    1956.3962,
    2.616235,
    0.4,
    1.5,
    4,
    10,
)
for _, r in a[a.ref == "2019ApJ...880L...5H"].iterrows():
    print(r.pl_name, "k / (Rp in solar units)", r.q / r.st_rad)
    if not r.pl_name.startswith(("K2-43 ", "K2-198 ")):
        continue
    key = (
        "c1/201200000/05000/ktwo201205469-c01_llc.fits"
        if r.pl_name.startswith("K2-43 ")
        else "c6/212700000/68000/ktwo212768333-c06_llc.fits"
    )
    photometry(
        r.pl_name,
        "k2/public/lightcurves/" + key,
        r.pl_tranmid - 2454833 - 3 * r.pl_orbper,
        r.pl_orbper,
        0.75,
        3,
        6,
        1,
    )
# Post hoc timing sensitivity only. Table 1, arXiv:2606.07511.
photometry(
    "GJ 3929 b revised timing",
    "tess/public/tid/s0078/0000/0001/8858/9164/tess2024114025118-s0078-0000000188589164-0273-s_lc.fits",
    3452.8997 - 90 * 2.6162644,
    2.6162644,
    0.4,
    1.5,
    4,
    10,
)
fetch(
    "morton.txt",
    "https://content.cld.iop.org/journals/0004-637X/822/2/86/revision1/apj523473t6_mrt.txt",
)
for line in Path("morton.txt").read_text().splitlines():
    if line.startswith("K03158."):
        print(line[:27])
