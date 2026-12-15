"""Rebuild distance likelihoods via DA/DB models from the Montreal tables."""

from pathlib import Path
import numpy as np
from scipy.interpolate import RegularGridInterpolator
import urllib.request

root = Path(__file__).resolve().parent


def models(fetch):
    for n in [60]:
        m, e = np.loadtxt(root / f"ps{n}.csv", delimiter=",").T
        ext = np.array([3.61, 2.59, 1.91, 1.50]) * (0.0432 if n == 59 else 0.0384)
        cols = [30, 31, 32, 33]
        if n == 59:
            m = np.r_[m, 19.5953, 19.53501, 19.82113, 20.09563, 20.20021]
            e = np.r_[e, 0.04946, 0.021, 0.02658, 0.03953, 0.16198]
            ext = np.r_[ext, np.array([4.239, 3.303, 2.285, 1.698, 1.263]) * 0.0432]
            cols += list(range(25, 30))
        w = 1 / (e**2 + 0.035**2)
        dm = np.linspace(5.8, 12, 621)
        L = np.zeros((3, len(dm)))
        for a in ["DA", "DB"]:
            lines = fetch(
                "https://www.astro.umontreal.ca/~bergeron/CoolingModels/Tables/Table_"
                + a
            ).splitlines()
            grid = np.array(
                [
                    list(map(float, l.split()))
                    for l in lines
                    if len(l.split()) == 50 and l.split()[0].endswith(".")
                ]
            )
            temps = np.unique(grid[:, 0])
            grav = np.unique(grid[:, 1])
            g, t = np.meshgrid(
                np.arange(7.0125, 8.5, 0.025), np.geomspace(6000, 30000, 180)
            )
            pts = np.c_[g.ravel(), t.ravel()]
            model = RegularGridInterpolator(
                (grav, temps), grid.reshape(len(grav), len(temps), -1)[:, :, cols]
            )(pts)
            for u in [0.5, 0.75, 1.0]:
                diff = m - ext * u - model
                offset = (diff @ w) / sum(w)
                amp = np.exp(-0.5 * ((diff - offset[:, None]) ** 2 @ w))
                for j, (mu, sig) in enumerate(
                    [(7.88, 0.14), (7.35, 0.21), (7.75, 1.0e6)]
                ):
                    wt = np.exp(-0.5 * ((pts[:, 0] - mu) / sig) ** 2)
                    idx = amp > 1e-15
                    L[j] += (
                        (
                            (wt[idx] * amp[idx])
                            @ np.exp(-0.5 * sum(w) * (offset[idx, None] - dm) ** 2)
                        )
                        / wt.sum()
                        / 6
                    )
        np.savetxt(
            root / f"photo{n}.csv",
            np.c_[10 ** (dm / 5 - 2), L.T],
            delimiter=",",
            fmt="%.10g",
            header="kpc,ordinary,large,flatGravity",
        )


if __name__ == "__main__":
    models(lambda url: urllib.request.urlopen(url, timeout=90).read().decode())
