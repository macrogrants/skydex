"""Vetting of near-HZ signals (PREREG items 1-4): activity indicators, GP comparison, aliases, data splits."""
import json

import numpy as np
import pandas as pd

from .data import ROOT
from .rvmodel import Data, baluev_fap, baluev_fap_std, fit_full, k_uncertainty, keplerian, periodogram, wls
from .search import load_star

IND = ["fwhm", "bis", "crx", "dlw", "halpha", "rhk", "sval", "hidx", "cairt"]


def alias_periods(P, T):
    f = 1 / P
    out = {}
    for name, fa in (("1d", 1.0), ("sid", 1.0027379), ("1yr", 1 / 365.25)):
        for s, lab in ((+1, "+"), (-1, "-")):
            g = abs(f + s * fa)   # a negative alias frequency is the alias at |f - fa|
            if g > 0 and 1 / g >= 1.1 and 1 / g <= 3 * T:
                out[name + lab] = 1 / g
    return out


def indicator_data(d, key):
    y = d.ind.get(key)
    if y is None:
        return None
    m = np.isfinite(y)
    if m.sum() < 20:
        return None
    t, y, inst = d.t[m], y[m], d.inst[m]
    err = np.zeros_like(y)
    for i in np.unique(inst):
        k = inst == i
        mad = 1.4826 * np.median(np.abs(y[k] - np.median(y[k])))
        err[k] = mad if mad > 0 else (np.std(y[k]) or 1.0)
    names = [d.names[i] for i in np.unique(inst)]
    remap = {i: j for j, i in enumerate(np.unique(inst))}
    di = Data(t, y, err, np.array([remap[i] for i in inst]), names)
    di.jit = np.zeros(di.ni)
    return di


def indicator_periodogram(di):
    """Indicator periodogram with offsets + linear trend, standard normalisation; returns freqs, Z (= dchi2/chi2_0)."""
    from .rvmodel import freq_grid
    fr = freq_grid(di, pmin=1.1, pmax_factor=1.0)
    pw, chi0 = periodogram(di, di.rv, fr, trend=True)
    return fr, pw / chi0


def window_fap(di, fr, Z, f0, width):
    """Global (whole-grid) Baluev FAP of the highest indicator peak within f0 ± width (deviation 3)."""
    m = np.abs(fr - f0) <= width
    if not m.any():
        return None, 1.0
    j = np.argmax(np.where(m, Z, -1))
    return float(1 / fr[j]), baluev_fap_std(Z[j], fr[-1], di.tt, 1.0 / di.err ** 2, di.ni + 1)


def activity_checks(d, fit, idx):
    P = fit["planets"][idx][0]
    T = d.T
    model = keplerian(d.tt, *fit["planets"][idx])
    res = {}
    flags = []
    for key in IND:
        di = indicator_data(d, key)
        if di is None:
            continue
        r = {}
        fr, Z = indicator_periodogram(di)
        for lab, Pp in [("P", P)] + list(alias_periods(P, T).items()):
            pk, fap = window_fap(di, fr, Z, 1 / Pp, 1 / T)
            r[lab] = dict(P_peak=pk, fap=fap)
            if fap < 1e-2:
                flags.append(f"{key}@{lab}")
        # correlation with the planet model (indicator mean-subtracted per instrument)
        m = np.isfinite(d.ind[key])
        y = d.ind[key][m].copy()
        for i in np.unique(d.inst[m]):
            k = d.inst[m] == i
            y[k] -= np.median(y[k])
        rr = float(np.corrcoef(model[m], y)[0, 1]) if np.std(y) > 0 else 0.0
        r["pearson_model"] = rr
        if abs(rr) > 0.3:
            flags.append(f"{key}:r={rr:.2f}")
        # strongest indicator peaks (rotation candidates), with their global FAP
        top = np.argsort(Z)[::-1][:400]
        peaks = []
        for j in top:
            if all(abs(fr[j] - 1 / q[0]) > 2 / T for q in peaks):
                peaks.append((float(1 / fr[j]), baluev_fap_std(Z[j], fr[-1], di.tt, 1.0 / di.err ** 2, di.ni + 1)))
            if len(peaks) >= 3:
                break
        r["top_periods"] = [q[0] for q in peaks]
        r["top_faps"] = [q[1] for q in peaks]
        r["top_fap"] = peaks[0][1] if peaks else 1.0
        res[key] = r
    return res, flags


def gp_compare(d, fit, idx, prot_guess):
    """celerite2 RotationTerm GP: GP alone vs GP + this Keplerian (others fixed at ML values)."""
    import celerite2
    from celerite2 import terms
    from scipy.optimize import minimize

    others = [q for j, q in enumerate(fit["planets"]) if j != idx]
    base = d.rv - sum((keplerian(d.tt, *q) for q in others), np.zeros_like(d.rv))
    X = d.lin_design(True)
    cand = fit["planets"][idx]

    def nll(theta, with_kep):
        lsig, lprot, lq0, ldq, f = theta[:5]
        ljit = theta[5:5 + d.ni]
        y = base.copy()
        if with_kep:
            P, K, ph = theta[5 + d.ni:8 + d.ni]
            y = y - K * np.cos(2 * np.pi * d.tt / P + ph)
        var = d.err ** 2 + np.exp(2 * ljit)[d.inst]
        try:
            k = terms.RotationTerm(sigma=np.exp(lsig), period=np.exp(lprot), Q0=np.exp(lq0), dQ=np.exp(ldq),
                                   f=1 / (1 + np.exp(-f)))
            gp = celerite2.GaussianProcess(k, mean=0.0)
            gp.compute(d.t, diag=var, quiet=True)
            # profile the linear params by GLS using the GP
            A = np.column_stack([gp.apply_inverse(X[:, j]) for j in range(X.shape[1])])
            beta = np.linalg.solve(X.T @ A, A.T @ y)
            v = -gp.log_likelihood(y - X @ beta)
            return v if np.isfinite(v) else 1e25
        except Exception:
            return 1e25

    sd = np.std(base)
    best = {}
    for with_kep in (False, True):
        bestv = None
        for pr in prot_guess:
            lo, hi = pr * 0.8, pr * 1.2
            # deviation 3: keep the GP rotation period off the candidate period and 2x it (RotationTerm also has P/2)
            for q in (cand[0], 2 * cand[0]):
                if lo < q * 1.1 and hi > q * 0.9:
                    if pr < q:
                        hi = min(hi, q * 0.9)
                    else:
                        lo = max(lo, q * 1.1)
            if hi <= lo:
                continue
            pr = float(np.clip(pr, lo * 1.001, hi * 0.999))
            th = [np.log(sd / 2), np.log(pr), np.log(1.0), np.log(1.0), 0.0] + list(np.log(np.maximum(d.jit, 0.1)))
            bnd = [(np.log(1e-2), np.log(10 * sd + 1)), (np.log(lo), np.log(hi)), (np.log(0.3), np.log(50)),
                   (np.log(0.01), np.log(100)), (-6, 6)] + [(np.log(1e-3), np.log(10 * sd + 1))] * d.ni
            if with_kep:
                th += [cand[0], cand[1], cand[4]]
                bnd += [(cand[0] * 0.98, cand[0] * 1.02), (0, 10 * cand[1] + 1), (-10, 10)]
            o = minimize(nll, th, args=(with_kep,), method="L-BFGS-B", bounds=bnd, options=dict(maxiter=3000))
            if bestv is None or o.fun < bestv.fun:
                bestv = o
        if bestv is None:
            return dict(dlnL=float("nan"), K_gp=float("nan"), P_gp=float("nan"), prot_gp=float("nan"), prot_gp_alone=float("nan"),
                        note="no rotation period away from P and 2P")
        best[with_kep] = bestv
    o1 = best[True]
    # crude sigma_K from the profile: refit with K fixed at K-dK
    K = o1.x[6 + d.ni]
    return dict(dlnL=float(best[False].fun - o1.fun), K_gp=float(K), P_gp=float(o1.x[5 + d.ni]),
                prot_gp=float(np.exp(o1.x[1])), prot_gp_alone=float(np.exp(best[False].x[1])))


def alias_test(d, fit, idx):
    P = fit["planets"][idx][0]
    base_nll = fit["nll"]
    out = {}
    for lab, Pa in alias_periods(P, d.T).items():
        pl = [list(q) for q in fit["planets"]]
        q = pl[idx]
        pl[idx] = [Pa, q[1], 0.05, 0.0, q[4]]
        # find best phase/amp by sinusoid init on residual of others
        others = sum((keplerian(d.tt, *o) for j, o in enumerate(pl) if j != idx), np.zeros_like(d.rv))
        from .search import sinusoid_init
        pl[idx] = sinusoid_init(d, d.rv - others, Pa)
        f = fit_full(d, pl)
        out[lab] = dict(P=float(Pa), dnll=float(f["nll"] - base_nll))  # >0: alias worse
    worst = min([v["dnll"] for v in out.values()], default=np.inf)
    return out, bool(worst > 5)


def split_checks(d, fit, idx):
    P = fit["planets"][idx][0]
    others = sum((keplerian(d.tt, *o) for j, o in enumerate(fit["planets"]) if j != idx), np.zeros_like(d.rv))
    y = d.rv - others
    jit = fit["jit"]
    res = {}

    def sub(mask):
        if mask.sum() < 15:
            return None
        names = [d.names[i] for i in np.unique(d.inst[mask])]
        remap = {i: j for j, i in enumerate(np.unique(d.inst[mask]))}
        ds = Data(d.t[mask], y[mask], d.err[mask], np.array([remap[i] for i in d.inst[mask]]), names)
        ds.t0, ds.tt = d.t0, d.t[mask] - d.t0
        K, sK = k_uncertainty(ds, P, jit[np.unique(d.inst[mask])], ds.rv)
        return dict(n=int(mask.sum()), K=K, sK=sK)

    tm = np.median(d.t)
    res["first_half"] = sub(d.t <= tm)
    res["second_half"] = sub(d.t > tm)
    for i, n in enumerate(d.names):
        if (d.inst == i).sum() >= 20:
            res["inst:" + n] = sub(d.inst == i)
    full = sub(np.ones(len(d.t), bool))
    res["all"] = full
    ok = True
    why = []
    for k, v in res.items():
        if v is None or k == "all":
            continue
        z = abs(v["K"] - full["K"]) / np.hypot(v["sK"], 1e-9)
        if z > 2:
            ok = False; why.append(f"{k}: K={v['K']:.2f}±{v['sK']:.2f} vs {full['K']:.2f}")
    for h in ("first_half", "second_half"):
        v = res[h]
        if v is None or v["K"] / v["sK"] < 2:
            ok = False; why.append(f"{h} K<2σ")
    # stacked power vs N
    order = np.argsort(d.t)
    pw = []
    for frac in (0.5, 0.75, 1.0):
        m = np.zeros(len(d.t), bool); m[order[: int(frac * len(d.t))]] = True
        names = [d.names[i] for i in np.unique(d.inst[m])]
        remap = {i: j for j, i in enumerate(np.unique(d.inst[m]))}
        ds = Data(d.t[m], y[m], d.err[m], np.array([remap[i] for i in d.inst[m]]), names)
        ds.jit = jit[np.unique(d.inst[m])]
        p, _ = periodogram(ds, ds.rv, np.array([1 / P]))
        pw.append(float(p[0]))
    res["stacked_dchi2"] = pw
    if not (pw[2] > pw[1] > pw[0]):
        ok = False; why.append("power not growing with N")
    return res, ok, why


def vet(sid, idx, prot_lit=None):
    r = json.loads((ROOT / "search" / f"{sid}.json").read_text())
    d = load_star(sid)
    d.jit = np.array([r["jit"][n] for n in d.names])
    pl = [[p["P"], p["K"], np.sqrt(p["e"]) * np.cos(p["w"]), np.sqrt(p["e"]) * np.sin(p["w"]), p["phi0"]] for p in r["planets"]]
    fit = fit_full(d, pl)
    d.jit = fit["jit"]
    P = fit["planets"][idx][0]
    act, aflags = activity_checks(d, fit, idx)
    prots = [x for x in ([prot_lit] if prot_lit else []) if x]
    for key in ("fwhm", "halpha", "sval", "rhk", "crx", "dlw", "cairt"):
        if key in act:
            prots += [q for q, f in zip(act[key]["top_periods"], act[key]["top_faps"]) if f < 1e-3 and 3 < q < 200
                      and abs(q - P) / P > 0.1 and abs(q - 2 * P) / (2 * P) > 0.1]
    if prot_lit:
        for pr in [prot_lit, prot_lit / 2]:
            if abs(P - pr) / pr < 0.10:
                aflags.append(f"P within 10% of Prot{'/2' if pr != prot_lit else ''}={pr:.1f}")
    prots = sorted(set(round(x, 2) for x in prots))[:4] or [10.0, 30.0, 60.0]
    gp = gp_compare(d, fit, idx, prots)
    al, alias_ok = alias_test(d, fit, idx)
    sp, split_ok, split_why = split_checks(d, fit, idx)
    out = dict(sid=sid, idx=idx, P=P, K=fit["planets"][idx][1], activity=act, activity_flags=aflags, prot_tried=prots,
               gp=gp, gp_ok=bool(gp["dlnL"] > 10), aliases=al, alias_ok=alias_ok, splits=sp, split_ok=split_ok,
               split_why=split_why)
    out["pass"] = bool(not aflags and out["gp_ok"] and alias_ok and split_ok)
    (ROOT / "vet").mkdir(exist_ok=True)
    (ROOT / "vet" / f"{sid}_{idx}.json").write_text(json.dumps(out, indent=1, default=float))
    return out
