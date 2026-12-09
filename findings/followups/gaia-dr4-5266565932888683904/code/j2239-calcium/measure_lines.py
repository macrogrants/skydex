"""Equivalent widths of Ca II K and H, and limits on hydrogen and helium lines, in the public SDSS-V BOSS
spectra of Gaia DR4 2212797391765189760 (sdss_id 68702279).

Usage: python3 measure_lines.py SPEC.fits [SPEC.fits ...]      (needs numpy and astropy)

Method. Wavelengths are vacuum, as in the SDSS files. For each line a straight-line continuum is fitted to two
side bands and the equivalent width is summed over a fixed window; pixels with a non-zero AND_MASK are dropped.
The formal error comes from the pipeline inverse variances. As a check on those errors the same measurement is
repeated at 200 line-free wavelengths: `null_sd` is the scatter of (width / formal error) there, which would be
1.0 if the formal errors were right, and `sigma_empirical` is the detection significance after dividing by it.
`combined` is the inverse-variance mean of the epochs whose median signal-to-noise per pixel is above 4, with
errors scaled by `null_sd`."""
import json
import sys

import numpy as np
from astropy.io import fits

LINES = {  # name: (centre, half-width of the line window, side bands), vacuum Angstrom
    "CaII_K_3934.8": (3934.78, 6.0, ((3895, 3922), (3948, 3958))),
    "CaII_H_3969.6": (3969.59, 6.0, ((3948, 3958), (3985, 4010))),
    "Hdelta_4102.9": (4102.89, 12.0, ((4050, 4085), (4120, 4155))),
    "Hgamma_4341.7": (4341.68, 12.0, ((4290, 4325), (4360, 4395))),
    "HeI_4472.7": (4472.73, 8.0, ((4440, 4460), (4485, 4510))),
    "Hbeta_4862.7": (4862.68, 15.0, ((4800, 4840), (4885, 4925))),
    "HeI_5877.2": (5877.25, 8.0, ((5830, 5862), (5905, 5940))),
    "Halpha_6564.6": (6564.61, 15.0, ((6500, 6540), (6590, 6630))),
}
MIN_SN = 4.0


def ew(lam, f, iv, c, hw, bands):
    side = np.zeros(lam.size, bool)
    for a, b in bands:
        side |= (lam > a) & (lam < b)
    side &= iv > 0
    line = (np.abs(lam - c) < hw) & (iv > 0)
    if side.sum() < 8 or line.sum() < 3:
        return None
    cont = np.polyval(np.polyfit(lam[side], f[side], 1, w=np.sqrt(iv[side])), lam)
    dl = np.gradient(lam)
    w = np.sum((1 - f[line] / cont[line]) * dl[line])
    e = np.sqrt(np.sum((dl[line] / cont[line]) ** 2 / iv[line]))
    return float(w), float(e)


def null_sd(lam, f, iv, hw):
    rng = np.random.default_rng(1)
    z = []
    for c0 in rng.uniform(4080, 4300, 100).tolist() + rng.uniform(5000, 5700, 100).tolist():
        q = ew(lam, f, iv, c0, hw, ((c0 - hw - 30, c0 - hw - 3), (c0 + hw + 3, c0 + hw + 30)))
        if q:
            z.append(q[0] / q[1])
    return float(np.std(z))


out, good = {}, {}
for path in sys.argv[1:]:
    with fits.open(path) as h:
        t, meta = h[1].data, h[2].data
        lam = 10 ** np.asarray(t["LOGLAM"], float)
        f, iv = np.asarray(t["FLUX"], float), np.asarray(t["IVAR"], float)
        iv = np.where(np.asarray(t["AND_MASK"]) == 0, iv, 0.0)
        mjd = int(meta["MJD"][0])
        res = {"run2d": str(h[0].header.get("RUN2D")), "exptime_s": float(meta["EXPTIME"][0]),
               "sn_median_all": round(float(meta["SN_MEDIAN_ALL"][0]), 2), "zwarning": int(meta["ZWARNING"][0])}
    for name, (c, hw, bands) in LINES.items():
        r = ew(lam, f, iv, c, hw, bands)
        if r is None:
            continue
        k = null_sd(lam, f, iv, hw)
        res[name] = {"EW_A": round(r[0], 2), "err_formal_A": round(r[1], 2), "sigma_formal": round(r[0] / r[1], 1),
                     "null_sd": round(k, 2), "err_empirical_A": round(r[1] * k, 2),
                     "sigma_empirical": round(r[0] / (r[1] * k), 1)}
        if res["sn_median_all"] > MIN_SN:
            good.setdefault(name, []).append((r[0], r[1] * k))
    out[f"MJD_{mjd}"] = res

comb = {}
for name, v in good.items():
    w = np.array([1 / e ** 2 for _, e in v])
    m = float(np.sum(w * np.array([x for x, _ in v])) / w.sum())
    e = float(1 / np.sqrt(w.sum()))
    comb[name] = {"n_epochs": len(v), "EW_A": round(m, 2), "err_empirical_A": round(e, 2), "sigma_empirical": round(m / e, 1),
                  "upper_limit_2sigma_A": round(max(m, 0) + 2 * e, 2)}
out["combined"] = comb
print(json.dumps(out, indent=1))
