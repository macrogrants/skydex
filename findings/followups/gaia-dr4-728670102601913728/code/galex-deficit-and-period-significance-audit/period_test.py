"""Independent period test for Gaia DR4 728670102601913728 (11 Dec 2026).
Input: nightly light curve (Skydex PR #218 unified CSV, fetched by fetch_inputs.py).
Statistic: episode-level Rayleigh Z (each dip episode counted once, at its deepest night), max over P in [20, 400] d.
Null: within each observing season, circularly shift the nightly dip flags by a random offset. This keeps per-season dip
counts, episode durations and the sampling, and destroys any phase coherence between seasons. LEE handled by taking the
max over the same period grid in every null draw."""
import csv, sys, json, numpy as np
rng = np.random.default_rng(20261211)
rows = list(csv.DictReader(open(sys.argv[1])))
mjd = np.array([float(r['mjd']) for r in rows]); order = np.argsort(mjd); mjd = mjd[order]
dmag = np.array([float(r['dmag_max']) for r in rows])[order]
thr = float(sys.argv[2]) if len(sys.argv) > 2 else 0.5
dip = dmag >= thr
# seasons: gaps > 60 d
season = np.concatenate([[0], np.cumsum(np.diff(mjd) > 60)])
def episodes(flags, t, gap=15.0):
    idx = np.where(flags)[0]
    if len(idx) == 0: return np.array([])
    eps, cur = [], [idx[0]]
    for i in idx[1:]:
        if t[i] - t[cur[-1]] <= gap: cur.append(i)
        else: eps.append(cur); cur = [i]
    eps.append(cur)
    return np.array([np.median(t[e]) for e in eps])
P = np.exp(np.linspace(np.log(20), np.log(400), 6000))
def zmax(tep, mask=None):
    if len(tep) < 3: return 0.0, np.nan, np.zeros_like(P)
    ph = 2*np.pi*np.outer(1/P, tep)
    z = (np.cos(ph).sum(1)**2 + np.sin(ph).sum(1)**2)/len(tep)
    if mask is not None: z = np.where(mask, z, 0)
    k = np.argmax(z); return z[k], P[k], z
def shuffled():
    f = np.zeros_like(dip)
    for s in np.unique(season):
        ii = np.where(season == s)[0]
        f[ii] = np.roll(dip[ii], rng.integers(len(ii)))
    return f
out = {"threshold_mag": thr, "n_nights": int(len(mjd)), "n_dip_nights": int(dip.sum()), "span": [float(mjd.min()), float(mjd.max())]}
tep = episodes(dip, mjd); out["n_episodes"] = int(len(tep))
z, pbest, zall = zmax(tep); out["best_P"] = float(pbest); out["Zmax"] = float(z)
near = (P > 100) & (P < 118); out["Z_at_108_window"] = float(zall[near].max()); out["P_in_108_window"] = float(P[near][np.argmax(zall[near])])
nulls = np.array([zmax(episodes(shuffled(), mjd))[0] for _ in range(int(sys.argv[3]) if len(sys.argv) > 3 else 1000)])
out["p_global_LEE"] = float((1 + (nulls >= z).sum())/(1 + len(nulls)))
out["p_108_window_vs_global_null"] = float((1 + (nulls >= out["Z_at_108_window"]).sum())/(1 + len(nulls)))
# halves (split at MJD 57000) and pre/post Apr 2025 (MJD 60770)
for name, m in {"pre2014": mjd < 57000, "2014_2025": (mjd >= 57000) & (mjd < 60770), "post_Apr2025": mjd >= 60770}.items():
    te = episodes(dip & m, mjd); zz, pp, za = zmax(te)
    ph = None
    if len(te):
        ph = float(np.angle(np.exp(2j*np.pi*te/108.64).mean())/(2*np.pi))  # mean phase on a 108.64 d clock (T0 = MJD 0)
    out[name] = {"n_episodes": int(len(te)), "best_P": float(pp) if pp == pp else None, "Zmax": float(zz),
                 "Z_108.64": float(za[np.argmin(abs(P-108.64))]) if len(te) >= 3 else None, "mean_phase_108.64": ph,
                 "R_108.64": float(abs(np.exp(2j*np.pi*te/108.64).mean())) if len(te) else None}
print(json.dumps(out, indent=1))
