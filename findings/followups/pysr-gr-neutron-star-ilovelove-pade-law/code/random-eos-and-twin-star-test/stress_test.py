"""Stress test of the two-variable I-Love-Love law on random equations of state and twin-star branches.

usage: python3 stress_test.py --dataset <ns_gr_dataset.csv written by the finding's reproduce_gr_ns_laws.py> [--out results.json]
"""
import argparse, itertools, json, sys, warnings
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
from scipy.integrate import solve_ivp
warnings.filterwarnings("ignore")
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "code" / "pysr-gr-neutron-star-ilovelove-pade-law"))
import eos_library as EL
from tov_solver import solve_star_rho0

A_N = 2 ** 1.4 / 5; C0 = 2 ** .2 / 20 ** (1 / 7); C1 = ((21 - 2 * np.pi ** 2) / (9 * np.pi ** 2)) ** (1 / 7) / ((15 - np.pi ** 2) / (3 * np.pi ** 2)) ** .2
def law2(L2, L3, p=(15.162289, 39.387006, 2.464710, 1.934855, 2.738660)):      # frozen constants from the finding
    u = L2 ** .2; x = L3 ** (1 / 7) / u; k0, k1, a, b, c = p
    return 4 + (A_N * (1 - (k0 + k1 / u) * (x - C0) * (x - C1)) * u ** 5 + a * u ** 4) / (u ** 3 + b * u ** 2 + c * (x / C0) ** 2)
def law1(L2, p=(2.399792, 1.831456, 3.264677)): u = L2 ** .2; a, b, c = p; return 4 + (A_N * u ** 5 + a * u ** 4) / (u ** 3 + b * u ** 2 + c)
def yy17(L2): x = np.log(L2); return np.exp(1.496 + .05951 * x + .02238 * x ** 2 - 6.953e-4 * x ** 3 + 8.345e-6 * x ** 4)

def polytrope(g, lo=(33.9, 1.6, 1.2, 1.2), hi=(35.0, 4.8, 4.8, 4.8)): return EL.PiecewisePolytropeEoS("r", *[g.uniform(a, b) for a, b in zip(lo, hi)])
def first_branch(seed):
    g = np.random.default_rng(seed); kind = "random hadronic" if seed % 2 == 0 else "random hybrid"
    for _ in range(80):
        try:
            e = polytrope(g)
            if seed % 2: e = EL.HybridPhaseTransitionEoS("h", e, g.uniform(3.5e14, 9e14), g.uniform(.2, 1.6), g.uniform(.4, 1.))
            rows, M = [], 0
            for rho in np.geomspace(3e14, 3.5e15, 22):
                s = solve_star_rho0(e, rho, rtol=1e-8, atol=1e-10)
                if s["M_sun"] <= M or s["max_cs2"] > 1: break
                M = s["M_sun"]
                if M > .9: rows.append((kind, seed, M, s["R_km"], s["I_bar"], s["Lambda2"], s["Lambda3"]))
            if M > 1.97 and len(rows) >= 4: return rows
        except Exception: continue
    return []
def third_family(seed):                                                       # stars on a second stable branch after a strong phase transition
    g = np.random.default_rng(10_000 + seed)
    for _ in range(60):
        try:
            e = EL.HybridPhaseTransitionEoS("t", polytrope(g, (34.2, 2, 2, 2), (34.9, 4.5, 4.5, 4)), g.uniform(3.5e14, 8e14), g.uniform(.9, 2.2), 1.)
            A = np.array([[s[k] for k in ("M_sun", "R_km", "I_bar", "Lambda2", "Lambda3", "max_cs2")] for s in (solve_star_rho0(e, r, rtol=1e-7, atol=1e-9) for r in np.geomspace(3.5e14, 6e15, 45))])
            dM = np.diff(A[:, 0]); j = np.where(dM < -1e-4)[0]
            if not len(j): continue
            sel = [i + 1 for i in np.where(dM > 1e-4)[0] if i >= j[0] and A[i + 1, 5] <= 1 + 1e-9 and A[i + 1, 0] > .9]
            if len(sel) >= 3 and A[sel, 0].max() >= 1.8: return [("third family", seed, *A[i, :5]) for i in sel]
        except Exception: continue
    return []
def independent(e, rho):                                                      # separate solver: linear radius grid, second-order H equation, exterior frame-dragging match
    pc = e.p_of_rho0(rho * EL.RHO_CGS_TO_KM2); r0 = 1e-3; ec = e.eps_of_p(pc)
    def f(r, Y):
        m, lp, H, b, wb, dw = Y; p = np.exp(lp); ep, de = e.eps_of_p(p), e.deps_dp(p); F = 1 / (1 - 2 * m / r); nu = 2 * (m + 4 * np.pi * r ** 3 * p) * F / r ** 2
        d2H = -b * (2 / r + F * (2 * m / r ** 2 + 4 * np.pi * r * (p - ep))) - H * (-6 * F / r ** 2 + 4 * np.pi * F * (5 * ep + 9 * p + (ep + p) * de) - nu ** 2)
        return [4 * np.pi * r * r * ep, -(ep + p) * nu / 2 / p, b, d2H, dw, -(4 / r) * dw + 4 * np.pi * r * (ep + p) * F * dw + 16 * np.pi * (ep + p) * F * wb]
    ev = lambda r, Y: Y[1] - np.log(pc * 1e-13); ev.terminal = True
    s = solve_ivp(f, (r0, 60), [4 / 3 * np.pi * r0 ** 3 * ec, np.log(pc), r0 ** 2, 2 * r0, 1., 16 * np.pi / 5 * (ec + pc) * r0], method="LSODA", rtol=1e-10, atol=1e-14, events=ev, max_step=.02)
    R = s.t[-1]; m, _, H, b, wb, dw = s.y[:, -1]; C = m / R; y = R * b / H; J = R ** 4 * dw / 6; I = J / (wb + 2 * J / R ** 3)
    k2 = 8 * C ** 5 / 5 * (1 - 2 * C) ** 2 * (2 + 2 * C * (y - 1) - y) / (2 * C * (6 - 3 * y + 3 * C * (5 * y - 8)) + 4 * C ** 3 * (13 - 11 * y + C * (3 * y - 2) + 2 * C * C * (1 + y)) + 3 * (1 - 2 * C) ** 2 * (2 - y + 2 * C * (y - 1)) * np.log(1 - 2 * C))
    return I / m ** 3, 2 / 3 * k2 / C ** 5

T = {"1": lambda x, w: 1 + 0 * x, "x": lambda x, w: x, "w": lambda x, w: w, "x2": lambda x, w: x * x, "xw": lambda x, w: x * w, "w2": lambda x, w: w * w, "x3": lambda x, w: x ** 3, "x2w": lambda x, w: x * x * w, "xw2": lambda x, w: x * w * w, "w3": lambda x, w: w ** 3}
def basis(v, a, b): x, w = np.log(a), 5 / 7 * np.log(b) - np.log(a); return np.stack([T[k](x, w) for k in v], -1)
def best_poly(k, a, b, i):                                                    # best k-term cubic in (ln L2, ln L3), same inputs and training stars as the law
    o = []
    for v in itertools.combinations(T, k):
        if v[0] == "1": B = basis(v, a, b); c = np.linalg.lstsq(B, np.log(i), rcond=None)[0]; o.append((np.sqrt(np.mean((B @ c - np.log(i)) ** 2)), v, c))
    return min(o, key=lambda t: t[0])

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--dataset", type=Path, required=True); ap.add_argument("--out", type=Path); ap.add_argument("--jobs", type=int, default=8); a = ap.parse_args()
    d = pd.read_csv(a.dataset); OUT = {"solver": {}, "table": {}}
    cat = EL.build_eos_catalog()
    for n in ("SLy", "APR4", "H4"):
        for rho in (8e14, 1.2e15): i, l = independent(cat[n], rho); s = solve_star_rho0(cat[n], rho); OUT["solver"][f"{n} {rho:.1e}"] = [i / s["I_bar"] - 1, l / s["Lambda2"] - 1]
    print("independent solver, largest fractional difference in I and Lambda2:", np.abs(list(OUT["solver"].values())).max(0))
    with Pool(a.jobs) as p: rows = [x for f, n in ((first_branch, 240), (third_family, 72)) for l in p.imap_unordered(f, range(n), chunksize=2) for x in l]
    r = pd.DataFrame(rows, columns=["set", "seed", "M", "R", "I", "L2", "L3"]); t = d[d.split == "train"]; P = best_poly(5, t.Lambda2.values, t.Lambda3.values, t.I_bar.values)
    sets = {k: (v.Lambda2.values, v.Lambda3.values, v.I_bar.values, 0) for k, v in d.groupby("split")}; sets.update({k: (v.L2.values, v.L3.values, v.I.values, v.seed.nunique()) for k, v in r.groupby("set")})
    print(f"{'stars':18s} {'N':>5s} {'EoS':>4s}  RMS/max error in I-bar (%): two-variable law, same-input 5p log-polynomial, one-variable law, YY17")
    for k, (x, y, i, n) in sets.items():
        E = [100 * (m / i - 1) for m in (law2(x, y), np.exp(basis(P[1], x, y) @ P[2]), law1(x), yy17(x))]; OUT["table"][k] = dict(N=len(x), eos=n, **{m: [float(np.sqrt(np.mean(e ** 2))), float(np.abs(e).max())] for m, e in zip(("law2", "poly5", "law1", "yy17"), E)})
        print(f"{k:18s} {len(x):5d} {n:4d}  " + "  ".join(f"{np.sqrt(np.mean(e ** 2)):.3f}/{np.abs(e).max():.2f}" for e in E))
    OUT["lambda3_precision"] = {}
    for M in (1.2, 1.4, 1.8):
        s = t[(t.M_sun - M).abs() < .05]; h = 1e-4; g = np.median(np.abs(np.log(law2(s.Lambda2, s.Lambda3 * (1 + h)) / law2(s.Lambda2, s.Lambda3)) / h)); OUT["lambda3_precision"][M] = float(.3 / g); print(f"M={M}: Lambda3 error that moves I-bar by 0.3%: {.3 / g:.1f}%")
    if a.out: a.out.write_text(json.dumps(OUT, indent=1))
