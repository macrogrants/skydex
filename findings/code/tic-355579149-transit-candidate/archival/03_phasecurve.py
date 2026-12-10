"""D11 step 3: out-of-transit phase curve and secondary eclipse from the raw (not median-filtered) cutout light curves.
Per sector: transits masked (+-1 duration), 30-min bins, flares clipped; least squares of
    f = poly2(t) + offset per orbit segment + [rotation: sin, cos at the sector's Lomb-Scargle period and at half of it]
        - A_ell cos(4 pi phi) + A_beam sin(2 pi phi) - A_refl cos(2 pi phi)          (phi = 0 at mid-transit)
The three amplitudes are averaged over sectors; the error is the larger of the formal error and the scatter between sectors.
Limits (mean + 3 sigma, floor at 3 sigma) are turned into a companion mass:
    A_ell = 1.21 (m/M) (Rs/a)^3     [alpha_ell = 0.15 (15+u)(1+g)/(3-u), u = 0.5, g = 0.3; sin i = 1]
    A_beam = B K / c, B = x e^x/(e^x - 1), x = hc/(lambda k Teff) at 0.80 micron (black body)
Control: A_beam = A_ell = 0.5 ppt injected into the raw flux must come back. Secondary eclipse: box of the transit duration at
phase 0.5 on the 1-day-detrended data, and the deepest box between phases 0.3 and 0.7 (eccentric orbits).
Usage: 03_phasecurve.py <tic>"""
import sys, json, numpy as np, lcm, warnings
warnings.filterwarnings("ignore")
from astropy.timeseries import LombScargle
from scipy.optimize import brentq
from stars import STARS
tic = sys.argv[1]; C = STARS[tic]; F = json.load(open(f"fit_{tic}.json")); ST = json.load(open(f"stellar_{tic}.json"))
fp = F.get("density_prior") or F["density_free"]; P = fp["P_d"][0]; t0 = fp["T0_btjd"][0]; dur = fp["T14_h"][0] / 24; TEFF = C.get("teff") or {"201816114": 3431, "24978854": 3701, "154844593": 3780}[tic]
def prep(t, f):
    ph = (t - t0 + 0.5 * P) % P - 0.5 * P; k = np.abs(ph) > 1.0 * dur; t, f = t[k], f[k]
    b = np.floor(t / (0.5 / 24)).astype(np.int64); u, inv, cnt = np.unique(b, return_inverse=True, return_counts=True); t = np.bincount(inv, t) / cnt; f = np.bincount(inv, f) / cnt
    brk = np.where(np.diff(t) > 0.5)[0] + 1; seg = np.zeros(len(t), int)
    for i, j in enumerate(brk): seg[j:] = i + 1
    keep = np.ones(len(t), bool)
    for s in np.unique(seg):                           # trim 0.3 d at segment edges (thermal ramps), as in the search
        m = seg == s; keep[m] = (t[m] > t[m][0] + 0.3) & (t[m] < t[m][-1] - 0.3) & (m.sum() > 40)
    return t[keep], f[keep], seg[keep]
def fit(t, f, seg, rot=True):
    tm = t.mean(); x = (t - tm) / 10.0; ph = 2 * np.pi * (t - t0) / P
    A = [x, x ** 2] + [(seg == s).astype(float) for s in np.unique(seg)]; orb = np.c_[-np.cos(2 * ph), np.sin(ph), -np.cos(ph)]
    B = np.c_[np.array(A).T, orb]; c, *_ = np.linalg.lstsq(B, f, rcond=None); r = f - B @ c; k = np.abs(r - np.median(r)) < 4 * lcm.rsig(r); prot = None
    if rot:
        fq = np.linspace(1 / 20.0, 1 / 1.0, 4000); pw = LombScargle(t[k], r[k]).power(fq); prot = float(1 / fq[int(np.argmax(pw))])
        for pr in (prot, prot / 2):
            if min(abs(pr / P - 1), abs(pr / (P / 2) - 1)) > 1.5 * pr / (t[-1] - t[0]):          # only if the sector can tell it from the orbital terms
                A += [np.sin(2 * np.pi * t / pr), np.cos(2 * np.pi * t / pr)]
    B = np.c_[np.array(A).T, orb]; B, y = B[k], f[k]; c, *_ = np.linalg.lstsq(B, y, rcond=None); r = y - B @ c
    cov = np.linalg.inv(B.T @ B) * r.var() * len(r) / (len(r) - B.shape[1])
    # red-noise inflation: rms of 1-day means of the residuals against the white-noise expectation
    nb = np.floor(t[k]).astype(int); u, inv, cnt = np.unique(nb, return_inverse=True, return_counts=True); mu = np.bincount(inv, r) / cnt; g = cnt > 10
    infl = max(1.0, float(np.std(mu[g]) / (r.std() / np.sqrt(np.mean(cnt[g]))))) if g.sum() > 3 else 1.0
    return c[-3:], np.sqrt(np.diag(cov)[-3:]) * infl, prot, float(r.std()), infl
out = dict(tic=tic, P=P, t0=t0, sectors=[]); V, E, Vi = [], [], []
for src, sec in C["lcs"]:
    z = np.load(f"lc/{tic}_{src}_{sec}.npz"); t, f = z["t"], z["f"].astype(float)
    tt, ff, seg = prep(t, f)
    if len(tt) < 200: continue
    c, e, prot, rms, infl = fit(tt, ff, seg); inj = f * (1 - 5e-4 * np.cos(4 * np.pi * (t - t0) / P) + 5e-4 * np.sin(2 * np.pi * (t - t0) / P)); ci, *_ = fit(*prep(t, inj))
    V.append(c); E.append(e); Vi.append(ci - c)
    out["sectors"].append(dict(sector=sec, n=len(tt), rot_period_d=round(prot, 2), rms_30min_ppt=round(1e3 * rms, 2), red_noise_inflation=round(infl, 1), A_ell_ppt=[round(1e3 * c[0], 3), round(1e3 * e[0], 3)], A_beam_ppt=[round(1e3 * c[1], 3), round(1e3 * e[1], 3)], A_refl_ppt=[round(1e3 * c[2], 3), round(1e3 * e[2], 3)], injected_0p5_recovered_ppt=[round(1e3 * ci[0] - 1e3 * c[0], 3), round(1e3 * ci[1] - 1e3 * c[1], 3)]))
    print(out["sectors"][-1], flush=True)
V, E, Vi = np.array(V), np.array(E), np.array(Vi); w = 1 / E ** 2; mean = (V * w).sum(0) / w.sum(0); formal = 1 / np.sqrt(w.sum(0)); n = len(V)
scat = np.sqrt(((V - mean) ** 2 * w).sum(0) / w.sum(0) / max(n - 1, 1)) if n >= 3 else formal; err = np.maximum(formal, scat); lim = np.maximum(mean, 0) + 3 * err
M, R = ST["M"], ST["R"]; aRs = 4.2066 * (ST["rho_solar"] * P ** 2) ** (1 / 3); x = 14388.0 / (0.80 * TEFF); Bf = x * np.exp(x) / (np.exp(x) - 1)
Kof = lambda m: 212.91 * m * (M + m) ** (-2 / 3) * P ** (-1 / 3)
m_ell = lim[0] / (1.21 / aRs ** 3) * M; fb = lambda m: Bf * Kof(m) / 299792.458 - lim[1]; m_beam = brentq(fb, 1e-4, 5.0) if fb(5.0) > 0 else None
out.update(n_sectors=n, A_ell_ppt=[round(1e3 * mean[0], 3), round(1e3 * err[0], 3)], A_beam_ppt=[round(1e3 * mean[1], 3), round(1e3 * err[1], 3)], A_refl_ppt=[round(1e3 * mean[2], 3), round(1e3 * err[2], 3)],
           limits_3sigma_ppt=dict(ell=round(1e3 * lim[0], 3), beam=round(1e3 * lim[1], 3), refl=round(1e3 * lim[2], 3)), injection_recovery_mean_ppt=[round(1e3 * float(Vi[:, 0].mean()), 3), round(1e3 * float(Vi[:, 1].mean()), 3)],
           a_over_Rs_used=round(aRs, 1), beaming_factor=round(float(Bf), 2), K_limit_kms=round(float(lim[1] * 299792.458 / Bf), 1), mass_limit_beaming_msun=(round(float(m_beam), 3) if m_beam else None), mass_limit_ellipsoidal_msun=round(float(m_ell), 2),
           expected_for_0p1_msun_ppt=dict(ell=round(1e3 * 1.21 * (0.1 / M) / aRs ** 3, 3), beam=round(1e3 * Bf * Kof(0.1) / 299792.458, 3)))
# ---- secondary eclipse on the 1-day-detrended data
lcm.BIN = 10.0 / 1440; T, Y = [], []
for src, sec in C["lcs"]:
    z = np.load(f"lc/{tic}_{src}_{sec}.npz"); t, y = lcm.detrend(z["t"], z["f"].astype(float)); k = np.abs(y - np.median(y)) < 8 * lcm.rsig(y); T.append(t[k]); Y.append(y[k])
T, Y = np.concatenate(T), np.concatenate(Y); d5, e5, n5 = lcm.box(T, Y, P, t0 + 0.5 * P, dur); sc = []
for p in np.arange(0.3, 0.7001, 0.2 * dur / P):
    d, e, m = lcm.box(T, Y, P, t0 + p * P, dur)
    if d == d and m >= 3: sc.append((d / e, float(p), d, e))
scf = []
for p in np.arange(0.3, 0.7001, 0.2 * dur / P):
    d, e, m = lcm.box(T, -Y, P, t0 + p * P, dur)
    if d == d and m >= 3: scf.append(d / e)
sm = max(sc); out["secondary"] = dict(deepest_flipped_snr=round(float(max(scf)), 1), phase_0p5_ppt=[round(1e3 * d5, 2), round(1e3 * e5, 2)], limit_3sigma_ppt=round(1e3 * (max(d5, 0) + 3 * e5), 2), deepest_0p3_0p7=dict(snr=round(sm[0], 1), phase=round(sm[1], 3), depth_ppt=round(1e3 * sm[2], 2)), n_trials=len(sc), worst_error_ppt_0p3_0p7=round(1e3 * max(s[3] for s in sc), 2))
json.dump(out, open(f"phasecurve_{tic}.json", "w"), indent=1); print(json.dumps({k: v for k, v in out.items() if k != "sectors"}))
