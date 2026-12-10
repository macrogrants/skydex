"""D11 step 2: joint ephemeris and limb-darkened transit model (batman, quadratic law, exposure-integrated) on every sector.
 (a) per-sector epoch scan at the staged period (free epoch) and a fine joint BLS -> starting ephemeris;
 (b) affine-invariant ensemble MCMC (written out below, numpy only) over T0, P, k = Rp/Rs, impact parameter b, log10 stellar
     density, u1, u2 and a flux offset. Two runs: density free (uniform in log10 rho, -1.5..2.5) and density with the
     stellar prior of stellar_<tic>.json (if present). Priors: k uniform 0.01..1, b uniform 0..1+k, u1/u2 Gaussian (0.1);
 (c) mid-time of every epoch with the best model held fixed (delta chi-square = 1 errors) -> O-C about the linear ephemeris.
Usage: 02_fit.py <tic> [nsteps]"""
import sys, os, json, numpy as np, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "pylib")
import batman, lcm, d9lib
from astropy.timeseries import BoxLeastSquares
from stars import STARS
tic = sys.argv[1]; NST = int(sys.argv[2]) if len(sys.argv) > 2 else 3000; C = STARS[tic]; P0, t00, dur0 = C["P"], C["t0"], C["dur"]
rng = np.random.default_rng(11); out = dict(tic=tic)
lcm.BIN = 0.0                                   # keep native cadence (no 10-minute binning) so ingress and egress stay resolved
S = []
for src, sec in C["lcs"]:
    z = np.load(f"lc/{tic}_{src}_{sec}.npz"); t, y = lcm.detrend(z["t"], z["f"].astype(float)); k = np.abs(y - np.median(y)) < 8 * lcm.rsig(y); t, y = t[k], y[k]
    cad = float(np.median(np.diff(t))) * 1440; S.append(dict(src=src, sec=sec, t=t, y=y, cad=round(cad, 1)))
# ---- (a) per-sector scan at fixed P, free epoch
for s in S:
    nb = max(1, int(round(10.0 / s["cad"]))); n = len(s["t"]) // nb * nb; tb = s["t"][:n].reshape(-1, nb).mean(1); yb = s["y"][:n].reshape(-1, nb).mean(1)
    gap = (s["t"][:n].reshape(-1, nb).ptp(1) < 0.03) ; tb, yb = tb[gap], yb[gap]; s["tb"], s["yb"] = tb, yb
    sh, SN, Dp = d9lib.scan(tb, yb, P0, dur0, t00, 0.1); _, SF, _ = d9lib.scan(tb, -yb, P0, dur0, t00, 0.1); i = int(np.argmax(SN)); far = np.abs((sh - sh[i] + P0 / 2) % P0 - P0 / 2) > 2 * dur0
    n0 = int(round((np.median(tb) - t00 - sh[i]) / P0)); s["n0"] = n0; s["tmid"] = t00 + sh[i] + n0 * P0
    s["scan"] = dict(source=s["src"], sector=s["sec"], cadence_min=s["cad"], sigma_10min_ppt=round(1e3 * lcm.rsig(yb), 2), best_shift_d=round(float((sh[i] + P0 / 2) % P0 - P0 / 2), 4), snr=round(float(SN[i]), 1),
                     depth_ppt=round(1e3 * float(Dp[i]), 2), next_best_snr_elsewhere=round(float(SN[far].max()), 1), best_snr_flipped=round(float(SF.max()), 1))
    print(s["scan"], flush=True)
out["per_sector_scan_at_staged_period"] = [s["scan"] for s in S]
good = [s for s in S if s["scan"]["snr"] > max(6, s["scan"]["next_best_snr_elsewhere"] + 1, s["scan"]["best_snr_flipped"] + 1)]
out["sectors_with_recovery"] = [s["sec"] for s in good]
# stepwise linear ephemeris from sector mid-times, nearest sector first so that cycle counts cannot slip
ref = max(good, key=lambda s: s["sec"]); E_, T_ = [0], [ref["tmid"]]; P = P0
for s in sorted([g for g in good if g is not ref], key=lambda s: abs(s["tmid"] - ref["tmid"])):
    n = int(round((s["tmid"] - T_[0]) / P)); E_.append(n); T_.append(s["tmid"]); P = float(np.polyfit(E_, T_, 1)[0])
pf = np.polyfit(E_, T_, 1); P, t0 = float(pf[0]), float(pf[1]); out["stepwise"] = dict(P=round(P, 6), t0=round(t0, 4), cycles=E_, resid_min=[round(1440 * (b - (t0 + a * P)), 1) for a, b in zip(E_, T_)])
print("stepwise", out["stepwise"], flush=True)
T = np.concatenate([s["tb"] for s in good]); Y = np.concatenate([s["yb"] for s in good]); sg = lcm.rsig(Y); span = T.max() - T.min()
g = np.arange(P - 6 * dur0 * P / span, P + 6 * dur0 * P / span, 0.03 * dur0 * P / span); du = np.array([0.7, 1.0, 1.3]) * dur0
r = BoxLeastSquares(T, Y, dy=np.full(len(T), sg)).power(g, du, objective="likelihood"); i = int(np.argmax(r.power)); rf = BoxLeastSquares(T, -Y, dy=np.full(len(T), sg)).power(g, du, objective="likelihood")
P, t0 = float(r.period[i]), float(r.transit_time[i]); out["joint_bls"] = dict(P=round(P, 6), t0=round(t0, 4), depth_ppt=round(1e3 * float(r.depth[i]), 2), snr=round(float(r.depth_snr[i]), 1), snr_flipped=round(float(rf.depth_snr[int(np.argmax(rf.power))]), 1), n_sectors=len(good), span_d=round(float(span), 1))
print("joint", out["joint_bls"], flush=True)
# ---- (b) MCMC
nref = int(round((np.average(T) - t0) / P)); tref = t0 + nref * P          # reference epoch near the middle of the data: T0 and P decorrelate
tt, yy, ee, cc, ss = [], [], [], [], []
for s in good:
    ph = (s["t"] - tref + 0.5 * P) % P - 0.5 * P; k = np.abs(ph) < max(3.5 * dur0, 0.2); sig = lcm.rsig(s["y"][~k])
    tt.append(s["t"][k]); yy.append(s["y"][k]); ee.append(np.full(k.sum(), sig)); cc.append(np.full(k.sum(), s["cad"])); ss.append(np.full(k.sum(), s["sec"]))
tt, yy, ee, cc, ss = map(np.concatenate, (tt, yy, ee, cc, ss)); cads = sorted(set(cc)); out["n_points_fit"] = int(len(tt))
pm = batman.TransitParams(); pm.t0 = tref; pm.per = P; pm.rp = 0.1; pm.a = 20.0; pm.inc = 89.0; pm.ecc = 0.0; pm.w = 90.0; LD0 = C.get("ld", (0.28, 0.35)); pm.u = list(LD0); pm.limb_dark = "quadratic"
MOD = {c: batman.TransitModel(pm, tt[cc == c], supersample_factor=(3 if c < 5 else 5 if c < 15 else 11), exp_time=c / 1440) for c in cads}
def aRs(lrho, per): return 4.2066 * (10 ** lrho * per ** 2) ** (1 / 3)
def model(th, times=None):
    dT, dP, k, b, lr, u1, u2, off = th; a = aRs(lr, P + dP)
    pm.t0 = tref + dT; pm.per = P + dP; pm.rp = k; pm.a = a; pm.inc = float(np.degrees(np.arccos(min(b / a, 1.0)))); pm.u = [u1, u2]; m = np.empty(len(tt))
    for c in cads: m[cc == c] = MOD[c].light_curve(pm) - 1
    return m + off
ST = json.load(open(f"stellar_{tic}.json")) if os.path.exists(f"stellar_{tic}.json") else None
def lnp(th, prior):
    dT, dP, k, b, lr, u1, u2, off = th
    if not (0.01 < k < 1.0 and 0 <= b < 1 + k and -1.5 < lr < 2.5 and abs(dT) < 0.1 and abs(dP) < 0.01 and u1 > 0 and u2 > -0.3 and u1 + u2 < 1): return -np.inf
    if b >= aRs(lr, P + dP): return -np.inf
    l = -0.5 * (((u1 - LD0[0]) / 0.1) ** 2 + ((u2 - LD0[1]) / 0.1) ** 2)
    if prior: l += -0.5 * ((lr - prior[0]) / prior[1]) ** 2
    return l - 0.5 * float((((yy - model(th)) / ee) ** 2).sum())
def run(prior, nst, grid):
    nw = 32; ok = [g_ for g_ in grid if g_["dchi2"] < 4.0] or [min(grid, key=lambda g_: g_["dchi2"])]; starts = []       # walkers start on the conditional best fits within delta chi-square 4
    for _ in range(3 * nw):
        g_ = ok[rng.integers(len(ok))]; starts.append([rng.normal(0, 0.001), rng.normal(0, 1e-5), g_["k"] * (1 + 0.03 * rng.normal()), abs(g_["b"] + 0.02 * rng.normal()), np.log10(g_["rho"]) + 0.03 * rng.normal(), LD0[0] + 0.03 * rng.normal(), LD0[1] + 0.03 * rng.normal(), 1e-4 * rng.normal()])
    starts = np.array(starts); l0 = np.array([lnp(x, prior) for x in starts]); order = np.argsort(-l0)[:nw]; X = starts[order]; L = l0[order]
    X = X[np.isfinite(L)]; L = L[np.isfinite(L)]
    while len(X) < nw: j = rng.integers(len(X)); X = np.vstack([X, X[j] * (1 + 1e-3 * rng.normal(size=8)) + 1e-6 * rng.normal(size=8)]); L = np.r_[L, lnp(X[-1], prior)]
    ch = []; acc = 0
    for it in range(nst):
        for h in (0, 1):
            A = np.arange(h, nw, 2); B = np.arange(1 - h, nw, 2)
            for j in A:
                z = (1 + rng.random()) ** 2 / 2.0; o = X[rng.choice(B)]; y_ = o + z * (X[j] - o); ly = lnp(y_, prior)
                if np.isfinite(ly) and np.log(rng.random()) < 7 * np.log(z) + ly - L[j]: X[j] = y_; L[j] = ly; acc += 1
        if it >= nst // 2 and it % 5 == 0: ch.append(np.c_[X, L])
        if it % 500 == 0: print("  step", it, "best lnp %.1f acc %.2f" % (L.max(), acc / ((it + 1) * nw)), flush=True)
    ch = np.concatenate(ch)
    return ch
def summ(ch, Rs=None):
    q = lambda v: [round(float(x), 5) for x in np.percentile(v, [50, 16, 84, 2.5, 97.5])]
    dT, dP, k, b, lr = ch[:, 0], ch[:, 1], ch[:, 2], ch[:, 3], ch[:, 4]; a = aRs(lr, P + dP)
    T14 = (P + dP) / np.pi * np.arcsin(np.clip(np.sqrt(np.clip((1 + k) ** 2 - b ** 2, 0, None)) / a, 0, 1)) * 24
    i = int(np.argmax(ch[:, -1])); m = model(ch[i, :8]); chi2 = float((((yy - m) / ee) ** 2).sum())
    o = dict(P_d=[round(float(x), 7) for x in (np.median(P + dP), np.std(dP))], T0_btjd=[round(float(x), 5) for x in (np.median(tref + dT), np.std(dT))], k=q(k), b=q(b), log10_rho_solar=q(lr), rho_solar=q(10 ** lr), a_over_Rs=q(a), T14_h=q(T14),
             depth_model_mid_ppt=round(-1e3 * float(m.min() - ch[i, 7]), 2), frac_grazing=round(float(np.mean(b + k > 1)), 3), best=dict(k=round(float(ch[i, 2]), 4), b=round(float(ch[i, 3]), 3), rho=round(float(10 ** ch[i, 4]), 2), chi2=round(chi2, 1), n=int(len(tt))), n_samples=int(len(ch)))
    if Rs: o["Rp_Rjup"] = q(k * Rs * 9.731); o["Rs_used"] = Rs
    return o, ch[i, :8]
# conditional best fits: non-grazing (b < 1-k) against grazing, by chi-square
from scipy.optimize import least_squares
def cond(bfix, prior):
    best = None
    for k0 in (0.1, 0.15, 0.3, 0.6):
        f = lambda p: np.r_[(yy - model([p[0], p[1], min(abs(p[2]), 0.999), bfix, np.clip(p[3], -1.4, 2.4), LD0[0], LD0[1], p[4]])) / ee, ([(p[3] - prior[0]) / prior[1]] if prior else [])]
        try: r_ = least_squares(f, [0, 0, k0, prior[0] if prior else 0.6, 0], x_scale=[1e-3, 1e-5, 0.02, 0.1, 1e-3])
        except Exception: continue
        c2 = float((r_.fun ** 2).sum())
        if bfix < aRs(np.clip(r_.x[3], -1.4, 2.4), P) and (best is None or c2 < best[0]): best = (c2, min(abs(r_.x[2]), 0.999), float(np.clip(r_.x[3], -1.4, 2.4)))
    return best
for nm, prior in (("density_free", None), ("density_prior", (np.log10(ST["rho_solar"]), ST["log_rho_err_dex"]) if ST else None)):
    if nm == "density_prior" and not ST: continue
    print(nm, flush=True); grid = []
    for b_ in np.r_[np.arange(0, 0.81, 0.1), np.arange(0.85, 1.71, 0.05)]:
        cb = cond(round(float(b_), 2), prior)
        if cb: grid.append(dict(b=round(float(b_), 2), chi2=round(cb[0], 1), k=round(cb[1], 4), rho=round(10 ** cb[2], 2), grazing=bool(b_ + cb[1] > 1)))
    cmin = min(g_["chi2"] for g_ in grid); red = max(cmin / (len(tt) - 5), 1.0)
    for g_ in grid: g_["dchi2"] = round((g_["chi2"] - cmin) / red, 1)
    ch = run(prior, NST, grid); o, best = summ(ch, ST["R"] if ST else None); o["prior_log10_rho"] = list(prior) if prior else None
    ng = [g_ for g_ in grid if not g_["grazing"]]; gz = [g_ for g_ in grid if g_["grazing"]]; o["b_grid"] = grid; o["best_non_grazing"] = min(ng, key=lambda g_: g_["dchi2"]) if ng else None; o["best_grazing"] = min(gz, key=lambda g_: g_["dchi2"]) if gz else None
    out[nm] = o; print(json.dumps({k_: v for k_, v in o.items() if k_ != "b_grid"}), flush=True); print("  b:dchi2:k", " ".join(f"{g_['b']}:{g_['dchi2']}:{g_['k']}{'g' if g_['grazing'] else ''}" for g_ in grid), flush=True)
    if nm == "density_free" or True: BEST = best; np.savez_compressed(f"chain_{tic}_{nm}.npz", ch=ch[::4].astype("f4"), tref=tref, P=P)
# ---- (c) per-epoch mid-times with the best model shape
Pb, Tb = P + BEST[1], tref + BEST[0]; ep = np.round((tt - Tb) / Pb).astype(int); rows = []
def chi_shift(sel, d):
    th = BEST.copy(); th[0] += d; return float(((((yy - model(th)) / ee) ** 2)[sel]).sum())
for n in np.unique(ep):
    sel = ep == n; inn = sel & (np.abs(tt - Tb - n * Pb) < 0.5 * dur0)
    if inn.sum() < 2 or (sel & (tt < Tb + n * Pb - 0.6 * dur0)).sum() < 3 or (sel & (tt > Tb + n * Pb + 0.6 * dur0)).sum() < 3: continue
    ds = np.arange(-0.03, 0.0301, 0.0005); c = np.array([chi_shift(sel, d) for d in ds]); i = int(np.argmin(c)); ok = ds[c < c[i] + 1]
    th = BEST.copy(); flat = float(((((yy - th[7]) / ee) ** 2)[sel]).sum())
    rows.append(dict(epoch=int(n + nref - nref), cycle=int(n), t_pred=round(float(Tb + n * Pb), 4), sector=int(ss[sel][0]), o_minus_c_min=round(1440 * float(ds[i]), 1), err_min=round(1440 * float(max(ok.max() - ok.min(), 0.0005) / 2), 1), dchi2_vs_flat=round(flat - float(c[i]), 1), n_in=int(inn.sum()), at_edge=bool(i in (0, len(ds) - 1))))
out["epochs"] = rows; use = [r_ for r_ in rows if not r_["at_edge"] and r_["dchi2_vs_flat"] > 9]
if len(use) > 2:
    oc = np.array([r_["o_minus_c_min"] for r_ in use]); er = np.array([max(r_["err_min"], 0.5) for r_ in use]); n_ = np.array([r_["cycle"] for r_ in use])
    A = np.c_[np.ones(len(n_)), n_]; w = 1 / er; co, *_ = np.linalg.lstsq(A * w[:, None], oc * w, rcond=None); res = oc - A @ co; cov = np.linalg.inv((A * w[:, None]).T @ (A * w[:, None]))
    out["timing"] = dict(n_epochs=len(use), chi2_linear=round(float(((res / er) ** 2).sum()), 1), dof=len(use) - 2, rms_min=round(float(res.std()), 1), linear_fit_P_d=round(float(Pb + co[1] / 1440), 7), linear_fit_P_err_d=round(float(np.sqrt(cov[1, 1]) / 1440), 7), max_abs_resid_min=round(float(np.abs(res).max()), 1))
    od = n_ % 2 != 0; wm = lambda m: (float(np.sum(res[m] / er[m] ** 2) / np.sum(1 / er[m] ** 2)), float(1 / np.sqrt(np.sum(1 / er[m] ** 2))))
    if od.sum() >= 2 and (~od).sum() >= 2:
        a_, b_ = wm(od), wm(~od); out["timing"]["odd_minus_even_min"] = [round(a_[0] - b_[0], 1), round(float(np.hypot(a_[1], b_[1])), 1)]; out["timing"]["n_odd_even"] = [int(od.sum()), int((~od).sum())]
        # if the true period were 2P (two similar stars), the alternate eclipses are displaced by (2 * 2P / pi) e cos(omega): turn the limit into e cos(omega)
        lim = (abs(a_[0] - b_[0]) + 3 * float(np.hypot(a_[1], b_[1]))) / 1440; out["timing"]["ecosw_limit_if_2P_3sigma"] = float("%.1e" % (lim * np.pi / (4 * Pb)))
    sc_ = max(1.0, np.sqrt(out["timing"]["chi2_linear"] / out["timing"]["dof"])); out["timing"]["error_scale_from_chi2"] = round(float(sc_), 2)
    if "odd_minus_even_min" in out["timing"]: out["timing"]["odd_minus_even_scaled_err_min"] = round(out["timing"]["odd_minus_even_min"][1] * float(sc_), 1)
    secs_ = np.array([r_["sector"] for r_ in use]); ps_ = {}
    for s_ in np.unique(secs_):
        m1 = (secs_ == s_) & od; m2 = (secs_ == s_) & ~od
        if m1.sum() and m2.sum(): a_, b_ = wm(m1), wm(m2); ps_[int(s_)] = [round(a_[0] - b_[0], 1), round(float(np.hypot(a_[1], b_[1]) * sc_), 1)]
    out["timing"]["odd_minus_even_by_sector_min"] = ps_
    print("timing", out["timing"], flush=True)
out["ephemeris_reference"] = dict(tref_btjd=round(float(tref), 4), last_epoch_btjd=round(float(Tb + int(np.round((tt.max() - Tb) / Pb)) * Pb), 4), P=round(float(Pb), 6))
json.dump(out, open(f"fit_{tic}.json", "w"), indent=1)
