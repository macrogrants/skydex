"""Excess statistics of the white-dwarf infrared-excess search: predictions (M1, M2, M4), calibration constants (C2, C3), A and B (E1, E2),
candidate rule E3 and its mirror (E4). Used by 14_excess.py (real data) and 15_inject.py (injections), so both go through the same code."""
import os
for _k in ["OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"]: os.environ[_k] = "1"
import numpy as np, pandas as pd
from scipy.optimize import minimize_scalar
from scipy.stats import chi2 as chi2dist
import wdmodel as wm
IR = ["f106", "f129", "f146", "f158", "f184", "f213"]; ANCH = ["f062", "f087"]; RED = ["f158", "f184", "f213"]; ALLF = ANCH + IR
PIV = {f: wm.PIVOT[f.upper()] for f in ALLF}
LN10_25 = np.log(10) / 2.5

def rsd(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return 1.4826 * np.median(np.abs(x - np.median(x))) if len(x) else np.nan

def ab2njy(m): return 10 ** ((31.4 - np.asarray(m, float)) / 2.5)

def gaia_fluxes(w):
    """Gaia G, BP, RP as AB fluxes in nJy with errors (1% floor)"""
    out = {}
    for b, mc, ec in (("G", "Gmag", "e_Gmag"), ("BP", "BPmag", "e_BPmag"), ("RP", "RPmag", "e_RPmag")):
        m = w.get(mc, np.nan)
        if np.isfinite(m):
            f = float(ab2njy(m + wm.V2AB[b])); e = w.get(ec, np.nan); e = 0.05 if not np.isfinite(e) else e
            out[b] = (f, f * max(0.01, e * LN10_25))
    return out

def model_rel(band, lnT, logg, av, kind):
    """model flux in band relative to the G-band flux (same star), reddened"""
    T = np.exp(lnT); col = wm.da_colour(band, T, logg) if kind == "DA" else wm.bb_colour(band, T)
    return 10 ** (-0.4 * (np.atleast_1d(col)[0] + av * (wm.KEXT[band] - wm.KEXT["G"])))

def classify(w):
    """model kind and starting temperature (rule M1)"""
    T = w.get("TeffH", np.nan)
    if np.isfinite(T) and wm.TMIN <= T <= wm.TMAX:
        e = w.get("e_TeffH", np.nan); e = 0.15 * T if not np.isfinite(e) or e <= 0 else e
        lg = w.get("loggH", np.nan); lg = 8.0 if not np.isfinite(lg) else float(np.clip(lg, 7.0, 9.0))
        return "DA", float(T), float(e / T), lg
    av = np.nan_to_num(w.get("meanAV", 0.0)); c = w.get("BPmag", np.nan) - w.get("RPmag", np.nan) - av * (wm.KEXT["BP"] - wm.KEXT["RP"])
    if not np.isfinite(c): return "NONE", np.nan, np.nan, 8.0
    ec = np.hypot(np.nan_to_num(w.get("e_BPmag", 0.1), nan=0.1), np.nan_to_num(w.get("e_RPmag", 0.1), nan=0.1)); T = float(wm.bb_teff_from_bprp(c)); T1 = float(wm.bb_teff_from_bprp(c - ec)); T2 = float(wm.bb_teff_from_bprp(c + ec))
    return "BB", T, max(abs(np.log(T1 / T2)) / 2, 0.03), 8.0

def predict_one(w, flux, err, gaia, d0, s0, allow_fit=True):
    """Predicted photospheric flux (nJy) and its fractional uncertainty in every Roman filter.
    flux, err: dict filter -> observed Roman flux and statistical error (nJy). gaia: dict from gaia_fluxes(). d0, s0: first-pass delta and sigma_sys per filter (anchors).
    Returns dict with kind ('fit' or 'cat'), per-filter pred, sig_pred, slope (d ln F / d ln T along the prediction), and fit diagnostics."""
    kind, T0, elnT, logg = classify(w); av = float(np.nan_to_num(w.get("meanAV", 0.0)))
    out = dict(mkind=kind, T_cat=T0, elnT_cat=elnT, logg=logg, pkind="none", pred={}, sig_pred={}, slope={}, T_used=np.nan, elnT_used=np.nan, fit_chi2=np.nan, fit_dof=0, fit_p=np.nan, fit_n_anchor=0)
    if kind == "NONE" or "G" not in gaia: return out
    anchors = [a for a in ANCH if a in flux and np.isfinite(flux[a]) and flux[a] > 0 and a in d0 and np.isfinite(d0[a])]
    if allow_fit and kind == "DA" and anchors:
        names = []; dat = []; sig = []
        for b in ("G", "BP", "RP"):
            if b in gaia: names.append(b); dat.append(gaia[b][0]); sig.append(gaia[b][1])
        for a in anchors:
            fc = flux[a] / np.exp(d0[a]); names.append(a.upper()); dat.append(fc); sig.append(fc * np.hypot(err[a] / flux[a], s0.get(a, 0.02)))
        dat = np.array(dat); wgt = 1 / np.array(sig) ** 2
        def prof(lnT):
            m = np.array([model_rel(b, lnT, logg, av, "DA") for b in names]); S = (wgt * dat * m).sum() / (wgt * m * m).sum(); return float((wgt * (dat - S * m) ** 2).sum()), S, m
        res = minimize_scalar(lambda t: prof(t)[0], bounds=(np.log(wm.TMIN), np.log(wm.TMAX)), method="bounded", options=dict(xatol=1e-4))
        # guard against a local minimum: coarse scan
        grid = np.linspace(np.log(wm.TMIN), np.log(wm.TMAX), 60); cg = np.array([prof(t)[0] for t in grid]); tb = grid[np.argmin(cg)]
        if cg.min() < res.fun - 1e-6:
            res = minimize_scalar(lambda t: prof(t)[0], bounds=(max(np.log(wm.TMIN), tb - 0.06), min(np.log(wm.TMAX), tb + 0.06)), method="bounded", options=dict(xatol=1e-4))
        t = float(res.x); c2, S, m = prof(t); h = 0.02; tl = max(t - h, np.log(wm.TMIN)); th = min(t + h, np.log(wm.TMAX)); cl, Sl, _ = prof(tl); ch, Sh, _ = prof(th)
        curv = (cl - c2) / (tl - t) ** 2 if th == t else ((ch - c2) / (th - t) ** 2 if tl == t else 0.5 * ((cl - c2) / (tl - t) ** 2 + (ch - c2) / (th - t) ** 2))
        dof = len(dat) - 2
        if curv > 0 and dof >= 1:
            infl = max(1.0, np.sqrt(c2 / dof)); slnT = infl / np.sqrt(curv); sS = infl / np.sqrt((wgt * m * m).sum()) / S
            out.update(pkind="fit", T_used=float(np.exp(t)), elnT_used=float(slnT), fit_chi2=float(c2), fit_dof=int(dof), fit_p=float(chi2dist.sf(c2, dof)), fit_n_anchor=len(anchors), fit_scale=float(S))
            for f in ALLF:
                B = f.upper(); p = S * model_rel(B, t, logg, av, "DA"); pl_ = Sl * model_rel(B, tl, logg, av, "DA"); ph = Sh * model_rel(B, th, logg, av, "DA"); sl = (np.log(ph) - np.log(pl_)) / (th - tl)
                out["pred"][f] = float(p); out["slope"][f] = float(sl); out["sig_pred"][f] = float(np.hypot(sl * slnT, sS))
            return out
    if kind in ("DA", "BB"):
        t = np.log(T0); Sg = gaia["G"][0]; out.update(pkind="cat", T_used=T0, elnT_used=elnT)
        for f in ALLF:
            B = f.upper(); p = Sg * model_rel(B, t, logg, av, kind); sl = (np.log(model_rel(B, t + 0.02, logg, av, kind)) - np.log(model_rel(B, t - 0.02, logg, av, kind))) / 0.04
            out["pred"][f] = float(p); out["slope"][f] = float(sl); out["sig_pred"][f] = float(np.hypot(sl * elnT, gaia["G"][1] / Sg))
    return out

def solve_sys(resid, var_other, floor=0.02):
    """sigma_sys >= floor such that robust scatter of resid / sqrt(var_other + sys^2) is 1 (rule C3)"""
    resid = np.asarray(resid, float); var_other = np.asarray(var_other, float); ok = np.isfinite(resid) & np.isfinite(var_other); resid = resid[ok]; var_other = var_other[ok]
    if len(resid) < 5: return np.nan
    f = lambda s: rsd(resid / np.sqrt(var_other + s * s)) - 1
    if f(floor) <= 0: return floor
    lo, hi = floor, 2.0
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        if f(mid) > 0: lo = mid
        else: hi = mid
    return float(hi)

def const_get(C, table, f, pkind, default=np.nan):
    t = C[table]
    return t.get((f, pkind), t.get((f, "all"), default))

def anchor_for(f, flux, pkind):
    """reddest valid anchor (E2): F087, else F062; F106 for f >= F158 when neither exists"""
    for a in ("f087", "f062"):
        if a in flux and np.isfinite(flux[a]) and flux[a] > 0: return a
    if f in RED and "f106" in flux and np.isfinite(flux["f106"]) and flux["f106"] > 0: return "f106"
    return None

def stats_one(P, flux, err, C, visits=None, progkey=None):
    """A and B per infrared filter and the E3 decision (before vetoes) for sign +1 (excess) and -1 (mirror)."""
    res = dict(A={}, B={}, r={}, frac={}, anchor={}, nvisA3={}, nvisA3m={})
    pk = P["pkind"]
    if pk == "none": return res, dict(tier=0, f_i=None, single=False), dict(tier=0, f_i=None, single=False)
    def delta(f):
        d = C["delta_prog"].get((f, pk, progkey.get(f) if progkey else None))
        return d if d is not None else const_get(C, "delta", f, pk, 0.0)
    rr = {}; st = {}
    for f in ALLF:
        if f in flux and np.isfinite(flux[f]) and flux[f] > 0 and f in P["pred"]:
            rr[f] = np.log(flux[f] / P["pred"][f]) - delta(f); st[f] = err[f] / flux[f]
    for f in IR:
        if f not in rr: continue
        sy = const_get(C, "sys", f, pk); tot = np.sqrt(st[f] ** 2 + P["sig_pred"][f] ** 2 + sy ** 2)
        res["r"][f] = rr[f]; res["A"][f] = rr[f] / tot; res["frac"][f] = float(np.expm1(rr[f]))
        a = anchor_for(f, flux, pk)
        if a is not None and a in rr and PIV[a] < PIV[f]:
            sb = C["sysB"].get((f, a, pk), C["sysB"].get((f, a, "all"), np.nan))
            if np.isfinite(sb):
                vb = st[f] ** 2 + st[a] ** 2 + ((P["slope"][f] - P["slope"][a]) * P["elnT_used"]) ** 2 + sb ** 2
                res["B"][f] = (rr[f] - rr[a]) / np.sqrt(vb); res["anchor"][f] = a
        if visits and f in visits:
            n = 0; nm = 0
            for fv, ev in visits[f]:
                if fv > 0:
                    a_v = (np.log(fv / P["pred"][f]) - delta(f)) / np.sqrt((ev / fv) ** 2 + P["sig_pred"][f] ** 2 + sy ** 2); n += a_v >= 3; nm += a_v <= -3
            res["nvisA3"][f] = int(n); res["nvisA3m"][f] = int(nm)
    dec = []
    for sgn in (1, -1):
        A = {f: sgn * v for f, v in res["A"].items()}; B = {f: sgn * v for f, v in res["B"].items()}; nv = res["nvisA3"] if sgn == 1 else res["nvisA3m"]
        red = [f for f in RED if f in A and A[f] >= 4]; d = dict(tier=0, f_i=None, single=False, second=None)
        if red:
            fi = max(red, key=lambda f: A[f]); d["f_i"] = fi
            others = [f for f in IR if f != fi and f in A and A[f] >= 3]
            ii = bool(others) or nv.get(fi, 0) >= 2; d["second"] = others[0] if others else ("visits" if nv.get(fi, 0) >= 2 else None)
            if ii:
                if fi in B:
                    a = res["anchor"][fi]; grows = (B[fi] >= 3) and (sgn * res["r"][fi] > sgn * rr[a])
                    d["tier"] = 1 if grows else 0; d["fail_iii"] = not grows
                else: d["tier"] = 2
            else: d["single"] = True
        else:
            d["single"] = any(A[f] >= 4 for f in A)
        dec.append(d)
    return res, dec[0], dec[1]
