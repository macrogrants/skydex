"""VVV periods for the Roman-1054 WFI01 candidates (added 2026-12-12). Needs numpy, pandas, astropy.

  python3 vvv_periods.py            # periods, shuffle thresholds, rank against 200 control stars (numbers in the entry)
  python3 vvv_periods.py alias      # the lead's period vs its sidereal-day aliases on the Roman night, plus null tests
  python3 vvv_periods.py perr       # bootstrap error of the lead's period

The 200-star control and the alias test were designed after the lead's VVV period had been seen.
Inputs (this folder): vvv_ks_lightcurves.csv (VIRAC2 Ks epochs from ESO safcat.VVVX_VIRAC_V2_LC),
vvv_period_control.csv (the same search on 200 random field stars, 100 shuffles each), lightcurves.csv (Roman F146 night).
"""
import pathlib
import sys

import numpy as np
import pandas as pd
from astropy.timeseries import LombScargle

HERE = pathlib.Path(__file__).parent
FREQ = np.linspace(1 / 50, 1 / 0.05, 400000)
SIDEREAL = 1.00273791          # VVV's sampling repeats on the sidereal day, so aliases sit at f +- k * this


def clean(g):
    g = g[(g.phot_flag == 0) & (g.ambiguous_match == 0) & np.isfinite(g.mag)]
    med = g.mag.median(); mad = 1.4826 * np.median(np.abs(g.mag - med))
    return g[(g.mag > med - 6 * mad - 0.3) & (g.mag < med + 3.0)].sort_values("mjdobs")


def vvv(star):
    g = clean(pd.read_csv(HERE / "vvv_ks_lightcurves.csv").query("star == @star"))
    return g.mjdobs.values, g.mag.values, np.fmax(g.emag.values, 0.01)


def roman(star):
    r = pd.read_csv(HERE / "lightcurves.csv").query("star == @star")
    return r.mjd_mid.values, r.mag_cal.values, np.fmax(r.mag_err.values, 0.01)


def periods():
    lc = pd.read_csv(HERE / "vvv_ks_lightcurves.csv")
    ctl = pd.read_csv(HERE / "vvv_period_control.csv")
    rng = np.random.default_rng(11)
    for star in sorted(lc.star.unique()):
        t, y, dy = vvv(star)
        p = LombScargle(t, y, dy).power(FREQ); i = np.argmax(p)
        thr = np.quantile([LombScargle(t, rng.permutation(y), dy).power(FREQ[::20]).max() for _ in range(200)], 0.99)
        ratio = p[i] / thr
        print(f"star {star:5d}  n={len(t):3d}  P={1 / FREQ[i]:.6f} d  power={p[i]:.3f}  shuffle-99%={thr:.3f}  "
              f"ratio={ratio:.2f}  control stars at or above: {(ctl.ratio >= ratio).sum()} of {len(ctl)}")


def template_chi2(t, y, dy, f, tr, yr, er, scale_max=2.0):
    """fit the 3-harmonic VVV shape at frequency f to the Roman points: free phase, offset, amplitude scale"""
    ls = LombScargle(t, y, dy, nterms=3)
    best = (np.inf, None)
    for p0 in np.linspace(0, 1, 400, endpoint=False):
        m = ls.model(t.mean() + p0 / f + (tr - tr.min()), f); m = m - m.mean()
        for sc in np.linspace(0.5, scale_max, 16):
            res = yr - sc * m; off = np.average(res, weights=1 / er ** 2)
            chi = np.sum(((res - off) / er) ** 2)
            if chi < best[0]:
                best = (chi, sc)
    return best


def alias(star=15817, P0=0.665264):
    t, y, dy = vvv(star); tr, yr, er = roman(star)
    ls3 = LombScargle(t, y, dy, nterms=3)
    print(f"star {star}: Roman night N={len(yr)}")
    for k in (-1, 0, 1, 2):
        fc = 1 / P0 + k * SIDEREAL
        if fc <= 0.05:
            continue
        ff = np.linspace(fc - 0.01, fc + 0.01, 8001)   # wide enough to catch the true alias peak
        pw = ls3.power(ff); f = ff[np.argmax(pw)]
        chi, sc = template_chi2(t, y, dy, f, tr, yr, er)
        print(f"  alias {k:+d}: P={1 / f:.6f} d  VVV 3-harm power={pw.max():.3f}  Roman chi2={chi:.1f} (scale {sc:.2f}, cap 2)")
    # the ~1.996 d peak is the 3P subharmonic of 0.665 d; show what an uncapped amplitude scale does
    ff = np.linspace(1 / 1.99573 - 0.005, 1 / 1.99573 + 0.005, 4001); pw = ls3.power(ff); f = ff[np.argmax(pw)]
    for cap in (2.0, 5.0):
        chi, sc = template_chi2(t, y, dy, f, tr, yr, er, scale_max=cap)
        print(f"  3P subharmonic P={1 / f:.6f} d (VVV 3-harm power {pw.max():.3f}): chi2={chi:.1f} at scale {sc:.2f} (cap {cap})")
    # nulls on the same Roman points
    x = (tr - tr.mean()) * 24
    for deg in (2, 3):
        c = np.polyfit(x, yr, deg, w=1 / er)
        print(f"  null: polynomial degree {deg}: chi2={np.sum(((yr - np.polyval(c, x)) / er) ** 2):.1f}")
    rng = np.random.default_rng(5); better = []
    for P in rng.uniform(0.2, 2.0, 150):
        if any(abs(1 / P - (1 / P0 + k * SIDEREAL)) < 0.02 for k in (-1, 0, 1, 2)):
            continue
        ffr = np.linspace(1 / P - 0.002, 1 / P + 0.002, 201); f = ffr[np.argmax(ls3.power(ffr))]
        chi, _ = template_chi2(t, y, dy, f, tr, yr, er)
        if chi < 104:
            better.append(round(1 / f, 3))
    print(f"  null: random periods 0.2-2 d (aliases excluded) fitting better than chi2 104: {better}")


def perr(star=15817, P0=0.665264, n=100):
    t, y, dy = vvv(star); rng = np.random.default_rng(3); Ps = []
    for _ in range(n):
        i = rng.integers(0, len(t), len(t)); f0 = 1 / P0
        ff = np.linspace(f0 * (1 - 1e-4), f0 * (1 + 1e-4), 2001)
        Ps.append(1 / ff[np.argmax(LombScargle(t[i], y[i], dy[i], nterms=3).power(ff))])
    print(f"star {star}: bootstrap P = {np.mean(Ps):.6f} +- {np.std(Ps):.6f} d ({n} resamples)")


if __name__ == "__main__":
    {"alias": alias, "perr": perr}.get(sys.argv[1] if len(sys.argv) > 1 else "", periods)()
