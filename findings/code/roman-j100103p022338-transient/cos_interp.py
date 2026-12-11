"""Rough interpretation checks for the COSMOS candidates C1049_T07 / C1049_T08 (kept apart from the measurements).
Data per candidate: the two gained fluxes of 2026-12-08 (F062, F158; 12-08 minus the mean of the earlier epochs) and the change from
2026-10-24 to 2026-11-12 in each filter (for C1049_T07, whose 10-24 exposures touch a bad pixel, the direct 11-12 fluxes) = 4 numbers.
Supernova templates (sncosmo; classes and peak-luminosity ranges of cls_fit.py) on a redshift grid: which (class, z, phase) reproduce
them (chi-square with a 5% floor; amplitude and phase free) with a peak M_B inside the class range.  Epochs: t3, t2 = t3 - 26.04 d,
t1 = t3 - 44.62 d (observer frame).  Also absolute magnitudes at candidate redshifts.
With --rubin the Rubin difference fluxes of the same UT date (forced photometry served by the ALeRCE broker, cos_rubin.py; g, r, i, z on
2026-12-08, or 2026-12-07 where a band was not observed on 12-08; taken as the full flux of the new source) are added at the last epoch.
usage: cos_interp.py [--rubin]  -> work/transients2/cosmos_t/<id>_interp[_rubin].txt, <id>_sn_grid[_rubin].csv
(no network apart from sncosmo fetching its public bandpass and template files on first use)"""
import sys, os, warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sncosmo, cls_fit as cf
from scipy.stats import chi2 as c2
W = "work/transients2/cosmos_t/"; FILT = ["f062", "f158"]; D32, D31 = 26.04, 44.62; MWEBV = 0.016
ZREF = {"C1049_T07": [(0.758, "the z=0.758 radio galaxy 3.75 arcsec away"), (1.0, "the catalogued faint objects 1.1-2.6 arcsec away, photo-z 0.8-1.0")], "C1049_T08": [(0.7285, "the galaxy 0.85 arcsec away, zCOSMOS spectroscopic redshift")]}
zs = np.array([0.02, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7285, 0.758, 0.85, 1.0, 1.15, 1.3, 1.5, 1.75, 2.0])
RUB = "--rubin" in sys.argv; TAG = "_rubin" if RUB else ""
def bp(f): return sncosmo.get_bandpass(f) if f.startswith("lsst") else cf.band(f)
def use(src, z, f):
    b = bp(f); return b.minwave() / (1 + z) >= src.minwave() and b.maxwave() / (1 + z) <= src.maxwave()
for cid in ("C1049_T07", "C1049_T08"):
    G = pd.read_csv(W + cid + "_gained.csv").set_index("filt"); S = pd.read_csv(W + cid + "_summary.csv").set_index(["filt", "epoch"]); L = []; P = lambda s: (L.append(s), print(s))
    d3 = np.array([G.gain02[f] for f in FILT]); e3 = np.array([G.gain02_err[f] for f in FILT])
    if cid == "C1049_T07": d2 = np.array([S.flux[(f, "2026-11-12")] for f in FILT]); e2 = np.array([S.err[(f, "2026-11-12")] for f in FILT]); mode = "direct"
    else: d2 = np.array([S.flux[(f, "2026-11-12")] - S.flux[(f, "2026-10-24")] for f in FILT]); e2 = np.array([np.hypot(S.err[(f, "2026-11-12")], S.err[(f, "2026-10-24")]) for f in FILT]); mode = "diff"
    RB = []; dr = np.array([]); er = np.array([])
    if RUB:
        N = pd.read_csv(W + "rubin/" + cid + "_rubin_nightly.csv"); N = N[N.source == "forced"]
        for b in "griz":
            q = N[(N.band == b) & (N.date == "2026-12-08")]
            if not len(q): q = N[(N.band == b) & (N.date == "2026-12-07")]
            if len(q): RB.append(("lsst" + b, float(q.flux_njy.iloc[0]), float(q.err_njy.iloc[0]) * max(1.0, np.sqrt(q.chi2.iloc[0] / max(q.n.iloc[0] - 1, 1))), q.date.iloc[0]))
        dr = np.array([x[1] for x in RB]); er = np.array([np.hypot(x[2], 0.05 * x[1]) for x in RB])
    d = np.r_[d3, d2, dr]; e = np.r_[np.hypot(e3, 0.05 * d3), e2, er]
    if RUB: P("  Rubin difference fluxes added at the last epoch (nJy; errors scaled by the scatter within the night, 5%% floor added in the fit): %s" % " ".join("%s %.0f+-%.0f (%s)" % (a[4:], b, c, dd_[5:]) for a, b, c, dd_ in RB))
    P("%s: gained flux 2026-12-08 (nJy): %s ; 2026-11-12 %s: %s" % (cid, " ".join("%s %.0f+-%.0f" % (f, a, b) for f, a, b in zip(FILT, d3, e3)), "direct flux" if mode == "direct" else "minus 2026-10-24", " ".join("%s %.0f+-%.0f" % (f, a, b) for f, a, b in zip(FILT, d2, e2))))
    m3 = 31.4 - 2.5 * np.log10(d3)
    for z, why in ZREF[cid]:
        mu = cf.COSMO.distmod(z).value; P("  at z = %.4f (%s): distance modulus %.2f; M = m - DM + 2.5 log(1+z): %.2f at rest-frame %.2f um (F062), %.2f at %.2f um (F158); 1 arcsec = %.2f kpc" % (z, why, mu, m3[0] - mu + 2.5 * np.log10(1 + z), 0.62 / (1 + z), m3[1] - mu + 2.5 * np.log10(1 + z), 1.577 / (1 + z), cf.COSMO.kpc_proper_per_arcmin(z).value / 60))
    rows = []
    for cls, names in cf.TEMPLATES.items():
        for name in names:
            if name == "bb-bazin": continue
            try: src = sncosmo.get_source(name)
            except Exception: continue
            shapes = [dict(x1=x, c=c_) for x in (-2.0, 0.0, 2.0) for c_ in (-0.2, 0.0, 0.2)] if cls == "Ia" else [dict(hostebv=h) for h in (0.0, 0.15, 0.4)]
            for z in zs:
                if not all(use(src, z, f) for f in FILT + [x[0] for x in RB if x[0] != "lsstg"]): continue
                kr = [k for k, x in enumerate(RB) if use(src, z, x[0])]; rb = [RB[k][0] for k in kr]; sel = np.r_[np.arange(4), 4 + np.array(kr, int)].astype(int); dd, ee = d[sel], e[sel]
                for sh in shapes:
                    if cls == "Ia": m = sncosmo.Model(src, effects=[sncosmo.F99Dust()], effect_names=["mw"], effect_frames=["obs"]); m.set(z=z, t0=0, mwebv=MWEBV, x1=sh["x1"], c=sh["c"]); amp = "x0"
                    else: m = sncosmo.Model(src, effects=[sncosmo.CCM89Dust(), sncosmo.F99Dust()], effect_names=["host", "mw"], effect_frames=["rest", "obs"]); m.set(z=z, t0=0, mwebv=MWEBV, hostebv=sh["hostebv"]); amp = "amplitude"
                    m.set(**{amp: 1.0}); m0 = sncosmo.Model(src); m0.set(z=z, t0=0, **({"x1": sh["x1"], "c": sh["c"]} if cls == "Ia" else {})); m0.set(**{amp: 1.0})
                    try: pk = m0.source_peakabsmag("bessellb", "ab", cosmo=cf.COSMO)
                    except Exception: continue
                    def fl(t): return np.array([m.bandflux(f, t, zp=31.4, zpsys="ab") if t / (1 + z) > src.minphase() else 0.0 for f in FILT])
                    for t3 in np.arange(src.minphase(), min(src.maxphase(), 80.0), 1.0) * (1 + z):
                        f3, f2, f1 = fl(t3), fl(t3 - D32), fl(t3 - D31)
                        fr = np.array([m.bandflux(b, t3, zp=31.4, zpsys="ab") for b in rb]) if rb else np.array([])
                        md = np.r_[f3 - 0.5 * (f2 + f1), f2 if mode == "direct" else f2 - f1, fr]
                        if not np.isfinite(md).all() or (md[:2] <= 0).any(): continue
                        A = (dd * md / ee ** 2).sum() / (md ** 2 / ee ** 2).sum()
                        if A <= 0: continue
                        rows.append(dict(cls=cls, template=name, z=z, phase_rest=t3 / (1 + z), chi2=(((dd - A * md) / ee) ** 2).sum(), n=len(dd), MB_peak=pk - 2.5 * np.log10(A), **sh))
    R = pd.DataFrame(rows)
    def inrange(r):
        if r.cls == "Ia": return abs((r.MB_peak + cf.ALPHA * r.x1 - cf.BETA * r.c) - cf.IA_MB0) <= cf.IA_HALF
        lo, hi = cf.MB_RANGE[r.cls]; return lo <= r.MB_peak <= hi
    R["M_ok"] = R.apply(inrange, axis=1); R.to_csv(W + cid + "_sn_grid" + TAG + ".csv", index=False, float_format="%.4f"); R["thr"] = c2.isf(0.05, R.n - 2); thr = R.thr
    P("  supernova templates against the %d numbers (amplitude and phase free; redshift, shape and host dust on a grid; acceptable = chi-square probability > 0.05 for n - 2 degrees of freedom, chi2 < %.1f for n = %d; 'class luminosity' = peak M_B inside the class range):" % (R.n.max(), c2.isf(0.05, R.n.max() - 2), R.n.max()))
    for cls in cf.TEMPLATES:
        g = R[R.cls == cls]
        if not len(g): continue
        b = g.loc[g.chi2.idxmin()]; go = g[g.M_ok & (g.chi2 < g.thr)]
        P("    %-4s best at any luminosity: chi2 %.1f (n=%d), %s z=%.2f phase %+.0f d, M_B(peak) %.1f" % (cls, b.chi2, b.n, b.template, b.z, b.phase_rest, b.MB_peak))
        if len(g[g.M_ok]): bo = g[g.M_ok].loc[g[g.M_ok].chi2.idxmin()]; P("         best with class luminosity: chi2 %.1f (n=%d), %s z=%.2f phase %+.0f d, M_B(peak) %.1f" % (bo.chi2, bo.n, bo.template, bo.z, bo.phase_rest, bo.MB_peak))
        if len(go): P("         acceptable with class luminosity at z = %s ; phases %+.0f to %+.0f d (rest frame, relative to the template's reference epoch)" % (", ".join("%g" % x for x in sorted(go.z.unique())), go.phase_rest.min(), go.phase_rest.max()))
        else: P("         no acceptable grid point with a peak luminosity inside the class range")
        for z, why in ZREF[cid]:
            gz = go[np.isclose(go.z, z)]
            P("         at z = %g: %s" % (z, "acceptable; phases %+.0f to %+.0f d, peak M_B %.1f to %.1f" % (gz.phase_rest.min(), gz.phase_rest.max(), gz.MB_peak.min(), gz.MB_peak.max()) if len(gz) else "not acceptable with class luminosity"))
    open(W + cid + "_interp" + TAG + ".txt", "w").write("\n".join(L) + "\n"); print()
