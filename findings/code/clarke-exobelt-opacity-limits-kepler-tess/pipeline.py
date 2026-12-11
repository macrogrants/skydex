"""Clarke-exobelt transit pipeline: windows -> masked local detrending -> planet-only fit ->
linearised planet+belt comparison.  The same function `run` processes real transits, shifted-phase
controls (planet injected, no belt) and injections (planet + belt).  Rules: METHOD_2026-12-11.md.
"""
import numpy as np
from scipy.optimize import least_squares
from beltmodel import Templates, aR_from_T14, q_to_u, u_to_q

CAD = {"kepler_sc": 58.85 / 86400, "kepler_lc": 1765.5 / 86400, "tess": 120.0 / 86400}
BJD0 = {"kepler_sc": 2454833.0, "kepler_lc": 2454833.0, "tess": 2457000.0}
RE_KM, RSUN_KM = 6378.1, 695700.0
GAMMA, BELT_INC, BELT_TILT = 15.0, 80.0, 0.0
ORDERS = (1, 2, 3)          # detrending polynomial orders tried (lowest BIC wins)


def ld_default(teff, cadence):
    """Rough quadratic limb-darkening coefficients (approximate, from memory of Claret-type tables; used only
    as starting values, or held fixed for low signal-to-noise planets)."""
    kep = [(6500, (0.32, 0.30)), (5500, (0.40, 0.27)), (4500, (0.52, 0.19)), (3500, (0.50, 0.24)), (0, (0.42, 0.36))]
    tes = [(6500, (0.22, 0.30)), (5500, (0.30, 0.27)), (4500, (0.40, 0.23)), (3500, (0.36, 0.28)), (0, (0.25, 0.40))]
    for lo, u in (tes if cadence == "tess" else kep):
        if teff >= lo: return u
    return (0.4, 0.25)


def make_cfg(row, siblings, fit=None, tier="single"):
    """row: one line of targets.csv.  siblings: list of (P, tc_bjd, T14_days) of other transiting planets."""
    cad = row["cadence"]; c = {}
    c["name"] = row["pl_name"]; c["cadence"] = cad; c["exp"] = CAD[cad]
    c["P"] = float(row["pl_orbper"]); c["tc0"] = float(row["pl_tranmid"]) - BJD0[cad]
    c["k0"] = float(row["k"]); c["b0"] = float(row["b"]); c["T14_0"] = float(row["T14_h"]) / 24.0
    c["u0"] = ld_default(float(row["st_teff"]), cad)
    c["siblings"] = [(s[0], s[1] - BJD0[cad], s[2]) + tuple(s[3:]) for s in siblings]
    c["k_arch"], c["T14_arch"], c["b_arch"] = c["k0"], c["T14_0"], c["b0"]
    kv = c["k0"]
    if fit is not None:                                   # second pass: duration and impact parameter from the first fit
        c["T14_0"] = float(fit[1]); c["b0"] = float(fit[2]); kv = float(fit[0])
    v = 2 * np.sqrt(max((1 + kv) ** 2 - c["b0"] ** 2, 1e-4)) / c["T14_0"]               # R*/day
    rmin, rH = float(row["rmin_Rp"]), float(row["rH_Rp"])
    rcap = 1.0 * v / c["k0"]                                                            # lead time 1 day, in R_p
    rmax = min(rH, rcap)
    c["two_tier"] = bool(rmin < 6.6 and rmax > 6.6 * 1.3)
    if tier == "near":                                    # radii up to an Earth-analogue belt, short mask
        grid = list(np.geomspace(rmin, 6.6, 4)); hi_r = 6.6
    elif tier == "far":
        grid = list(np.geomspace(6.6, rmax, 7)[1:]); hi_r = rmax
    else:
        grid = list(np.geomspace(rmin, rmax, 8)); hi_r = rmax
        if rmin < 6.6 < rmax: grid.append(6.6)
    if min(grid) < 0.49 * rH < hi_r: grid.append(0.49 * rH)
    c["r_grid"] = sorted(set(np.round(grid, 4)))
    c["tier"] = tier
    rmax = hi_r
    c["rH_Rp"], c["rmin_Rp"], c["rcap_Rp"] = rH, rmin, rcap
    c["S"] = float(min(0.08 * c["P"], 1.0)) if int(row.get("ttv_flag", 0)) == 1 else 0.0
    # half-duration of the belt event: the belt edge leads the planet centre by r, and the part of the belt
    # nearest the stellar equator crosses the longest chord (amended 2026-12-11, see METHOD section 8)
    rs = 1.1 * rmax * c["k0"]
    ymin = max(0.0, max(c["b0"] - 0.1, 0.0) - rs * (np.cos(np.radians(BELT_INC)) + np.sin(np.radians(GAMMA)) * np.sin(np.radians(BELT_INC))))
    c["Hm"] = max((np.sqrt(1 - min(ymin, 0.99) ** 2) + rs) / v, 1.05 * c["T14_0"] / 2 + rmax * c["k0"] / v) + 3 * c["exp"]
    c["Hb"] = float(np.clip(2 * c["Hm"], 0.125, 1.5))
    return c


def prepare_lc(lc, cfg, use_sap=False):
    """Remove the transits of the other planets of the star: at tracked times when the sibling is deep
    enough to be followed transit by transit in this light curve, else at linear-ephemeris times."""
    t = lc["t"]; f = lc["sap"] if use_sap else lc["f"]
    keep = np.ones(t.size, bool); info = []
    for sib in cfg["siblings"]:
        p, tc, d = sib[:3]; k = sib[3] if len(sib) > 3 else np.nan
        tracked = None
        if np.isfinite(k) and k > 0:
            sc = {"P": p, "tc0": tc, "T14_0": d, "k0": k, "exp": cfg["exp"]}
            sig = 1.4826 * np.median(np.abs(np.diff(lc["f"]))) / np.sqrt(2)
            if k * k * np.sqrt(d / cfg["exp"]) / sig >= 15:
                n, tcs = coarse_centres(t, lc["f"], sc, 0.0)
                if n.size >= 3 and n.size >= 0.5 * t.size * cfg["exp"] / p: tracked = tcs
        if tracked is not None:
            j = np.clip(np.searchsorted(tracked, t), 1, tracked.size - 1)
            near = np.where(np.abs(t - tracked[j - 1]) < np.abs(t - tracked[j]), tracked[j - 1], tracked[j])
            keep &= np.abs(t - near) > 0.75 * d + 0.02
            info.append((p, "tracked", int(tracked.size)))
        else:
            ph = (t - tc + 0.5 * p) % p - 0.5 * p
            keep &= np.abs(ph) > 0.75 * d + 0.02
            info.append((p, "linear", 0))
    cfg["sibling_mask"] = info
    return t[keep], f[keep].copy()


def epochs(t, P, tc0, shift, H):
    n0 = int(np.floor((t[0] - tc0 - shift) / P)) - 1; n1 = int(np.ceil((t[-1] - tc0 - shift) / P)) + 1
    n = np.arange(n0, n1 + 1)
    return n, tc0 + shift + n * P


def windows(t, f, n, tcs, cfg, order_max=3):
    """Cut a window round each centre, fit a polynomial to the out-of-mask points only, divide.
    Returns concatenated arrays (tau, flux, sigma, window id, epoch number) and bookkeeping."""
    Hm, Hb, exp = cfg["Hm"], cfg["Hb"], cfg["exp"]
    H = Hm + Hb
    TAU, FL, SG, WID, EP = [], [], [], [], []
    nrej = {"coverage": 0, "rms": 0}
    tmp = []
    for ni, tc in zip(n, tcs):
        i0, i1 = np.searchsorted(t, [tc - H, tc + H])
        if i1 - i0 < 10: continue
        tau = t[i0:i1] - tc; y = f[i0:i1]
        inm = np.abs(tau) <= Hm
        left = tau < -Hm; right = tau > Hm
        if inm.sum() < 0.6 * (2 * Hm / exp) or left.sum() < 0.5 * (Hb / exp) or right.sum() < 0.5 * (Hb / exp):
            nrej["coverage"] += 1; continue
        x = tau / H; out = ~inm
        best = None
        good = out.copy()
        for it in range(3):
            best = None
            for od in ORDERS:
                A = np.vander(x[good], od + 1)
                co, *_ = np.linalg.lstsq(A, y[good], rcond=None)
                rss = np.sum((y[good] - A @ co) ** 2); N = good.sum()
                bic = N * np.log(rss / N) + (od + 1) * np.log(N)
                if best is None or bic < best[0]: best = (bic, od, co)
            res = y - np.vander(x, best[1] + 1) @ best[2]
            s = 1.4826 * np.median(np.abs(res[good] - np.median(res[good])))
            newgood = out & (np.abs(res) < 5 * s)
            if newgood.sum() == good.sum(): break
            good = newgood
        base = np.vander(x, best[1] + 1) @ best[2]
        use = inm | good
        tmp.append((tau[use], y[use] / base[use], s / np.median(base), ni, tc))
    if not tmp: return None
    sig = np.array([w[2] for w in tmp]); med = np.median(sig)
    k = 0; wep = []; wtc = []
    for tau, y, s, ni, tc in tmp:
        if s > 2.5 * med: nrej["rms"] += 1; continue
        TAU.append(tau); FL.append(y); SG.append(np.full(tau.size, s)); WID.append(np.full(tau.size, k)); EP.append(np.full(tau.size, ni)); k += 1
        wep.append(ni); wtc.append(tc)
    if k == 0: return None
    return dict(tau=np.concatenate(TAU), f=np.concatenate(FL), sig=np.concatenate(SG), wid=np.concatenate(WID),
                ep=np.concatenate(EP), nwin=k, nrej=nrej, wep=np.array(wep), wtc=np.array(wtc))


def inject(t, f, cfg, theta, tcs, chi0=0.0, r_Rp=None, T=None):
    """Multiply the flux by a planet (+ belt) model centred on each of tcs."""
    T = T or Templates(cfg["P"], cfg["Hm"] + cfg["Hb"], cfg["exp"])
    k, T14, b, q1, q2 = theta[:5]; u1, u2 = q_to_u(q1, q2)
    curve = T.planet(k, T14, b, u1, u2)
    if chi0 != 0.0: curve = curve + chi0 * T.belt(k, T14, b, u1, u2, r_Rp * cfg["k0"], gamma_deg=GAMMA, inc_deg=BELT_INC, tilt_deg=BELT_TILT)
    tcs = np.sort(tcs)
    if tcs.size == 1: return f * (1.0 - T.at(curve, t - tcs[0]))
    j = np.clip(np.searchsorted(tcs, t), 1, tcs.size - 1)
    near = np.where(np.abs(t - tcs[j - 1]) < np.abs(t - tcs[j]), tcs[j - 1], tcs[j])
    return f * (1.0 - T.at(curve, t - near))


class Fit:
    def __init__(self, cfg, W, T):
        self.cfg, self.W, self.T = cfg, W, T
        self.ep0 = int(np.median(W["ep"]))

    def tau_eff(self, dt0, dP, tshift=None):
        W = self.W
        te = W["tau"] - dt0 - dP * (W["ep"] - self.ep0)
        if tshift is not None: te = te - tshift[W["wid"]]
        return te

    def model(self, th, tshift=None):
        u1, u2 = q_to_u(th[3], th[4])
        return self.T.at(self.T.planet(th[0], th[1], th[2], u1, u2), self.tau_eff(th[5], th[6], tshift))

    def fit(self, th0, free, tshift=None, keep=None):
        W = self.W; cfg = self.cfg
        lo = np.array([0.2 * cfg["k0"], 0.5 * cfg["T14_0"], 0.0, 0.0, 0.0, -0.5 * cfg["T14_0"], -0.5 * cfg["T14_0"] / max(np.ptp(W["ep"]), 1)])
        hi = np.array([min(3 * cfg["k0"], 0.6), 1.6 * cfg["T14_0"], 1.2, 1.0, 1.0, 0.5 * cfg["T14_0"], 0.5 * cfg["T14_0"] / max(np.ptp(W["ep"]), 1)])
        idx = np.where(free)[0]
        keep = np.ones(W["tau"].size, bool) if keep is None else keep
        th = np.array(th0, float)

        def resid(p):
            th[idx] = p
            return ((W["f"] - 1 + self.model(th, tshift)) / W["sig"])[keep]
        p0 = np.clip(th[idx], lo[idx] + 1e-9, hi[idx] - 1e-9)
        sol = least_squares(resid, p0, bounds=(lo[idx], hi[idx]), x_scale=np.maximum(np.abs(p0), 1e-3) * 0.05 + 1e-4, diff_step=1e-3)
        th[idx] = sol.x
        return th, sol.cost * 2

    def timing(self, th, R, tshift=None):
        """Per-window time shift by grid search (61 steps over +-R) with a parabolic refinement."""
        W = self.W
        u1, u2 = q_to_u(th[3], th[4]); curve = self.T.planet(th[0], th[1], th[2], u1, u2)
        base = self.tau_eff(th[5], th[6])
        ds = np.linspace(-R, R, 61)
        chi = np.empty((61, W["nwin"]))
        y = W["f"] - 1
        for i, d in enumerate(ds):
            r = (y + self.T.at(curve, base - d)) / W["sig"]
            chi[i] = np.bincount(W["wid"], r * r, minlength=W["nwin"])
        j = np.clip(np.argmin(chi, 0), 1, 59); w = np.arange(W["nwin"])
        a, b_, c = chi[j - 1, w], chi[j, w], chi[j + 1, w]
        den = a - 2 * b_ + c
        off = np.where(den > 0, 0.5 * (a - c) / np.where(den > 0, den, 1), 0.0)
        return ds[j] + np.clip(off, -1, 1) * (ds[1] - ds[0])


def belt_stats(F, th, tshift, keep, timing_mode, free, r_list, sel=None, sign_templates=None):
    """Linearised planet+belt versus planet-only comparison.  Returns chi0_hat, sigma_formal per radius."""
    W, T, cfg = F.W, F.T, F.cfg
    use = keep if sel is None else (keep & sel)
    te = F.tau_eff(th[5], th[6], tshift)[use]
    sig = W["sig"][use]; wid = W["wid"][use]; ep = W["ep"][use]
    u1, u2 = q_to_u(th[3], th[4])
    c0 = T.planet(th[0], th[1], th[2], u1, u2)
    res = (W["f"][use] - 1 + T.at(c0, te)) / sig
    cols = []
    for j in range(5):
        if not free[j]: continue
        h = 1e-3 * max(abs(th[j]), 0.05)
        tp = np.array(th, float); tm = np.array(th, float)
        tp[j] = min(tp[j] + h, [0.6, 10, 1.2, 1.0, 1.0][j]); tm[j] = max(tm[j] - h, 0.0 if j != 1 else 1e-3)
        up = q_to_u(tp[3], tp[4]); um = q_to_u(tm[3], tm[4])
        d = (T.planet(tp[0], tp[1], tp[2], *up) - T.planet(tm[0], tm[1], tm[2], *um)) / (tp[j] - tm[j])
        cols.append(-T.at(d, te) / sig)
    dtau = np.gradient(c0, T.grid)
    dcol = -T.at(dtau, te) / sig                                   # d(model)/d(time shift)
    if timing_mode == "linear":
        cols.append(dcol); cols.append(dcol * (ep - F.ep0))
    D = np.array(cols).T if cols else np.zeros((res.size, 0))
    nw = W["nwin"]

    def proj(v):                                                   # remove a free time shift per window
        if timing_mode != "individual": return v
        num = np.bincount(wid, v * dcol, minlength=nw); den = np.bincount(wid, dcol * dcol, minlength=nw)
        return v - (num / np.where(den > 0, den, 1))[wid] * dcol
    if timing_mode == "individual":
        D = np.array([proj(D[:, j]) for j in range(D.shape[1])]).T if D.shape[1] else D
        res = proj(res)
    DtD = D.T @ D; Dtr = D.T @ res
    chi0, sg = [], []
    for i, r in enumerate(r_list):
        Bc = sign_templates[i] if sign_templates is not None else T.belt(th[0], th[1], th[2], u1, u2, r * cfg["k0"], gamma_deg=GAMMA, inc_deg=BELT_INC, tilt_deg=BELT_TILT)
        bcol = proj(-T.at(Bc, te) / sig)
        N = np.zeros((D.shape[1] + 1, D.shape[1] + 1)); rhs = np.zeros(D.shape[1] + 1)
        N[:-1, :-1] = DtD; N[:-1, -1] = N[-1, :-1] = D.T @ bcol; N[-1, -1] = bcol @ bcol
        rhs[:-1] = Dtr; rhs[-1] = bcol @ res
        try:
            Ni = np.linalg.inv(N + 1e-12 * np.eye(N.shape[0]) * np.trace(N))
            sol = Ni @ rhs
            chi0.append(sol[-1]); sg.append(np.sqrt(max(Ni[-1, -1], 0)))
        except np.linalg.LinAlgError:
            chi0.append(np.nan); sg.append(np.nan)
    return np.array(chi0), np.array(sg)


def coarse_centres(t, f, cfg, shift):
    """Transit centres for planets flagged with transit-timing variations.  A box matched filter is run over
    the whole light curve; dips at least half as deep as expected (and > 5 sigma) are candidates; the
    longest chain of candidates spaced by about one period (each step searched within min(0.02 P, 0.4 d)
    per epoch stepped, using the last observed spacing as local period) is taken as the planet."""
    P, T14 = cfg["P"], cfg["T14_0"]
    exp = cfg["exp"]
    cs = np.concatenate([[0.0], np.cumsum(f - 1.0)])

    def msum(a, b):
        i0 = np.searchsorted(t, a); i1 = np.searchsorted(t, b)
        return cs[i1] - cs[i0], i1 - i0
    c = np.arange(t[0] + T14, t[-1] - T14, T14 / 16)
    si, ni_ = msum(c - 0.4 * T14, c + 0.4 * T14)
    sl, nl = msum(c - 1.6 * T14, c - 0.65 * T14); sr, nr = msum(c + 0.65 * T14, c + 1.6 * T14)
    ok = (ni_ > 0.6 * 0.8 * T14 / exp) & (nl > 0.4 * 0.95 * T14 / exp) & (nr > 0.4 * 0.95 * T14 / exp)
    sig = 1.4826 * np.median(np.abs(np.diff(f))) / np.sqrt(2)
    depth = np.where(ok, 0.5 * (sl / np.maximum(nl, 1) + sr / np.maximum(nr, 1)) - si / np.maximum(ni_, 1), -np.inf)
    err = sig * np.sqrt(1.0 / np.maximum(ni_, 1) + 0.25 / np.maximum(nl, 1) + 0.25 / np.maximum(nr, 1))
    good = ok & (depth >= 0.5 * cfg["k0"] ** 2) & (depth >= 5 * err)
    cand = []
    idx = np.where(good)[0]
    for i in idx[np.argsort(-depth[idx])]:
        if all(abs(c[i] - x) > 0.8 * T14 for x in cand): cand.append(c[i])
    cand = np.sort(np.array(cand))
    if cand.size == 0: return np.array([], int), np.array([])
    step = min(0.02 * P, 0.4)

    def follow(seed, direction):
        chain = [seed]; cur = seed; Ploc = P; m = 1
        while t[0] - P < cur + direction * m * Ploc < t[-1] + P:
            pred = cur + direction * m * Ploc
            k = np.argmin(np.abs(cand - pred))
            if abs(cand[k] - pred) <= step * m:
                if m == 1: Ploc = abs(cand[k] - cur)
                cur = cand[k]; chain.append(cur); m = 1
            else:
                m += 1
        return chain
    best = []
    for seed in cand:
        ch = follow(seed, +1)
        if len(ch) > len(best): best = ch
    if best:
        back = follow(best[0], -1)[1:]
        best = sorted(set(back + best))
    tc = np.array(best)
    n = np.round((tc - cfg["tc0"] - shift) / P).astype(int)
    return n, tc


def run(t, f, cfg, shift=0.0, mode=None, want_detail=False):
    """Whole pipeline on (t, f).  mode: dict(timing, free) fixed by the real run and reused for controls."""
    P = cfg["P"]; H = cfg["Hm"] + cfg["Hb"]
    T = Templates(P, H, cfg["exp"])
    if mode is None:
        sig_pt = 1.4826 * np.median(np.abs(np.diff(f))) / np.sqrt(2)
        snr_tr = cfg["k0"] ** 2 * np.sqrt(cfg["T14_0"] / cfg["exp"]) / sig_pt
        ntr = np.ptp(t) / P * (t.size * cfg["exp"] / np.ptp(t))          # transits expected inside the data
        snr_all = snr_tr * np.sqrt(max(ntr, 1))
        mode = {"timing": "individual" if snr_tr >= 15 else "linear", "snr_tr": float(snr_tr), "snr_all": float(snr_all),
                "free": [True, True, bool(snr_all >= 30), bool(snr_all >= 100), bool(snr_all >= 100), True, True]}
    track = None
    if cfg.get("S", 0) > 0 and mode["timing"] == "individual":
        n, tcs = coarse_centres(t, f, cfg, shift)
        if n.size == 0: return None
        na, lin = epochs(t, P, cfg["tc0"], shift, H)
        o = np.argsort(n); pred = lin + np.interp(na, n[o], (tcs - (cfg["tc0"] + shift + n * P))[o])
        i0 = np.searchsorted(t, pred - 0.4 * cfg["T14_0"]); i1 = np.searchsorted(t, pred + 0.4 * cfg["T14_0"])
        has = (i1 - i0) > 0.6 * 0.8 * cfg["T14_0"] / cfg["exp"]
        track = [int(n.size), int((has & ~np.isin(na, n)).sum())]
    else:
        n, tcs = epochs(t, P, cfg["tc0"], shift, H)
    W = windows(t, f, n, tcs, cfg)
    if W is None: return None
    q1, q2 = u_to_q(*cfg["u0"])
    th0 = np.array([cfg["k0"], cfg["T14_0"], cfg["b0"], q1, q2, 0.0, 0.0])
    free = np.array(mode["free"], bool)
    tshift = None
    F = Fit(cfg, W, T)
    if mode["timing"] == "individual":
        fr = free.copy(); fr[5] = fr[6] = False                      # times are fitted per transit
        th = th0.copy()
        for it in range(3):                                          # fit shape, time each transit, re-centre windows
            th, c2 = F.fit(th, fr, tshift=tshift)
            d = F.timing(th, max(cfg["T14_0"] / 3, 0.02))
            if it == 2: break
            W = windows(t, f, W["wep"], W["wtc"] + d, cfg)
            if W is None: return None
            F = Fit(cfg, W, T)
        tshift = F.timing(th, max(cfg["T14_0"] / 6, 0.01))            # small residual shifts, nuisance parameters
        fr_final = fr
    else:
        th, c2 = F.fit(th0, free)
        fr_final = free
    r0 = (W["f"] - 1 + F.model(th, tshift)) / W["sig"]
    keep = np.abs(r0) < 5                                             # symmetric 5-sigma clip, then refit once
    th, c2 = F.fit(th, fr_final, tshift=tshift, keep=keep)
    r_list = np.array(cfg["r_grid"])
    u1, u2 = q_to_u(th[3], th[4])
    temps = [T.belt(th[0], th[1], th[2], u1, u2, r * cfg["k0"], gamma_deg=GAMMA, inc_deg=BELT_INC, tilt_deg=BELT_TILT) for r in r_list]
    leak = max(float(np.max(np.abs(tp[np.abs(T.grid) > cfg["Hm"]]), initial=0.0)) for tp in temps)   # must be 0
    out = {"theta": th.tolist(), "nwin": int(W["nwin"]), "npts": int(keep.sum()), "nrej": W["nrej"], "mode": mode,
           "chi2": float(c2), "sig_pt": float(np.median(W["sig"])), "leak": leak, "track": track,
           "dchi2_transit": float(np.sum(((W["f"] - 1) / W["sig"])[keep] ** 2) - c2)}
    stats = {}
    epw = W["ep"]; emid = np.median(W["wep"])
    sels = {"all": None, "odd": (epw % 2 == 1), "even": (epw % 2 == 0), "first": (epw <= emid), "second": (epw > emid)}
    for nm, sel in sels.items():
        if sel is not None and min(np.unique(epw[sel]).size, np.unique(epw[~sel]).size) < 1:
            stats[nm] = None; continue
        c, s = belt_stats(F, th, tshift, keep, mode["timing"], fr_final, r_list, sel=sel, sign_templates=temps)
        stats[nm] = {"chi0": c.tolist(), "sig": s.tolist()}
    out["stats"] = stats
    cen = W["wtc"] + th[5] + th[6] * (W["wep"] - F.ep0) + (tshift if tshift is not None else 0.0)
    out["ep"] = W["wep"].tolist(); out["tc"] = (cen - shift).tolist()
    if want_detail:
        te = F.tau_eff(th[5], th[6], tshift)
        res = W["f"] - 1 + F.model(th, tshift)
        out["_detail"] = dict(tau=te[keep], res=res[keep], sig=W["sig"][keep], ep=W["ep"][keep], grid=T.grid,
                              planet=T.planet(th[0], th[1], th[2], u1, u2), temps=np.array(temps), flux=W["f"][keep])
    return out
