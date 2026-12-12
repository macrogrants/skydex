"""[p93 copy of D11b fit325.py: ephemeris P0, T0 from argv 9-10 (reference epoch moved to the middle of the data); otherwise unchanged.]
D11b-s101 (a): limb-darkened transit fit of TIC 325018789 on the joined QLP light curve (deep/lc_325018789.npz from the
sector-101 pipeline: t BTJD, f normalised SAP flux, sc sector). Each sector is detrended with a 0.75-d running median of the
out-of-transit flux (transits masked at +-0.1 d), points within 0.25 d of a transit are kept, errors = robust out-of-transit scatter
of the sector. Model: tmodel.lc (quadratic limb darkening, 200-s exposures integrated, circular orbit).
Free: dT0, dP, k (0.01..0.8), b (0..1+k), log10 stellar density, u1, u2 (Gaussian 0.48 +- 0.1, 0.20 +- 0.1), flux offset.
Run 'free': log10 rho uniform -1.5..1.5. Run 'prior': log10 rho Gaussian, mean/sigma from argv (TIC/Gaia).
emcee, 32 walkers, nsteps, first half discarded. Also a profile in b (all else optimised) with and without the prior.
Usage: fit_p93.py <npz> <run free|prior> <logrho_mean> <logrho_sig> <Rstar> <Rstar_err> <nsteps> <out.json> <P0> <T0>"""
import sys, json, numpy as np, time
from scipy.optimize import minimize
import emcee
from tmodel import lc
npz, run, lrm, lrs, Rs, eRs, nsteps, outp = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6]), int(sys.argv[7]), sys.argv[8]
P0, T00 = float(sys.argv[9]), float(sys.argv[10]); _tt = np.load(npz)["t"]; T0r = T00 + round((np.median(_tt) - T00) / P0) * P0
z = np.load(npz); t, f, sc = z["t"], z["f"].astype(float), z["sc"]
T, F, E, S = [], [], [], []
for s in np.unique(sc):
    m = (sc == s) & np.isfinite(f) & np.isfinite(t); ts, fs = t[m], f[m]
    ph = ((ts - T0r + 0.5 * P0) % P0) - 0.5 * P0; oot = np.abs(ph) > 0.1
    tr = np.empty_like(fs)
    for i in range(len(ts)):
        w = oot & (np.abs(ts - ts[i]) < 0.375); tr[i] = np.median(fs[w]) if w.sum() > 20 else np.nan
    y = fs / tr; ok = np.isfinite(y); sig = 1.4826 * np.median(np.abs(y[ok & oot] - np.median(y[ok & oot])))
    keep = ok & (np.abs(ph) < 0.25) & (np.abs(y - 1) < 8 * sig)
    T.append(ts[keep]); F.append(y[keep]); E.append(np.full(keep.sum(), sig)); S.append(np.full(keep.sum(), s))
t, f, e, sc = map(np.concatenate, (T, F, E, S)); print("points", len(t), "sectors", np.unique(sc), flush=True)
def aR_of(lr, P): return 4.2066 * (10 ** lr * P * P) ** (1 / 3)
def model(th):
    dT, dP, k, b, lr, u1, u2, off = th; P = P0 + dP; return off * lc(t, T0r + dT, P, k, b, aR_of(lr, P), u1, u2)
def lnp(th, use_prior):
    dT, dP, k, b, lr, u1, u2, off = th
    if not (abs(dT) < 0.05 and abs(dP) < 0.001 and 0.01 < k < 0.8 and 0 <= b < 1 + k and -1.5 < lr < 1.5 and 0 < u1 < 1 and -0.5 < u2 < 1 and u1 + u2 < 1): return -np.inf
    if b >= aR_of(lr, P0 + dP): return -np.inf
    l = -0.5 * (((u1 - 0.48) / 0.1) ** 2 + ((u2 - 0.20) / 0.1) ** 2)
    if use_prior: l += -0.5 * ((lr - lrm) / lrs) ** 2
    r = (f - model(th)) / e; return l - 0.5 * float(r @ r)
up = run == "prior"; out = dict(run=run, n_points=int(len(t)), sectors=[int(x) for x in np.unique(sc)], P0=P0, T0_ref=T0r, prior_log10_rho=[lrm, lrs] if up else None, Rstar=[Rs, eRs])
# profile in b
prof = []; best = None; x0 = None
prev = None
for b in [0.0, 0.4, 0.6, 0.7, 0.8, 0.85, 0.9, 0.95, 1.0, 1.05, 1.1, 1.2, 1.35, 1.5]:
    bestb = None
    starts0 = [(max(0.08, b - 0.85), 0.3), (max(0.1, b - 0.8), -0.1)] + ([tuple(prev)] if prev is not None else [])
    for k0, lr0 in starts0:
        if b >= 1 + k0: k0 = b - 0.95
        fn = lambda q: -lnp(np.array([q[0], q[1], q[2], b, q[3], q[4], q[5], q[6]]), up)
        x0_ = [0, 0, k0, lr0, 0.48, 0.2, 1.0]
        if not np.isfinite(fn(x0_)): continue
        r = minimize(fn, x0_, method="Nelder-Mead", options=dict(maxiter=2500, xatol=1e-6, fatol=1e-2))
        if np.isfinite(r.fun) and (bestb is None or r.fun < bestb[0]): bestb = (r.fun, r.x)
    if bestb is None: continue
    prev = (bestb[1][2], bestb[1][3]); q = bestb[1]; th = np.array([q[0], q[1], q[2], b, q[3], q[4], q[5], q[6]]); prof.append(dict(b=b, m2lnp=round(2 * bestb[0], 2), k=round(q[2], 4), log10_rho=round(q[3], 3), grazing=bool(b + q[2] > 1)))
    if best is None or bestb[0] < best[0]: best = (bestb[0], th)
    print("b", b, prof[-1], flush=True)
mn = min(p["m2lnp"] for p in prof)
for p in prof: p["d"] = round(p["m2lnp"] - mn, 2)
ng = [p for p in prof if not p["grazing"]]; gz = [p for p in prof if p["grazing"]]
out["profile_b"] = prof; out["best_nongrazing"] = min(ng, key=lambda p: p["d"]) if ng else None; out["best_grazing"] = min(gz, key=lambda p: p["d"]) if gz else None
# MCMC
nw = 32; rng = np.random.default_rng(1); starts = []
cands = sorted(prof, key=lambda p: p["d"]); cands = [p for p in cands if p["d"] < 6] or cands[:3]
while len(starts) < nw:
    p = cands[len(starts) % len(cands)]; th = np.array([0, 0, p["k"], p["b"], p["log10_rho"], 0.48, 0.2, 1.0]) + rng.normal(0, [5e-4, 2e-6, 2e-3, 0.01, 0.02, 0.02, 0.02, 5e-5])
    th[3] = abs(th[3])
    if np.isfinite(lnp(th, up)): starts.append(th)
sam = emcee.EnsembleSampler(nw, 8, lnp, args=(up,)); t1 = time.time(); sam.run_mcmc(np.array(starts), nsteps, progress=False)
ch = sam.get_chain(discard=nsteps // 2, flat=True); print("mcmc s", round(time.time() - t1), "acc", np.mean(sam.acceptance_fraction), flush=True)
def q(x): a = np.percentile(x, [50, 16, 84, 2.5, 97.5]); return [round(float(v), 5) for v in a]
k, b, lr = ch[:, 2], ch[:, 3], ch[:, 4]; aR = aR_of(lr, P0 + ch[:, 1])
T14 = (P0 / np.pi) * np.arcsin(np.sqrt(np.clip((1 + k) ** 2 - b ** 2, 0, None)) / np.sqrt(aR ** 2 - b ** 2)) * 24
Rp = k * rng.normal(Rs, eRs, len(k)) * 9.731
out.update(k=q(k), b=q(b), log10_rho=q(lr), rho_solar=q(10 ** lr), aR=q(aR), T14_h=q(T14), Rp_Rjup=q(Rp), frac_grazing=round(float(np.mean(b + k > 1)), 3), frac_b_gt_0p9=round(float(np.mean(b > 0.9)), 3),
           Rp_Rjup_nongrazing=q(Rp[b + k <= 1]) if np.any(b + k <= 1) else None, Rp_Rjup_grazing=q(Rp[b + k > 1]) if np.any(b + k > 1) else None,
           P=q(P0 + ch[:, 1]), T0=q(T0r + ch[:, 0]), u1=q(ch[:, 5]), u2=q(ch[:, 6]), acceptance=round(float(np.mean(sam.acceptance_fraction)), 3), nsteps=nsteps, nwalkers=nw)
try: out["autocorr"] = [round(float(x), 1) for x in sam.get_autocorr_time(discard=nsteps // 2, quiet=True)]
except Exception as ex: out["autocorr"] = repr(ex)[:80]
hb, eb = np.histogram(b, bins=np.arange(0, 1.81, 0.05)); out["b_hist"] = dict(edges=[round(x, 2) for x in eb], counts=hb.tolist())
json.dump(out, open(outp, "w"), indent=1); print({x: out[x] for x in ("k", "b", "rho_solar", "Rp_Rjup", "frac_grazing", "best_nongrazing", "best_grazing")})
