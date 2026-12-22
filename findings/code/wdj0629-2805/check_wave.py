"""WDJ0629-2805: fit one slow wave to Gaia, ATLAS and ZTF. Usage: python check_wave.py FOLDER

lightcurves.csv: brightness in percent (Gaia: visit means; ATLAS: nightly difference flux over 275 uJy in c
and 263 uJy in o; ZTF: nightly means, comparison stars subtracted). other_white_dwarfs.csv: best period and
strength F of the same Gaia fit for 17,273 other white dwarfs of G 17.3 to 18.2.
"""
import sys
import numpy as np
import pandas as pd

d = pd.read_csv(sys.argv[1] + "/lightcurves.csv")
rng = np.random.default_rng(1)


def wave(t, p):
    a = 2 * np.pi * (t - 2020) / p
    return np.c_[np.cos(a), np.sin(a)]


def base(q):
    """one level per telescope or field; for ATLAS also a parabola (motion of the star) and a yearly term"""
    t = q.year.values
    m = [(q.group == g).values * 1.0 for g in q.group.unique()]
    if q["filter"].iloc[0].startswith("ATLAS"):
        m += [t - 2020, (t - 2020) ** 2, *wave(t, 1.0).T]
    return np.array(m).T


def solve(m, y, e):
    u = m / e[:, None]
    x = np.linalg.lstsq(u, y / e, rcond=None)[0]
    return x, ((y / e - u @ x) ** 2).sum(), np.linalg.pinv(u.T @ u)


def load(star, filters):
    out = []
    for f in filters:
        q = d[(d.star == star) & (d["filter"] == f)]
        t, y, e, b = q.year.values, q.percent.values, q.error.values, base(q)
        red = min(solve(np.c_[b, wave(t, p)], y, e)[1] for p in (1.7, 1.75, 1.8, 1.85)) / (len(y) - b.shape[1] - 2)
        out.append([f, t, y, e * max(1, red**0.5), b])
    return out


PH = np.arange(0, 2 * np.pi, np.pi / 90)
U = np.array([np.cos(PH), np.sin(PH)])


CACHE = {}


def parts(s, p):
    """per filter: chi2 of a free wave, its (cos, sin) heights and their inverse covariance"""
    out = []
    for f, t, y, e, b in s:
        key = (f, len(t), t[0], e[0], round(p, 6))
        if key not in CACHE:
            q, r = np.linalg.qr(np.c_[b, wave(t, p)] / e[:, None])
            ri = np.linalg.inv(r)
            CACHE[key] = q, ri[-2:], np.linalg.inv(ri[-2:] @ ri[-2:].T)
        q, ri, w = CACHE[key]
        z = y / e
        h = q.T @ z
        out.append((z @ z - h @ h, ri @ h, w))
    return out


def one_clock(s, p):
    """same period and phase in every filter, height free: chi2, phase, heights, errors"""
    tot, h = 0, []
    for c, x, w in parts(s, p):
        q = (U * (w @ U)).sum(0)
        a = np.maximum((w @ x) @ U / q, 0)
        tot = tot + c + x @ w @ x - 2 * a * ((w @ x) @ U) + a * a * q
        h.append((a, q**-0.5))
    k = tot.argmin()
    return tot[k], PH[k], [(a[k], s_[k]) for a, s_ in h]


def scan(s, grid, clock=False):
    c = np.array([one_clock(s, p)[0] if clock else sum(r[0] for r in parts(s, p)) for p in grid])
    ok = grid[c < c.min() + 1]
    return grid[c.argmin()], ok.min(), ok.max(), c.min()


ALL = ["Gaia G", "ATLAS c", "ATLAS o", "ZTF g", "ZTF r"]
s = load("target", ALL)
wide, fine = 1 / np.arange(1 / 5, 4, 0.01), np.arange(1.60, 2.0, 0.002)
for lab, i in (("Gaia alone", [0]), ("ATLAS alone", [1, 2]), ("ZTF alone", [3, 4])):
    sub = [s[k] for k in i]
    c0 = sum(solve(b, y, e)[1] for f, t, y, e, b in sub)
    p, lo, hi, c = scan(sub, fine)
    w = scan(sub, wide)
    print(f"{lab:12s} period {p:.2f} yr ({lo:.2f} to {hi:.2f}), chi2 gain {c0 - c:.0f}; best of 0.25 to 5 yr: {w[0]:.2f}")
for star in ("star 1", "star 2"):
    sub = load(star, ALL[1:3])
    c0 = sum(solve(b, y, e)[1] for f, t, y, e, b in sub)
    print(f"ATLAS comparison {star}: chi2 gain at 1.75 yr {c0 - sum(r[0] for r in parts(sub, 1.75)):.0f}")

f, t, y, e, b = s[0]
c0, cy, cw = solve(b, y, e)[1], solve(np.c_[b, wave(t, 1.0)], y, e)[1], solve(np.c_[b, wave(t, 1.82)], y, e)[1]
print(f"Gaia chi2: constant {c0:.0f}, one-year wave {cy:.0f}, 1.82-year wave {cw:.0f}")
for lab, k in (("ATLAS before 2020.1", d.year < 2020.1), ("ATLAS after 2020.1", d.year > 2020.1),
               ("ATLAS telescope 03a", d.group == "03a"), ("ATLAS telescope 04a", d.group == "04a")):
    for f in ("ATLAS c", "ATLAS o"):
        q = d[(d.star == "target") & (d["filter"] == f) & k]
        q = q[q.groupby("group").year.transform("size") > 8]
        t, y, e, b = q.year.values, q.percent.values, q.error.values, base(q)
        x, c, v = solve(np.c_[b, wave(t, 1.75)], y, e)
        k2 = c / (len(y) - len(x))
        h, eh = np.hypot(*x[-2:]), np.sqrt(k2 * v[-1, -1])
        print(f"  {lab} {f[-1]}: {len(y)} nights, half-height {h:.1f} +- {eh:.1f}%, maximum {2020 + np.arctan2(x[-1], x[-2]) / 2 / np.pi * 1.75:.2f}")

P, lo, hi, c1 = scan(s, fine, True)
_, ph, h = one_clock(s, P)
free = sum(r[0] for r in parts(s, P))
print(f"One clock: period {P:.3f} yr ({lo:.3f} to {hi:.3f}); chi2 {c1:.0f}, with a free phase in every filter {free:.0f}")
print("  half-height, percent: " + "; ".join(f"{f[0]} {a:.1f} +- {e:.1f}" for f, (a, e) in zip(s, h)))
print("  each filter's own time of maximum: " + ", ".join(
    f"{f[0]} {2020 + np.arctan2(x[1], x[0]) / 2 / np.pi * P:.2f}" for f, (c, x, w) in zip(s, parts(s, P))))

# simulated stars on the strict clock: the residuals are moved in half-year blocks, so slow scatter is kept
grid, wgrid, G, J, A, Z = np.arange(1.60, 2.0, 0.01), 1 / np.arange(1 / 2.3, 1 / 1.4, 0.004), [], [], [], []
mod = []
for (f, t, y, e, b), (a, _) in zip(s, h):
    m = a * np.cos(2 * np.pi * (t - 2020) / P - ph)
    x = solve(b, y - m, e)[0]
    mod.append((m, y - m - b @ x))
for _ in range(1000):
    sim = []
    for (f, t, y, e, b), (m, r) in zip(s, mod):
        k = np.floor(t * 2).astype(int)
        sign = dict(zip(np.unique(k), rng.choice([-1, 1], len(np.unique(k)))))
        sim.append([f, t, m + r * np.array([sign[j] for j in k]), e, b])
    G.append(scan(sim[:1], grid)[0])
    J.append(scan(sim, grid[(grid > 1.68) & (grid < 1.82)], True)[0])
    A.append(scan(sim[1:3], wgrid)[0])
    Z.append(scan(sim[3:], wgrid)[0])
pg = scan(s[:1], fine)[0]
print(f"1000 simulated stars: period error of Gaia alone {np.std(G):.3f} yr, ATLAS alone {np.std(A):.3f}, "
      f"ZTF alone {np.std(Z):.3f}, all on one clock {np.std(J):.3f}; "
      f"Gaia this far off ({pg - P:+.2f} yr) in {100 * np.mean(np.abs(np.array(G) - P) >= pg - P - 0.005):.0f}%")

o = pd.read_csv(sys.argv[1] + "/other_white_dwarfs.csv")
q = s[0]
e = d[(d.star == "target") & (d["filter"] == "Gaia G")].error.values
c0 = solve(q[4], q[2], e)[1]
c = min(solve(np.c_[q[4], wave(q[1], 1 / f)], q[2], e)[1] for f in np.arange(1 / 5, 1 / 0.2, 0.02))
F = (c0 - c) / (c / (len(e) - 4))
near = o[o.period_yr.between(1.4, 2.3)].F.max()
top = o[o.F > 60]
print(f"Gaia wave strength F {F:.0f}; other white dwarfs: {len(o)}, stronger: {(o.F > F).sum()} "
      f"(periods {o[o.F > F].period_yr.tolist()} yr), 99.9% below {o.F.quantile(.999):.0f}, highest near this period {near:.0f}; "
      f"{top.period_yr.between(.258, .272).sum()} of the {len(top)} above 60 lie at 0.26 to 0.27 yr")
