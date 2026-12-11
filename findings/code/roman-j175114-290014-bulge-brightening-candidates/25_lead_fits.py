"""Colour test and joint fits of one object from the per-exposure photometry in work/bulge2/deep (0.2 arcsec aperture).

 points      one point per filter and date (mean epoch of that filter's exposures; filters of one date are hours apart).
             Left out: F087 of 09-15/16 (smeared, one exposure with a 2 mag zero-point loss), exposures with a flagged
             bad detector pixel inside the aperture, and F087 altogether in the fits (a single usable date fixes nothing).
             Errors: comparison-star scatter, plus 0.02 mag in quadrature (date-to-date scatter of constant stars).
 baseline    VVV 2010-2019 Ks median transferred to the F213 scale by the local neighbours (09_virac.py); error sigma_cal.
 10-12       optional pseudo-point: F158 of 10-12 through the colour relation of comparison stars, expressed as F184.
 models      f_filter(t) = B_filter * M(t), M common to all filters (achromatic):
               point lens          M = A(u(t)), u^2 = u0^2 + ((t - t0)/tE)^2                      3 shape parameters
               blended point lens  M = g A + (1 - g), one g for all filters                        4
               Gaussian bump       M = 1 + a exp(-(t - t0)^2 / 2 s^2)                              3
               logistic rise       M = 1 + a / (1 + exp(-(t - t0)/w))                              3
               power-law onset     M = 1 + a max(0, t - ts)^p                                      3
               exponential rise    M = 1 + a exp((t - 61333)/tau)                                  2
             B_filter is solved linearly.  Ranges: chi-square profile on a (t0, u0[, g]) grid with tE optimised.
 colour      flux ratio 10-19/20 over 10-07/08 per filter; chi-square for a common ratio with and without the
             correction for the hours between filters (taken from the best point-lens curve); source fraction per filter
             needed if F213 is unblended.
Usage: 25_lead_fits.py <id>      Output: work/bulge2/deep/<id>_fits2.json, <id>_points.csv, <id>_fit.png"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, numpy as np, pandas as pd
from scipy.optimize import least_squares, minimize_scalar
from scipy.stats import chi2 as chi2d
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
DEEP = os.path.join(WORK, "deep"); FLOOR = 0.0184


def points(tid):
    X = pd.read_csv(os.path.join(DEEP, tid + "_per_exposure.csv"))
    X = X[~X.note.fillna("").str.contains("bad detector pixel")]
    X = X[~((X.filt == "F087") & (X.date == EP_DATE["E1"]))]
    rows = []
    for (f, d), g in X.groupby(["filt", "date"]):
        v = g.rel_flux_02.values; e = g.rel_flux_02_err.values; k = np.isfinite(v) & np.isfinite(e) & (e > 0)
        if not k.any():
            continue
        w = 1 / e[k] ** 2; m = float(np.sum(w * v[k]) / w.sum()); em = float(1 / np.sqrt(w.sum()))
        if k.sum() >= 3:                                   # never below the standard error of the scatter actually seen
            em = max(em, float(np.std(v[k], ddof=1) / np.sqrt(k.sum())))
        rows.append(dict(filt=f, date=d, mjd=float(np.sum(w * g.mjd.values[k]) / w.sum()), n_exp=int(k.sum()), rel_flux=m, err=em))
    return pd.DataFrame(rows).sort_values(["filt", "mjd"]).reset_index(drop=True)


class Fit:
    def __init__(self, P, vvv=None):
        self.P = P; self.t = P.mjd.values; self.f = P.rel_flux.values; self.e = np.hypot(P.err.values, FLOOR * np.abs(self.f))
        self.filts = sorted(P.filt.unique()); self.fi = np.array([self.filts.index(x) for x in P.filt]); self.vvv = vvv
        self.ndata = len(P) + (1 if vvv is not None else 0)

    def resid(self, M, Mbase=1.0, full=False):
        """M: model at the data times; the VVV point is the F213 baseline (M = Mbase = 1)."""
        r = np.zeros(self.ndata); B = np.zeros(len(self.filts))
        for k, fl in enumerate(self.filts):
            m = self.fi == k; a = M[m]; w = 1 / self.e[m] ** 2; num = np.sum(w * a * self.f[m]); den = np.sum(w * a * a)
            if self.vvv is not None and fl == "F213":
                num += Mbase * self.vvv[0] / self.vvv[1] ** 2; den += Mbase ** 2 / self.vvv[1] ** 2
            B[k] = num / den; r[np.nonzero(m)[0]] = (self.f[m] - B[k] * a) / self.e[m]
            if self.vvv is not None and fl == "F213":
                r[-1] = (self.vvv[0] - B[k] * Mbase) / self.vvv[1]
        return (r, B) if full else r

    def chi2(self, M):
        return float(np.sum(self.resid(M) ** 2))


def M_pspl(t, t0, tE, u0, g=1.0):
    return g * pspl_A(max(abs(u0), 1e-5), t0, tE, t) + 1 - g


ALT = {"gauss": (lambda t, p: 1 + abs(p[2]) * np.exp(-0.5 * ((t - p[0]) / (abs(p[1]) + 0.1)) ** 2), [(61335, 5, 3), (61350, 10, 10), (61400, 25, 300), (61340, 3, 5)], ([61300, 0.3, 0], [61700, 400, 1e5])),
       "logistic": (lambda t, p: 1 + abs(p[2]) / (1 + np.exp(-(t - p[0]) / (abs(p[1]) + 0.05))), [(61332, 3, 3), (61335, 5, 10), (61345, 6, 50), (61330, 1.5, 3)], ([61300, 0.05, 0], [61700, 200, 1e5])),
       "power": (lambda t, p: 1 + abs(p[2]) * np.clip(t - p[0], 0, None) ** abs(p[1]), [(61305, 2, 0.003), (61312, 3, 0.0003), (61318, 1.5, 0.05), (61300, 4, 1e-6)], ([61250, 0.3, 0], [61332, 12, 1e3])),
       "exponential": (lambda t, p: 1 + abs(p[1]) * np.exp((t - 61333.0) / (abs(p[0]) + 0.05)), [(5, 2), (10, 3), (3, 2.5), (20, 4)], ([0.05, 0], [500, 1e4]))}


def run(tid, with_e4):
    P = points(tid); tag = "with_1012" if with_e4 else "measured_only"
    S = pd.read_csv(os.path.join(WORK, "select", "s3_table_all.csv"), low_memory=False); s = S[S.id == tid].iloc[0]
    X = pd.read_csv(os.path.join(DEEP, tid + "_exp.csv")); fb = X[X.filt == "F213"].fbase02.iloc[0]
    vvv = None
    if s.virac == "match" and np.isfinite(s.exc_ref):
        vvv = (10 ** (0.4 * s.exc_ref), 0.921 * max(s.sigma_cal, 0.10) * 10 ** (0.4 * s.exc_ref))          # F213 baseline in units of fbase
    Pf = P[P.filt != "F087"].copy()
    if with_e4:
        E4 = pd.read_csv(os.path.join(DEEP, tid + "_e4.csv")); q = E4[(E4.filter_1012 == "F158") & (E4.anchor == EP_DATE["E3"])]
        a = P[(P.filt == "F184") & (P.date == EP_DATE["E3"])]
        if len(q) and len(a):
            f4 = a.rel_flux.iloc[0] * 10 ** (-0.4 * q.dmag_1012_minus_anchor.iloc[0]); e4 = f4 * 0.921 * np.hypot(q.null_sigma.iloc[0], 1.0857 * a.err.iloc[0] / a.rel_flux.iloc[0])
            Pf = pd.concat([Pf, pd.DataFrame([dict(filt="F184", date="2026-10-12 (F158 colour relation)", mjd=q.mjd_1012.iloc[0], n_exp=3, rel_flux=f4, err=e4)])], ignore_index=True).sort_values(["filt", "mjd"]).reset_index(drop=True)
    F = Fit(Pf, vvv); t = F.t; nb = len(F.filts); out = dict(id=tid, dataset=tag, n_points=F.ndata, n_filters=nb, filters=F.filts,
                                                            points=Pf.round(5).to_dict("records"), vvv_baseline_F213_rel_flux=vvv)
    out["constant"] = dict(chi2=F.chi2(np.ones(len(t))), dof=F.ndata - nb)
    # ---- point lens: profile grid
    t0g = np.r_[np.arange(61322, 61345, 0.5), np.arange(61345, 61400, 2.0), np.arange(61400, 61700, 10.0)]; u0g = np.r_[1e-4, np.geomspace(0.003, 2.0, 36)]
    def prof(g):
        C = np.full((len(t0g), len(u0g)), np.inf); TE = np.zeros_like(C)
        for i, t0 in enumerate(t0g):
            for j, u0 in enumerate(u0g):
                best = (np.inf, None)
                for lo, hi in ((0.5, 20), (20, 200), (200, 3000)):
                    r = minimize_scalar(lambda lt: F.chi2(M_pspl(t, t0, np.exp(lt), u0, g)), bounds=(np.log(lo), np.log(hi)), method="bounded", options=dict(xatol=1e-3))
                    if r.fun < best[0]:
                        best = (r.fun, np.exp(r.x))
                C[i, j], TE[i, j] = best
        return C, TE
    def summarise(C, TE, G=None, npar=3):
        k = np.unravel_index(np.argmin(C), C.shape); cmin = C[k]; d = dict(chi2=float(cmin), dof=F.ndata - nb - npar)
        ix = np.indices(C.shape)
        T0 = t0g[ix[0]] if G is None else t0g[ix[1]]; U0 = u0g[ix[1]] if G is None else u0g[ix[2]]
        best = dict(t0=float(T0[k]), tE=float(TE[k]), u0=float(U0[k]))
        if G is not None:
            best["g"] = float(G[ix[0]][k])
        d["best"] = best; d["p_value"] = float(chi2d.sf(cmin, max(d["dof"], 1))) if d["dof"] >= 1 else None
        for lab, dc in (("delta_chi2_1", 1.0), ("delta_chi2_4", 4.0)):
            m = C <= cmin + dc; Amax = pspl_A(np.maximum(U0[m], 1e-5), 0, 1, 0)
            gg = G[ix[0]][m] if G is not None else 1.0
            d[lab] = dict(t0=[float(T0[m].min()), float(T0[m].max())], tE=[float(TE[m].min()), float(TE[m].max())], u0=[float(U0[m].min()), float(U0[m].max())],
                          peak_magnification_of_source=[float(Amax.min()), float(Amax.max())], peak_total_flux_over_baseline=[float((gg * Amax + 1 - gg).min()), float((gg * Amax + 1 - gg).max())],
                          touches_grid_edge=dict(t0_max=bool(T0[m].max() >= t0g[-1]), u0_min=bool(U0[m].min() <= u0g[0]), tE_max=bool(TE[m].max() >= 2900)))
            if G is not None:
                d[lab]["g"] = [float(np.min(gg)), float(np.max(gg))]
        return d
    C1, TE1 = prof(1.0); out["point_lens"] = summarise(C1, TE1)
    b = out["point_lens"]["best"]; r, B = F.resid(M_pspl(t, b["t0"], b["tE"], b["u0"]), full=True)
    out["point_lens"]["residual_sigma"] = [round(float(x), 2) for x in r]; out["point_lens"]["baseline_rel_flux"] = {f: float(x) for f, x in zip(F.filts, B)}
    gg = np.array([1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.1, 0.05]); CC = []; TT = []
    for g in gg:
        c, te = prof(g); CC.append(c); TT.append(te)
    out["blended_point_lens"] = summarise(np.array(CC), np.array(TT), gg, npar=4)
    # ---- non-lensing smooth rises
    for name, (fn, starts, bounds) in ALT.items():
        best = None
        for p0 in starts:
            try:
                sol = least_squares(lambda p: F.resid(fn(t, p)), p0, bounds=bounds, x_scale="jac")
                if best is None or sol.cost < best.cost:
                    best = sol
            except Exception:
                pass
        if best is not None:
            npar = len(starts[0]); c2 = float(2 * best.cost)
            out[name] = dict(chi2=c2, dof=F.ndata - nb - npar, n_shape_parameters=npar, parameters=[float(x) for x in best.x], p_value=float(chi2d.sf(c2, F.ndata - nb - npar)) if F.ndata - nb - npar >= 1 else None,
                             residual_sigma=[round(float(x), 2) for x in F.resid(fn(t, best.x))])
    return out, Pf, F


def colour(tid, P, pl):
    """Flux ratio 10-19/20 over 10-07/08 per filter and the common-ratio test."""
    b = pl["best"]; rows = []
    for f in ("F213", "F184", "F062"):
        a = P[(P.filt == f) & (P.date == EP_DATE["E3"])]; c = P[(P.filt == f) & (P.date == EP_DATE["E5"])]
        if not len(a) or not len(c):
            continue
        R = c.rel_flux.iloc[0] / a.rel_flux.iloc[0]; eR = R * np.hypot(np.hypot(a.err.iloc[0] / a.rel_flux.iloc[0], FLOOR), np.hypot(c.err.iloc[0] / c.rel_flux.iloc[0], FLOOR))
        Rm = M_pspl(np.array([c.mjd.iloc[0]]), b["t0"], b["tE"], b["u0"])[0] / M_pspl(np.array([a.mjd.iloc[0]]), b["t0"], b["tE"], b["u0"])[0]
        rows.append(dict(filt=f, mjd_a=a.mjd.iloc[0], mjd_b=c.mjd.iloc[0], flux_ratio=R, err=eR, fractional_change=R - 1, model_ratio_at_these_times=Rm))
    T = pd.DataFrame(rows)
    if len(T) < 2:
        return T, {}
    ref = T[T.filt == "F213"].iloc[0]; T["time_corrected_ratio"] = T.flux_ratio * ref.model_ratio_at_these_times / T.model_ratio_at_these_times
    res = {}
    for col in ("flux_ratio", "time_corrected_ratio"):
        w = 1 / T.err ** 2; m = np.sum(w * T[col]) / w.sum(); res[col] = dict(common_ratio=float(m), chi2=float(np.sum(w * (T[col] - m) ** 2)), dof=len(T) - 1)
    # source fraction g_f needed in each other filter if F213 is unblended: (g A_b + 1 - g)/(g A_a + 1 - g) = R
    A = lambda tt: M_pspl(np.array([tt]), b["t0"], b["tE"], b["u0"])[0]
    base213 = pl["baseline_rel_flux"]["F213"]
    for r in T.itertuples():
        if r.filt == "F213":
            continue
        # F213 gives the magnification scale: A_a, A_b at this filter's times from the point-lens curve
        Aa, Ab = A(r.mjd_a), A(r.mjd_b)
        gs = []
        for R in (r.flux_ratio, r.flux_ratio - r.err, r.flux_ratio + r.err):
            g = (R - 1) / ((Ab - 1) - R * (Aa - 1)) if ((Ab - 1) - R * (Aa - 1)) != 0 else np.nan; gs.append(float(g))
        res[f"source_fraction_{r.filt}_if_F213_unblended"] = dict(value=gs[0], minus_1sigma_ratio=gs[1], plus_1sigma_ratio=gs[2], note="1 = no blend; > 1 would mean F213 is the blended filter")
    return T, res


if __name__ == "__main__":
    tid = sys.argv[1]; res = {}
    for we in (False, True):
        o, Pf, F = run(tid, we); res[o["dataset"]] = o
        print("\n=====", o["dataset"], "points", o["n_points"], "filters", o["filters"])
        for k in ("constant", "point_lens", "blended_point_lens", "gauss", "logistic", "power", "exponential"):
            if k in o:
                d = o[k]; print(f"{k:20s} chi2 {d['chi2']:8.2f} dof {d['dof']}  p {d.get('p_value')}  ", {a: d[a] for a in ("best", "parameters") if a in d})
        for k in ("point_lens", "blended_point_lens"):
            for lab in ("delta_chi2_1", "delta_chi2_4"):
                print(k, lab, json.dumps(o[k][lab]))
        print("point-lens residuals (sigma):", o["point_lens"]["residual_sigma"]); print(Pf.round(4).to_string(index=False))
    P = points(tid); P.to_csv(os.path.join(DEEP, tid + "_points.csv"), index=False)
    T, c = colour(tid, P, res["measured_only"]["point_lens"]); res["colour_test_1008_to_1019"] = dict(table=T.round(5).to_dict("records"), **c)
    pd.set_option("display.width", 220); print(T.round(4).to_string(index=False)); print(json.dumps(c, indent=1))
    json.dump(res, open(os.path.join(DEEP, tid + "_fits2.json"), "w"), indent=1)
