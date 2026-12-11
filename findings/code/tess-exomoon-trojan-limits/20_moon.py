"""Channel A: exomoon search (orbital sampling effect in the folded transit, plus transit timing/duration) for one
slice of the target list; real data, shifted-phase controls, subsets, injections of physical moons.
usage: python -I code/exomoon/20_moon.py <part> <nparts> [--noinj] [--only=<planet>]     (from the project root)
Output: work/exomoon/moon/<planet>.json and <planet>.npz (folded detrended data, model, residuals, timing table)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"   # shared machine: one thread per process
import json, math, os, sys, zlib
import numpy as np
import batman
from scipy.optimize import least_squares
from scipy.stats import chi2 as chi2dist
sys.path.insert(0, "code/exomoon")
import xlib as X

OUT = X.W + "/moon"; os.makedirs(OUT, exist_ok=True)
RADII = [0.5, 0.7, 1.0, 1.4, 2.0, 2.8, 4.0]
AFRAC = [0.25, 0.6, 1.0]
DTHR = 25.0
CAD = 2.0 / 1440.0

class TM:
    """batman wrapper with a cached model object per time array."""
    def __init__(self, P, u):
        self.P = P; self.u = list(u); self._key = None; self._m = None
        self.p = batman.TransitParams(); self.p.t0 = 0.0; self.p.per = P; self.p.ecc = 0.0; self.p.w = 90.0
        self.p.limb_dark = "quadratic"; self.p.u = self.u; self.p.rp = 0.1; self.p.a = 10.0; self.p.inc = 90.0
    def __call__(self, tau, k, aR, b):
        self.p.rp = k; self.p.a = aR; self.p.inc = math.degrees(math.acos(min(max(b / aR, 0.0), 1.0)))
        if tau is not self._key:                      # keep a reference so the identity test is safe
            self._m = batman.TransitModel(self.p, tau); self._key = tau
        return self._m.light_curve(self.p)

def limb_I(z, u):
    mu = np.sqrt(np.clip(1 - z * z, 0, 1))
    return (1 - u[0] * (1 - mu) - u[1] * (1 - mu) ** 2) / (1 - u[0] / 3 - u[1] / 6)

def ose_template(tau, P, k, aR, b, u, asR, nphi=96):
    """Orbital-sampling average of a unit-depth moon on a circular coplanar orbit of radius asR (stellar radii)."""
    phi = (np.arange(nphi) + 0.5) / nphi * 2 * np.pi
    x = asR * np.cos(phi)
    vis = np.abs(x) > k                                   # hidden in front of / behind the planet otherwise
    Xp = aR * np.sin(2 * np.pi * tau / P)
    S = np.zeros(tau.size)
    for xi in x[vis]:
        z = np.sqrt((Xp + xi) ** 2 + b * b)
        m = z < 1
        S[m] += limb_I(z[m], u)
    return S / nphi

def moon_dip(tau, tabs, P, k, aR, b, u, ks, asR, Ps, phi0):
    """Flux decrement of a physical moon of radius ks (stellar radii) at orbital radius asR, period Ps (d)."""
    phi = phi0 + 2 * np.pi * tabs / Ps
    xs = asR * np.cos(phi)
    z = np.sqrt((aR * np.sin(2 * np.pi * tau / P) + xs) ** 2 + b * b)
    frac = np.clip((1 + ks - z) / (2 * ks), 0, 1)        # linear taper across the limb
    dip = ks * ks * limb_I(np.minimum(z, 1.0), u) * frac
    dip[np.abs(xs) < max(k - ks, 0.0)] = 0.0
    return dip

def coarse_shift(t, fl, sig, tn, S, T14d):
    if S <= 0.5 * T14d + 1e-9: return 0.0, 0.0
    best = (0.0, 0.0); half = 0.4 * T14d; need = 0.6 * 2 * half / CAD
    a, b = np.searchsorted(t, [tn - S - T14d, tn + S + T14d])
    ts, fs = t[a:b], fl[a:b]
    if ts.size < need: return 0.0, 0.0
    cs = np.concatenate([[0.0], np.cumsum(fs)])
    for d in np.arange(-S, S + 1e-9, T14d / 20.0):
        i, j = np.searchsorted(ts, [tn + d - half, tn + d + half])
        n = j - i
        if n < need: continue
        s = -(cs[j] - cs[i]) / (sig * math.sqrt(n))
        if s > best[1]: best = (d, s)
    return best if best[1] >= 6.0 else (0.0, best[1])

def time_fit(t, f, tn, T14d, tfine, mfine, sigma_guess):
    """Fit the mid-time (and duration scale) of one transit with a quadratic baseline. Returns dict or None."""
    Ft = max(T14d, 0.2)
    a_, b_ = np.searchsorted(t, [tn - 0.5 * T14d - Ft, tn + 0.5 * T14d + Ft])
    tt = t[a_:b_] - tn; y = 1.0 + f[a_:b_]
    nin = (np.abs(tt) < 0.5 * T14d).sum()
    if nin < 0.7 * T14d / CAD or (tt < -0.5 * T14d).sum() < 0.4 * Ft / CAD or (tt > 0.5 * T14d).sum() < 0.4 * Ft / CAD: return None
    def chi(d, s):
        T = np.interp((tt - d) / s, tfine, mfine, left=1.0, right=1.0)
        A = np.vstack([T, T * tt, T * tt * tt]).T
        c, *_ = np.linalg.lstsq(A, y, rcond=None)
        r = y - A @ c
        return float(r @ r)
    ds = np.arange(-0.5 * T14d, 0.5 * T14d + 1e-9, max(1.0 / 1440.0, T14d / 120.0))
    c1 = np.array([chi(d, 1.0) for d in ds]); i = int(np.argmin(c1))
    if i == 0 or i == ds.size - 1: return None
    dof = tt.size - 4; s2 = c1[i] / dof
    den = c1[i - 1] - 2 * c1[i] + c1[i + 1]
    if den <= 0: return None
    dbest = ds[i] + 0.5 * (ds[1] - ds[0]) * (c1[i - 1] - c1[i + 1]) / den
    sig_t = math.sqrt(2 * s2 / den) * (ds[1] - ds[0])
    ss = np.arange(0.7, 1.301, 0.02)
    c2 = np.array([chi(dbest, s) for s in ss]); j = int(np.argmin(c2))
    if 0 < j < ss.size - 1 and (c2[j - 1] - 2 * c2[j] + c2[j + 1]) > 0:
        den2 = c2[j - 1] - 2 * c2[j] + c2[j + 1]
        sbest = ss[j] + 0.5 * 0.02 * (c2[j - 1] - c2[j + 1]) / den2; sig_s = math.sqrt(2 * (c2[j] / dof) / den2) * 0.02
    else: sbest, sig_s = float("nan"), float("nan")
    return dict(dt=dbest, sig_t=sig_t, s=sbest, sig_s=sig_s, rms=math.sqrt(s2))

def detrend_one(t, f, bad, ti, H, F):
    a_, b_ = np.searchsorted(t, [ti - H - F, ti + H + F])
    tt = t[a_:b_] - ti; y = 1.0 + f[a_:b_]; bd = bad[a_:b_]
    inw = np.abs(tt) < H
    good = ~bd
    if (inw & good).sum() < 0.7 * 2 * H / CAD: return None
    L = (tt <= -H) & good; R = (tt >= H) & good
    if L.sum() < 0.5 * F / CAD or R.sum() < 0.5 * F / CAD: return None
    fl = L | R; x = tt / (H + F); n = fl.sum(); best = None
    for order in range(0, 4):
        c = np.polyfit(x[fl], y[fl], order)
        r = y[fl] - np.polyval(c, x[fl]); rss = float(r @ r)
        bic = n * math.log(rss / n) + (order + 1) * math.log(n)
        if best is None or bic < best[0]: best = (bic, c, math.sqrt(rss / max(n - order - 1, 1)), order)
    yy = y / np.polyval(best[1], x)
    return tt[good], yy[good], best[2], best[3]

def fold_fit(tau, y, sg, tm, k0, aR0, b0, u, P, as_grid_R, do_ose=True):
    def res0(p): return (y - tm(tau, p[0], p[1], p[2])) / sg
    lo = [0.3 * k0, 0.3 * aR0, 0.0]; hi = [3 * k0, 3 * aR0, 0.98]
    x0 = [k0, aR0, min(max(b0, 0.01), 0.95)]
    f0 = least_squares(res0, x0, bounds=(lo, hi), x_scale=[k0, aR0, 0.3])
    chi0 = float(2 * f0.cost); k1, aR1, b1 = f0.x
    out = dict(k=float(k1), aR=float(aR1), b=float(b1), chi0=chi0, n=int(tau.size))
    if not do_ose: return out, None
    per = []
    for asR in as_grid_R:
        S = ose_template(tau, P, k1, aR1, b1, u, asR)
        def res1(p): return (y - tm(tau, p[0], p[1], p[2]) + p[3] * S) / sg
        f1 = least_squares(res1, [k1, aR1, b1, 0.0], bounds=(lo + [-np.inf], hi + [np.inf]), x_scale=[k0, aR0, 0.3, 1e-4])
        try:
            J = f1.jac; cov = np.linalg.inv(J.T @ J); eA = float(math.sqrt(cov[3, 3]))
        except Exception: eA = float("nan")
        per.append(dict(asR=float(asR), D=float(chi0 - 2 * f1.cost), A=float(f1.x[3]), eA=eA, k=float(f1.x[0])))
    pos = [p for p in per if p["A"] > 0]; neg = [p for p in per if p["A"] <= 0]
    bp = max(pos, key=lambda p: p["D"]) if pos else None; bn = max(neg, key=lambda p: p["D"]) if neg else None
    out.update(D=bp["D"] if bp else 0.0, A=bp["A"] if bp else 0.0, eA=bp["eA"] if bp else float("nan"), asR=bp["asR"] if bp else float("nan"),
               Dneg=bn["D"] if bn else 0.0, Aneg=bn["A"] if bn else 0.0, per_as=per)
    return out, (k1, aR1, b1)

def pipeline(t, f, bad, cfg, pred, S, tm, light=False):
    """pred: predicted mid-times; S: search half-width for the coarse time shift. bad: points never used."""
    P, T14d, H, F, u = cfg["P"], cfg["T14d"], cfg["H"], cfg["F"], cfg["u"]
    k, aR, b = cfg["k"], cfg["aR"], cfg["b"]
    g = ~bad
    tg, fg = t[g], f[g]
    if S > 0.5 * T14d + 1e-9:
        fl = X.flatten(t, f, cfg["sec"], bad, max(3 * T14d, 1.0))
        flg = fl[g]; okf = np.isfinite(flg); sig = X.robust_sigma(flg[okf])
    else:
        flg = fg; okf = np.ones(fg.size, bool); sig = 1.0
    tfine = np.arange(-1.5 * T14d, 1.5 * T14d, 20.0 / 86400.0)
    tgo, flo = tg[okf], flg[okf]
    times = []
    lo_ = np.searchsorted(tg, pred - S - H); hi_ = np.searchsorted(tg, pred + S + H)
    cand = [(n, tn) for n, tn in enumerate(pred) if hi_[n] - lo_[n] > 0.5 * T14d / CAD]
    for it in range(2):
        mfine = tm(tfine, k, aR, b)
        times = []
        for n, tn in cand:
            dc, sc = coarse_shift(tgo, flo, sig, tn, S, T14d) if S > 0.5 * T14d + 1e-9 else (0.0, 0.0)
            q = time_fit(tg, fg, tn + dc, T14d, tfine, mfine, sig)
            if q is None:
                times.append(dict(n=n, tpred=float(tn), t=float(tn), sig_t=float("nan"), fitted=False, tfitok=False, coarse=float(dc), coarse_snr=float(sc), s=float("nan"), sig_s=float("nan")))
            else:
                fitted = bool(q["sig_t"] < 0.1 * T14d)
                times.append(dict(n=n, tpred=float(tn), t=float(tn + dc + q["dt"]) if fitted else float(tn), sig_t=float(q["sig_t"]), fitted=fitted, tfitok=True,
                                  coarse=float(dc), coarse_snr=float(sc), s=float(q["s"]), sig_s=float(q["sig_s"])))
        nok = sum(q["tfitok"] for q in times); nfit = sum(q["fitted"] for q in times)
        timing_mode = nok > 0 and nfit >= 0.5 * nok       # per-transit times if most transits can be timed, else linear ephemeris
        taus, ys, sgs, idx, orders = [], [], [], [], []
        for i, q in enumerate(times):
            q["used"] = False
            if timing_mode and not q["fitted"]: continue
            if not timing_mode: q["t"] = q["tpred"]
            d = detrend_one(t, f, bad, q["t"], H, F)
            q["used"] = d is not None
            if d is None: continue
            taus.append(d[0]); ys.append(d[1]); sgs.append(np.full(d[0].size, d[2])); idx.append(np.full(d[0].size, i)); orders.append(d[3])
            q["flank_rms"] = float(d[2]); q["order"] = int(d[3])
        if not taus: return None
        tau = np.concatenate(taus); y = np.concatenate(ys); sg = np.concatenate(sgs); ix = np.concatenate(idx)
        if it == 0:
            o, shp = fold_fit(tau, y, sg, tm, k, aR, b, u, P, [], do_ose=False)
            k, aR, b = o["k"], o["aR"], o["b"]
    o, shp = fold_fit(tau, y, sg, tm, k, aR, b, u, P, cfg["as_grid_R"])
    o["ntr"] = int(len(taus)); o["times"] = times; o["timing_mode"] = bool(timing_mode)
    if light: return o
    o["_fold"] = (tau, y, sg, ix)
    return o

def timing_stats(times, P):
    tt = [q for q in times if q.get("fitted") and q.get("used")]
    out = dict(n_timed=len(tt))
    if len(tt) < 4: return out
    n = np.array([q["n"] for q in tt], float); tm_ = np.array([q["t"] for q in tt]); e = np.array([q["sig_t"] for q in tt])
    A = np.vstack([np.ones(n.size), n]).T
    c = np.linalg.lstsq(A / e[:, None], tm_ / e, rcond=None)[0]
    r = tm_ - A @ c; chi = float(np.sum((r / e) ** 2)); dof = n.size - 2
    out.update(ttv_chi2=chi, ttv_dof=dof, ttv_p=float(chi2dist.sf(chi, dof)), ttv_rms_min=float(np.sqrt(np.mean(r ** 2)) * 1440),
               ttv_med_err_min=float(np.median(e) * 1440), P_lin=float(c[1] / 1.0), t0_lin=float(c[0]),
               ttv_rms95_min=float(np.sqrt(np.sum(r ** 2) / chi2dist.ppf(0.05, dof)) * 1440))
    s = np.array([q["s"] for q in tt]); es = np.array([q["sig_s"] for q in tt]); m = np.isfinite(s) & np.isfinite(es) & (es > 0)
    if m.sum() >= 4:
        sm = np.sum(s[m] / es[m] ** 2) / np.sum(1 / es[m] ** 2); chis = float(np.sum(((s[m] - sm) / es[m]) ** 2))
        out.update(tdv_chi2=chis, tdv_dof=int(m.sum() - 1), tdv_p=float(chi2dist.sf(chis, m.sum() - 1)), tdv_rms_frac=float(np.std(s[m])), tdv_med_err_frac=float(np.median(es[m])))
        if out["ttv_p"] < 1e-3 and out["tdv_p"] < 1e-3 and m.sum() >= 6:
            # common-period sinusoids; moon signature: TDV leads/lags TTV by 90 deg
            best = None
            for per in np.linspace(2.0, max(2.5, (n.max() - n.min())), 400):
                w = 2 * np.pi * n[m] / per
                B = np.vstack([np.sin(w), np.cos(w), np.ones(w.size)]).T
                c1 = np.linalg.lstsq(B / e[m][:, None], r[m] / e[m], rcond=None)[0]; c2 = np.linalg.lstsq(B / es[m][:, None], s[m] / es[m], rcond=None)[0]
                tot = float(np.sum(((r[m] - B @ c1) / e[m]) ** 2) + np.sum(((s[m] - B @ c2) / es[m]) ** 2))
                if best is None or tot < best[0]: best = (tot, per, c1, c2)
            ph1 = math.atan2(best[2][1], best[2][0]); ph2 = math.atan2(best[3][1], best[3][0])
            dphi = abs((math.degrees(ph2 - ph1) + 180) % 360 - 180)
            out.update(joint_period_cycles=float(best[1]), ttv_tdv_phase_deg=float(dphi), moon_phase_test=bool(abs(dphi - 90) < 30))
    out["table"] = [[q["n"], q["t"], q["sig_t"], q["s"], q["sig_s"], float(r_)] for q, r_ in zip(tt, r)]
    return out

def run_planet(row, lc, rows, do_inj=True):
    name = row["pl_name"]; t, f0, sec = lc["t"], lc["f"], lc["sec"]
    P = row["P"]; T14d = row["T14_h"] / 24.0; k = row["k"]; b = min(row["b"], 0.9); aR = row["aR"]
    u = X.ld_coeffs(row["teff"])
    # geometry consistent with the catalogue duration (the catalogue a/R* can disagree with T14 for eccentric orbits)
    aR = max(P / (math.pi * T14d) * math.sqrt(max((1 + k) ** 2 - b * b, 0.01)), 1.5)
    Mp = row["Mp_e"] * X.ME; Ms = row["Ms"] * X.MSUN; Rs = row["Rs"] * X.RSUN; Rp = row["Rp_e"] * X.RE
    a_p = (X.G * Ms * (P * X.DAY) ** 2 / (4 * math.pi ** 2)) ** (1 / 3)
    amax = row["amax_Rp"] * Rp; aroche = row["aroche_Rp"] * Rp
    xmax_d = row["xmax_h"] / 24.0
    H = xmax_d + 0.5 * T14d + 10.0 / 1440.0
    F = max(2 * T14d, 0.5 * H, 0.3)
    amin = max(aroche, 1.5 * Rp)
    as_grid = np.linspace(amin, amax, 8)
    sib = [x for x in rows if x["pl_name"] != name]
    bad_sib = X.transit_mask(t, sib) if sib else np.zeros(t.size, bool)
    tm = TM(P, u)
    cfg = dict(P=P, T14d=T14d, H=H, F=F, u=u, k=k, aR=aR, b=b, sec=sec, as_grid_R=list(as_grid / Rs))
    # linear ephemeris refined on a flattened copy
    m0 = X.transit_mask(t, rows, scale=2.0, pad=0.05)
    fl0 = X.flatten(t, f0, sec, m0, max(3 * T14d, 1.0)); g = np.isfinite(fl0) & ~bad_sib
    Pf, t0f, snr, snr_cat, tc = X.refine_ephemeris(t[g], fl0[g], P, row["t0b"], T14d)
    if snr < 7: Pf, t0f = P, tc
    n0 = math.floor((t[0] - t0f) / Pf) - 1; n1 = math.ceil((t[-1] - t0f) / Pf) + 1
    pred = t0f + np.arange(n0, n1 + 1) * Pf
    S = max(0.5 * T14d, min(0.03 * P, 2.5))
    out = dict(pl_name=name, tic=int(row["tic"]), P_cat=P, P_ref=Pf, t0_ref_btjd=t0f, eph_snr=float(snr), T14_h=row["T14_h"], k_cat=k, aR_used=aR, b_cat=b,
               Rs=row["Rs"], Rp_e=row["Rp_e"], Mp_e=row["Mp_e"], e=row["e"], tmag=row["tmag"], H_h=H * 24, F_h=F * 24, S_h=S * 24, xmax_h=row["xmax_h"],
               amax_Rp=row["amax_Rp"], aroche_Rp=row["aroche_Rp"], RH_Rp=row["RH_Rp"], as_grid_Rp=list(as_grid / Rp), nsec=int(len(np.unique(sec))))
    real = pipeline(t, f0, bad_sib, cfg, pred, S, tm)
    if real is None:
        out["error"] = "no usable transit"; json.dump(out, open("%s/%s.json" % (OUT, name.replace(" ", "_")), "w")); return out
    tau, y, sg, ix = real.pop("_fold")
    out["real"] = {k_: v for k_, v in real.items()}
    used = [q for q in real["times"] if q["used"]]
    tfit = np.array([q["t"] for q in used])
    out["timing"] = timing_stats(real["times"], P)
    # timing-based mass limit for a moon at a_max: rms_TTV = a_s (Ms/Mp) / v_p / sqrt(2)
    vp = 2 * math.pi * a_p / P                                         # m per day
    if "ttv_rms95_min" in out["timing"]:
        out["timing"]["moon_mass_limit_amax_Me"] = float(math.sqrt(2) * out["timing"]["ttv_rms95_min"] / 1440.0 * vp * Mp / amax / X.ME)
        out["timing"]["ttv_amp_1Me_amax_min"] = float(amax * X.ME / Mp / vp * 1440.0)
    # subsets on the already detrended fold
    sub = {}
    order_i = np.unique(ix)
    sets = dict(odd=order_i[1::2], even=order_i[0::2], first=order_i[: len(order_i) // 2], second=order_i[len(order_i) // 2:])
    for nm, ii in sets.items():
        m = np.isin(ix, ii)
        if len(ii) < 1 or m.sum() < 50: continue
        o, _ = fold_fit(tau[m].copy(), y[m], sg[m], tm, real["k"], real["aR"], real["b"], u, P, cfg["as_grid_R"])
        sub[nm] = dict(D=o["D"], A=o["A"], eA=o["eA"], asR=o["asR"], Dneg=o["Dneg"], Aneg=o["Aneg"], ntr=int(len(ii)),
                       per_as=[[p["asR"], p["D"], p["A"], p["eA"]] for p in o["per_as"]])
    out["subsets"] = sub
    # model and residuals for plots
    kk, aa, bb = real["k"], real["aR"], real["b"]
    model0 = tm(tau, kk, aa, bb)
    np.savez_compressed("%s/%s.npz" % (OUT, name.replace(" ", "_")), tau=tau.astype("f4"), y=y.astype("f4"), sg=sg.astype("f4"), ix=ix.astype("i2"), model=model0.astype("f4"))
    # --- controls: planet model injected at shifted epochs, real transit windows excluded
    smin = 2 * H + F + 0.05
    ctrl = []
    if P - 2 * smin > H:
        nsh = int(min(24, max(4, math.floor((P - 2 * smin) / H))))
        shifts = np.linspace(smin, P - smin, nsh)
        bad_real = bad_sib.copy()
        for ti in tfit: bad_real |= np.abs(t - ti) < H
        for q in real["times"]:
            if not q["used"]: bad_real |= np.abs(t - (q["tpred"] + q["coarse"])) < H + 0.5 * T14d
        for sh in shifts:
            fc = f0.copy()
            for ti in tfit:
                m = np.abs(t - ti - sh) < 0.75 * T14d
                if m.any(): fc[m] = (1 + fc[m]) * tm(np.ascontiguousarray(t[m] - ti - sh), kk, aa, bb) - 1
            c = pipeline(t, fc, bad_real, cfg, tfit + sh, 0.5 * T14d, tm, light=True)
            if c is None: continue
            ctrl.append(dict(shift=float(sh), D=c["D"], A=c["A"], Dneg=c["Dneg"], Aneg=c["Aneg"], ntr=c["ntr"], k=c["k"]))
    out["controls"] = ctrl
    cmax = max([c["D"] for c in ctrl], default=0.0)
    out["control_max_D"] = cmax; out["n_controls"] = len(ctrl)
    thr = max(DTHR, cmax)
    out["above_threshold"] = bool(real["D"] >= DTHR and real["A"] > 0 and real["D"] > cmax)
    # --- injections of physical moons into the raw flux
    if do_inj:
        rng = np.random.default_rng(zlib.crc32(name.encode()))
        inj = []
        radii = [R for R in RADII if R < row["Rp_e"]]
        near = np.zeros(t.size, bool)
        for ti in tfit: near |= np.abs(t - ti) < H + 0.02
        tnear = t[near]; tin = np.zeros(tnear.size);
        j = np.argmin(np.abs(tnear[:, None] - tfit[None, :]), axis=1); taun = tnear - tfit[j]
        for fr in AFRAC:
            a_s = max(fr * amax, amin)
            Ps = 2 * math.pi * math.sqrt(a_s ** 3 / (X.G * Mp)) / X.DAY
            for R in radii:
                for rep in range(3):
                    phi0 = rng.uniform(0, 2 * np.pi)
                    dip = moon_dip(taun, tnear, P, kk, aa, bb, u, R * X.RE / Rs, a_s / Rs, Ps, phi0)
                    fi = f0.copy(); fi[near] = (1 + fi[near]) * (1 - dip) - 1
                    q = pipeline(t, fi, bad_sib, cfg, pred, S, tm, light=True)
                    if q is None: continue
                    inj.append(dict(afrac=fr, a_Rp=float(a_s / Rp), Ps_d=float(Ps), R=R, D=q["D"], A=q["A"], asR=q["asR"], rec=bool(q["D"] >= thr and q["A"] > 0),
                                    A_true=float((R * X.RE / Rs) ** 2)))
        out["inj"] = inj
        lim = {}
        for key, sel in [("all", lambda q: True)] + [("a%.2f" % fr, (lambda q, fr=fr: q["afrac"] == fr)) for fr in AFRAC]:
            best = None
            for R in sorted(radii, reverse=True):
                qq = [q for q in inj if q["R"] == R and sel(q)]
                if qq and np.mean([q["rec"] for q in qq]) >= 0.5: best = R
                else: break
            lim[key] = best
        out["limit_Re"] = lim
    json.dump(out, open("%s/%s.json" % (OUT, name.replace(" ", "_")), "w"))
    return out

if __name__ == "__main__":
    import pandas as pd
    part, nparts = int(sys.argv[1]), int(sys.argv[2]); do_inj = "--noinj" not in sys.argv
    only = [a.split("=", 1)[1] for a in sys.argv if a.startswith("--only=")]
    T = pd.read_csv(X.W + "/cat/targets_A.csv")
    it = list(enumerate(T.iterrows()))
    if "--reverse" in sys.argv: it = it[::-1]
    for i, (_, row) in it:
        if i % nparts != part: continue
        name = row["pl_name"]
        if only and name not in only: continue
        fo = "%s/%s.json" % (OUT, name.replace(" ", "_"))
        if os.path.exists(fo) and not only: continue
        if not os.path.exists("%s/lc/%s.npz" % (X.W, row["tic"])):
            print("no light curve", name, flush=True); continue
        try:
            rows = [x for x in X.planet_rows(row["tic"]) if np.isfinite(x["t0b"])]
            r = [x for x in rows if x["pl_name"] == name][0]
            lc = X.load_lc(row["tic"])
            o = run_planet(r, lc, rows, do_inj)
            if "error" in o: print(name, o["error"], flush=True); continue
            tg = o["timing"]
            print("%-14s ntr %2d k %.4f (cat %.4f) timed %d ttv rms %.2f min (err %.2f) nctrl %d limit %s" % (
                name, o["real"]["ntr"], o["real"]["k"], o["k_cat"], tg.get("n_timed", 0), tg.get("ttv_rms_min", float("nan")),
                tg.get("ttv_med_err_min", float("nan")), o["n_controls"], o.get("limit_Re")), flush=True)
        except Exception as e:
            import traceback; traceback.print_exc(); print("FAILED", name, repr(e)[:200], flush=True)
