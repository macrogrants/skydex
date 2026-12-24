#!/usr/bin/env python3
"""TYC 8557-81-1: period, aliases, amplitude and cross-mission phase check.

Inputs (same folder): tess_30min.csv (sector,btjd,mag,n) and gaia_dr4_g.csv (btjd,mag,mag_err).
Needs only numpy. Writes results.json and phase_curve.csv.
Model: per-sector offset + linear + quadratic trend, plus a 2-harmonic Fourier signal.
"""
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
P_START = 2.546          # centre of the fine TESS search
load = lambda f: np.genfromtxt(os.path.join(HERE, f), delimiter=",", names=True)

def harm(t, P, n=2):
    w = 2 * np.pi * np.asarray(t)[:, None] / P * np.arange(1, n + 1)
    return np.hstack([np.sin(w), np.cos(w)])

def amp(c, P, n=2):
    y = harm(np.linspace(0, P, 1000), P, n) @ c
    return float(np.ptp(y))

def detrend(s, t, m):
    """Project each sector's quadratic trend out of any columns."""
    qs = []
    for k in np.unique(s):
        i = np.where(s == k)[0]; x = (t[i] - t[i].mean()) / 13
        q, _ = np.linalg.qr(np.c_[np.ones_like(x), x, x**2]); qs.append((i, q))
    def f(A):
        A = np.array(A, float)
        for i, q in qs: A[i] -= q @ (q.T @ A[i])
        return A
    return f

def power(freqs, t, m, proj, n=2):
    """Fraction of variance removed by an n-harmonic signal."""
    if n == 1 and len(t) < 500:          # closed-form 2x2 solution, all frequencies at once
        w = 2 * np.pi * np.outer(freqs, t); y = m - m.mean()
        S = np.sin(w); C = np.cos(w); S -= S.mean(1, keepdims=True); C -= C.mean(1, keepdims=True)
        ss, cc, sc, sy, cy = (S*S).sum(1), (C*C).sum(1), (S*C).sum(1), S @ y, C @ y
        return (cc*sy**2 - 2*sc*sy*cy + ss*cy**2) / (ss*cc - sc**2) / (y @ y)
    y = proj(m); y0 = y @ y; out = np.empty(len(freqs))
    for j, f in enumerate(freqs):
        X = proj(harm(t, 1 / f, n)); c = np.linalg.lstsq(X, y, rcond=None)[0]
        out[j] = 1 - ((y - X @ c) ** 2).sum() / y0
    return out

def peaks(freqs, p, k=3):
    i = np.where((p[1:-1] > p[:-2]) & (p[1:-1] > p[2:]))[0] + 1
    i = i[np.argsort(p[i])[::-1][:k]]
    return [[round(1 / freqs[a], 5), round(float(p[a]), 3)] for a in i]

T = load("tess_30min.csv"); G = load("gaia_dr4_g.csv")
s, t, m = T["sector"], T["btjd"], T["mag"]; tg, mg, eg = G["btjd"], G["mag"], G["mag_err"]
R = {}

# 1. TESS alone: fine search, bootstrap over sectors
proj = detrend(s, t, m)
f = np.arange(1 / P_START - .004, 1 / P_START + .004, 1 / (t.max() - t.min()) / 12)
R["tess_top_peaks_P_power"] = pk = peaks(f, power(f, t, m, proj))
P = pk[0][0]
R["tess_n"], R["tess_baseline_d"] = len(t), round(float(np.ptp(t)), 1)

# 2. per-sector amplitude and odd/even test at twice the period
A, D = {}, []
for k in np.unique(s):
    i = s == k; pr = detrend(s[i], t[i], m[i]); y = pr(m[i])
    c = np.linalg.lstsq(pr(harm(t[i], P)), y, rcond=None)[0]; A[int(k)] = round(1e3 * amp(c, P), 1)
    c4 = np.linalg.lstsq(pr(harm(t[i], 2 * P, 4)), y, rcond=None)[0]
    g = np.linspace(0, 1, 1000, endpoint=False); z = harm(g * 2 * P, 2 * P, 4) @ c4
    # brightest point of the mean cycle, then compare the two half-cycles there
    zz = z[:500] + z[500:]; j = np.argmin(zz); D.append(1e3 * (z[j] - z[j + 500]))
R["tess_full_amplitude_mmag_by_sector"] = A
R["tess_full_amplitude_mmag_median"] = round(float(np.median(list(A.values()))), 1)
R["odd_minus_even_maximum_mmag"] = [round(float(np.mean(D)), 2), round(float(np.std(D, ddof=1) / len(D) ** .5), 2)]

# 3. Gaia alone: blind 0.02-5 c/d search
pg = lambda M: (lambda y: y - y.mean(0))(np.array(M, float))
fg = np.arange(.02, 5, 1 / np.ptp(tg) / 10)
g1 = power(fg, tg, mg, pg, 1); R["gaia_blind_top_peaks_P_power"] = peaks(fg, g1)
R["gaia_power_at_tess_aliases"] = [[q[0], round(float(power([1 / q[0]], tg, mg, pg, 1)[0]), 3)] for q in pk]
rng = np.random.default_rng(1)
R["gaia_shuffled_max_power_of_100"] = round(max(float(power(fg, tg, rng.permutation(mg), pg, 1).max()) for _ in range(100)), 3)
Xg = np.c_[np.ones_like(tg), harm(tg, P)]
c = np.linalg.lstsq(Xg, mg, rcond=None)[0]; R["gaia_full_amplitude_mmag"] = round(1e3 * amp(c[1:], P), 1)
R["gaia_n"] = len(tg)
b = []
for _ in range(500):
    i = rng.integers(0, len(tg), len(tg)); b.append(1e3 * amp(np.linalg.lstsq(Xg[i], mg[i], rcond=None)[0][1:], P))
R["gaia_full_amplitude_err_mmag"] = round(float(np.std(b)), 1)

# 4. period uncertainties: bootstrap Gaia points, and TESS sectors, around the main peak
fn = np.linspace(1 / P - .00025, 1 / P + .00025, 401)
b = []
for _ in range(300):
    i = rng.integers(0, len(tg), len(tg)); b.append(1 / fn[np.argmax(power(fn, tg[i], mg[i], pg, 1))])
R["gaia_period_d"] = [round(1 / float(fn[np.argmax(power(fn, tg, mg, pg, 1))]), 5), round(float(np.std(b)), 5)]
# per-sector pieces of the normal equations make the sector bootstrap cheap
ks = np.unique(s); fn = np.linspace(1 / P - .00015, 1 / P + .00015, 121); y = proj(m); E = []
for f0 in fn:
    X = proj(harm(t, 1 / f0)); E.append([(X[s == k].T @ X[s == k], X[s == k].T @ y[s == k]) for k in ks])
def best(pick):
    v = []
    for e in E:
        A_ = sum(e[j][0] for j in pick); B_ = sum(e[j][1] for j in pick); v.append(B_ @ np.linalg.solve(A_, B_))
    return 1 / fn[np.argmax(v)]
b = [best(rng.integers(0, len(ks), len(ks))) for _ in range(100)]
R["tess_period_d"] = [round(float(best(range(len(ks)))), 5), round(float(np.std(b)), 5)]

# 5. phase agreement of the two missions at the Gaia period (brightness maximum = phase 0)
P0 = R["gaia_period_d"][0]
T0 = 58000 - 56999.5
def model(tt, mm, pr):
    c = np.linalg.lstsq(pr(harm(tt - T0, P0)), pr(mm), rcond=None)[0]
    g = np.linspace(0, 1, 2000, endpoint=False); return c, g[np.argmin(harm(g * P0, P0) @ c)]
ct, pt = model(t, m, proj); cg, pg0 = model(tg, mg, pg)
R["max_light_phase_difference_gaia_minus_tess_cycles"] = round(float((pg0 - pt + .5) % 1 - .5), 3)
R["phase0_btjd"] = round(float(T0 + pt * P0), 3)

# phase curves for plotting: TESS in 50 bins, every Gaia point
X = harm(t - T0, P0); r = proj(m) - proj(X) @ ct + X @ ct; ph = ((t - R["phase0_btjd"]) / P0) % 1
rows = [["TESS", round((j + .5) / 50, 3), round(float(np.median(r[(ph * 50).astype(int) == j])), 5),
         round(float(np.std(r[(ph * 50).astype(int) == j]) / np.sqrt(((ph * 50).astype(int) == j).sum())), 5)] for j in range(50)]
Xg = np.c_[np.ones_like(tg), harm(tg - T0, P0)]; z = np.linalg.lstsq(Xg, mg, rcond=None)[0][0]
rows += [["Gaia", round(float(a), 4), round(float(b_ - z), 5), round(float(e), 5)] for a, b_, e in sorted(zip(((tg - R["phase0_btjd"]) / P0) % 1, mg, eg))]
with open(os.path.join(HERE, "phase_curve.csv"), "w") as o:
    o.write("mission,phase,dmag,err\n"); o.writelines(",".join(map(str, q)) + "\n" for q in rows)
json.dump(R, open(os.path.join(HERE, "results.json"), "w"), indent=1); print(json.dumps(R, indent=1))
