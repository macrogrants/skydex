"""S00200: epoch light curve in every filter from the forced pixel photometry (24_forced_phot.py), model fits with
uncertainties, non-lensing alternatives, and the within-night slope test.

Epochs: exposures are grouped by filter and night; for F146 on 09-29/30 also by visit (10 visits).  The error of an
epoch is empirical: the same grouping is applied to every comparison star of similar flux, pairwise epoch differences
of those stars give sigma_pair(e, e'), and the per-epoch sigma follows from sigma_pair^2 = sigma_e^2 + sigma_e'^2
(least squares; when a filter has two epochs the pair variance is shared in proportion to 1 / number of exposures).  Trailed night-1 F146 exposures (lcproc.good_exposures
of the light-curve unit) are not used.

Models (flux per filter f, relative to that filter's 09-29/30 epoch or first epoch):
  PSPL         F_f(t) = Fs_f A(u(t)) + Fb_f,  u^2 = u0^2 + ((t-t0)/tE)^2 ; unblended: Fb_f = 0
  Gaussian     F_f(t) = B_f [1 + a_f exp(-(t-t0)^2 / 2 s^2)]            ; achromatic: a_f = a
  two-sided exponential (fast-rise/slow-decay allowed)  F_f(t) = B_f [1 + a_f h(t)], h = exp(-|t-t0|/tau_rise or tau_decay)
The per-filter linear parameters are solved by weighted least squares for every trial of the shape parameters
(non-negative), so chi2 is the profile over them.  Uncertainties: Metropolis MCMC over the shape parameters (flat priors
in t0, ln tE in [1, 1000] d, u0 in [0, 2]) and profile likelihood in tE.
Data sets:  R = Roman epochs only (night means);  RV = R + the 2010-2019 VVV baseline in Ks and H transferred to
F213 / F158 with the local Roman-VIRAC2 relation (28_s00200_virac.py).
Output: work/bulge/s00200/epochs_S00200.csv, fits_S00200.json, slope_S00200.json, lightcurve_S00200.png, mcmc_*.npy"""
import os, sys, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import lcproc as L
OUT = os.path.join(WORK, "s00200"); TID = sys.argv[1] if len(sys.argv) > 1 else "S00200"
O = pd.read_csv(os.path.join(OUT, f"forced_{TID}.csv")); Z = np.load(os.path.join(OUT, f"forced_{TID}.npz"), allow_pickle=True)
KZ = Z["keep"].item(); inner = Z["inner"]; it = int(Z["it"]); F04 = Z["F04"]; exps = Z["exp"]; dets = Z["det"]; filts = Z["filt"]; mjds = Z["mjd"]
kt = int(np.nonzero(inner == it)[0][0])
T0 = 61298.0
# ---- exposures not used: trailed night-1 F146 frames
bad = set()
if TID == "S00200":
    z1 = np.load(os.path.join(LC, "f0_n1_wfi03.npz")); g1 = L.good_exposures(z1)
    bad = {(e, "wfi03") for e, g in zip(z1["exp"], g1) if not g}
# ... and, in every filter, exposures whose zero point is > 0.75 mag fainter than the reference exposure of the filter
# (the trailed first exposure of each 09-15/16 visit loses most of the flux from a 0.4" aperture; astrometric rms 0.6-0.9 px)
O["used"] = [not (((r.exp, r.det) in bad and r.filt == "F146") or r.zp > 0.75) for r in O.itertuples()]
print("exposures not used (trailed):", O[~O.used][["filt", "exp", "det", "zp", "astrom_rms_px"]].round(2).values.tolist())
O["night"] = np.floor(O.mjd + 0.3).astype(int)


def groups(filt, by_visit=False):
    o = O[(O.filt == filt) & O.used]
    if by_visit:
        return [(f"{filt} {n} v{v}", g) for (n, v), g in o.groupby(["night", o.exp.str[:19]])]
    return [(f"{filt} {n}", g) for n, g in o.groupby("night")]


def epoch_table(filt, by_visit=False):
    """Epoch means of the target and of each comparison star (same exposures), relative to the reference exposure."""
    kz = KZ[filt]; E = list(kz["E"]); res = kz["res"]; sim = kz["sim"]
    G = groups(filt, by_visit); rows = []; cm = []
    for name, g in G:
        q = [E.index(int(np.nonzero((exps == r.exp) & (dets == r.det) & (filts == filt))[0][0])) for r in g.itertuples()]
        w = 1 / g.err.values ** 2
        ok = np.isfinite(g.dmag.values)
        if ok.sum() == 0:
            # non-detection: flux-space mean
            f = g.flux04_norm.values; fe = g.ferr_formal_norm.values
            rows.append(dict(name=name, filt=filt, mjd=g.mjd.mean(), n=len(g), dets=",".join(sorted(set(g.det))), dmag=np.nan, flux_norm=np.mean(f), flux_err_formal=np.sqrt(np.sum(fe ** 2)) / len(g), q=q))
        else:
            f = g.flux04_norm.values; fe = g.ferr_formal_norm.values
            rows.append(dict(name=name, filt=filt, mjd=g.mjd.mean(), n=len(g), dets=",".join(sorted(set(g.det))), dmag=-2.5 * np.log10(np.mean(f[ok])) + 2.5 * np.log10(O[(O.filt == filt) & O.is_ref].flux04_norm.iloc[0]),
                             flux_norm=np.mean(f), flux_err_formal=np.sqrt(np.sum(fe ** 2)) / len(g), q=q, scatter_within=np.std(g.dmag.values[ok]) if ok.sum() > 1 else np.nan))
        cm.append(-2.5 * np.log10(np.mean(10 ** (-0.4 * res[q]), 0)))
    Ep = pd.DataFrame(rows); cm = np.array(cm)                       # cm[epoch, comp]
    n = len(Ep); cs = cm[:, sim] if sim.sum() >= 8 else cm
    # per-epoch sigma from pairwise scatter of the comparison stars
    if n >= 2:
        pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
        v = np.array([(1.4826 * np.median(np.abs((cs[i] - cs[j]) - np.median(cs[i] - cs[j])))) ** 2 for i, j in pairs])
        if n == 2:                                                    # two epochs: share the pair variance in proportion to 1 / (number of exposures)
            wn = 1.0 / Ep.n.values.astype(float); s2 = v[0] * wn / wn.sum()
        else:
            A = np.zeros((len(pairs), n))
            for k, (i, j) in enumerate(pairs):
                A[k, i] = A[k, j] = 1
            from scipy.optimize import nnls
            s2 = nnls(A, v)[0]
            s2 = np.maximum(s2, 0.25 * np.min(v) / 2)                 # floor: no epoch better than half the best pair's share
        Ep["err"] = np.sqrt(s2 + 0.003 ** 2)
    else:                                                             # a single epoch in this filter: exposure errors of 24_forced_phot.py, averaged
        g = G[0][1]; Ep["err"] = float(np.sqrt(np.nanmean(g.err.values ** 2) / len(g)))
    Ep["nsim"] = int(sim.sum() if sim.sum() >= 8 else len(sim))
    return Ep, cm


EP = []; CM = {}
for filt in O.filt.unique():
    if filt not in KZ:
        continue
    Ep, cm = epoch_table(filt); EP.append(Ep); CM[filt] = cm
EP = pd.concat(EP, ignore_index=True)
# reference epoch per filter (09-29/30 if present, else the first): magnitudes relative to it
out = []
for filt, g in EP.groupby("filt"):
    ref = g[(g.mjd > 61312) & (g.mjd < 61314)]
    ref = ref.iloc[0] if len(ref) else g.sort_values("mjd").iloc[0]
    o = O[(O.filt == filt)].iloc[0]
    for r in g.itertuples():
        out.append(dict(filt=filt, epoch=r.name, mjd=r.mjd, days=r.mjd - T0, n_exp=r.n, detectors=r.dets, dmag_vs_ref=r.dmag - ref.dmag if np.isfinite(r.dmag) else np.nan, err=r.err if np.isfinite(r.dmag) else np.nan,
                        is_ref=bool(r.name == ref["name"]), ref_epoch=ref["name"], mag_ab_aper04=o.zp_abs - 2.5 * np.log10(r.flux_norm) if r.flux_norm > 0 else np.nan,
                        flux_norm=r.flux_norm, flux_err_formal=r.flux_err_formal, snr_formal=r.flux_norm / r.flux_err_formal,
                        maglim3_ab=o.zp_abs - 2.5 * np.log10(3 * r.flux_err_formal), scatter_within=getattr(r, "scatter_within", np.nan), n_similar_comp=r.nsim))
E = pd.DataFrame(out).sort_values(["filt", "mjd"]).reset_index(drop=True)
# F062 / F087 / F106: the source is too red to be seen (F129 - F158 = 2.7 mag at maximum); the forced flux there is at the
# level expected from the wings of bluer neighbours and is reported as a limit, not as a detection of the source
E["detected"] = (E.snr_formal > 5) & E.dmag_vs_ref.notna() & ~E.filt.isin(["F062", "F087", "F106"])
from astropy.time import Time
E["utc"] = Time(E.mjd.values, format="mjd").strftime("%Y-%m-%d %H:%M")
E.to_csv(os.path.join(OUT, f"epochs_{TID}.csv"), index=False)
pd.set_option("display.width", 250)
print(E[["filt", "utc", "mjd", "n_exp", "detectors", "dmag_vs_ref", "err", "mag_ab_aper04", "snr_formal", "maglim3_ab", "scatter_within", "n_similar_comp", "detected"]].round(3).to_string(index=False))
if TID != "S00200":
    sys.exit()

# ---------------------------------------------------------------- within-night F146 slope at pixel level
kz = KZ["F146"]; Eidx = list(kz["E"]); res = kz["res"]; sim = kz["sim"]
o2 = O[(O.filt == "F146") & (O.night == 61313) & O.used].copy()
q = [Eidx.index(int(np.nonzero((exps == r.exp) & (dets == r.det) & (filts == "F146"))[0][0])) for r in o2.itertuples()]
t = (o2.mjd.values - o2.mjd.values.mean())                      # days


def slope(dm):
    ok = np.isfinite(dm); c = np.polyfit(t[ok], dm[ok], 1); return -c[0] * 0.921 * 100, np.std(dm[ok] - np.polyval(c, t[ok]))   # % flux per day, rms mag


st, rmst = slope(o2.dmag.values)
sc = np.array([slope(res[q, k]) for k in range(res.shape[1])])
ss = sc[sim, 0] if sim.sum() >= 8 else sc[:, 0]
vis = o2.groupby(o2.exp.str[:19]).agg(t_h=("mjd", lambda v: (v.mean() - o2.mjd.min()) * 24), dmag=("dmag", "mean"), n=("dmag", "size"), sd=("dmag", "std")).sort_values("t_h")
SL = dict(n_exposures=int(len(o2)), span_h=float((o2.mjd.max() - o2.mjd.min()) * 24), slope_pct_per_day=float(st), rms_about_line_mag=float(rmst), comp_slope_sigma_pct_per_day=float(1.4826 * np.median(np.abs(ss - np.median(ss)))),
          comp_slope_median=float(np.median(ss)), n_comp=int(len(ss)), frac_comp_abs_slope_larger=float((np.abs(ss - np.median(ss)) >= abs(st - np.median(ss))).mean()),
          first_half_minus_second_half_mag=float(o2.dmag.values[t < 0].mean() - o2.dmag.values[t >= 0].mean()), visits=[[round(float(r.t_h), 3), round(float(r.dmag), 4), int(r.n), round(float(r.sd), 4)] for r in vis.itertuples()])
SL["slope_err_pct_per_day"] = SL["comp_slope_sigma_pct_per_day"]
print("within-night F146 slope (pixel level):", json.dumps({k: v for k, v in SL.items() if k != "visits"}))
print("visit means [h, dmag vs ref exposure, n, sd]:", SL["visits"])

# ---------------------------------------------------------------- data for the fits
VC = os.path.join(OUT, "virac_roman_calib.csv")
base = {}
VBP = os.path.join(OUT, "virac_baseline.json")
if os.path.exists(VBP):
    for f_, e_ in json.load(open(VBP)).get("roman_baseline_estimates", {}).items():
        # adopted = mean of the available estimates (VIRAC2 direct with colour term, VIRAC2 relative to the 1.26" neighbour,
        # UKIDSS GPS relative to that neighbour); error = their spread, the single-star scatter of the relation and the
        # error of the survey mean, in quadrature
        base[f_] = dict(mag=e_["adopted"], err=e_["adopted_err"], virac="Ks" if f_ == "F213" else "H", estimates={k: v for k, v in e_.items() if k not in ("adopted", "adopted_err")}, n=0)
print("VVV baselines transferred to Roman filters:", json.dumps(base))


def dataset(kind, filters=("F146", "F213", "F184", "F158", "F129", "F106")):
    """kind 'R' or 'RV'.  Returns list of (filt, t[days since T0], flux, err, is_baseline)."""
    D = []
    for filt in filters:
        g = E[(E.filt == filt) & E.detected]
        if not len(g):
            continue
        f = 10 ** (-0.4 * g.dmag_vs_ref.values); fe = 0.921 * g.err.values * f
        t_ = list(g.days.values); f = list(f); fe = list(fe); b = [False] * len(g)
        if kind == "RV" and filt in base and filt in ("F213", "F158"):
            mref = g[g.is_ref].mag_ab_aper04.iloc[0]
            fb = 10 ** (-0.4 * (base[filt]["mag"] - mref)); t_.append(-3000.0); f.append(fb); fe.append(0.921 * base[filt]["err"] * fb); b.append(True)
        D.append((filt, np.array(t_), np.array(f), np.array(fe), np.array(b)))
    return D


def A_pspl(t, p):
    t0, ltE, u0 = p[:3]; u = np.sqrt(u0 ** 2 + ((t - t0) / np.exp(ltE)) ** 2); return (u * u + 2) / (u * np.sqrt(u * u + 4))


def g_gauss(t, p):
    t0, ls, a = p[:3]; return 1 + a * np.exp(-0.5 * ((t - t0) / np.exp(ls)) ** 2)


def h_gauss(t, p):
    t0, ls = p[:2]; return np.exp(-0.5 * ((t - t0) / np.exp(ls)) ** 2)       # F = B_f + (B_f a_f) h: both linear terms >= 0


def g_exp(t, p):
    t0, ltr, ltd, a = p[:4]; return 1 + a * np.where(t < t0, np.exp(np.clip((t - t0) / np.exp(ltr), -700, 0)), np.exp(np.clip(-(t - t0) / np.exp(ltd), -700, 0)))


def h_exp(t, p):
    t0, ltr, ltd = p[:3]; return np.where(t < t0, np.exp(np.clip((t - t0) / np.exp(ltr), -700, 0)), np.exp(np.clip(-(t - t0) / np.exp(ltd), -700, 0)))


MODELS = {  # name: (shape function, two linear terms per filter?, bounds [(lo, hi)...], label)
    "pspl": (A_pspl, False, [(-200, 300), (np.log(1.0), np.log(1000.0)), (0.0, 2.0)]),
    "pspl_blend": (A_pspl, True, [(-200, 300), (np.log(1.0), np.log(1000.0)), (0.0, 2.0)]),
    "gauss": (g_gauss, False, [(-200, 300), (np.log(0.3), np.log(300.0)), (0.0, 1000.0)]),
    "gauss_colour": (h_gauss, True, [(-200, 300), (np.log(0.3), np.log(300.0))]),
    "exp2": (g_exp, False, [(-200, 300), (np.log(0.05), np.log(300.0)), (np.log(0.05), np.log(300.0)), (0.0, 1000.0)]),
    "exp2_colour": (h_exp, True, [(-200, 300), (np.log(0.05), np.log(300.0)), (np.log(0.05), np.log(300.0))]),
}


def chi2(p, D, name, detail=False):
    fn, two, bnd = MODELS[name]
    for v, (lo, hi) in zip(p, bnd):
        if not (lo <= v <= hi):
            return (np.inf, None) if detail else np.inf
    c2 = 0; lin = {}
    for filt, t, f, fe, b in D:
        a = fn(t, p); w = 1 / fe ** 2
        if two and len(t) >= 2:
            # f = Fs * a + Fb, both >= 0 (for the colour models: B + B a_f (h - 1), same algebra with h)
            S = np.array([[np.sum(w * a * a), np.sum(w * a)], [np.sum(w * a), np.sum(w)]]); y = np.array([np.sum(w * a * f), np.sum(w * f)])
            try:
                fs, fb = np.linalg.solve(S, y)
            except np.linalg.LinAlgError:
                fs, fb = np.sum(w * a * f) / np.sum(w * a * a), 0.0
            if fb < 0:
                fs, fb = np.sum(w * a * f) / np.sum(w * a * a), 0.0
            if fs < 0:
                fs, fb = 0.0, np.sum(w * f) / np.sum(w)
        else:
            fs, fb = np.sum(w * a * f) / np.sum(w * a * a), 0.0
        c2 += np.sum(w * (f - fs * a - fb) ** 2); lin[filt] = (float(fs), float(fb))
    return (c2, lin) if detail else c2


def npar(name, D):
    fn, two, bnd = MODELS[name]
    return len(bnd) + sum((2 if (two and len(d[1]) >= 2) else 1) for d in D)


def best(name, D, nstart=60, seed=0):
    """Best of nstart Nelder-Mead runs from random starts (800 iterations each), then a long polish of the winner."""
    from scipy.optimize import minimize
    rng = np.random.default_rng(seed); bnd = MODELS[name][2]; bestv = (np.inf, None)
    for k in range(nstart):
        p0 = np.array([rng.uniform(max(lo, -30), min(hi, 60)) if i == 0 else rng.uniform(lo, min(hi, 6 if i > 0 else hi)) for i, (lo, hi) in enumerate(bnd)])
        r = minimize(chi2, p0, args=(D, name), method="Nelder-Mead", options=dict(xatol=1e-3, fatol=1e-4, maxiter=800))
        if r.fun < bestv[0]:
            bestv = (r.fun, r.x)
    r = minimize(chi2, bestv[1], args=(D, name), method="Nelder-Mead", options=dict(xatol=1e-5, fatol=1e-7, maxiter=6000))
    return (r.fun, r.x) if r.fun <= bestv[0] else bestv


def mcmc(name, D, p0, nstep=60000, seed=1):
    rng = np.random.default_rng(seed); p = np.array(p0, float); c = chi2(p, D, name); n = len(p)
    step = np.array([0.5, 0.1, 0.03, 0.1][:n]); chain = np.zeros((nstep, n + 1)); acc = 0
    cov = np.diag(step ** 2)
    for i in range(nstep):
        if i in (2000, 6000, 12000):                                 # adapt the proposal to the chain so far (burn-in only)
            cc = np.cov(chain[max(0, i - 4000):i, :n].T) * 2.4 ** 2 / n
            if np.all(np.isfinite(cc)) and np.linalg.det(cc) > 0:
                cov = cc
        q = rng.multivariate_normal(p, cov); cq = chi2(q, D, name)
        if np.log(rng.uniform()) < -0.5 * (cq - c):
            p, c = q, cq; acc += 1
        chain[i, :n] = p; chain[i, n] = c
    return chain[15000:], acc / nstep


def summarize(x):
    return dict(median=float(np.median(x)), lo68=float(np.percentile(x, 16)), hi68=float(np.percentile(x, 84)), lo95=float(np.percentile(x, 2.5)), hi95=float(np.percentile(x, 97.5)))


FIT = dict(T0_mjd=T0, slope=SL, baselines=base)
t_n2 = float(E[(E.filt == "F146") & E.is_ref].days.iloc[0])
for kind in ("R", "RV"):
    D = dataset(kind)
    if kind == "RV" and not base:
        continue
    nd = sum(len(d[1]) for d in D)
    # filters with a single point and one free normalisation carry no information; count the constraining points
    FIT[kind] = dict(n_points=int(nd), filters={d[0]: int(len(d[1])) for d in D}, models={})
    print(f"\n=== data set {kind}: {nd} points in {len(D)} filters: " + ", ".join(f"{d[0]}:{len(d[1])}" for d in D))
    for name in MODELS:
        c, p = best(name, D)
        k = npar(name, D); _, lin = chi2(p, D, name, True)
        m = dict(chi2=float(c), npar=int(k), dof=int(nd - k), p=[float(v) for v in p], linear=lin)
        fn = MODELS[name][0]
        # predicted within-night slope of the model at the F146 09-29/30 epoch, % flux per day (source+blend)
        fs, fb = lin["F146"]; dt = 0.05
        f1, f2 = fs * fn(np.array([t_n2 - dt]), p)[0] + fb, fs * fn(np.array([t_n2 + dt]), p)[0] + fb
        m["pred_slope_pct_per_day"] = float((f2 - f1) / (2 * dt) / ((f1 + f2) / 2) * 100)
        if name.startswith("pspl"):
            m.update(t0_mjd=float(T0 + p[0]), tE_d=float(np.exp(p[1])), u0=float(p[2]), A_peak=float(A_pspl(np.array([p[0]]), p)[0]))
        FIT[kind]["models"][name] = m
        print(f"{name:13s} chi2 = {c:8.2f}  npar = {k:2d}  dof = {nd-k:2d}  p = {np.round(p,3)}  predicted F146 slope on 09-29/30 = {m['pred_slope_pct_per_day']:+.1f} %/day" + (f"  t0 = MJD {T0+p[0]:.2f}, tE = {np.exp(p[1]):.1f} d, u0 = {p[2]:.3f}, A_peak = {m['A_peak']:.2f}" if name.startswith("pspl") else ""))
    for name in ("pspl", "pspl_blend"):
        p0 = FIT[kind]["models"][name]["p"]
        ch = np.concatenate([mcmc(name, D, p0, seed=s)[0] for s in (1, 2, 3, 4)])
        np.save(os.path.join(OUT, f"mcmc_{kind}_{name}.npy"), ch.astype(np.float32))
        t0s, tEs, u0s = T0 + ch[:, 0], np.exp(ch[:, 1]), ch[:, 2]
        us = np.maximum(u0s, 1e-6); Apk = (us ** 2 + 2) / (us * np.sqrt(us ** 2 + 4))
        # predicted slope for every sample
        sl = np.zeros(len(ch)); idx = np.arange(0, len(ch), 40)
        for n_, i in enumerate(idx):
            _, lin = chi2(ch[i, :3], D, name, True); fs, fb = lin["F146"]
            f1, f2 = fs * A_pspl(np.array([t_n2 - 0.05]), ch[i])[0] + fb, fs * A_pspl(np.array([t_n2 + 0.05]), ch[i])[0] + fb
            sl[n_] = (f2 - f1) / 0.1 / ((f1 + f2) / 2) * 100
        sl = sl[:len(idx)]
        FIT[kind]["models"][name]["mcmc"] = dict(n=int(len(ch)), t0_mjd=summarize(t0s), tE_d=summarize(tEs), u0=summarize(u0s), A_peak=summarize(Apk), pred_slope_pct_per_day=summarize(sl), chi2_min_chain=float(ch[:, 3].min()))
        s_ = FIT[kind]["models"][name]["mcmc"]
        print(f"MCMC {kind} {name}: t0 = MJD {s_['t0_mjd']['median']:.2f} (+{s_['t0_mjd']['hi68']-s_['t0_mjd']['median']:.2f} -{s_['t0_mjd']['median']-s_['t0_mjd']['lo68']:.2f}; 95%: {s_['t0_mjd']['lo95']:.2f}..{s_['t0_mjd']['hi95']:.2f}),"
              f" tE = {s_['tE_d']['median']:.1f} d (68%: {s_['tE_d']['lo68']:.1f}..{s_['tE_d']['hi68']:.1f}; 95%: {s_['tE_d']['lo95']:.1f}..{s_['tE_d']['hi95']:.1f}),"
              f" u0 = {s_['u0']['median']:.3f} (68%: {s_['u0']['lo68']:.3f}..{s_['u0']['hi68']:.3f}; 95%: {s_['u0']['lo95']:.3f}..{s_['u0']['hi95']:.3f}), A_peak = {s_['A_peak']['median']:.2f} (68%: {s_['A_peak']['lo68']:.2f}..{s_['A_peak']['hi68']:.2f}),"
              f" predicted slope = {s_['pred_slope_pct_per_day']['median']:+.1f} (68%: {s_['pred_slope_pct_per_day']['lo68']:+.1f}..{s_['pred_slope_pct_per_day']['hi68']:+.1f}) %/day")
    # profile likelihood in tE for the unblended model
    prof = []
    for tE in np.r_[np.exp(np.linspace(np.log(3), np.log(300), 16)), np.arange(14, 26.01, 0.25)]:
        from scipy.optimize import minimize
        bb = np.inf
        for t0s_ in (18.0, 22.0, 26.0):
            for u0_ in (0.05, 0.2, 0.6):
                r = minimize(lambda x: chi2([x[0], np.log(tE), x[1]], D, "pspl"), [t0s_, u0_], method="Nelder-Mead", options=dict(xatol=1e-3, fatol=1e-4))
                bb = min(bb, r.fun)
        prof.append([float(tE), float(bb)])
    FIT[kind]["profile_tE_pspl"] = prof
    c0 = FIT[kind]["models"]["pspl"]["chi2"]; ok = [p_[0] for p_ in prof if p_[1] - c0 < 1.0]; ok2 = [p_[0] for p_ in prof if p_[1] - c0 < 4.0]
    print(f"profile likelihood (unblended): tE with dchi2<1: {min(ok) if ok else np.nan:.1f}..{max(ok) if ok else np.nan:.1f} d; dchi2<4: {min(ok2) if ok2 else np.nan:.1f}..{max(ok2) if ok2 else np.nan:.1f} d")
json.dump(FIT, open(os.path.join(OUT, f"fits_{TID}.json"), "w"), indent=1)
json.dump(SL, open(os.path.join(OUT, f"slope_{TID}.json"), "w"), indent=1)

# ---------------------------------------------------------------- figure
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
col = {"F062": "#7b3294", "F087": "#2166ac", "F106": "#4393c3", "F129": "#35978f", "F146": "#1b7837", "F158": "#a6761d", "F184": "#d95f02", "F213": "#b2182b"}
fig, ax = plt.subplots(1, 3, figsize=(16, 4.6), gridspec_kw=dict(width_ratios=[1.6, 1.6, 1]))
kind = "RV" if "RV" in FIT else "R"
tt = np.linspace(-5, 45, 600)
for a, name in zip(ax[:2], ("pspl", "gauss")):
    m = FIT[kind]["models"][name]; fn = MODELS[name][0]
    for filt, t, f, fe, b in dataset(kind):
        fs, fb = m["linear"][filt]
        a.errorbar(t[~b], f[~b] / fs, fe[~b] / fs, fmt="o", color=col[filt], ms=5, label=f"{filt} ({(~b).sum()} epochs)")
        if b.any():
            a.errorbar([-4], f[b] / fs, fe[b] / fs, fmt="s", mfc="none", color=col[filt], ms=6)
    a.plot(tt, fn(tt, m["p"]), "k-", lw=1)
    a.set_xlabel(f"days since MJD {T0:.0f} (open squares at -4: VVV 2010-2019 baseline)"); a.set_ylabel("flux / fitted baseline flux of the filter"); a.set_yscale("log")
    a.set_title(f"{name}: chi2 = {m['chi2']:.1f} for {m['dof']} dof ({kind} data)", fontsize=9); a.legend(fontsize=7)
a = ax[2]; v = np.array(SL["visits"])
a.errorbar(v[:, 0], 10 ** (-0.4 * v[:, 1]), 0.921 * v[:, 3] / np.sqrt(np.maximum(v[:, 2], 1)), fmt="o", color=col["F146"])
th = np.linspace(0, SL["span_h"], 10); mid = SL["span_h"] / 2
a.plot(th, np.mean(10 ** (-0.4 * v[:, 1])) * (1 + SL["slope_pct_per_day"] / 100 * (th - mid) / 24), "k-", lw=1, label=f"measured {SL['slope_pct_per_day']:+.1f} +- {SL['slope_err_pct_per_day']:.1f} %/day")
if "mcmc" in FIT[kind]["models"]["pspl"]:
    ps = FIT[kind]["models"]["pspl"]["mcmc"]["pred_slope_pct_per_day"]
    a.plot(th, np.mean(10 ** (-0.4 * v[:, 1])) * (1 + ps["median"] / 100 * (th - mid) / 24), "r--", lw=1, label=f"PSPL prediction {ps['median']:+.1f} ({ps['lo68']:+.1f}..{ps['hi68']:+.1f}) %/day")
a.set_xlabel("hours since first F146 exposure on 2026-09-29"); a.set_ylabel("F146 flux / reference exposure (visit means, pixel photometry)"); a.legend(fontsize=7)
fig.tight_layout(); fig.savefig(os.path.join(OUT, f"lightcurve_{TID}.png"), dpi=90)
