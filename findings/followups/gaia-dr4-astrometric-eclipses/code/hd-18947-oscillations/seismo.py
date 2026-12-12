"""Solar-like oscillation power excess in the eclipsing red giant HD 18947 (TIC 209429773), from TESS QLP light curves.

Parent: skydex.org/gaia-dr4-astrometric-eclipses (this star's 42.5-d eclipses). Steps:
 1. TESS light curves via the parent's analyze.py (MAST HLSP; TESS-SPOC else QLP; QUALITY == 0) for the target and two
    dwarf control stars from the same entry observed in overlapping sectors (TIC 219345200, 197807043).
 2. Per sector: the parent's per-segment cubic baseline; every eclipse in the parent's eclipses.csv masked (+-T14 around mid-time);
    6-sigma clipping. Lomb-Scargle power density (ppm^2/uHz) on 5-270 uHz, 0.1 uHz grid; sectors averaged.
 3. Background: Harvey term + white noise, fitted (Whittle likelihood for an average of N spectra) only outside 60-125 uHz, so
    a hump there cannot be absorbed. SNR = power / background.
 4. Excess: mean SNR in a 30-uHz window slid in 2.5-uHz steps. The hump window is compared with every window outside
    60-125 uHz (empirical null), for the target, for each target sector alone, and for the controls.
 5. nu_max: Gaussian + constant fitted to the 2-uHz-smoothed SNR (55-130 uHz); error from leave-one-sector-out jackknife.
    Seismic log g = 4.438 + log10(nu_max/3090) + 0.5 log10(Teff/5777), with Teff from Gaia DR3 GSP-Phot.
 6. Large separation: collapsed-echelle contrast for trial dnu 5-12 uHz over 68-112 uHz, compared with 300 spectra in which
    0.4-uHz blocks of the same window are shuffled (keeps the envelope and resolution, destroys any comb).
Writes results.json (incl. the window curves plotted) and seismo.png. Run from the repository root."""
import os, sys, json, glob, tempfile, numpy as np, pandas as pd
from astropy.timeseries import LombScargle
from scipy.optimize import minimize, curve_fit
HERE = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.join(HERE, "../../../../code/gaia-dr4-astrometric-eclipses")
sys.path.insert(0, PARENT); import analyze as A
TARGET, CONTROLS = 209429773, [219345200, 197807043]
F = np.arange(5, 270, 0.1); HUMP = (60, 125)
ev = pd.read_csv(os.path.join(PARENT, "eclipses.csv"))
stars = {s["tic"]: s for s in json.load(open(os.path.join(PARENT, "results.json")))["stars"]}

def spectra(tic, cache):
    s = stars[tic]; got = A.download(tic, s["ra"], s["dec"], cache); e = ev[(ev.tic == tic) & ev.on_orbit]; out = {}
    for sec, kind, fn in got:
        lc = A.load(kind, fn)
        if not lc: continue
        t, f = lc; dt = np.median(np.diff(t)) * 86400
        r = A.baseline_resid(t, f); m = np.ones(len(t), bool)
        for x in e.itertuples(): m &= np.abs(t - x.t0) > x.T14
        t, r = t[m], r[m] * 1e6; r -= np.median(r); ok = np.abs(r) < 6 * 1.4826 * np.median(np.abs(r - np.median(r))); t, r = t[ok], r[ok]
        p = LombScargle(t * 86400, r, center_data=True, fit_mean=False).power(F * 1e-6, normalization="psd")
        out[sec] = dict(kind=kind, cadence_s=round(dt), n=len(t), P=p * 4 / len(t) * len(t) * dt * 1e-6)   # ppm^2/uHz
    return out

def background(P, n):
    fit = ((F > 10) & (F < HUMP[0])) | ((F > HUMP[1]) & (F < 265))
    M = lambda p, f: np.exp(p[0]) / (1 + (f / p[1]) ** p[2]) + np.exp(p[3])
    nll = lambda p: np.sum(np.log(M(p, F[fit])) + P[fit] / M(p, F[fit])) if p[1] > 0 and p[2] > 0 else 1e30
    best = min((minimize(nll, [np.log(P[F > 10][0]), b0, 2, np.log(np.median(P[F > 200]))], method="Nelder-Mead",
                         options=dict(maxiter=20000, xatol=1e-7, fatol=1e-7)) for b0 in (5, 10, 20, 40)), key=lambda r: r.fun)
    return M(best.x, F), best.x

def windows(snr):
    cs = np.arange(25, 250, 2.5); m = np.array([snr[(F > c - 15) & (F < c + 15)].mean() for c in cs])
    out = (cs < HUMP[0]) | (cs > HUMP[1]); hump = snr[(F > 73) & (F < 103)].mean()
    return dict(hump_73_103=round(float(hump), 3), null_median=round(float(np.median(m[out])), 3), null_max=round(float(m[out].max()), 3),
                null_std=round(float(m[out].std()), 3), excess_sigma=round(float((hump - np.median(m[out])) / m[out].std()), 1)), cs, m

def numax(snr):
    k = 21; sm = np.convolve(snr, np.ones(k) / k, mode="same"); w = (F > 55) & (F < 130)
    g = lambda f, c, h, nm, wd: c + h * np.exp(-0.5 * ((f - nm) / wd) ** 2)
    p, _ = curve_fit(g, F[w], sm[w], p0=[1, 1, 88, 10], bounds=([0, 0, 60, 2], [3, 10, 120, 40])); return p

def dnu_test(snr, rng):
    w = (F > 68) & (F < 112); f, s = F[w], snr[w] - 1; tr = np.arange(5.0, 12, 0.02)
    def best(ss):
        c = []
        for d in tr:
            ph = (f[:len(ss)] % d) / d; b = np.linspace(0, 1, 21); v = np.array([ss[(ph >= a) & (ph < bb)].mean() for a, bb in zip(b[:-1], b[1:])]); c.append(v.max() - np.median(v))
        return max(c), tr[int(np.argmax(c))]
    obs, d = best(s); nb = 4; blocks = [s[i:i + nb] for i in range(0, len(s) - len(s) % nb, nb)]
    null = np.array([best(np.concatenate([blocks[i] for i in rng.permutation(len(blocks))]))[0] for _ in range(300)])
    return dict(best_trial_dnu=round(float(d), 2), contrast=round(float(obs), 3), shuffled_median=round(float(np.median(null)), 3),
                shuffled_p99=round(float(np.percentile(null, 99)), 3), fraction_shuffled_ge_observed=round(float(np.mean(null >= obs)), 3))

def main():
    cache = os.environ.get("ECL_CACHE") or tempfile.mkdtemp(prefix="seis_"); os.makedirs(cache, exist_ok=True)
    res = dict(target=dict(tic=TARGET, name=stars[TARGET]["simbad_name"]), controls={})
    sp = spectra(TARGET, cache); secs = sorted(sp); P = np.mean([sp[k]["P"] for k in secs], axis=0)
    B, bp = background(P, len(secs)); snr = P / B; W, cs, m = windows(snr)
    res["target"].update(sectors={str(k): dict(kind=sp[k]["kind"], cadence_s=sp[k]["cadence_s"], n_points=sp[k]["n"]) for k in secs},
                         background=dict(harvey_amp=round(float(np.exp(bp[0])), 1), harvey_nu_uHz=round(float(bp[1]), 2), harvey_exp=round(float(bp[2]), 2),
                                         white_ppm2_per_uHz=round(float(np.exp(bp[3])), 1)), excess=W)
    per = {}
    for k in secs:   # each sector alone, with its own background
        b, _ = background(sp[k]["P"], 1); per[str(k)] = windows(sp[k]["P"] / b)[0]
    res["target"]["excess_by_sector"] = per
    p = numax(snr); jk = []
    for k in secs:
        Pk = np.mean([sp[j]["P"] for j in secs if j != k], axis=0); bk, _ = background(Pk, len(secs) - 1); jk.append(numax(Pk / bk)[2])
    n = len(secs); err = float(np.sqrt((n - 1) / n * np.sum((np.array(jk) - np.mean(jk)) ** 2)))
    ap = A.tap(f"SELECT teff_gspphot, logg_gspphot, radius_gspphot FROM gaiadr3.astrophysical_parameters WHERE source_id={stars[TARGET]['gaia_dr4']}").iloc[0]
    teff = float(ap.teff_gspphot); res["target"]["gaia_dr3_gspphot"] = dict(teff=round(teff), logg=round(float(ap.logg_gspphot), 2), radius=round(float(ap.radius_gspphot), 2))
    res["target"]["numax_uHz"] = round(float(p[2]), 1); res["target"]["numax_err_uHz"] = round(err, 1); res["target"]["envelope_sigma_uHz"] = round(float(p[3]), 1)
    res["target"]["numax_jackknife"] = [round(float(x), 1) for x in jk]
    lg = 4.438 + np.log10(p[2] / 3090) + 0.5 * np.log10(teff / 5777); res["target"]["seismic_logg"] = round(float(lg), 3)
    res["target"]["seismic_logg_err"] = round(float(err / p[2] / np.log(10)), 3)
    res["target"]["numax_predicted_from_gaia_uHz"] = round(float(3090 * 10 ** (float(ap.logg_gspphot) - 4.438) * (teff / 5777) ** -0.5), 1)
    res["target"]["dnu"] = dnu_test(snr, np.random.default_rng(1))
    res["window_curves"] = dict(centres_uHz=[float(x) for x in cs], target=[round(float(x), 3) for x in m])
    for c in CONTROLS:
        s2 = spectra(c, cache); P2 = np.mean([s2[k]["P"] for k in s2], axis=0); b2, _ = background(P2, len(s2))
        wc = windows(P2 / b2); res["controls"][str(c)] = dict(name=stars[c]["simbad_name"], sectors=sorted(s2), excess=wc[0])
        res["window_curves"][f"TIC {c}"] = [round(float(x), 3) for x in wc[2]]
    json.dump(dict(method=__doc__.splitlines()[0], **res), open(os.path.join(HERE, "results.json"), "w"), indent=1)
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
    k = 11; ax[0].loglog(F, np.convolve(P, np.ones(k) / k, mode="same"), "k", lw=0.6, label="HD 18947, mean of %d sectors" % n)
    ax[0].loglog(F, B, "C0--", label="background (fitted outside 60-125 μHz)"); ax[0].axvspan(*HUMP, color="C1", alpha=0.12)
    ax[0].set_xlabel("frequency (μHz)"); ax[0].set_ylabel("power density (ppm²/μHz)"); ax[0].legend(fontsize=8)
    ax[1].plot(cs, m, "o-", ms=3, color="k", label="HD 18947")
    for c in CONTROLS:
        s2 = spectra(c, cache); P2 = np.mean([s2[q]["P"] for q in s2], axis=0); b2, _ = background(P2, len(s2)); ax[1].plot(*windows(P2 / b2)[1:], "-", lw=1, label=f"control TIC {c}")
    ax[1].axhline(1, color="grey", lw=0.5); ax[1].axvline(p[2], color="C3", ls=":", label=f"ν_max = {p[2]:.1f} μHz")
    ax[1].set_xlabel("window centre (μHz), 30-μHz windows"); ax[1].set_ylabel("mean power / background"); ax[1].legend(fontsize=8)
    plt.tight_layout(); plt.savefig(os.path.join(HERE, "seismo.png"), dpi=100)
    print(json.dumps(res, indent=1))

if __name__ == "__main__": main()
