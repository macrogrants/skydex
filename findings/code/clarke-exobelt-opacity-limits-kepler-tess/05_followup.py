"""Follow-up checks.
 (1) Geometry sensitivity of the belt template (model only): if the true belt had another inclination,
     tilt or half-angle, what fraction of its opacity would the baseline template (gamma 15, i 80, tilt 0)
     return?  Computed as the least-squares amplitude of the baseline template fitted to the alternative
     curve on the planet's own time grid, with the planet-parameter derivatives projected out.
 (2) Independent reduction for the planets with the largest |z|: SAP flux instead of PDCSAP, and the
     detrending polynomial order fixed at 2; real transits only, compared with the main run's sigma_emp.
 (3) Ring versus belt for the same planets: an opaque, inclined flat ring (r_in = 0.6 r_out) fitted with the
     same linearised machinery; reports the chi-square of each one-amplitude model.
Usage: 05_followup.py [planet ...]   (default: the 4 largest |z| in work/exobelt/summary/limits.csv)
"""
import os, sys, json, re
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("MKL_NUM_THREADS", "1")
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pipeline as pl, beltmodel as bm, importlib
run3 = importlib.import_module("03_run"); W = run3.W


def ring_cloud(r_out, k, r_in_frac=0.6, inc_deg=80.0, tilt_deg=0.0, nr=24, nphi=240):
    """Opaque flat ring: weights are projected areas / pi."""
    i = np.radians(inc_deg)
    rr = (np.arange(nr) + 0.5) / nr * (1 - r_in_frac) * r_out + r_in_frac * r_out
    ph = (np.arange(nphi) + 0.5) * 2 * np.pi / nphi
    RR, PH = np.meshgrid(rr, ph)
    x0 = RR * np.cos(PH); y0 = RR * np.sin(PH) * np.cos(i)
    t = np.radians(tilt_deg)
    x = x0 * np.cos(t) - y0 * np.sin(t); y = x0 * np.sin(t) + y0 * np.cos(t)
    w = RR * (rr[1] - rr[0]) * (2 * np.pi / nphi) * abs(np.cos(i)) / np.pi
    keep = (x ** 2 + y ** 2) > k ** 2
    return x[keep], y[keep], w[keep]


def cloud_curve(T, cloud, k, T14, b, u1, u2):
    x, y, w = cloud
    aR = bm.aR_from_T14(T14, T.P, k, b)
    ph = 2 * np.pi * T.grid / T.P; X = aR * np.sin(ph); Y = b * np.cos(ph)
    out = np.zeros(T.grid.size); near = np.where(np.abs(X) < 1 + np.max(np.hypot(x, y)) + 1e-6)[0]
    norm = 1 - u1 / 3 - u2 / 6
    for c in np.array_split(near, max(1, near.size * x.size // 4_000_000 + 1)):
        rho2 = (X[c, None] + x[None, :]) ** 2 + (Y[c, None] + y[None, :]) ** 2
        ins = rho2 < 1; mu = np.sqrt(np.where(ins, 1 - rho2, 0.0))
        out[c] = np.where(ins, (1 - u1 * (1 - mu) - u2 * (1 - mu) ** 2) / norm, 0.0) @ w
    return bm.boxcar(out, T.nsub)


def geometry(names):
    rows = []
    for name in names:
        R = json.load(open(os.path.join(W, "runs", run3.slug(name) + ".json")))
        for tier, Tr in R["tiers"].items():
            if Tr["status"] != "ok": continue
            cfg = Tr["cfg"]; th = Tr["real"]["theta"]; u1, u2 = bm.q_to_u(th[3], th[4])
            T = bm.Templates(cfg["P"], cfg["Hm"] + cfg["Hb"], cfg["exp"])
            g = T.grid; sel = np.abs(g) <= cfg["Hm"]
            D = [T.planet(th[0] * (1 + 1e-3), th[1], th[2], u1, u2) - T.planet(th[0], th[1], th[2], u1, u2),
                 T.planet(th[0], th[1] * (1 + 1e-3), th[2], u1, u2) - T.planet(th[0], th[1], th[2], u1, u2)]
            D = np.array(D)[:, sel].T

            def perp(v):
                c, *_ = np.linalg.lstsq(D, v[sel], rcond=None); return v[sel] - D @ c
            for r in (cfg["r_grid"][0], cfg["r_grid"][-1]):
                base = perp(T.belt(th[0], th[1], th[2], u1, u2, r * cfg["k0"], gamma_deg=15, inc_deg=80, tilt_deg=0))
                for lab, kw in (("i=90", dict(gamma_deg=15, inc_deg=90, tilt_deg=0)), ("i=60", dict(gamma_deg=15, inc_deg=60, tilt_deg=0)),
                                ("tilt=23.5,i=90", dict(gamma_deg=15, inc_deg=90, tilt_deg=23.5)), ("tilt=45,i=90", dict(gamma_deg=15, inc_deg=90, tilt_deg=45)),
                                ("gamma=30", dict(gamma_deg=30, inc_deg=80, tilt_deg=0))):
                    alt = perp(T.belt(th[0], th[1], th[2], u1, u2, r * cfg["k0"], **kw))
                    rows.append(dict(planet=name, tier=tier, r_Rp=r, geometry=lab, returned_fraction=float(alt @ base / (base @ base)),
                                     shape_correlation=float(alt @ base / np.sqrt((alt @ alt) * (base @ base)))))
    G = pd.DataFrame(rows); G.to_csv(os.path.join(W, "summary", "geometry_sensitivity.csv"), index=False, float_format="%.4g")
    print(G.to_string())


def rerun(names):
    L = pd.read_csv(os.path.join(W, "summary", "limits.csv"))
    tg = pd.read_csv(os.path.join(W, "targets", "targets.csv")); ps = pd.read_csv(os.path.join(W, "targets", "pscomppars_transiting.csv"))
    rows = []
    for name in names:
        row = tg[tg.pl_name == name].iloc[0]; sib = run3.siblings_of(row, ps)
        lc = np.load(os.path.join(W, "lc", run3.slug(row.hostname) + "__" + row.cadence + ".npz"))
        R = json.load(open(os.path.join(W, "runs", run3.slug(name) + ".json")))
        for tier, Tr in R["tiers"].items():
            if Tr["status"] != "ok": continue
            cfg = Tr["cfg"]; cfg["siblings"] = [tuple(s) for s in cfg["siblings"]]
            Lt = L[(L.planet == name) & (L.tier == tier)].sort_values("r_Rp")
            for lab, use_sap, omax in (("SAP flux", True, 3), ("polynomial order 2 only", False, None)):
                t, f = pl.prepare_lc(lc, cfg, use_sap=use_sap)
                pl.ORDERS = (2,) if omax is None else (1, 2, 3)
                try:
                    r = pl.run(t, f, cfg)
                finally:
                    pl.ORDERS = (1, 2, 3)
                if r is None: continue
                chi = np.array(r["stats"]["all"]["chi0"])
                for i, (_, x) in enumerate(Lt.iterrows()):
                    rows.append(dict(planet=name, tier=tier, r_Rp=x.r_Rp, variant=lab, z_main=x.z, z_variant=(chi[i] - x.ctrl_mean) / x.sigma_emp, nwin=r["nwin"]))
    V = pd.DataFrame(rows); V.to_csv(os.path.join(W, "summary", "followup_variants.csv"), index=False, float_format="%.4g")
    print(V.to_string())


def ring_vs_belt(names):
    L = pd.read_csv(os.path.join(W, "summary", "limits.csv")); rows = []
    for name in names:
        R = json.load(open(os.path.join(W, "runs", run3.slug(name) + ".json")))
        Lp = L[L.planet == name]; x = Lp.loc[Lp.z.abs().idxmax()]; tier = x.tier
        Tr = R["tiers"][tier]; cfg = Tr["cfg"]; th = Tr["real"]["theta"]; u1, u2 = bm.q_to_u(th[3], th[4])
        d = np.load(os.path.join(W, "runs", run3.slug(name) + f"_{tier}_detail.npz"))
        T = bm.Templates(cfg["P"], cfg["Hm"] + cfg["Hb"], cfg["exp"])
        tau, res, sig = d["tau"], d["res"], d["sig"]
        free = [0, 1] + ([2] if Tr["real"]["mode"]["free"][2] else []) + ([3, 4] if Tr["real"]["mode"]["free"][3] else [])
        cols = []
        for j in free:
            tp = list(th); h = 1e-3 * max(abs(th[j]), 0.05); tp[j] += h
            cols.append(np.interp(tau, T.grid, (T.planet(tp[0], tp[1], tp[2], *bm.q_to_u(tp[3], tp[4])) - T.planet(th[0], th[1], th[2], u1, u2)) / h) / sig)
        D = np.array(cols).T; y = res / sig
        def fit(curve):
            A = np.column_stack([D, -np.interp(tau, T.grid, curve) / sig])
            c, *_ = np.linalg.lstsq(A, y, rcond=None); return c[-1], float(np.sum((y - A @ c) ** 2))
        c0, *_ = np.linalg.lstsq(D, y, rcond=None); chi_pl = float(np.sum((y - D @ c0) ** 2))
        ir = int(np.argmin(np.abs(np.array(cfg["r_grid"]) - x.r_Rp)))
        a_b, chi_b = fit(d["temps"][ir])
        best = None
        for r in cfg["r_grid"]:
            for inc in (45.0, 70.0, 85.0):
                a_r, chi_r = fit(cloud_curve(T, ring_cloud(r * cfg["k0"], th[0], inc_deg=inc), th[0], th[1], th[2], u1, u2))
                if best is None or chi_r < best[0]: best = (chi_r, r, inc, a_r)
        rows.append(dict(planet=name, tier=tier, r_belt_Rp=x.r_Rp, z=x.z, chi2_planet=chi_pl, dchi2_belt=chi_pl - chi_b, belt_amp=a_b,
                         dchi2_best_ring=chi_pl - best[0], ring_r_out_Rp=best[1], ring_inc=best[2], ring_opacity=best[3]))
    V = pd.DataFrame(rows); V.to_csv(os.path.join(W, "summary", "ring_vs_belt.csv"), index=False, float_format="%.5g")
    print(V.to_string())


if __name__ == "__main__":
    L = pd.read_csv(os.path.join(W, "summary", "limits.csv"))
    names = sys.argv[1:] or list(L.loc[L.groupby("planet").z.apply(lambda s: s.abs().idxmax())].sort_values("z", key=np.abs, ascending=False).planet.head(4))
    print("planets:", names)
    print("\n== geometry sensitivity"); geometry(names[:2] + [n for n in ("TOI-700 d",) if n not in names[:2] and os.path.exists(os.path.join(W, "runs", run3.slug(n) + ".json"))])
    print("\n== independent reductions"); rerun(names)
    print("\n== ring versus belt"); ring_vs_belt(names)
