"""read_gemini_figure.py: splitting of the two Gemini spectra in figure 2 of Nitta et al. 2017 (ASP Conf. Ser. 509, 461), measured like the other exposures.
The figure is not attached. Get the open-access PDF (ADS: 2017ASPC..509..461N), then
  pdftocairo -svg -f 3 -l 3 paper.pdf page3.svg
  uv run --with numpy,scipy python read_gemini_figure.py page3.svg
The two curves are lines in the PDF, so their points can be read exactly. Run check_cycle.py first: the line shape comes from numbers.json; free here are the splitting,
the strength of the line, a straight continuum for each line and a small wavelength offset for each line."""
import json
import re
import sys
import numpy as np
from scipy.optimize import least_squares

SHAPE = np.array(json.load(open('numbers.json'))['line_shape']).reshape(2, 7)
LINES = ((4862.7, 100), (4341.7, 75))
X4000, X4500, Y1, Y3 = 2400.4, 3230.2, 4513.0, 6061.2   # places of the axis ticks at 4000 and 4500 angstroms, and at flux 1 and 3
COLOURS = {'upper spectrum': '22.17', 'lower spectrum': '48.04'}


def triplet(x, l, B, p):
    s, (d, a, w0, w1, q, bw, bd) = 4.67e-7 * l * l * B, p
    z = lambda x, w: 1 / (1 + (x / w) ** 2)
    return 1 - d * (a * z(x - q * B * B, w0) + (1 - a) / 2 * (z(x - s - 2 * q * B * B, w1) + z(x + s - 2 * q * B * B, w1))) - bd * np.exp(-.5 * (x / bw) ** 2)


paths = re.findall(r'<path fill="none"[^>]*stroke="rgb\(([^)]*)\)"[^>]*? d="([^"]*)"', open(sys.argv[1]).read())
for name, colour in COLOURS.items():
    p = np.array([[float(v) for v in m] for c, d in paths if c.startswith(colour) for m in re.findall(r'([\d.]+) ([\d.]+)', d)])
    w, f = 4000 + (p[:, 0] - X4000) * 500 / (X4500 - X4000), 1 + (p[:, 1] - Y1) * 2 / (Y3 - Y1)
    i = np.digitize(w, np.arange(3800, 4952, 3.))   # median in steps of 3 angstroms: removes the cosmic-ray spikes
    w, f = np.array([(w[i == j].mean(), np.median(f[i == j])) for j in range(1, i.max() + 1) if (i == j).sum() > 1]).T

    def resid(v):
        r = []
        for m, (l, h) in enumerate(LINES):
            x = w - l
            q = (np.abs(x) < h) & (w < 4945)
            s = SHAPE[m] * np.r_[v[1], 1, 1, 1, 1, 1, v[1]]
            r.append((f[q] / np.median(f[q]) - (v[2 + 3 * m] + v[3 + 3 * m] * x[q] / 100) * triplet(x[q] - v[4 + 3 * m], l, v[0], s)) / .012)
        return np.concatenate(r)

    fits = [least_squares(resid, [b, 1] + [1.4, 0, -2] * 2, loss='soft_l1', bounds=([.3, .5] + [.5, -3, -8] * 2, [8, 1.5] + [4, 3, 8] * 2)) for b in (1.5, 2.5, 3.5, 4.5, 6)]
    b = min(fits, key=lambda r: r.cost)
    e = np.sqrt(np.linalg.pinv(b.jac.T @ b.jac)[0, 0]) * max(1, 1.4826 * np.median(np.abs(resid(b.x))))
    print(f'{name}: {b.x[0]:.2f} +- {e:.2f} million gauss (error from the fit only)')
