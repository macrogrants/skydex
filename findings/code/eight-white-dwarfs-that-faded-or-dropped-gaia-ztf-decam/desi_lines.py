"""Measures the public DESI spectrum of star 2 from the table beside this file.  python3 desi_lines.py  ->  desi_star2_lines.csv
Needs numpy, pandas, scipy. Wavelengths are vacuum and corrected for the Earth's motion by the DESI pipeline."""
from pathlib import Path
import numpy as np, pandas as pd
from scipy.optimize import curve_fit

HERE = Path(__file__).resolve().parent
C = 299792.458  # km/s
METALS = {"Ca II K": 3934.78, "Mg II": 4482.40, "Na I D1": 5891.58, "Na I D2": 5897.56, "He I 4473": 4472.73, "He I 5877": 5877.25}
HYDROGEN = {"H-alpha": (6564.61, 70), "H-beta": (4862.68, 60), "H-gamma": (4341.68, 45), "H-delta": (4102.89, 38)}

s = pd.read_csv(HERE / "desi_star2_spectrum.csv"); s = s[s.err > 0]
w, f, v = s.wavelength_A_vacuum.values, s.flux.values, 1 / s.err.values ** 2


def strength(l0, velocity, half=5, near=9, far=35):
    """Missing light in a window of +-half around the line, in angstroms (positive = absorption)."""
    l = l0 * (1 + velocity / C); a, b = abs(w - l) < half, (abs(w - l) > near) & (abs(w - l) < far)
    p = np.polyfit(w[b] - l, f[b], 1, w=np.sqrt(v[b])); m = np.polyval(p, w[a] - l); step = .8
    noise = ((f[b] - np.polyval(p, w[b] - l)) * np.sqrt(v[b])).std()
    return ((1 - f[a] / m) * step).sum(), np.sqrt((1 / v[a] / m ** 2).sum()) * step * max(1, noise)


def profile(x, level, slope, velocity, d1, g1, d2, g2, l0, split=0., middle=1.):
    """A wide and a narrow line (Lorentz curves) on a straight line. split = distance of the two side parts of the narrow one, middle = share of its middle part."""
    l = l0 * (1 + velocity / C); k = lambda u, g: 1 / (1 + (u / g) ** 2)
    narrow = middle * k(x - l, g2) + (1 - middle) / 2 * (k(x - l - split, g2) + k(x - l + split, g2)) if split else k(x - l, g2)
    return (level + slope * (x - l0) / 100) * (1 - d1 * k(x - l, g1) - d2 * narrow)


def mirror(l0, reach=16):
    """Velocity around which a line is its own mirror image. Needs no line shape; an even slope of the light around the line is allowed."""
    arm = w >= 5780 if l0 > 6000 else w < 5780; x, y, n = w[arm], f[arm], 1 / v[arm]; u = np.arange(.4, reach, .8); grid = np.arange(-100, 500, 4.); chi2 = []
    for speed in grid:
        l = l0 * (1 + speed / C); d = np.interp(l + u, x, y) - np.interp(l - u, x, y); k = 1 / (np.interp(l + u, x, n) + np.interp(l - u, x, n))
        chi2.append(((d - u * (u * d * k).sum() / (u * u * k).sum()) ** 2 * k).sum())
    chi2 = np.array(chi2); best = grid[chi2.argmin()]; q = abs(grid - best) <= 60; p = np.polyfit(grid[q] - best, chi2[q], 2)
    return best - p[1] / 2 / p[0], p[0] ** -.5


rows, speeds, fields = [], [], np.arange(.05, 1.001, .05); worse = np.zeros(len(fields))
low, high = [0, -np.inf, -900, 0, 8, 0, .6], [np.inf, np.inf, 900, 1, 200, 1, 12]
for name, (l0, h) in HYDROGEN.items():
    q = abs(w - l0) < h; x, y, e = w[q], f[q], v[q] ** -.5; best = None
    for start in ((.1, 3), (.15, 6), (.05, 1.5)):
        p, cov = curve_fit(lambda x, *p: profile(x, *p, l0), x, y, p0=[np.median(y), 0, 150, .3, 25, *start], sigma=e, absolute_sigma=True, maxfev=20000, bounds=(low, high))
        chi2 = (((y - profile(x, *p, l0)) / e) ** 2).sum()
        if best is None or chi2 < best[1]:
            best = p, chi2, cov
    p, chi2, cov = best; scale = chi2 / (len(x) - 7); err = np.sqrt(cov[2, 2] * scale); speeds.append((p[2], err))
    rows.append((f"velocity of {name}", p[2], err, "km/s")); print(f"{name}: velocity {p[2]:+.0f} +- {err:.0f} km/s (chi2 {chi2:.0f} for {len(x) - 7})")
    for i, b in enumerate(fields):  # the side parts move by 4.67e-13 * wavelength^2 * field (gauss); the middle part has 0 to 50% of the narrow line, by the direction of the field
        d = 4.67e-7 * l0 ** 2 * b; tries = []
        for g2 in (p[6], 1.5, 4):
            for share in (.03, .25, .47):
                try: z, _ = curve_fit(lambda x, *q: profile(x, *q[:7], l0, d, q[7]), x, y, p0=[*p[:6], np.clip(g2, .7, 11.9), share], sigma=e, maxfev=4000, bounds=(low + [0], high + [.5]))
                except RuntimeError: continue
                tries.append((((y - profile(x, *z[:7], l0, d, z[7])) / e) ** 2).sum())
        worse[i] += (min(tries) - chi2) / scale
a, b = np.array(speeds).T; mean = (a / b ** 2).sum() / (1 / b ** 2).sum(); c = (((a - mean) / b) ** 2).sum() / (len(a) - 1); err = (1 / b ** 2).sum() ** -.5 * max(1, c ** .5)
rows.append(("velocity, four hydrogen lines together", mean, err, "km/s")); print(f"together: {mean:+.0f} +- {err:.0f} km/s")
a, b = np.array([mirror(l0) for l0, _ in HYDROGEN.values()]).T; m2 = (a / b ** 2).sum() / (1 / b ** 2).sum()
rows.append(("the same from the mirror symmetry of the lines", m2, (1 / b ** 2).sum() ** -.5, "km/s")); print("mirror symmetry:", ", ".join(f"{n} {x:+.0f} +- {y:.0f}" for n, x, y in zip(HYDROGEN, a, b)), f"km/s; together {m2:+.0f} +- {(1 / b ** 2).sum() ** -.5:.0f}")
M, logg = 1.289, 9.257  # Kilic et al. 2026, arXiv:2606.25377
R = np.sqrt(M / (10 ** logg / 27423.)); rows.append(("redshift expected from the published mass and gravity", .6365 * M / R, np.nan, "km/s")); print(f"expected from {M} suns and log g {logg}: {.6365 * M / R:+.0f} km/s (radius {R:.5f} suns)")
over = worse - min(0, worse.min()) > 9; limit = fields[len(fields) - np.argmin(over[::-1])]; rows.append(("magnetic field excluded above (3 sigma)", limit, np.nan, "million gauss"))
print("splitting by a magnetic field (4 more free shares), chi2 against no field:", ", ".join(f"{b:.2f} MG {x:+.1f}" for b, x in zip(fields, worse)), f"; excluded above {limit:.2f}")
for name, l0 in METALS.items():
    x, e = strength(l0, mean); rows.append((f"strength of {name}", x, e, "A")); print(f"{name}: {x:+.2f} +- {e:.2f} A")
pd.DataFrame(rows, columns=["quantity", "value", "err", "unit"]).round(3).to_csv(HERE / "desi_star2_lines.csv", index=False)
