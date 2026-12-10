"""Step 28: limb-darkened transit fit for a candidate (own numerical model, quadratic law, integrated over each exposure), on the
QLP sectors with cadence <= 10 min. The method follows the sibling batch (tess-dropped-signal-vetting 31_transitfit.py): on a grid of
impact parameters b the radius ratio k, stellar density and mid-time are optimised, with a Gaussian prior on log density from the
TIC mass and radius (0.2 dex); solutions within delta chi-square 9 of the best (chi-square scaled by the reduced chi-square when
that exceeds 1) are "allowed". Output: allowed b range, radius range, whether a non-grazing solution (b + k <= 1) is allowed.
Model check (run with no arguments): uniform-source depth equals k^2, and the limb-darkened mid-transit depth matches the
small-planet formula k^2 I(0)/<I> to 1 per cent.
Usage: 28_fit.py <tic> <deep dir with lc_<tic>.npz and deep.csv> <Rstar> <Mstar> <Teff>"""
import sys, json, csv, os, numpy as np
from scipy.optimize import least_squares
NR = 600; RG = (np.arange(NR) + 0.5) / NR
def occulted(z, k, u1, u2):
    """fraction of stellar flux hidden by a dark disc of radius k at centre distance z (array), quadratic limb darkening"""
    mu = np.sqrt(1 - RG ** 2); I = 1 - u1 * (1 - mu) - u2 * (1 - mu) ** 2; tot = np.sum(I * 2 * np.pi * RG) / NR
    z = np.atleast_1d(np.abs(z))[:, None]; r = RG[None, :]
    with np.errstate(invalid="ignore", divide="ignore"):
        c = (r ** 2 + z ** 2 - k ** 2) / (2 * r * z)
    al = np.where(r + z <= k, np.pi, np.where(np.abs(r - z) >= k, 0.0, np.arccos(np.clip(c, -1, 1))))
    al = np.where((z < 1e-9) & (r <= k), np.pi, al)
    return np.sum(I[None, :] * 2 * r * al, axis=1) / NR / tot
def light(dt, P, k, b, a, u1, u2, cad_d, ns):
    off = (np.arange(ns) + 0.5) / ns - 0.5; out = np.zeros(len(dt))
    for o in off:
        x = a * np.sin(2 * np.pi * (dt + o * cad_d) / P); z = np.sqrt(x ** 2 + b ** 2); m = (z < 1 + k) & (np.cos(2 * np.pi * (dt + o * cad_d) / P) > 0)
        if m.any(): out[m] -= occulted(z[m], k, u1, u2)
    return out / ns
if len(sys.argv) == 1:
    print("uniform depth / k^2:", float(occulted(0.0, 0.1, 0, 0)[0]) / 0.01); u1, u2 = 0.4, 0.22
    print("limb-darkened centre depth / small-planet formula:", float(occulted(0.0, 0.05, u1, u2)[0]) / (0.0025 / (1 - u1 / 3 - u2 / 6))); sys.exit()
tic, d, R, M, Teff = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
C = {r["tic"]: r for r in csv.DictReader(open(os.path.join(d, "deep.csv")))}[tic]; P, t0, dur = float(C["P"]), float(C["t0"]), float(C["box_dur_d"])
z = np.load(os.path.join(d, "lc_%s.npz" % tic)); T, F, SC = z["t"], z["f"].astype(float), z["sc"]; rho_tic = M / R ** 3
u1 = float(np.interp(Teff, [3000, 3500, 4000, 4500, 5000, 5500, 6000, 6500, 7000], [0.45, 0.50, 0.55, 0.50, 0.44, 0.39, 0.33, 0.28, 0.24])); u2 = 0.22
S = []
for s in np.unique(SC):
    m = SC == s; t = T[m]; f = F[m]; cad = float(np.median(np.diff(t))) * 1440
    if cad > 11 or len(t) < 300: continue
    S.append((int(s), cad, t, f))
E_, Tm = [], []        # mid-time per sector at fixed P, then a straight line
for sec, cad, t, f in S:
    n0 = round((np.median(t) - t0) / P); sh = np.arange(-0.15, 0.1501, 0.002); sn = []
    for x in sh:
        ph = ((t - t0 - x + 0.5 * P) % P) - 0.5 * P; i = np.abs(ph) < 0.5 * dur; o = (np.abs(ph) > dur) & (np.abs(ph) < 3 * dur)
        sn.append((f[o].mean() - f[i].mean()) / (f[o].std() / np.sqrt(max(i.sum(), 1))) if i.sum() > 3 and o.sum() > 6 else 0)
    E_.append(n0); Tm.append(t0 + n0 * P + sh[int(np.argmax(sn))])
if len(S) >= 2: P, t0 = [float(x) for x in np.polyfit(E_, Tm, 1)]
tt, yy, ee, cc = [], [], [], []
for sec, cad, t, f in S:
    dt = ((t - t0 + 0.5 * P) % P) - 0.5 * P; k = np.abs(dt) < max(4 * dur, 0.3); oot = k & (np.abs(dt) > 1.5 * dur)
    sig = 1.4826 * np.median(np.abs(f[oot] - np.median(f[oot]))); tt.append(dt[k]); yy.append(f[k] / np.median(f[oot]) - 1); ee.append(np.full(k.sum(), sig)); cc.append(np.full(k.sum(), round(cad, 1)))
tt, yy, ee, cc = map(np.concatenate, (tt, yy, ee, cc)); cads = sorted(set(cc))
def model(k, b, lrho, dt0):
    a = 4.2066 * (10 ** lrho * P ** 2) ** (1 / 3); out = np.zeros(len(tt))
    if b >= a: return out
    for c in cads:
        m = cc == c; out[m] = light(tt[m] - dt0, P, k, b, a, u1, u2, c / 1440, 3 if c < 5 else 7)
    return out
def fit(b, k0=None):
    best = None
    for kk in ([k0] if k0 else []) + [0.08, 0.15, 0.3]:
        fn = lambda p: np.r_[(yy - model(abs(p[0]), b, p[1], p[2]) - p[3]) / ee, (p[1] - np.log10(rho_tic)) / 0.2]
        r = least_squares(fn, [kk, np.log10(rho_tic), 0.0, 0.0], x_scale=[0.02, 0.1, 0.002, 1e-3], diff_step=1e-3); c2 = float((r.fun ** 2).sum())
        if best is None or c2 < best[0]: best = (c2, abs(r.x[0]), r.x[1], r.x[2])
    return best
grid = np.unique(np.round(np.r_[np.arange(0.0, 1.301, 0.1), np.arange(0.75, 1.0, 0.05)], 2)); res = []; k0 = None
for b in grid:
    c2, k, lr, dt0 = fit(b, k0); k0 = k; res.append(dict(b=float(b), chi2=round(c2, 1), k=round(k, 4), rp_rjup=round(k * R * 9.731, 2), rho_solar=round(10 ** lr, 2), grazing=bool(b + k > 1)))
cmin = min(r["chi2"] for r in res); n = len(tt); red = cmin / (n - 4)
for r in res: r["dchi2"] = round((r["chi2"] - cmin) / max(red, 1.0), 1)
ok = [r for r in res if r["dchi2"] < 9]; bst = min(res, key=lambda r: r["chi2"]); ng = [r for r in ok if not r["grazing"]]
out = dict(tic=int(tic), sectors_used=[s[0] for s in S], n_points=int(n), P=P, t0=t0, u=[u1, u2], rho_tic_solar=round(rho_tic, 2), reduced_chi2=round(red, 2), best=bst,
           allowed_b=[min(r["b"] for r in ok), max(r["b"] for r in ok)], allowed_rp_rjup=[min(r["rp_rjup"] for r in ok), max(r["rp_rjup"] for r in ok)],
           allowed_k=[min(r["k"] for r in ok), max(r["k"] for r in ok)], non_grazing_allowed=bool(ng), non_grazing_rp_rjup=[min(r["rp_rjup"] for r in ng), max(r["rp_rjup"] for r in ng)] if ng else None,
           allowed_rho_solar=[min(r["rho_solar"] for r in ok), max(r["rho_solar"] for r in ok)], grid=res)
json.dump(out, open(os.path.join(d, "fit_%s.json" % tic), "w"), indent=1); print(json.dumps({k_: v for k_, v in out.items() if k_ != "grid"}))
