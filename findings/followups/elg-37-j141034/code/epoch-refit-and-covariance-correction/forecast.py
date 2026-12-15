from audit import *
from astropy.time import Time

R = np.eye(12)
R[np.tril_indices(12, -1)] = np.fromstring(o["correlations"].strip("()"), sep=",")
R += np.tril(R, -1).T
idx = [2, 5, 6, 8, 9, 10, 11]
sig = vals(
    o,
    "parallax_error semi_major_axis_error arg_periastron_error inclination_error eccentricity_error period_error t_periastron_error",
)
r = np.random.default_rng(371).multivariate_normal(
    [plx, axis, w, i, e, P, T], R[np.ix_(idx, idx)] * np.outer(sig, sig), 100000
)
pi, aa, ww, ii, ee, pp, tt = r[r[:, 4] >= 0].T
K = (
    2
    * np.pi
    * 4.74047
    * aa
    / pi
    * np.sin(np.radians(ii))
    / (pp / 365.25)
    / np.sqrt(1 - ee**2)
)


def vel(date):
    t = (Time(date, scale="tcb").jyear - 2017.5) * 365.25
    M = (t - tt) / pp * 2 * np.pi
    E = M.copy()
    for _ in range(12):
        E -= (E - ee * np.sin(E) - M) / (1 - ee * np.cos(E))
    f = np.arctan2(np.sqrt(1 - ee**2) * np.sin(E), np.cos(E) - ee)
    return K * (np.cos(f + np.radians(ww)) + ee * np.cos(np.radians(ww)))


dates = [f"{y}-{m:02d}-15" for y in range(2027, 2031) for m in (2, 4, 6)]
V = list(map(vel, dates))
with open(root / "RVforecast.csv", "w", newline="") as h:
    out = csv.writer(h)
    out.writerow(
        ["epoch1", "epoch2", "absdv16", "absdv50", "absdv84", "frac_gt6", "frac_gt10"]
    )
    for l, date in enumerate(dates):
        for j in range(l + 1, len(dates)):
            dv = abs(V[l] - V[j])
            row = [
                date,
                dates[j],
                *np.percentile(dv, [16, 50, 84]),
                np.mean(dv > 6),
                np.mean(dv > 10),
            ]
            out.writerow(row)
            if l == 1:
                print(*row)
