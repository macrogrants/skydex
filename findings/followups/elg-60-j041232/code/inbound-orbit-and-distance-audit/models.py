"""Optional re-fit of Montreal H and He photometric tables."""

import requests, numpy as np
from pathlib import Path

root = Path(__file__).resolve().parent


def fit(n, fetch):
    m, e = np.loadtxt(root / "ps.csv", delimiter=",").T
    ext = np.array([3.61, 2.59, 1.91, 1.50]) * (0.0432 if n == 59 else 0.0384)
    cols = [30, 31, 32, 33]
    if n == 59:
        # SDSS PSF magnitudes and errors in the parent DR18 snapshot
        m = np.r_[m, 19.5953, 19.53501, 19.82113, 20.09563, 20.20021]
        e = np.r_[e, 0.04946, 0.021, 0.02658, 0.03953, 0.16198]
        ext = np.r_[ext, np.array([4.239, 3.303, 2.285, 1.698, 1.263]) * 0.0432]
        cols += list(range(25, 30))
    result = []
    for a in ["DA", "DB"]:
        lines = fetch(
            "https://www.astro.umontreal.ca/~bergeron/CoolingModels/Tables/Table_" + a
        ).splitlines()
        grid = np.array(
            [
                list(map(float, l.split()))
                for l in lines
                if len(l.split()) == 50 and l.split()[0].endswith(".")
            ]
        )
        for logg in [7.0, 7.5, 8.0, 8.5, 9.0]:
            g = grid[grid[:, 1] == logg]
            for reddening in [0, 1]:
                for count in sorted(set([4, len(m)])):
                    w = 1 / (e[:count] ** 2 + 0.035**2)
                    dm = m[:count] - ext[:count] * reddening - g[:, cols[:count]]
                    mean = dm @ w / sum(w)
                    chi = (dm - mean[:, None]) ** 2 @ w
                    distance = 10 ** (1 + mean / 5)
                    raw, err, bias = np.loadtxt(root / "star.csv", delimiter=",")[2:5]
                    j = chi.argmin()
                    from scipy.optimize import minimize_scalar

                    vals = []
                    for k in range(len(g)):

                        def cost(d):
                            return (
                                chi[k]
                                + sum(w) * (5 * np.log10(d / distance[k])) ** 2
                                + ((1000 / d - (raw - bias)) / err) ** 2
                            )

                        sol = minimize_scalar(
                            cost, bounds=(100, 5000), method="bounded"
                        )
                        vals.append((sol.fun, sol.x, g[k, 0], g[k, 2]))
                    best = min(vals)
                    result.append(
                        [
                            int(a == "DB"),
                            logg,
                            reddening,
                            count,
                            g[j, 0],
                            g[j, 2],
                            g[j, -1] / 1e6,
                            10 ** (1 + mean[j] / 5),
                            chi[j],
                            *best,
                        ]
                    )
    np.savetxt(
        root / "fits.csv",
        result,
        delimiter=",",
        header="He,logg,dust_fraction,bands,Teff,mass,age_Myr,photometric_pc,chi2,jointChi2,joint_pc,joint_K,joint_mass",
        fmt="%.8g",
    )


if __name__ == "__main__":
    fit(60, lambda u: requests.get(u, timeout=90).text)
