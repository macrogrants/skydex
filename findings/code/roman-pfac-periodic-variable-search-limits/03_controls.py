"""Controls + injections (RULES sec.8). Usage: 03_controls.py <scramble|sine|eclipse>
Same LS screen as 02_search (jitter errors, corrected amp)."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_k] = "1"
import sys, time
import numpy as np, pandas as pd
from astropy.timeseries import LombScargle

ROOT = "."; OUT = f"{ROOT}/work/muse_deepvar/results"
mode = sys.argv[1]
lc = pd.read_parquet(f"{OUT}/lightcurves.parquet")
off = pd.read_csv(f"{OUT}/ensemble_offsets.csv")
corr = {(r.date, r.filt): (r.offset if abs(r.offset) >= 0.02 else 0.0) for r in off.itertuples()}
lc["c"] = [corr.get((d, f), 0.0) for d, f in zip(lc.date.values, lc.filt.values)]
lc["fluxc"] = lc.flux.values/(1+lc.c.values); lc["errc"] = lc.err.values/(1+lc.c.values)
med = lc.groupby(["rid", "filt"], observed=True)["fluxc"].transform("median")
lc["y"] = lc.fluxc.values/med.values - 1.0; lc["dy"] = lc.errc.values/med.values
jit = pd.read_csv(f"{OUT}/jitter.csv").set_index("filt")["jitter"].to_dict()
lc["dyt"] = np.sqrt(lc.dy.values**2 + np.array([jit[x] for x in lc.filt.values])**2)
T = float(lc.mjd.max()-lc.mjd.min()); freq = np.arange(1/30.0, 1/0.15, 1.0/(10*T))

def screen(t, y, dy):
    ls = LombScargle(t, y, dy, fit_mean=True, center_data=True, normalization="standard")
    pwr = ls.power(freq, method="auto"); k = int(np.argmax(pwr)); fb = freq[k]; pb = float(pwr[k])
    try: fap = float(ls.false_alarm_probability(pb, method="baluev"))
    except Exception: fap = np.nan
    ms = ls.model(t, fb); A = float((ms.max()-ms.min())/2)
    sigA = float(np.sqrt(2.0/np.sum(1.0/dy**2)))
    return dict(P_best=1.0/fb, power=pb, fap=fap, amp=A,
                screen_pass=int((pb >= 0.30) and (fap <= 1e-4) and (A >= 0.15) and (A/max(sigA,1e-12) >= 6)))

groups = dict(tuple(lc.groupby("rid", observed=True)))
cov = pd.read_csv(f"{OUT}/lc_coverage.csv"); searchable = cov.loc[cov.searchable == True, "rid"].tolist()  # noqa: E712
# constant subset with jitter errors: chi2/dof of y about 0
def chi2dof(g): return float(np.sum((g.y.values/g.dyt.values)**2)/max(len(g)-1, 1))
chi = {r: chi2dof(groups[r]) for r in searchable}
rng = np.random.default_rng(20261212)
const_pool = [r for r in searchable if chi[r] < 2.0]
print(f"constant pool chi2dof(jitter)<2: {len(const_pool)} of {len(searchable)}; median chi2dof={np.median(list(chi.values())):.2f}", flush=True)
if len(const_pool) < 400:
    ordered = sorted(searchable, key=lambda r: chi[r]); const_pool = ordered[:400]
    print("pool too small: using 400 lowest-chi2dof stars (recorded)", flush=True)
sel400 = rng.choice(np.array(sorted(const_pool)), size=min(400, len(const_pool)), replace=False)
log = []
t0 = time.time()
if mode == "scramble":
    rows = []
    for j, rid in enumerate(sel400):
        g = groups[rid]; t, y, dy, f = g.mjd.values, g.y.values.copy(), g.dyt.values, g.filt.values
        for s in range(5):
            ys = y.copy()
            for fl in np.unique(f):
                m = f == fl; ys[m] = rng.permutation(ys[m])
            r = screen(t, ys, dy); r.update(rid=int(rid), seed_idx=s); rows.append(r)
        if (j+1) % 100 == 0: print(f"scramble {j+1}/400 elapsed {time.time()-t0:.0f}s passes={sum(r['screen_pass'] for r in rows)}", flush=True)
    pd.DataFrame(rows).to_csv(f"{OUT}/scrambles.csv", index=False)
    print(f"DONE scramble n={len(rows)} passes={sum(r['screen_pass'] for r in rows)}", flush=True)
elif mode in ("sine", "eclipse"):
    sel150 = rng.choice(sel400, size=min(150, len(sel400)), replace=False)
    rows = []
    if mode == "sine":
        cfgs = [(P, A) for P in (0.3, 0.55, 0.8, 1.7, 3.5, 9.0, 20.0) for A in (0.10, 0.20, 0.40)]
    else:
        cfgs = [(P, D) for P in (1.7, 3.5, 9.0) for D in (0.30, 0.50)]
    for ci, (P, Aval) in enumerate(cfgs):
        for rid in sel150:
            g = groups[rid]; t, y, dy = g.mjd.values, g.y.values.copy(), g.dyt.values
            ph = rng.random(); phv = (t/P + ph) % 1.0
            if mode == "sine":
                yi = y + Aval*np.sin(2*np.pi*(t/P + ph)) - Aval*np.sin(2*np.pi*ph)*0  # pure added sinusoid
            else:
                fac = np.where(phv < 0.05, 1.0-Aval, 1.0); yi = (1+y)*fac - 1.0
            r = screen(t, yi, dy)
            prec = abs(r["P_best"]-P)/P < 0.03; harm = abs(r["P_best"]-P/2)/(P/2) < 0.03 or abs(r["P_best"]-2*P)/(2*P) < 0.03
            r.update(rid=int(rid), P_inj=P, A_inj=Aval, type=mode, period_recovered=int(prec),
                     harmonic_recovered=int(harm and not prec)); rows.append(r)
        sub = [r for r in rows if r["P_inj"] == P and r["A_inj"] == Aval]
        print(f"{mode} P={P} A/D={Aval}: pass {sum(r['screen_pass'] for r in sub)}/{len(sub)} "
              f"precise {sum(r['period_recovered'] for r in sub)} harmonic {sum(r['harmonic_recovered'] for r in sub)} elapsed {time.time()-t0:.0f}s", flush=True)
    pd.DataFrame(rows).to_csv(f"{OUT}/injections_{mode}.csv", index=False)
    print(f"DONE {mode} n={len(rows)} passes={sum(r['screen_pass'] for r in rows)}", flush=True)
else:
    raise SystemExit("mode must be scramble|sine|eclipse")
