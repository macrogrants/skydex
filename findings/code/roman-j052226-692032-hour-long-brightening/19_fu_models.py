#!/usr/bin/env python
"""Follow-up step 19 (task 4): models of the wfi04 46793 event with uncertainties.

(i)  Finite-source point-lens with linear limb darkening and blending.  Exact uniform-disc magnification by
     lens-centred polar integration (the PSPL magnification integrates in closed form along the radius:
     int A(u) u du = (u/2) sqrt(u^2+4)), limb darkening by 8 concentric uniform annuli.  Affine-invariant
     ensemble MCMC (own implementation of the stretch move).  Parameters: t0, ln t* (t* = rho tE, time for the
     lens to cross one source radius), b = u0/rho, ln rho, Gamma (uniform 0-0.7), source flux fraction f_s
     (uniform in (0,1]; a second chain has f_s = 1), baseline.
(ii) Generic pulses: generalised Gaussian (free exponent), trapezoid, Gaussian, point lens, flare (fast rise,
     exponential decay).  Models are INDISTINGUISHABLE if delta BIC < 10 (declared rule T4).
Then, stated as INFERRED: for an unrelated lens, Einstein angle / lens mass versus lens distance and the wave-optics
parameter at 1.46 micron; for self-lensing by a companion of the dwarf, the companion mass, separation and period that
reproduce amplitude and duration, and what step 18 says about those periods.

Outputs (work/lmc/followup/): models_{name}.json, models_{name}_fits.csv, models_{name}_chain.npz, models_{name}.png
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(v, "1")
import sys, json, argparse, warnings
import numpy as np, pandas as pd
warnings.simplefilter("ignore")
sys.path.insert(0, os.path.dirname(__file__))
from common import WORK
from scipy.optimize import least_squares

FU = os.path.join(WORK, "followup")
G = 6.674e-11; C = 2.998e8; MSUN = 1.989e30; RSUN = 6.957e8; AU = 1.496e11; PC = 3.086e16; MEARTH = 5.972e24
XG, WG = np.polynomial.legendre.leggauss(48)
NANN = 8


def Gf(r): return 0.5 * r * np.sqrt(r * r + 4)


def a_ud(u, rho):
    """Exact magnification of a uniform disc of radius rho (Einstein radii) at lens-source separation u (array)."""
    u = np.abs(np.atleast_1d(u).astype(float)); out = np.empty_like(u); ins = u <= rho
    if ins.any():
        phi = 0.5 * np.pi * (XG + 1); w = 0.5 * np.pi * WG; ui = u[ins][:, None]
        u2 = ui * np.cos(phi) + np.sqrt(np.maximum(rho * rho - (ui * np.sin(phi)) ** 2, 0))
        out[ins] = 2 * (Gf(u2) * w).sum(axis=1) / (np.pi * rho * rho)
    if (~ins).any():
        uo = u[~ins][:, None]; pm = np.arcsin(np.minimum(rho / uo, 1.0)); th = 0.25 * np.pi * (XG + 1); w = 0.25 * np.pi * WG
        phi = pm * np.sin(th); s = np.sqrt(np.maximum(rho * rho - (uo * np.sin(phi)) ** 2, 0)); c = uo * np.cos(phi)
        out[~ins] = 2 * ((Gf(c + s) - Gf(c - s)) * pm * np.cos(th) * w).sum(axis=1) / (np.pi * rho * rho)
    return out


def a_ld(u, rho, gam):
    r = np.arange(NANN + 1) / NANN; W = (r[1:] ** 2 - r[:-1] ** 2) * (1 - gam) + gam * ((1 - r[:-1] ** 2) ** 1.5 - (1 - r[1:] ** 2) ** 1.5)
    prev = np.zeros(len(np.atleast_1d(u))); tot = np.zeros_like(prev)
    for k in range(1, NANN + 1):
        cur = r[k] ** 2 * a_ud(u, rho * r[k]); tot += W[k - 1] * (cur - prev) / (r[k] ** 2 - r[k - 1] ** 2); prev = cur
    return tot


def fspl(t, p, fs_fixed=None):
    t0, lts, b, lrho, gam, fs, f0 = p; rho = np.exp(lrho); ts = np.exp(lts)
    if fs_fixed is not None: fs = fs_fixed
    u = rho * np.sqrt(b * b + ((t - t0) / ts) ** 2)
    return f0 * (1 + fs * (a_ld(u, rho, gam) - 1))


def lnprob(p, t, y, s, t0c, fs_fixed):
    t0, lts, b, lrho, gam, fs, f0 = p
    if not (abs(t0 - t0c) < 1.0 and np.log(0.02) < lts < np.log(5.0) and 0 <= b < 3 and np.log(0.02) < lrho < np.log(40) and 0 <= gam <= 0.7 and 0 < fs <= 1 and 0.8 < f0 < 1.2): return -np.inf
    return -0.5 * (((y - fspl(t, p, fs_fixed)) / s) ** 2).sum()


def stretch_mcmc(lp, p0, nstep, rng, a=2.0):
    nw, nd = p0.shape; x = p0.copy(); l = np.array([lp(q) for q in x]); chain = np.empty((nstep, nw, nd)); ll = np.empty((nstep, nw)); acc = 0
    half = nw // 2
    for s in range(nstep):
        for g in (0, 1):
            me = np.arange(half) if g == 0 else np.arange(half, nw); oth = np.arange(half, nw) if g == 0 else np.arange(half)
            for i in me:
                j = rng.choice(oth); z = ((a - 1) * rng.random() + 1) ** 2 / a; q = x[j] + z * (x[i] - x[j]); lq = lp(q)
                if np.log(rng.random()) < (nd - 1) * np.log(z) + lq - l[i]: x[i] = q; l[i] = lq; acc += 1
        chain[s] = x; ll[s] = l
    return chain, ll, acc / (nstep * nw)


# generic pulses
def m_gg(t, a, t0, w, p, c): return c * (1 + a * np.exp(-np.abs((t - t0) / w) ** p))
def m_trap(t, a, t0, T, Tf, c):
    d = np.abs(t - t0); Tf = np.clip(Tf, 0, T); r = np.where(d <= Tf / 2, 1.0, np.where(d >= T / 2, 0.0, (T / 2 - d) / np.maximum(T / 2 - Tf / 2, 1e-9)))
    return c * (1 + a * r)
def m_pspl(t, t0, tE, u0, c):
    u = np.sqrt(u0 ** 2 + ((t - t0) / tE) ** 2); return c * (u * u + 2) / (u * np.sqrt(u * u + 4))
def m_flare(t, a, t0, tr, td, c):
    d = t - t0; return c * (1 + a * np.where(d < 0, np.exp(-(d / np.maximum(tr, 1e-4)) ** 2), np.exp(-d / np.maximum(td, 1e-4))))


def best_fit(f, starts, lo, hi, t, y, s):
    best = None
    for p0 in starts:
        try: r = least_squares(lambda p: (f(t, *p) - y) / s, p0, bounds=(lo, hi), max_nfev=4000)
        except Exception: continue
        if best is None or r.cost < best.cost: best = r
    return best


def q16(x): return [float(v) for v in np.percentile(x, [16, 50, 84])]


if __name__ == "__main__":
    ap_ = argparse.ArgumentParser(); ap_.add_argument("--name", default="c46793"); ap_.add_argument("--nstep", type=int, default=2500); ap_.add_argument("--nwalk", type=int, default=40); a = ap_.parse_args()
    name = a.name; rng = np.random.default_rng(19); J = dict(name=name)
    L = pd.read_csv(os.path.join(FU, f"lc1018_{name}_d1.csv")); R = json.load(open(os.path.join(FU, f"repeat_{name}.json"))); S = json.load(open(os.path.join(FU, f"sed_{name}.json")))
    t0c = float(np.interp(R["event_mjd"], L.mjd, L.t_h)); fw = R["event_fwhm_h"]
    fitrows = []; chains = {}
    for series in ("psf_ratio", "ap_ratio"):
        g = L.ok & np.isfinite(L[series]) & (np.abs(L.t_h - t0c) < 6.0); t = L.t_h.values[g]; y = L[series].values[g]
        out = np.abs(t - t0c) > 1.5 * fw; s0 = 1.4826 * np.median(np.abs(y[out] - np.median(y[out]))); y = y / np.median(y[out]); s = np.full(len(t), s0)
        amp0 = float(np.max(pd.Series(y).rolling(9, center=True).median().dropna()) - 1); N = len(t)
        # ---- generic models
        gen = {}
        gen["generalised Gaussian"] = (m_gg, best_fit(m_gg, [[amp0, t0c, fw / 1.6, pp, 1.0] for pp in (2, 3, 5, 8)], [0, t0c - 1, 0.05, 1.0, 0.9], [1, t0c + 1, 3, 30, 1.1], t, y, s))
        gen["Gaussian"] = (m_gg, best_fit(lambda t_, a_, t0_, w_, c_: m_gg(t_, a_, t0_, w_, 2.0, c_), [[amp0, t0c, fw / 1.6, 1.0]], [0, t0c - 1, 0.05, 0.9], [1, t0c + 1, 3, 1.1], t, y, s))
        gen["trapezoid"] = (m_trap, best_fit(m_trap, [[amp0, t0c, 2 * fw, ff * fw, 1.0] for ff in (0.2, 0.6, 1.0)], [0, t0c - 1, 0.1, 0.0, 0.9], [1, t0c + 1, 6, 6, 1.1], t, y, s))
        gen["point lens (no finite source, unblended)"] = (m_pspl, best_fit(m_pspl, [[t0c, fw / 2, uu, 1.0] for uu in (1.0, 1.7, 2.5)], [t0c - 1, 0.01, 0.01, 0.9], [t0c + 1, 5, 6, 1.1], t, y, s))
        gen["flare (Gaussian rise, exponential decay)"] = (m_flare, best_fit(m_flare, [[amp0, t0c - fw / 2, 0.1, fw, 1.0], [amp0, t0c - fw / 3, 0.3, fw / 2, 1.0]], [0, t0c - 2, 0.005, 0.02, 0.9], [2, t0c + 1, 2, 6, 1.1], t, y, s))
        gen["constant"] = (None, None)
        c2const = float((((y - np.average(y)) / s) ** 2).sum())
        for k, (f, r) in gen.items():
            if r is None and k != "constant": continue
            c2 = c2const if k == "constant" else float(2 * r.cost); npar = 1 if k == "constant" else len(r.x)
            fitrows.append(dict(series=series, model=k, chi2=c2, npar=npar, n=N, bic=c2 + npar * np.log(N), params=None if k == "constant" else [float(v) for v in r.x]))
        # ---- finite-source point lens: least squares then MCMC
        starts = [[t0c, np.log(fw / 1.4), bb, np.log(rr), 0.3, 1.0, 1.0] for bb in (0.1, 0.5, 0.8) for rr in (1.5, 3.4, 6.0)]
        lo = [t0c - 1, np.log(0.02), 0, np.log(0.02), 0, 0.999, 0.9]; hi = [t0c + 1, np.log(5), 3, np.log(40), 0.7, 1.0, 1.1]
        r1 = best_fit(lambda t_, *p: fspl(t_, p), starts, lo, hi, t, y, s)
        fitrows.append(dict(series=series, model="finite-source point lens, limb-darkened, f_s = 1", chi2=float(2 * r1.cost), npar=6, n=N, bic=float(2 * r1.cost + 6 * np.log(N)), params=[float(v) for v in r1.x]))
        for lab, fsf in (("fs1", 1.0), ("fsfree", None)):
            if series == "ap_ratio" and lab == "fsfree": continue
            p0 = np.array(r1.x)[None, :] + rng.normal(0, 1, (a.nwalk, 7)) * np.array([0.01, 0.03, 0.05, 0.05, 0.05, 0.0, 0.0005])
            p0[:, 2] = np.abs(p0[:, 2]); p0[:, 4] = np.clip(p0[:, 4], 0.01, 0.69); p0[:, 5] = 1.0 if fsf else rng.uniform(0.5, 1.0, a.nwalk)
            if fsf is None: p0[:, 3] += 0.5 * np.log(p0[:, 5])       # amplitude ~ 2 f_s / rho^2
            ch, ll, acc = stretch_mcmc(lambda q: lnprob(q, t, y, s, t0c, fsf), p0, a.nstep, rng)
            burn = a.nstep // 2; flat = ch[burn:].reshape(-1, 7); chains[f"{series}_{lab}"] = flat[::5].astype("f4")
            rho = np.exp(flat[:, 3]); ts = np.exp(flat[:, 1]); b = flat[:, 2]; fs = flat[:, 5] if fsf is None else np.ones(len(flat))
            peak = fs * (np.array([a_ld(np.array([r_ * b_]), r_, g_)[0] for r_, b_, g_ in flat[::40, [3, 2, 4]] * [1, 1, 1] + 0 * 0][:0] or [0]).sum() if False else fs)  # placeholder (peak computed below)
            sub = flat[::max(1, len(flat) // 600)]; pk = np.array([(q[5] if fsf is None else 1.0) * (a_ld(np.array([np.exp(q[3]) * q[2]]), np.exp(q[3]), q[4])[0] - 1) for q in sub])
            # split-chain convergence indicator on ln t*
            h1 = ch[burn:burn + (a.nstep - burn) // 2, :, 1].mean(); h2 = ch[burn + (a.nstep - burn) // 2:, :, 1].mean(); sd = ch[burn:, :, 1].std()
            J[f"fspl_{series}_{lab}"] = dict(chi2_min=float(-2 * ll.max()), n=N, acceptance=float(acc), halves_shift_in_sigma_ln_tstar=float(abs(h1 - h2) / sd), rho=q16(rho), source_radius_crossing_time_min=q16(ts * 60), einstein_time_min=q16(ts / rho * 60),
                                             impact_parameter_in_source_radii=q16(b), u0=q16(b * rho), limb_darkening_gamma=q16(flat[:, 4]), source_flux_fraction=q16(fs), peak_excess_fraction=q16(pk),
                                             chord_crossing_time_h=q16(2 * ts * np.sqrt(np.maximum(1 - b * b, 0))), rho_p2_5_p97_5=[float(v) for v in np.percentile(rho, [2.5, 97.5])],
                                             tstar_min_p2_5_p97_5=[float(v) for v in np.percentile(ts * 60, [2.5, 97.5])], b_p2_5_p97_5=[float(v) for v in np.percentile(b, [2.5, 97.5])])
            print(series, lab, json.dumps(J[f"fspl_{series}_{lab}"])[:900], flush=True)
        if series == "psf_ratio": data = (t, y, s, r1, gen)
    F = pd.DataFrame(fitrows); F["dbic_vs_best"] = F.bic - F.groupby("series").bic.transform("min"); F["indistinguishable_from_best"] = F.dbic_vs_best < 10
    F.to_csv(os.path.join(FU, f"models_{name}_fits.csv"), index=False); np.savez_compressed(os.path.join(FU, f"models_{name}_chain.npz"), **chains)
    print(F[["series", "model", "chi2", "npar", "n", "bic", "dbic_vs_best", "indistinguishable_from_best"]].round(1).to_string(), flush=True)
    gg = F[(F.series == "psf_ratio") & (F.model == "generalised Gaussian")].iloc[0]; tr = F[(F.series == "psf_ratio") & (F.model == "trapezoid")].iloc[0]
    J["generic"] = dict(generalised_gaussian=dict(amplitude=gg.params[0], t0_h=gg.params[1], exponent=gg.params[3], fwhm_h=float(2 * gg.params[2] * np.log(2) ** (1 / gg.params[3]))),
                        trapezoid=dict(amplitude=tr.params[0], t0_h=tr.params[1], total_duration_h=tr.params[2], flat_top_h=min(tr.params[3], tr.params[2])))
    # ------------------------------------------------ inferred physical quantities
    ch = chains["psf_ratio_fs1"].astype(float); rho = np.exp(ch[:, 3]); ts = np.exp(ch[:, 1]) * 3600.0; b = ch[:, 2]
    dd = S["fit_dwarf_foreground"]["dwarf_class_distances"]; best = min(dd, key=lambda d: d["dchi2"])
    Rs, Ms, Ds = best["radius_rsun"], best["mass_msun"], best["distance_pc"]
    inf = dict(note="INFERRED quantities; they assume the source is the dwarf of step 17 (spectral type, radius, mass, distance from the template fit and the Mamajek table) and f_s = 1",
               source=dict(spt=best["spt"], radius_rsun=Rs, mass_msun=Ms, distance_pc=Ds, alternatives=[(d["spt"], d["radius_rsun"], round(d["distance_pc"])) for d in dd]))
    # unrelated lens
    def unrelated(Rstar_rsun, Dsrc_pc, label):
        th_star = Rstar_rsun * RSUN / (Dsrc_pc * PC)                               # rad
        thE = th_star / rho; rows = []
        for x in (0.05, 0.1, 0.25, 0.5, 0.75, 0.9, 0.99):
            Dl = x * Dsrc_pc * PC; M = thE ** 2 * C * C / (4 * G) * Dl * Dsrc_pc * PC / (Dsrc_pc * PC - Dl)
            w = 8 * np.pi * G * M / (C * C * 1.46e-6); v = th_star / ts * Dl / 1e3
            rows.append(dict(lens_distance_pc=float(x * Dsrc_pc), lens_mass_msun=q16(M / MSUN), lens_mass_mearth=q16(M / MEARTH), wave_optics_w_4piRs_over_lambda=q16(w), transverse_velocity_at_lens_km_s=q16(v)))
        return dict(case=label, source_angular_radius_microarcsec=float(th_star * 206265e6), einstein_angle_microarcsec=q16(thE * 206265e6), relative_proper_motion_mas_yr=q16(th_star / ts * 206265e3 * 3.156e7), by_lens_distance=rows,
                    geometric_optics="valid where w = 4 pi R_S / lambda >> 1 (R_S the lens Schwarzschild radius); the finite source (rho > 1) further averages any fringes")
    inf["unrelated_lens_dwarf_source"] = unrelated(Rs, Ds, f"source = the foreground dwarf ({best['spt']}, {Rs} Rsun at {Ds:.0f} pc)")
    R_lmc = Rs * 49.97e3 / Ds
    inf["unrelated_lens_if_source_were_at_LMC"] = unrelated(R_lmc, 49.97e3, f"hypothetical: the same SED at the LMC distance needs a radius of {R_lmc:.1f} Rsun at the dwarf's temperature; step 17 finds no such LMC star (reddened LMC star excluded)")
    # self-lensing: amplitude -> R_E = R*/rho ; duration -> relative orbital speed v = R*/t* ; solve for companion mass and separation (circular orbit)
    sl = []
    for Rv in sorted({Rs, 0.09, 0.115}):
        RE = Rv * RSUN / rho; K = RE ** 2 * C * C / (4 * G); v = Rv * RSUN / ts; Mst = Ms * MSUN
        Mc = 0.5 * (-Mst + np.sqrt(Mst ** 2 + 4 * K * v * v / G)); a_ = G * (Mc + Mst) / v ** 2; P = 2 * np.pi * a_ / v / 86400
        sl.append(dict(dwarf_radius_rsun=Rv, companion_mass_msun=q16(Mc / MSUN), separation_au=q16(a_ / AU), period_d=q16(P), period_d_p2_5_p97_5=[float(x) for x in np.percentile(P, [2.5, 97.5])],
                       orbital_speed_km_s=q16(v / 1e3), einstein_radius_rsun=q16(RE / RSUN), transit_probability=q16(Rv * RSUN / a_)))
    # with blending (f_s free) the companion mass grows: use the free-f_s chain
    ch2 = chains["psf_ratio_fsfree"].astype(float); rho2 = np.exp(ch2[:, 3]); ts2 = np.exp(ch2[:, 1]) * 3600
    RE = Rs * RSUN / rho2; K = RE ** 2 * C * C / (4 * G); v = Rs * RSUN / ts2; Mst = Ms * MSUN; Mc2 = 0.5 * (-Mst + np.sqrt(Mst ** 2 + 4 * K * v * v / G)); P2 = 2 * np.pi * G * (Mc2 + Mst) / v ** 3 / 86400
    PR = pd.read_csv(os.path.join(FU, f"repeat_{name}_periods.csv"))
    def frac_excl(plo, phi):
        q = PR[(PR.period_hi_d > plo) & (PR.period_lo_d < phi)]; return float(q.fraction_excluded.mean()) if len(q) else None
    allP = np.concatenate([np.percentile(2 * np.pi * G * (0.5 * (-Ms * MSUN + np.sqrt((Ms * MSUN) ** 2 + 4 * ((Rv * RSUN / rho) ** 2 * C * C / (4 * G)) * (Rv * RSUN / ts) ** 2 / G)) + Ms * MSUN) / (Rv * RSUN / ts) ** 3 / 86400, [2.5, 97.5]) for Rv in (0.09, Rs, 0.115)])
    inf["self_lensing"] = dict(formulae="R_E = sqrt(4 G M_c a / c^2) = R*/rho; v = R*/t* = sqrt(G (M_c + M*) / a); not included: occultation by the companion's own disc (a 0.012 Rsun white dwarf hides (0.012/R*)^2 ~ 1.4% of the dwarf, so the lensing amplitude would be ~1.4% larger than observed), eccentricity, blending",
                               solutions_f_s_1=sl, with_free_blending=dict(companion_mass_msun=q16(Mc2 / MSUN), period_d=q16(P2), companion_mass_p2_5_p97_5=[float(x) for x in np.percentile(Mc2 / MSUN, [2.5, 97.5])]),
                               period_range_considered_d=[float(allP.min()), float(allP.max())], fraction_of_that_period_range_excluded_by_step_18=frac_excl(float(allP.min()), float(allP.max())))
    J["inferred"] = inf
    json.dump(J, open(os.path.join(FU, f"models_{name}.json"), "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print(json.dumps(inf["self_lensing"])[:1800]); print(json.dumps(inf["unrelated_lens_dwarf_source"])[:1500], flush=True)
    # figure
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    t, y, s, r1, gen = data; fig, ax = plt.subplots(2, 1, figsize=(10, 7.5), sharex=True, gridspec_kw=dict(height_ratios=[3, 1.3])); tt = np.linspace(t0c - 3, t0c + 3, 1200)
    nb = 5; tb = t[:len(t) // nb * nb].reshape(-1, nb).mean(1); yb = y[:len(t) // nb * nb].reshape(-1, nb).mean(1)
    ax[0].plot(t - t0c, y, ".", color="0.75", ms=3, label="single exposures (catalogue PSF flux)"); ax[0].errorbar(tb - t0c, yb, yerr=s[0] / np.sqrt(nb), fmt="ko", ms=3, lw=0.6, label="5-exposure means")
    ax[0].plot(tt - t0c, fspl(tt, r1.x), "C3-", lw=1.2, label="finite-source point lens (limb-darkened)")
    for k, col in (("generalised Gaussian", "C0"), ("trapezoid", "C2"), ("flare (Gaussian rise, exponential decay)", "C1"), ("point lens (no finite source, unblended)", "C4")):
        f, r = gen[k]; ax[0].plot(tt - t0c, f(tt, *r.x), "-", color=col, lw=0.8, label=k)
        ax[1].plot(tb - t0c, (f(t, *r.x) - fspl(t, r1.x))[:len(t) // nb * nb].reshape(-1, nb).mean(1), "-", color=col, lw=0.8)
    ax[1].errorbar(tb - t0c, yb - fspl(t, r1.x)[:len(t) // nb * nb].reshape(-1, nb).mean(1), yerr=s[0] / np.sqrt(nb), fmt="ko", ms=3, lw=0.6)
    ax[0].set_xlim(-3, 3); ax[0].set_ylabel("flux / baseline"); ax[0].legend(fontsize=7); ax[1].axhline(0, color="C3", lw=0.8); ax[1].set_xlabel("hours from event centre"); ax[1].set_ylabel("data, models - finite-source model")
    fig.suptitle(f"{name}: F146 event and models (19_fu_models.py)"); fig.tight_layout(); fig.savefig(os.path.join(FU, f"models_{name}.png"), dpi=120); plt.close(fig)
