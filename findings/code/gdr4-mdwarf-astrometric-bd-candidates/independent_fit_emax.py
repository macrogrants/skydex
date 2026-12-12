"""Independent-code check of the pre-registered eccentricity rule (C4: e <= 0.8).
For candidates whose unconstrained independent fit runs to the e = 0.95 limit, refit with e <= EMAX using the
independent fitter's own code (src/independent_fit.py, weighted-mean variant) from many starts around the period,
and report D at the best e-constrained orbit. Writes results/independent_fit_emax.json.
Usage: python3 independent_fit_emax.py [sid ...]"""
import sys, os, json, numpy as np
argv = [a for a in sys.argv[1:]]
sys.argv = [sys.argv[0], "--mean"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import independent_fit as I

EMAX = 0.8
SIDS = argv or ["6073242571576880128", "1261796967786112", "1730546884538726656"]
out = {}
for sid in SIDS:
    ra, dec = I.coords(sid)
    jd, w, sig, th, _ = I.transits(I.fetch(sid)); t = jd - I.T_REF; pf = I.parallax_factors(jd, th, ra, dec)
    l0, s0, x0 = I.null_fit(t, th, pf, w, sig)
    P0 = I.audit(sid)["best"]["P"]
    rng = np.random.default_rng(7); best = None
    for k in range(40):
        P = P0 * (1 + 0.01 * rng.normal()); e = rng.uniform(0, EMAX); tp = rng.uniform(0, P)
        X, Yk = I.kepler_xy(t, P, e, tp); M = np.column_stack([I.base(t, th, pf), X * np.cos(th), X * np.sin(th), Yk * np.cos(th), Yk * np.sin(th)])
        v = sig ** 2 + s0 ** 2; x = np.linalg.lstsq(M / np.sqrt(v)[:, None], w / np.sqrt(v), rcond=None)[0]
        a0, om, Om, inc = I.ti_to_campbell(*x[5:])
        st = dict(P=P, e=e, tp=tp, a0=a0, om=om, Om=Om, inc=inc, x=x[:5], s=s0)
        try:
            l1, s1, p = I.campbell_fit(t, th, pf, w, sig, st, EMAX)
        except Exception:
            continue
        if best is None or l1 > best[0]: best = (l1, s1, p)
    l1, s1, p = best
    out[sid] = dict(emax=EMAX, D=2 * (l1 - l0), P=p[0], e=p[1], a0=p[3], jit=s1, plx=p[11], n=int(len(t)))
    print(f"{sid}: e <= {EMAX}: D = {out[sid]['D']:.2f}  P = {p[0]:.2f}  e = {p[1]:.3f}  a0 = {p[3]:.3f}  jit = {s1:.3f}", flush=True)
json.dump(out, open(I.outpath("independent_fit_emax.json"), "w"), indent=1, default=float)
