"""Rough interpretation checks for G1089_T01 (kept apart from the measurements).
(1) blackbody fit to the seven difference fluxes (2026-11-16/17 minus 2026-11-05) at the redshift of NGC 1433; absolute magnitudes at
    the candidate distances; (2) supernova templates (sncosmo; classes and peak-luminosity ranges of cls_fit.py) on a redshift grid:
    which (class, z, phase) reproduce the seven difference fluxes (chi-square with a 5% floor, amplitude free) with a peak M_B inside
    the class range.  The model difference is m(t2) - m(t1), t1 = t2 - 11.3 d (observer frame), so the rise is part of the fit.
usage: n1433_interp.py  -> work/transients2/n1433t1/interp.txt, sn_grid.csv   (no network)"""
import sys, os, warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sncosmo, cls_fit as cf
from scipy.optimize import minimize
W = "work/transients2/n1433t1/"; S = pd.read_csv(W + "summary.csv"); L = []; P = lambda s: (L.append(s), print(s))
filt = list(S.filt); lam = S.lam_um.values; d = S["diff"].values; e = np.hypot(S.diff_err.values, 0.05 * d); DT = 11.3; MWEBV = 0.0078
P("difference fluxes (nJy): " + " ".join("%s %.0f+-%.0f" % (f, a, b) for f, a, b in zip(filt, d, S.diff_err)))
al = np.polyfit(np.log(lam), np.log(np.clip(d, 1, None)), 1, w=d / S.diff_err.values); P("power law f_nu ~ lambda^%.2f (weighted, 0.62-2.1 um)" % al[0])
# (1) blackbody at z = 0.0036 through the Roman bandpasses
def bb(T, z=0.0036):
    out = []
    for f in filt:
        b = cf.band(f); w = np.linspace(b.minwave(), b.maxwave(), 200); tr = b(w); wr = w / (1 + z); fl = 1 / (wr ** 5 * np.expm1(1.43877688e8 / (wr * T)))   # f_lambda
        out.append(np.trapz(fl * tr * w, w) / np.trapz(tr / w, w))   # ~ mean f_nu
    return np.array(out)
def chi(T):
    m = bb(T); A = (d * m / e ** 2).sum() / (m ** 2 / e ** 2).sum(); return (((d - A * m) / e) ** 2).sum()
Ts = np.arange(3000, 30001, 250.0); c = np.array([chi(T) for T in Ts]); i = c.argmin(); ok = Ts[c < c.min() + 1]
P("blackbody at z=0.0036: T = %.0f K (chi2 %.1f for 5 dof; delta chi2 < 1: %.0f-%.0f K; delta chi2 < 4: %.0f-%.0f K); line emission (H-alpha lies in F062) is not modelled" % (Ts[i], c[i], ok.min(), ok.max(), Ts[c < c.min() + 4].min(), Ts[c < c.min() + 4].max()))
m62 = 31.4 - 2.5 * np.log10(d[0]); m62d = 31.4 - 2.5 * np.log10(S.f2.values[0])
for D in (8.0, 14.5, 18.6):
    mu = 5 * np.log10(D * 1e5); P("distance %.1f Mpc (modulus %.2f): M(F062) = %.2f from the difference flux (%.2f from the direct flux); projected distance from the nucleus (147.3 arcsec) %.1f kpc" % (D, mu, m62 - mu, m62d - mu, 147.3 / 206265 * D * 1e3))
# (2) supernova templates
rows = []; zs = np.array([0.02, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.65, 0.8, 0.95, 1.1, 1.25, 1.4])
det = [f for f, s in zip(filt, S.sn_diff) if s > 4.5]
def use(src, z, f):
    b = cf.band(f); return b.minwave() / (1 + z) >= src.minwave() and b.maxwave() / (1 + z) <= src.maxwave()
for cls, names in cf.TEMPLATES.items():
    for name in names:
        if name == "bb-bazin": continue
        src = sncosmo.get_source(name)
        shapes = [dict(x1=x, c=c_) for x in (-2.0, 0.0, 2.0) for c_ in (-0.2, 0.0, 0.2)] if cls == "Ia" else [dict(hostebv=h) for h in (0.0, 0.15, 0.4)]
        for z in zs:
            if not all(use(src, z, f) for f in det): continue
            fu = [k for k, f in enumerate(filt) if use(src, z, f)]
            for sh in shapes:
                if cls == "Ia": m = sncosmo.Model(src, effects=[sncosmo.F99Dust()], effect_names=["mw"], effect_frames=["obs"]); m.set(z=z, t0=0, mwebv=MWEBV, x1=sh["x1"], c=sh["c"]); amp = "x0"
                else: m = sncosmo.Model(src, effects=[sncosmo.CCM89Dust(), sncosmo.F99Dust()], effect_names=["host", "mw"], effect_frames=["rest", "obs"]); m.set(z=z, t0=0, mwebv=MWEBV, hostebv=sh["hostebv"]); amp = "amplitude"
                m.set(**{amp: 1.0}); m0 = sncosmo.Model(src); m0.set(z=z, t0=0, **({"x1": sh["x1"], "c": sh["c"]} if cls == "Ia" else {})); m0.set(**{amp: 1.0})
                try: pk = m0.source_peakabsmag("bessellb", "ab", cosmo=cf.COSMO)
                except Exception: continue
                ph = np.arange(src.minphase(), min(src.maxphase(), 60.0), 1.0) * (1 + z)       # observer days from model phase 0
                for t2 in ph:
                    f2 = np.array([m.bandflux(filt[k], t2, zp=31.4, zpsys="ab") for k in fu]); t1 = t2 - DT
                    f1 = np.array([m.bandflux(filt[k], t1, zp=31.4, zpsys="ab") if t1 / (1 + z) > src.minphase() else 0.0 for k in fu]); md = f2 - f1
                    if not np.isfinite(md).all() or (md <= 0).all(): continue
                    dd, ee = d[fu], e[fu]; A = (dd * md / ee ** 2).sum() / (md ** 2 / ee ** 2).sum()
                    if A <= 0: continue
                    x2 = (((dd - A * md) / ee) ** 2).sum(); MB = pk - 2.5 * np.log10(A)
                    rows.append(dict(cls=cls, template=name, z=z, phase_rest=t2 / (1 + z), chi2=x2, n=len(fu), MB_peak=MB, **sh))
G = pd.DataFrame(rows)
def inrange(r):
    if r.cls == "Ia": return abs((r.MB_peak + cf.ALPHA * r.x1 - cf.BETA * r.c) - cf.IA_MB0) <= cf.IA_HALF
    lo, hi = cf.MB_RANGE[r.cls]; return lo <= r.MB_peak <= hi
G["M_ok"] = G.apply(inrange, axis=1); G.to_csv(W + "sn_grid.csv", index=False, float_format="%.4f")
from scipy.stats import chi2 as c2
P(""); P("supernova templates against the 7 difference fluxes (amplitude, phase, redshift and shape/host dust free; 'ok' = peak M_B inside the class range):")
for cls in cf.TEMPLATES:
    g = G[G.cls == cls]
    if not len(g): continue
    b = g.loc[g.chi2.idxmin()]; go = g[g.M_ok]
    P("  %-4s best any luminosity: chi2 %.1f (n=%d) %s z=%.2f phase %+.0f d M_B(peak) %.1f" % (cls, b.chi2, b.n, b.template, b.z, b.phase_rest, b.MB_peak))
    if len(go):
        bo = go.loc[go.chi2.idxmin()]; thr = c2.isf(0.05, max(bo.n - 3, 1)); a = go[go.chi2 < thr]
        P("       best with class luminosity: chi2 %.1f (n=%d) %s z=%.2f phase %+.0f d M_B(peak) %.1f %s; acceptable (p>0.05 for n-3 dof) at z = %s, phases %s" % (bo.chi2, bo.n, bo.template, bo.z, bo.phase_rest, bo.MB_peak,
          {k: bo[k] for k in ("x1", "c", "hostebv") if k in bo and np.isfinite(bo[k])}, sorted(a.z.unique()) if len(a) else "none", ("%+.0f to %+.0f d" % (a.phase_rest.min(), a.phase_rest.max())) if len(a) else "-"))
    else: P("       no grid point has a peak luminosity inside the class range")
open(W + "interp.txt", "w").write("\n".join(L) + "\n")
