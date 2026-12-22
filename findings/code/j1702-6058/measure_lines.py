"""1701+610: broad H-beta and H-alpha in four public spectra. Usage: python measure_lines.py FOLDER

spectra.csv: flux in 1e-17 erg/s/cm2/A as published (SDSS plate 351, fibres 188 and 183; SDSS-V fields 101159 and
101145), wavelengths divided by 1.16495. galaxy_templates.csv: SDSS DR5 galaxy templates spDR2-023 to 028.
Each fit is a non-negative sum of galaxy templates, three power laws, narrow lines and one broad Gaussian per line.
"""
import sys
import numpy as np
import pandas as pd
from scipy.optimize import nnls

C = 299792.458
D = pd.read_csv(sys.argv[1] + "/spectra.csv")
G = pd.read_csv(sys.argv[1] + "/galaxy_templates.csv").to_numpy().T
BLUE = dict(narrow=[[(5008.24, 1), (4960.30, 0.336)], [(4862.68, 1)], [(4341.68, 1)], [(4364.4, 1)], [(4687.0, 1)]],
            broad=[4862.68, 4341.68])
RED = dict(narrow=[[(6585.3, 1), (6549.9, 0.338)], [(6564.61, 1)], [(6718.3, 1)], [(6732.7, 1)], [(6302.05, 1), (6365.5, 0.33)]],
           broad=[6564.61])


def gauss(x, c, s):
    return np.exp(-0.5 * ((x - c) / s) ** 2) / (s * 2.5066)


def fit(q, lo, hi, lines, host):
    """returns narrow [O III] 5007 (or [N II]) flux, broad flux of the first line, its width in km/s"""
    x, f, e = q[(q[:, 0] > lo) & (q[:, 0] < hi)].T
    cont = [np.interp(x, G[0], t) for t in G[1:]] if host else []
    cont += [(x / 5000) ** p for p in (-2.5, -1.0, 0.5)]

    def solve(sig, off, fw, dv):
        a = cont + [sum(h * gauss(x, c * (1 + off / C), c * sig / C) for c, h in n) for n in lines["narrow"]]
        a += [gauss(x, c * (1 + dv / C), c * fw / 2.3548 / C) for c in lines["broad"]]
        a = np.array(a).T / e[:, None]
        s = np.linalg.norm(a, axis=0)
        s[s == 0] = 1
        b, r = nnls(a / s, f / e)
        return r, b / s

    sig, off = min(((s, o) for s in (130, 160, 190, 220, 260) for o in (-50, 0, 50, 100)), key=lambda k: solve(*k, 6000, 500)[0])
    fw, dv = min(((w, v) for w in range(3000, 14001, 1000) for v in (-1000, 0, 500, 1000, 1500)), key=lambda k: solve(sig, off, *k)[0])
    b = solve(sig, off, fw, dv)[1]
    n = len(cont)
    return b[n], b[n + len(lines["narrow"])], fw


rows = []
for name, q in D.groupby("spectrum", sort=False):
    q = q[["rest_wavelength_A", "flux", "error"]].to_numpy()
    x, f, e = q.T
    o3, hb, fw = zip(*[fit(q, *w, BLUE, h) for h in (True, False) for w in ((4150, 5450), (4700, 5150))])
    r = np.array(hb) / np.array(o3)
    k = ((x > 4745) & (x < 4790)) | ((x > 5080) & (x < 5120))
    m = (x > 4790) & (x < 4940)
    p = np.polyfit(x[k], f[k], 1)
    tot = ((f - np.polyval(p, x)) * np.gradient(x))[m].sum()
    ha = fit(q, 6150, 7000, RED, True)
    ha_cut = fit(q[(x < 7590 / 1.16495) | (x > 7700 / 1.16495)], 6150, 7000, RED, True)[1]
    rows.append((np.mean(o3[:2]), tot / np.mean(o3[:2]), r[:2].mean(), r[2:].mean(), ha[1] / np.mean(o3[:2]), ha[1]))
    print(f"{name:15s} [O III] {np.mean(o3[:2]):4.0f}  all H-beta/[O III] {rows[-1][1]:.2f}  broad H-beta/[O III]: starlight fitted "
          f"{r[0]:.2f}, {r[1]:.2f} (width {fw[0]}, {fw[1]} km/s); not fitted {r[2]:.2f}, {r[3]:.2f}  broad H-alpha {ha[1]:.0f} "
          f"(/[O III] {rows[-1][4]:.1f}, width {ha[2]}; without the air band {ha_cut:.0f})  flux at 4200 A {np.median(f[(x > 4180) & (x < 4220)]):.1f}")
r = np.array(rows)
new, old = r[2:].mean(0), r[:2].mean(0)
print("2022-2023 over 2000: [O III] %.2f, all H-beta/[O III] %.1f, broad H-beta/[O III] %.1f (starlight fitted) and %.1f (not fitted), broad H-alpha/[O III] %.1f"
      % tuple((new / old)[:5]))
print("Published: Stephens 1989, all H-beta/[O III] = 21.6/55.8 = %.2f; Dong et al. 2005 (spectrum of 2000), broad H-beta/[O III] = 84/514 = %.2f, broad H-alpha/[O III] = 1036/514 = %.1f"
      % (21.6 / 55.8, 84 / 514, 1036 / 514))
