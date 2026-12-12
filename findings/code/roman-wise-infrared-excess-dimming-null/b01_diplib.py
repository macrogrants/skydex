"""Channel B library: box trigger, asymmetric-trapezoid dip fits and the shape statistics defined in
work/dyson/chanB/cuts_B_2026-12-11.md (T1 boxiness, T2 asymmetry, T3 flag) plus the D-cut metrics.

Light curves are z = detrended fractional residual / per-star robust scatter (from code/lmc/lcsearch.py,
imported read-only).  Time unit: exposure index (uniform cadence).  A DIP is negative in z; the fit works on
y = -z so that the dip is a positive trapezoid of height a (sigma units).
"""
import numpy as np
from scipy.optimize import minimize

S_MAX_B = 30.0      # level b surface-brightness ratio at 1.46 um
LD_FAC = 1.2        # level a: depth <= 1.2 k^2 (limb darkening)


def box_widths(ne):
    return np.unique(np.round(np.geomspace(4, 0.5 * ne, 12)).astype(int))


def box_trigger(z, widths, block=8000, clip=6.0):
    """Zero-mean box matched filter. Returns dict of (S, width, start) for the most negative (dip) and most
    positive (bump) box of each light curve.  S = (sum_in - n_in*mean_all)/sqrt(n_in (1 - n_in/N))."""
    n, ne = z.shape
    out = {k: np.zeros(n, t) for k, t in (("S_neg", "f4"), ("w_neg", "i4"), ("i_neg", "i4"), ("S_pos", "f4"), ("w_pos", "i4"), ("i_pos", "i4"))}
    for s in range(0, n, block):
        zz = z[s:s + block]
        w = np.isfinite(zz)
        zz = np.clip(np.where(w, zz, 0.0), -clip, clip).astype("f8")
        C = np.concatenate([np.zeros((len(zz), 1)), np.cumsum(zz, 1)], 1)
        Cw = np.concatenate([np.zeros((len(zz), 1)), np.cumsum(w, 1)], 1)
        N = Cw[:, -1:]; mean = C[:, -1:] / np.maximum(N, 1)
        bn = np.zeros(len(zz)); bp = np.zeros(len(zz))
        for W in widths:
            sm = C[:, W:] - C[:, :-W]; nn = Cw[:, W:] - Cw[:, :-W]
            den = np.sqrt(np.maximum(nn * (1 - nn / np.maximum(N, 1)), 1e-9))
            S = np.where(nn >= max(3, W // 2), (sm - nn * mean) / den, 0.0)
            j = S.argmin(1); v = -S[np.arange(len(S)), j]
            m = v > bn; bn[m] = v[m]
            out["S_neg"][s:s + block][m] = v[m]; out["w_neg"][s:s + block][m] = W; out["i_neg"][s:s + block][m] = j[m]
            j = S.argmax(1); v = S[np.arange(len(S)), j]
            m = v > bp; bp[m] = v[m]
            out["S_pos"][s:s + block][m] = v[m]; out["w_pos"][s:s + block][m] = W; out["i_pos"][s:s + block][m] = j[m]
    return out


def box_trigger1(y, widths):
    """Single light curve: (S_pos_max, S_neg_max)."""
    o = box_trigger(y[None, :], widths)
    return float(o["S_pos"][0]), float(o["S_neg"][0])


def trap_shape(t, t1, d_in, d_flat, d_eg):
    """Unit trapezoid: 0 before t1, ramps to 1 over d_in, flat for d_flat, ramps to 0 over d_eg."""
    t4 = t1 + d_in + d_flat + d_eg
    s = np.minimum((t - t1) / max(d_in, 1e-6), (t4 - t) / max(d_eg, 1e-6))
    return np.clip(s, 0.0, 1.0)


class Fitter:
    """Linear-baseline + trapezoid fits to one light curve y (dip positive), weights w (0/1)."""

    def __init__(self, ti, y, w):
        g = w > 0
        self.t = ti[g].astype("f8"); self.y = y[g].astype("f8"); self.n = int(g.sum())
        self.ne = len(ti); self.tn = (self.t - 0.5 * self.ne) / self.ne
        A = np.stack([np.ones(self.n), self.tn], 1)
        self.Q, _ = np.linalg.qr(A)                     # orthonormal basis of the linear baseline
        self.yp = self.y - self.Q @ (self.Q.T @ self.y)  # y with the baseline projected out
        self.chi2_line = float(self.yp @ self.yp)
        self.A = A

    def chi2_shape(self, s):
        """chi2 of baseline + a*s with a >= 0 free (baseline projected out analytically)."""
        q = self.Q.T @ s
        ss = s @ s - q @ q
        if ss <= 1e-9: return self.chi2_line
        sy = s @ self.yp
        if sy <= 0: return self.chi2_line
        return self.chi2_line - sy * sy / ss

    def chi2_fixed(self, s, a):
        """chi2 of baseline + a*s with a fixed."""
        q = self.Q.T @ s
        return self.chi2_line - 2 * a * (s @ self.yp) + a * a * (s @ s - q @ q)

    def lin(self, s):
        """Solve a (>=0), b, c for shape s. Returns chi2, a, b, c, e_a."""
        q = self.Q.T @ s
        ss = s @ s - q @ q
        if ss <= 1e-9: return self.chi2_line, 0.0, 0.0, 0.0, np.inf
        a = max((s @ self.yp) / ss, 0.0)
        p, *_ = np.linalg.lstsq(self.A, self.y - a * s, rcond=None)
        return self.chi2_line - (a * a * ss if a > 0 else 0.0), float(a), float(p[0]), float(p[1]), float(1 / np.sqrt(ss))

    # ---- free asymmetric trapezoid: params t1, d_in, d_flat, d_eg
    def _obj_asym(self, p):
        t1, d_in, d_flat, d_eg = p
        if d_in < 0 or d_flat < 0 or d_eg < 0 or d_in + d_flat + d_eg < 1.0 or d_in + d_flat + d_eg > self.ne:
            return 1e30
        return self.chi2_shape(trap_shape(self.t, t1, d_in, d_flat, d_eg))

    def fit_asym(self, i0, W):
        starts = [(i0 - 0.5, 0.7, W - 0.4, 0.7), (i0 - 0.25 * W, 0.5 * W, 0.5 * W, 0.5 * W), (i0 - 0.5 * W, W, 0.0, W),
                  (i0 - 0.5, 0.7, 0.5 * W, 0.8 * W), (i0 - 0.6 * W, 0.8 * W, 0.5 * W, 0.7)]
        best = None
        for p0 in starts:
            p0 = np.array(p0, float)
            simp = np.vstack([p0] + [p0 + np.eye(4)[k] * max(1.0, 0.2 * W) for k in range(4)])
            r = minimize(self._obj_asym, p0, method="Nelder-Mead",
                         options=dict(initial_simplex=simp, xatol=0.05, fatol=0.05, maxiter=300, maxfev=300))
            if best is None or r.fun < best.fun: best = r
        # polish: restart from the best
        p0 = best.x
        simp = np.vstack([p0] + [p0 + np.eye(4)[k] * 0.6 for k in range(4)])
        r = minimize(self._obj_asym, p0, method="Nelder-Mead", options=dict(initial_simplex=simp, xatol=0.01, fatol=0.003, maxiter=500, maxfev=500))
        if r.fun < best.fun: best = r
        t1, d_in, d_flat, d_eg = best.x
        c2, a, b, c, ea = self.lin(trap_shape(self.t, t1, d_in, d_flat, d_eg))
        return dict(chi2=c2, t1=float(t1), d_in=float(d_in), d_flat=float(d_flat), d_eg=float(d_eg), a=a, b=b, c=c, e_a=ea)

    # ---- symmetric trapezoid: params tc, T14, f (edge fraction of each side, 0..0.5); optional lower bound on f
    def _obj_sym(self, p, fmin):
        tc, T, f = p
        if T < 1.0 or T > self.ne or f < fmin or f > 0.5: return 1e30
        return self.chi2_shape(trap_shape(self.t, tc - 0.5 * T, f * T, (1 - 2 * f) * T, f * T))

    def fit_sym(self, tc0, T0, fmin=0.0, fstarts=(0.02, 0.25, 0.5)):
        best = None
        for f0 in fstarts:
            for Ts in (1.0,):
                f0_ = min(0.5, max(f0, fmin + 1e-3)); p0 = np.array([tc0, T0 * Ts, f0_])
                simp = np.vstack([p0, p0 + [max(1.0, 0.1 * T0), 0, 0], p0 + [0, max(1.0, 0.2 * T0), 0],
                                  p0 + [0, 0, 0.1 if f0_ < 0.4 else -0.1]])
                r = minimize(self._obj_sym, p0, args=(fmin,), method="Nelder-Mead",
                             options=dict(initial_simplex=simp, xatol=0.01, fatol=0.005, maxiter=400, maxfev=400))
                if best is None or r.fun < best.fun: best = r
        tc, T, f = best.x
        c2, a, b, c, ea = self.lin(trap_shape(self.t, tc - 0.5 * T, f * T, (1 - 2 * f) * T, f * T))
        return dict(chi2=c2, tc=float(tc), T14=float(T), f=float(f), a=a)

    # ---- symmetric trapezoid whose edges obey the sphere bound for ITS OWN depth: params tc, T14, a, g
    def _obj_sphere(self, p, sigma, S):
        tc, T, a, g = p
        if T < 1.0 or T > self.ne or a <= 0 or g < 0 or g > 1: return 1e30
        fm = f_min(a * sigma, S)
        f = fm + g * (0.5 - fm)
        return self.chi2_fixed(trap_shape(self.t, tc - 0.5 * T, f * T, (1 - 2 * f) * T, f * T), a)

    def fit_sphere(self, tc0, T0, a0, sigma, S):
        best = None
        for g0 in (0.0, 0.5, 1.0):
            for Ts in (1.0,):
                for As in (1.0, 0.7):
                    p0 = np.array([tc0, T0 * Ts, max(a0 * As, 0.1), g0])
                    simp = np.vstack([p0, p0 + [max(1.0, 0.1 * T0), 0, 0, 0], p0 + [0, max(1.0, 0.2 * T0), 0, 0],
                                      p0 + [0, 0, 0.15 * p0[2] + 0.1, 0], p0 + [0, 0, 0, 0.2 if g0 < 0.7 else -0.2]])
                    r = minimize(self._obj_sphere, p0, args=(sigma, S), method="Nelder-Mead",
                                 options=dict(initial_simplex=simp, xatol=0.01, fatol=0.005, maxiter=500, maxfev=500))
                    if best is None or r.fun < best.fun: best = r
        tc, T, a, g = best.x
        fm = f_min(a * sigma, S)
        return dict(chi2=float(best.fun), tc=float(tc), T14=float(T), a=float(a), f=float(fm + g * (0.5 - fm)))


def f_min(delta, S):
    """Minimum edge fraction T12/T14 for two opaque spheres producing fractional depth delta."""
    delta = min(max(delta, 0.0), 0.999)
    if S <= LD_FAC:
        k = np.sqrt(delta / LD_FAC)
    else:
        k = np.sqrt(delta / (S * (1 - delta)))
    k = min(k, 1.0)
    return k / (1 + k)


def evaluate_dip(z, ti, i0, W, sigma, widths, aux=None, S_box=None, full=True, prefilter=None, nphase=12):
    """All metrics for one dip.  z: light curve with DIPS NEGATIVE (pass -z for the inverted control).
    i0, W: start index and width of the triggering box.  sigma: fractional per-point scatter of the star.
    prefilter: dict(dchi2_min, a_min, n_in_min, t14_max_frac, n_base_min) -> skip the expensive part if it fails."""
    w = np.isfinite(z).astype("f8"); y = -np.nan_to_num(z).astype("f8")
    ne = len(ti)
    F = Fitter(ti, y, w)
    o = dict(fit_ok=True, chi2_line=F.chi2_line, nval=F.n)
    A = F.fit_asym(float(i0), float(W))
    o.update({"chi2_asym": A["chi2"], "t1": A["t1"], "d_in": A["d_in"], "d_flat": A["d_flat"], "d_eg": A["d_eg"],
              "a": A["a"], "e_a": A["e_a"], "b": A["b"], "c": A["c"]})
    T14 = A["d_in"] + A["d_flat"] + A["d_eg"]; t4 = A["t1"] + T14
    o["T14"] = T14; o["t4"] = t4; o["tc"] = A["t1"] + 0.5 * T14
    o["dchi2"] = F.chi2_line - A["chi2"]
    o["depth_frac"] = A["a"] * sigma; o["e_depth_frac"] = A["e_a"] * sigma
    g = w > 0
    inside = g & (ti >= A["t1"]) & (ti <= t4)
    before = g & (ti < A["t1"]); after = g & (ti > t4)
    o["n_in"] = int(inside.sum()); o["n_before"] = int(before.sum()); o["n_after"] = int(after.sum())
    o["stage"] = 1
    if prefilter is not None:
        P = prefilter
        if not (o["dchi2"] >= P["dchi2_min"] and A["a"] >= P["a_min"] and o["n_in"] >= P["n_in_min"]
                and T14 <= P["t14_max_frac"] * ne and o["n_before"] >= P["n_base_min"] and o["n_after"] >= P["n_base_min"]):
            return o
    if not full: return o
    o["stage"] = 2
    shape_full = trap_shape(ti.astype("f8"), A["t1"], A["d_in"], A["d_flat"], A["d_eg"])
    tn = (ti - 0.5 * ne) / ne
    model = A["b"] + A["c"] * tn + A["a"] * shape_full
    res = y - model
    # D4: few points / dither comb (shape fixed, refit a, b, c)
    def dchi(wm):
        gg = wm > 0
        if gg.sum() < 10: return 0.0
        Am = np.stack([shape_full[gg], np.ones(gg.sum()), tn[gg]], 1)
        p, *_ = np.linalg.lstsq(Am, y[gg], rcond=None)
        c1 = ((y[gg] - Am @ p) ** 2).sum()
        p0, *_ = np.linalg.lstsq(Am[:, 1:], y[gg], rcond=None)
        c0 = ((y[gg] - Am[:, 1:] @ p0) ** 2).sum()
        return float(c0 - c1)
    dev = (y - A["b"] - A["c"] * tn) * w
    top2 = np.argsort(-dev)[:2]; w2 = w.copy(); w2[top2] = 0
    o["dchi2_drop2"] = dchi(w2)
    dmin = np.inf
    for ph in range(nphase):
        dmin = min(dmin, dchi(w * ((np.arange(ne) % nphase) != ph)) * nphase / (nphase - 1.0))
    o["dchi2_dropphase"] = float(dmin)
    # D5: flat baseline, residual triggers
    out = g & ~inside
    o["mad_out"] = float(1.4826 * np.median(np.abs(res[out] - np.median(res[out])))) if out.sum() > 5 else np.nan
    rp, rn = box_trigger1(np.where(g, res, np.nan), widths)
    o["S_res_pos"] = rp; o["S_res_neg"] = rn          # in y (dip-positive) convention: pos = further dip-like residual
    o["chi2_in_red"] = float((res[inside] ** 2).mean()) if inside.any() else np.nan
    # T2 asymmetry
    Sm = F.fit_sym(o["tc"], T14, fstarts=(0.02, min(0.5, max(0.01, 0.5 * (A["d_in"] + A["d_eg"]) / T14)), 0.5))
    o["chi2_sym"] = Sm["chi2"]; o["f_sym"] = Sm["f"]; o["T14_sym"] = Sm["T14"]; o["a_sym"] = Sm["a"]
    o["dchi2_asym"] = Sm["chi2"] - A["chi2"]
    mn = max(min(A["d_in"], A["d_eg"]), 1.0); o["edge_ratio"] = max(A["d_in"], A["d_eg"], 1.0) / mn
    o["fast_side"] = "in" if A["d_in"] < A["d_eg"] else "eg"
    # T1 boxiness, levels a and b
    for lev, S in (("a", 1.0), ("b", S_MAX_B)):
        if lev == "b" and o["dchi2_box_a"] < 15.0:      # level b can only be smaller than level a
            o["chi2_sph_b"] = np.nan; o["dchi2_box_b"] = min(o["dchi2_box_a"], 0.0) if o["dchi2_box_a"] < 0 else 0.0
            o["f_sph_b"] = np.nan; o["a_sph_b"] = np.nan; continue
        B = F.fit_sphere(o["tc"], T14, max(A["a"], 0.1), sigma, S)
        o[f"chi2_sph_{lev}"] = B["chi2"]; o[f"dchi2_box_{lev}"] = B["chi2"] - A["chi2"]
        o[f"f_sph_{lev}"] = B["f"]; o[f"a_sph_{lev}"] = B["a"]
    o["f_in"] = A["d_in"] / T14; o["f_eg"] = A["d_eg"] / T14
    o["fmin_a"] = f_min(o["depth_frac"], 1.0); o["fmin_b"] = f_min(o["depth_frac"], S_MAX_B)
    o["flat_frac"] = A["d_flat"] / T14
    if aux is not None:
        za = aux["z_ap"]; wa = np.isfinite(za); ya = -np.nan_to_num(za).astype("f8")
        if wa.sum() > 10:
            Am = np.stack([shape_full[wa], np.ones(wa.sum()), tn[wa]], 1)
            try:
                cov = np.linalg.inv(Am.T @ Am + 1e-12 * np.eye(3)); p = cov @ (Am.T @ ya[wa])
                o["ap_snr"] = float(p[0] / np.sqrt(max(cov[0, 0], 1e-30)))
                dF_ap = p[0] * aux["sig_ap"] * aux["med_ap"]; dF_psf = A["a"] * aux["sig"] * aux["med"]
                o["ap_ratio"] = float(dF_ap / dF_psf) if dF_psf > 0 else np.nan
            except np.linalg.LinAlgError:
                o["ap_snr"] = np.nan; o["ap_ratio"] = np.nan
        else:
            o["ap_snr"] = np.nan; o["ap_ratio"] = np.nan
        for nm in ("dx", "dy"):
            d = aux[nm].astype("f8"); gd = np.isfinite(d)
            gi = gd & (shape_full >= 0.5); gb = gd & (shape_full <= 0)
            if gi.sum() >= 2 and gb.sum() >= 10:
                sh = np.median(d[gi]) - np.median(d[gb])
                esh = 1.2533 * 1.4826 * np.median(np.abs(d[gb] - np.median(d[gb]))) * np.sqrt(1.0 / gi.sum() + 1.0 / gb.sum())
                o[f"c{nm}"] = float(sh); o[f"c{nm}_sig"] = float(sh / max(esh, 1e-6))
            else:
                o[f"c{nm}"] = np.nan; o[f"c{nm}_sig"] = np.nan
    return o
