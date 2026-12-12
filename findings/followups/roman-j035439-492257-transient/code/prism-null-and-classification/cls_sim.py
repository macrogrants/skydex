"""Simulation check of the classification rules (RULES_classification.txt): simulated Type Ia (SALT3-NIR) and core-collapse
supernovae (Vincenzi et al. 2019 templates that are NOT in the fitting library) are observed with the sampling and noise of
  A  the T03 data (six filters on 2026-10-11 plus the six non-detections of 2026-09-29), or
  B  the AT 2026amvp light curve (26 points, 5 dates over 39 d),
  C  as A, but only objects that resemble T03: >8 sigma in at least four filters on the last date and not detected
     (all filters combined < 5 sigma) 12 days earlier; phases drawn between -18 and +3 rest-frame days from B maximum,
and passed through cls_fit.fit_object / class_table / label_object, with free redshift and with a photometric host prior
(sigma 0.12, centre scattered by the same sigma).  Output: one row per simulated object and class.
usage: cls_sim.py <A|B|C> <n_per_truth> <seed> <out.csv>"""
import sys, numpy as np, pandas as pd, sncosmo
sys.path.insert(0, "code/transients2"); import cls_fit as cf
HELD = {"II": ["v19-2012aw-corr", "v19-2013fs-corr", "v19-2008bj-corr", "v19-2016x-corr", "v19-asassn15oz-corr"], "IIn": ["v19-2011ht-corr", "v19-2007pk-corr"],
        "SE": ["v19-2009jf-corr", "v19-2004aw-corr", "v19-2008ax-corr", "v19-2002ap-corr", "v19-2005hg-corr"]}
MSIM = {"II": (-17.0, 1.0), "IIn": (-18.6, 1.0), "SE": (-17.6, 0.9)}
def sampling(which):
    if which in ("A", "C"):
        t = pd.read_csv("work/transients2/cls/T03/lc_T03.csv"); return pd.DataFrame(dict(mjd=t.mjd, filt=t.filt.str.lower(), err=t.err_nJy))
    t = pd.read_csv("work/transients/pfac1084/lightcurve_P01.csv"); return pd.DataFrame(dict(mjd=t.mjd, filt=t.filt.str.lower(), err=t.err_nJy))
def draw(truth, S, rng, which):
    for _ in range(3000 if which == "C" else 400):
        z = rng.uniform(0.85, 1.5); tlast = S.mjd.max(); tfirst = S.mjd.min()
        if truth == "Ia":
            m = sncosmo.Model("salt3-nir"); x1 = float(np.clip(rng.normal(0, 1), -2.5, 2.5)); c = float(np.clip(rng.normal(0, 0.1), -0.2, 0.3))
            m.set(z=z, x1=x1, c=c); MB = -19.25 - 0.14 * x1 + 3.1 * c + rng.normal(0, 0.12); m.set_source_peakabsmag(MB, "bessellb", "ab", cosmo=cf.COSMO); src = "salt3-nir"; pk = 0.0; par = dict(x1=x1, c=c)
        else:
            src = HELD[truth][rng.integers(len(HELD[truth]))]; m = sncosmo.Model(src, effects=[sncosmo.CCM89Dust()], effect_names=["host"], effect_frames=["rest"])
            m.set(z=z, hostebv=0.0); mu, sg = MSIM[truth]; lo, hi = cf.MB_RANGE[truth]; MB = float(np.clip(rng.normal(mu, sg), lo + 0.2, hi - 0.2)); m.set_source_peakabsmag(MB, "bessellb", "ab", cosmo=cf.COSMO)
            ebv = float(abs(rng.normal(0, 0.1))); m.set(hostebv=ebv); pk = float(m.source.peakphase("bessellb")); par = dict(hostebv=ebv)
        # phase of the last epoch relative to B maximum (rest frame)
        ph = rng.uniform(-12, 30) if truth == "Ia" else rng.uniform(-12, 60)
        if which == "B": ph = rng.uniform(5, 40) if truth == "Ia" else rng.uniform(5, 70)
        if which == "C": ph = rng.uniform(-18, 3)
        m.set(t0=tlast - (ph + pk) * (1 + z))
        try: f = cf.bandflux_any(m, S.filt.values, S.mjd.values)
        except Exception: continue
        obs = f + rng.normal(0, 1, len(S)) * np.sqrt(S.err.values ** 2 + (0.03 * f) ** 2)
        lc = pd.DataFrame(dict(mjd=S.mjd.values, filt=S.filt.values, flux=obs, err=S.err.values))
        last = lc[lc.mjd > tlast - 1]
        if which == "C":       # T03-like: bright in at least 4 filters on the last date, not detected (combined < 5 sigma) 12 days earlier
            first = lc[lc.mjd < tlast - 1]; comb = (first.flux / first.err ** 2).sum() / np.sqrt((1 / first.err ** 2).sum())
            if not ((last.flux > 8 * last.err).sum() >= 4 and comb < 5): continue
        if (last.flux > 5 * last.err).sum() >= 3: return lc, dict(truth=truth, src=src, z=z, MB=MB, phase_last=ph, **par)
    return None, None
if __name__ == "__main__":
    which, n, seed, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; rng = np.random.default_rng(seed); S = sampling(which); rows = []
    for k in range(n):
        for truth in ("Ia", "II", "IIn", "SE"):
            lc, info = draw(truth, S, rng, which)
            if lc is None: print("no detectable draw for", truth); continue
            zc = float(info["z"] + rng.normal(0, 0.12)); zp = dict(z=zc, lo=zc - 0.12, hi=zc + 0.12, kind="phot")
            r = cf.fit_object(lc, zp, 0.01, baseline=False, do_errors=False); tab = cf.class_table(r); lab = cf.label_object(lc, r, tab)
            for _, t in tab.iterrows():
                rows.append(dict(sim=which, k=k, **{("true_" + a): b for a, b in info.items()}, zprior=zc, mode=t["mode"], cls=t["cls"], verdict=t["verdict"], chi2=t.get("chi2"), dof=t.get("dof"), dchi2=t.get("dchi2"), zfit=t.get("z"), MBfit=t.get("MB"), label=lab["label"], confidence=lab["confidence"]))
            pd.DataFrame(rows).to_csv(out, index=False)
            print(k, truth, info["src"], "z %.2f MB %.2f ph %.0f" % (info["z"], info["MB"], info["phase_last"]), "| host:", lab["allowed_host"], "| free:", lab["allowed_free"], "|", lab["label"], flush=True)
