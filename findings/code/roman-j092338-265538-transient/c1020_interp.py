"""Rough interpretation checks for the program-1020 candidates C1020_T16 and C1020_T14 (kept apart from the measurements); adapted
from n1433_interp.py.
(1) power law and blackbody fit to the seven gained fluxes (2026-11-01 minus 2026-10-24) at z = 0 and, for C1020_T14, at the
    photometric redshift of the galaxy it sits on (0.47); absolute magnitude of the gained flux there; (2) supernova templates (sncosmo; classes and peak-luminosity ranges of cls_fit.py) on a redshift grid:
    which (class, z, phase) reproduce the seven difference fluxes (chi-square with a 5% floor, amplitude free) with a peak M_B inside
    the class range.  The model difference is m(t2) - m(t1), t1 = t2 - 7.70 d (observer frame), so the rise is part of the fit (for C1020_T14 the
    flux already present on 2026-10-24 may include the transient; the difference formulation allows for that).
usage: c1020_interp.py <id>  -> work/transients2/c1020_t/<id>/interp.txt, sn_grid.csv   (no network)"""
import sys, os, warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sncosmo, cls_fit as cf
from scipy.optimize import minimize
CID = sys.argv[1]; W = "work/transients2/c1020_t/%s/" % CID; ZH = {"C1020_T14": 0.467}.get(CID); S = pd.read_csv(W + "summary.csv"); L = []; P = lambda s: (L.append(s), print(s))
filt = list(S.filt); lam = S.lam_um.values; d = S["diff"].values; e = np.hypot(S.diff_err.values, 0.05 * d); DT = 7.70; MWEBV = 0.021
P("difference fluxes (nJy): " + " ".join("%s %.0f+-%.0f" % (f, a, b) for f, a, b in zip(filt, d, S.diff_err)))
gd = d > 2 * S.diff_err.values; al, alc = np.polyfit(np.log(lam[gd]), np.log(d[gd]), 1, w=(d / S.diff_err.values)[gd], cov="unscaled"); P("power law f_nu ~ lambda^(%.2f +- %.2f) (weighted, filters with gained flux above 2 sigma: %s)" % (al[0], np.sqrt(alc[0, 0]), ",".join(np.array(filt)[gd])))
# (1) blackbody at z = 0.0036 through the Roman bandpasses
def bb(T, z=0.0036):
    out = []
    for f in filt:
        b = cf.band(f); w = np.linspace(b.minwave(), b.maxwave(), 200); tr = b(w); wr = w / (1 + z); fl = 1 / (wr ** 5 * np.expm1(1.43877688e8 / (wr * T)))   # f_lambda
        out.append(np.trapz(fl * tr * w, w) / np.trapz(tr / w, w))   # ~ mean f_nu
    return np.array(out)
def chi(T):
    m = bb(T); A = (d * m / e ** 2).sum() / (m ** 2 / e ** 2).sum(); return (((d - A * m) / e) ** 2).sum()
from astropy.cosmology import FlatLambdaCDM
cos = FlatLambdaCDM(H0=70, Om0=0.3)
for z in ([0.0] + ([ZH] if ZH else [])):
    Ts = np.arange(3000, 60001, 500.0); c = np.array([sum(((d - ((d * bb(T, z) / e ** 2).sum() / (bb(T, z) ** 2 / e ** 2).sum()) * bb(T, z)) / e) ** 2) for T in Ts]); i = c.argmin(); ok = Ts[c < c.min() + 4]
    P("blackbody at z=%.2f: T = %.0f K (chi2 %.1f for 5 dof; delta chi2 < 4: %.0f-%.0f K%s)" % (z, Ts[i], c[i], ok.min(), ok.max(), "; the upper end is the grid limit: only a lower limit on T" if ok.max() >= 60000 else ""))
m62 = 31.4 - 2.5 * np.log10(d[0])
if ZH:
    for z in (0.37, 0.467, 0.56):
        mu = cos.distmod(z).value; P("z = %.3f (modulus %.2f, flat LCDM H0 70 Om 0.3): gained F062 flux %.2f AB -> M = %.2f at rest wavelength %.2f um (K term 2.5 log(1+z) = %.2f included); 1 arcsec = %.2f kpc" % (z, mu, m62, m62 - mu + 2.5 * np.log10(1 + z), 0.62 / (1 + z), 2.5 * np.log10(1 + z), cos.kpc_proper_per_arcmin(z).value / 60))
if not ZH:
    P("no redshift is known for this source; absolute magnitude of the gained F062 flux (%.2f AB) at assumed redshifts (flat LCDM H0 70 Om 0.3; K term 2.5 log(1+z) included):" % m62)
    for z in (0.1, 0.2, 0.3, 0.5, 0.7, 1.0, 1.5):
        mu = cos.distmod(z).value; P("  z = %.1f: modulus %.2f, M = %.1f at rest wavelength %.2f um; 1 arcsec = %.1f kpc" % (z, mu, m62 - mu + 2.5 * np.log10(1 + z), 0.62 / (1 + z), cos.kpc_proper_per_arcmin(z).value / 60))
# (2) supernova templates
rows = []; zs = np.array([0.02, 0.05, 0.1, 0.15, 0.2, 0.3, 0.37, 0.47, 0.56, 0.65, 0.8, 0.95, 1.1, 1.25, 1.4, 1.6, 1.8, 2.0])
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
P(""); P("supernova templates against the 7 gained fluxes (amplitude, phase, redshift and shape/host dust free; 'ok' = peak M_B inside the class range):")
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
    if ZH:
        gh = g[g.z.isin([0.37, 0.47, 0.56])]
        if len(gh):
            bh = gh.loc[gh.chi2.idxmin()]; goh = gh[gh.M_ok]; thr = c2.isf(0.05, max(int(bh.n) - 3, 1)); ah = goh[goh.chi2 < thr]
            P("       at the host photometric redshift (0.37, 0.47, 0.56): best chi2 %.1f (n=%d) %s z=%.2f phase %+.0f d M_B(peak) %.1f; with class luminosity and p>0.05: %s" % (bh.chi2, bh.n, bh.template, bh.z, bh.phase_rest, bh.MB_peak, ("z %s, phases %+.0f to %+.0f d, M_B %.1f to %.1f" % (sorted(ah.z.unique()), ah.phase_rest.min(), ah.phase_rest.max(), ah.MB_peak.min(), ah.MB_peak.max())) if len(ah) else ("none (best with class luminosity: chi2 %.1f)" % goh.chi2.min() if len(goh) else "none")))
open(W + "interp.txt", "w").write("\n".join(L) + "\n")
