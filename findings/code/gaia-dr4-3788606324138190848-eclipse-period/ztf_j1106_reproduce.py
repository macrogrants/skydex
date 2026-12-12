#!/usr/bin/env python3
"""Recompute the period, ephemeris and eclipse depth of Gaia DR4 3788606324138190848 (J110642.7-041013.5) from
photometry.csv alone. No network access. Needs numpy and astropy:

  uv run --no-project --with numpy --with astropy python ztf_j1106_reproduce.py photometry.csv
  python3 ztf_j1106_reproduce.py photometry.csv          (with numpy and astropy installed)
Runtime 6 to 9 minutes, memory under 1 GB.

photometry.csv holds every point used: 78 Gaia DR4 G transits and 67 ZTF points in zi and zr. All times are BJD_TDB
(ZTF at mid-exposure). A file that still labels its Gaia times BJD (TCB) is converted to TDB here (about 20 s).

Steps, each printed next to the number quoted in the entry:
  1. Gaia alone, blind: Lomb-Scargle periodogram from 0.2 h to 48 h (400,000 frequencies); the peak's p value is
     (k + 1) / 1001, with k the number of 1,000 shuffled light curves whose highest peak is at least as high.
  2. ZTF alone, blind: Lomb-Scargle from 0.02 d to 1.5 d (200,000 frequencies) on the zi and zr points, each band
     with its median removed; bootstrap scatter of the period. Shuffle control: 1,000 copies that keep each
     magnitude with its error, on the same frequency grid.
  3. Window tests: each data set searched only within 5% of the other's period (and of half and twice it), against
     1,000 shuffles. The same test at Gaia DR4's catalogued 25.081 min.
  4. Period from a two-harmonic fit to all three bands together (period grid of 0.05% around 191.2451 min, then a
     finer grid), with 300 bootstrap resamples within each band.
  5. Eclipses: per band, the out-of-eclipse level is the median of points more than 0.1 in phase from the eclipse;
     in-eclipse points are more than 0.5 mag fainter. Depth = median in-eclipse magnitude minus that level (a lower
     limit). A straight line through the in-eclipse times of Gaia G and ZTF zi against cycle number gives the
     ephemeris; 2,000 bootstrap resamples give its uncertainty and that of the first minimum of 2027. The eclipse
     full width is at least twice the largest distance of an in-eclipse point from the line.
Seeds are fixed, so two runs print the same numbers.
"""
import csv, sys
import numpy as np
from astropy.time import Time
from astropy.timeseries import LombScargle

P_GAIA_BLIND_MIN, P_ZTF_MIN, P_DR4_MIN = 191.2451, 191.2487, 25.081  # the periods the window tests are centred on
JD_2027 = 2461406.5
QUOTED = {"gaia_blind": "191.2451 min, power 0.0987, p 0.001", "ztf_blind": "191.2487 min, power 0.130",
          "ztf_shuffles": "p 0.001, highest shuffled peak 0.110", "ztf_boot": "0.11 s", "gaia_at_ztf": "p 0.001",
          "ztf_at_gaia": "p 0.001, best 191.2458 min", "gaia_at_dr4": "p 0.014", "harmonic": "191.24569 min +- 0.06 s",
          "linear": "191.24548 min +- 0.008 s", "t0": "2458418.86829", "points": "13 over 26,988 cycles", "oc": "2.32 min",
          "width": "11.1 min", "depth_g": "2.812 below 17.693, faintest 20.538", "depth_zi": "1.396 below 17.906, faintest 19.515",
          "first_2027": "2461406.54764 +- 2.1 min"}


def load(path):
    """{band: (time BJD_TDB, magnitude, error)} and the median TCB - TDB of the Gaia times in seconds."""
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    bands, shift = {}, 0.0
    for band in ("Gaia G", "ZTF zi", "ZTF zr"):
        sel = [r for r in rows if r["band"] == band]
        scales = {r["time_scale"] for r in sel}
        t = np.array([float(r["time"]) for r in sel])
        if scales == {"BJD (TCB)"}:
            tdb = Time(t, format="jd", scale="tcb").tdb.jd
            shift, t = float(np.median(t - tdb)) * 86400, tdb
        elif scales != {"BJD_TDB"}:
            raise SystemExit(f"{band}: unexpected time scale {scales}")
        bands[band] = (t, np.array([float(r["mag"]) for r in sel]), np.array([float(r["mag_err"]) for r in sel]))
    return bands, shift


def blind_search(t, m, e, freq, n_shuffles, rng):
    """Lomb-Scargle power (floating mean, weights 1/error^2) of the light curve and the highest peak of each of
    n_shuffles shuffled copies. Evaluated directly for all copies at once, 5,000 frequencies at a time: the same
    periodogram as astropy's LombScargle, without its FFT approximation, in about a minute instead of twenty."""
    order = [np.arange(len(t))] + [rng.permutation(len(t)) for _ in range(n_shuffles)]
    w = np.column_stack([1 / e[i] ** 2 for i in order])
    w /= w.sum(axis=0)
    y = np.column_stack([m[i] for i in order])
    wy = w * y
    Y = wy.sum(axis=0)
    YY = (wy * y).sum(axis=0) - Y ** 2
    x, power, tops = t - t.min(), [], np.zeros(len(order))
    for part in np.array_split(freq, max(1, len(freq) // 5000)):
        arg = 2 * np.pi * part[:, None] * x[None, :]
        cos, sin = np.cos(arg), np.sin(arg)
        C, S, C2, S2 = cos @ w, sin @ w, np.cos(2 * arg) @ w, np.sin(2 * arg) @ w
        YC, YS = cos @ wy - Y * C, sin @ wy - Y * S
        CC, SS, CS = 0.5 * (1 + C2) - C ** 2, 0.5 * (1 - C2) - S ** 2, 0.5 * S2 - C * S
        p = (SS * YC ** 2 + CC * YS ** 2 - 2 * CS * YC * YS) / (YY * (CC * SS - CS ** 2))
        power.append(p[:, 0])
        tops = np.maximum(tops, p.max(axis=0))
    return np.concatenate(power), tops[1:]


def window_test(t, m, e, p_min, seed):
    """Best peak within 5% of p_min, half and twice it; p from up to 1,000 shuffles (stops once 10 beat it)."""
    rng, span = np.random.default_rng(seed), float(t.max() - t.min())
    grids = []
    for mult in (0.5, 1.0, 2.0):
        f0 = 1440.0 / (p_min * mult)
        lo, hi = f0 / 1.05, f0 * 1.05
        grids.append(np.linspace(lo, hi, int(min(60000, max(200, (hi - lo) * span * 3)))))

    def best(mm, ee):
        ls, top = LombScargle(t, mm, ee), (0.0, None)
        for g in grids:
            power = ls.power(g, method="fast")
            i = int(np.argmax(power))
            if power[i] > top[0]:
                top = (float(power[i]), float(g[i]))
        return top
    power, freq = best(m, e)
    k = n = 0
    while n < 1000 and k < 10:
        idx = rng.permutation(len(t))
        k += best(m[idx], e[idx])[0] >= power
        n += 1
    return 1440.0 / freq, power, (k + 1) / (n + 1)


def design(t, period):
    ph = 2 * np.pi * t / period
    return np.column_stack([np.ones_like(t), np.cos(ph), np.sin(ph), np.cos(2 * ph), np.sin(2 * ph)])


def chi2_grid(bands, periods):
    """Summed chi-square of a two-harmonic model per band, for every trial period at once."""
    total = np.zeros(len(periods))
    for t, y, e in bands.values():
        ph = 2 * np.pi * t[None, :] / periods[:, None]
        A = np.stack([np.ones_like(ph), np.cos(ph), np.sin(ph), np.cos(2 * ph), np.sin(2 * ph)], axis=2) / e[None, :, None]
        b = y / e
        N, r = np.einsum("pni,pnj->pij", A, A), np.einsum("pni,n->pi", A, b)
        c = np.einsum("pij,pj->pi", np.linalg.pinv(N, hermitian=True), r)  # least squares, also when a resample is degenerate
        total += b @ b - 2 * np.einsum("pi,pi->p", r, c) + np.einsum("pi,pij,pj->p", c, N, c)
    return total


def harmonic_solution(bands):
    """Period (d) minimising the summed chi-square, and the time of the G-band model's minimum light."""
    p0 = P_GAIA_BLIND_MIN / 1440
    grid = np.linspace(p0 * (1 - 5e-4), p0 * (1 + 5e-4), 6001)
    i = int(np.argmin(chi2_grid(bands, grid)))
    fine = np.linspace(grid[max(i - 3, 0)], grid[min(i + 4, len(grid)) - 1], 601)
    period = float(fine[np.argmin(chi2_grid(bands, fine))])
    t, y, e = bands["Gaia G"]
    c, *_ = np.linalg.lstsq(design(t, period) / e[:, None], y / e, rcond=None)
    g = np.linspace(0, 1, 4000)
    phase = g[np.argmax(design(g * period, period) @ c)]  # faintest point of the model
    return period, (np.floor(np.median(t) / period) + phase) * period


def line(times, cycles):
    (t0, period), *_ = np.linalg.lstsq(np.column_stack([np.ones_like(cycles), cycles]), times, rcond=None)
    return t0, period


def row(label, rebuilt, quoted):
    print(f"  {label:44} {rebuilt:44} {quoted}")


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    bands, shift = load(sys.argv[1])
    tg, mg, eg = bands["Gaia G"]
    print("points: " + ", ".join(f"{b} {len(v[0])}" for b, v in bands.items()) + (f"; Gaia times converted from TCB to TDB: {shift:.2f} s" if shift else "; all times BJD_TDB"))
    print(f"  {'quantity':44} {'rebuilt':44} quoted in the entry")

    # 1. Gaia alone, blind
    span = float(tg.max() - tg.min())
    freq = np.linspace(24 / 48.0, 24 / 0.2, int(min(400000, (24 / 0.2) * span * 3)))
    power, tops = blind_search(tg, mg, eg, freq, 1000, np.random.default_rng(3))
    i = int(np.argmax(power))
    k = int(np.sum(tops >= power[i]))
    row("Gaia blind search, best period", f"{1440 / freq[i]:.4f} min, power {power[i]:.4f}, p {(k + 1) / 1001:.3f}", QUOTED["gaia_blind"])

    # 2. ZTF alone, blind (zi and zr together, each with its median removed)
    tz = np.concatenate([bands[b][0] for b in ("ZTF zi", "ZTF zr")])
    mz = np.concatenate([bands[b][1] - np.median(bands[b][1]) for b in ("ZTF zi", "ZTF zr")])
    ez = np.concatenate([bands[b][2] for b in ("ZTF zi", "ZTF zr")])
    fz = np.linspace(1 / 1.5, 1 / 0.02, 200000)
    pz = LombScargle(tz, mz, ez).power(fz)
    j = int(np.argmax(pz))
    row("ZTF blind search, best period", f"{1440 / fz[j]:.4f} min, power {pz[j]:.3f}", QUOTED["ztf_blind"])
    rng = np.random.default_rng(2)
    _, tops = blind_search(tz, mz, ez, fz, 1000, np.random.default_rng(5))
    row("  1,000 shuffles of (magnitude, error) pairs", f"p {(int(np.sum(tops >= pz[j])) + 1) / 1001:.3f}, highest shuffled peak {tops.max():.3f}", QUOTED["ztf_shuffles"])
    fb = np.linspace(fz[j] * 0.999, fz[j] * 1.001, 4000)
    boot = []
    for _ in range(60):
        idx = rng.integers(0, len(tz), len(tz))
        boot.append(1 / fb[np.argmax(LombScargle(tz[idx], mz[idx], ez[idx]).power(fb))])
    row("  bootstrap scatter of the ZTF period", f"{np.std(boot) * 86400:.2f} s", QUOTED["ztf_boot"])

    # 3. window tests
    p, w, pv = window_test(tg, mg, eg, P_ZTF_MIN, 1)
    row("Gaia within 5% of the ZTF period", f"p {pv:.3f}, best {p:.4f} min, power {w:.4f}", QUOTED["gaia_at_ztf"])
    p, w, pv = window_test(tz, mz, ez, P_GAIA_BLIND_MIN, 1106)
    row("ZTF within 5% of the Gaia period", f"p {pv:.3f}, best {p:.4f} min, power {w:.4f}", QUOTED["ztf_at_gaia"])
    p, w, pv = window_test(tg, mg, eg, P_DR4_MIN, 2)
    row("Gaia within 5% of Gaia DR4's 25.081 min", f"p {pv:.3f}, best {p:.4f} min, power {w:.4f}", QUOTED["gaia_at_dr4"])

    # 4. two-harmonic period from all bands (median removed per band)
    fit = {b: (t, m - np.median(m), e) for b, (t, m, e) in bands.items()}
    period_h, t_min_h = harmonic_solution(fit)
    rng = np.random.default_rng(1106)
    boot = []
    for _ in range(300):
        res = {}
        for b, (t, m, e) in fit.items():
            idx = rng.integers(0, len(t), len(t))
            res[b] = (t[idx], m[idx], e[idx])
        boot.append(harmonic_solution(res)[0])
    row("period, two-harmonic fit to Gaia + ZTF", f"{period_h * 1440:.5f} min +- {np.std(boot) * 86400:.2f} s", QUOTED["harmonic"])

    # 5. eclipses: depth per band, then a linear ephemeris through the in-eclipse times
    t_in, depth = [], {}
    for b, (t, m, e) in bands.items():
        phase = ((t - t_min_h) / period_h + 0.5) % 1.0 - 0.5
        level = float(np.median(m[np.abs(phase) > 0.1]))
        ecl = m > level + 0.5
        depth[b] = (int(ecl.sum()), level, float(np.median(m[ecl]) - level) if ecl.any() else None, float(m[ecl].max()) if ecl.any() else None)
        if b in ("Gaia G", "ZTF zi"):
            t_in.extend(t[ecl])
    t_in = np.array(t_in)
    cycles = np.round((t_in - t_min_h) / period_h)
    t0, period = line(t_in, cycles)
    oc = t_in - (t0 + cycles * period)
    rng = np.random.default_rng(1106)
    boot = []
    while len(boot) < 2000:
        idx = rng.integers(0, len(t_in), len(t_in))
        if len(np.unique(cycles[idx])) >= 3:
            boot.append(line(t_in[idx], cycles[idx]))
    boot = np.array(boot)
    n27 = np.ceil((JD_2027 - t0) / period)
    row("in-eclipse points (Gaia G + ZTF zi)", f"{len(t_in)} over {int(cycles.max() - cycles.min()):,} cycles "
        f"({depth['Gaia G'][0]} + {depth['ZTF zi'][0]}; ZTF zr {depth['ZTF zr'][0]})", QUOTED["points"])
    row("period, linear ephemeris", f"{period * 1440:.5f} min +- {np.std(boot[:, 1]) * 86400:.3f} s", QUOTED["linear"])
    row("time of minimum (BJD_TDB)", f"{t0:.5f} +- {np.std(boot[:, 0]) * 1440:.2f} min", QUOTED["t0"])
    row("observed minus computed, rms", f"{np.sqrt(np.mean(oc ** 2)) * 1440:.2f} min", QUOTED["oc"])
    row("eclipse full width, lower limit", f"{2 * np.abs(oc).max() * 1440:.1f} min", QUOTED["width"])
    for b, key in (("Gaia G", "depth_g"), ("ZTF zi", "depth_zi")):
        n, level, d, faint = depth[b]
        row(f"eclipse depth, {b} (mag)", f"{d:.3f} below {level:.3f}, faintest {faint:.3f}", QUOTED[key])
    row("first minimum of 2027 (BJD_TDB)", f"{t0 + n27 * period:.5f} +- {np.std(boot[:, 0] + n27 * boot[:, 1]) * 1440:.1f} min", QUOTED["first_2027"])


if __name__ == "__main__":
    main()
