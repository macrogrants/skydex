"""LP 588-14. Offline replay from the derived tables. NumPy and SciPy."""
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
# Approximate seeds identify windows only. The centers are fitted independently.
DEEP = [(3, -53, 1406.12), (70, 0, 3230.536), (97, 21, 3953.42), (97, 22, 3987.84)]
SHALLOW = [(3, -53), (42, -22), (43, -21), (70, 0), (97, 22), (108, 32)]
TRIGGER = 3212.20344784  # Sector 70 TESS-SPOC planetCandidate epochTjd
EPOCH = 3230.53658
PERIOD = 34.42291      # rounded 4-event timing fit
Y, X = np.indices((5, 5)).reshape(2, -1)
SKY = np.c_[np.ones(25), X-2, Y-2]
REMOVE = np.eye(25) - SKY @ np.linalg.pinv(SKY)


def fit(table, sector, k, seed, width, aperture):
    """Trapezoid averaged over each cadence, local slope and intercept."""
    rows = table[(table[:, 0] == sector) & (table[:, 1] == k)]
    rows = rows[abs(rows[:, 2] - seed) < width / 24]
    x = (rows[:, 2] - seed) * 24
    f = rows[:, aperture]
    f = f / np.median(f[abs(x) > 1.8])
    u = x[:, None] + np.linspace(-.48, .48, 25) * rows[0, 3]

    def residual(par):
        mid, depth, dur, flat, base, slope = par
        loss = np.clip((1 - 2*abs(u - mid)/dur)/(1 - flat), 0, 1).mean(axis=1)
        return base + slope*x - depth*loss - f

    sol = least_squares(residual, [0, .27, 2.7, .1, 1, 0], loss="soft_l1",
                        f_scale=.018, bounds=([-.6, .05, 1.3, 0, .7, -.03],
                                             [.6, .55, 4, .65, 1.3, .03]))
    assert sol.success
    mid, depth, dur, _, base, _ = sol.x
    return seed + mid/24, depth/base, dur


def utc(btjd):
    """Approximate the time of arrival at Earth for a deep eclipse."""
    try:
        from astropy.coordinates import SkyCoord, get_body_barycentric
        from astropy.constants import c
        from astropy import units as u
        from astropy.time import Time
    except ImportError:
        return "install astropy for UTC"
    v = SkyCoord(23.69185, -1.04305, unit="deg").cartesian
    t0 = t = Time(2457000, btjd, format="jd", scale="tdb")
    for _ in range(3):
        t = t0 - (get_body_barycentric("earth", t).dot(v)/c).to(u.s)
    return t.utc.iso


def timing():
    table = np.loadtxt(HERE / "deep.csv", delimiter=",", skiprows=1)
    cycles = np.array([k for s, k, seed in DEEP])
    for aperture, label in [(4, "3x3"), (5, "central")]:
        for width in [7, 4, 9]:
            result = [fit(table, *event, width, aperture) for event in DEEP]
            times, depth, duration = np.asarray(result).T
            p, e = np.polyfit(cycles, times, 1)
            # Retrospective split. The two 2025 centers do not enter p_early.
            p_early = (times[1] - times[0])/53
            late = (times[2:] - times[1] - cycles[2:]*p_early)*1440
            if aperture == 4 and width == 7:
                print("Deep sector, cycle, fitted BTJD, peak loss (%), hours")
                for (s, k, _), (t, loss, hours) in zip(DEEP, result):
                    print(f"{s:3d} {k:3d} {t:.7f} {100*loss:.2f} {hours:.3f}")
                print("All four, O-C minutes", np.round((times-e-p*cycles)*1440, 3))
                print("Early spacing / 34.34617 d", round((times[1]-times[0])/34.34617, 5))
                print("2025 separation, days", round(times[3]-times[2], 7))
                print("Trigger phase after deep center", round(((TRIGGER-e)/p) % 1, 6))
                print("Deep cycle 34 prediction, BTJD", round(e+34*p, 6),
                      "geocentric UTC", utc(e+34*p))
                assert abs(p-PERIOD) < .000001
                print("Aperture, half-window h, 4-event P and E, early P, late O-C min")
            print(label, width, f"{p:.8f} {e:.7f} {p_early:.8f}", np.round(late, 3))


def shallow():
    raw = np.loadtxt(HERE / "shallow.csv", delimiter=",", skiprows=1)
    # Each row holds the expected and lost light at the same 25 pixels.
    scene = raw[:, 5:30] @ REMOVE
    loss = raw[:, 30:55] @ REMOVE
    depth = 100*(scene*loss).sum(1)/(scene*scene).sum(1)
    test = raw[:, 2] == 0
    assert list(zip(raw[test, 0], raw[test, 1])) == SHALLOW
    a = np.arange(81)*.05
    grid = np.array([(x, y) for y in a for x in a])
    r2 = (grid[:, :1]-X)**2 + (grid[:, 1:]-Y)**2
    spots = np.exp(-.5*r2/.70**2) @ REMOVE
    spots /= np.linalg.norm(spots, axis=1)[:, None]
    def peak(v):
        return grid[np.argmax(v @ spots.T, axis=1)]
    dist = np.linalg.norm(peak(scene[test]) - peak(loss[test]), axis=1)
    print("Shallow sector, cycle, prediction BTJD, clean core n, loss (%), offset pixels")
    for row, d, shift in zip(raw[test], depth[test], dist):
        s, k, _, n = row[:4]
        print(f"{s:3.0f} {k:3.0f} {TRIGGER+k*PERIOD:.6f} {n:2.0f} {d:.3f} {shift:.3f}")
    control = []
    for j in np.unique(raw[~test, 2]):
        use = raw[:, 2] == j
        assert list(zip(raw[use, 0], raw[use, 1])) == SHALLOW
        control.append(np.median(depth[use]))
    print("Median loss (%), shifts tested, maximum shifted median (%)",
          round(np.median(depth[test]), 4), len(control), round(max(control), 4))


def coverage():
    a = np.loadtxt(HERE / "coverage.csv", delimiter=",", skiprows=1)
    print("Deep recurrence tests: divisor, comparable extra windows, normal in both")
    for divisor in range(2, 11):
        rows = a[a[:, 0] == divisor]
        valid = (rows[:, 4] >= 2) & (rows[:, 5] >= 3) & (rows[:, 6] >= 3)
        print(divisor, sum(valid), sum(valid & (rows[:, 7] > .94) & (rows[:, 8] > .94)))


if __name__ == "__main__":
    timing()
    shallow()
    coverage()
