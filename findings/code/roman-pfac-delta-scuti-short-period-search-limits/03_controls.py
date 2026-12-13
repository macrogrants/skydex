"""Controls + injections (RULES sec.7). Usage: 03_controls.py <scramble|inject>
Seed 20261213: selection of 400-star constant pool subset + 150-star injection
subset, then scrambles / injection phases from the same stream."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, time
sys.path.insert(0, "./code/muse_deltasct")
import numpy as np, pandas as pd
from dslib import ls_best, screen_pass, freq_grid, segment_replication, OUT

mode = sys.argv[1]
lc = pd.read_parquet(f"{OUT}/lightcurves_processed.parquet")
prim = lc[lc.primary].copy()
freq = freq_grid(prim.mjd.min(), prim.mjd.max())
searchable = pd.read_csv(f"{OUT}/searchable.csv")["rid"].astype(int).tolist()
groups = dict(tuple(prim.groupby("rid", observed=True)))

def chi2dof(g):
    return float(np.sum((g.y.values/g.dyt.values)**2)/max(len(g)-1, 1))
chi = {r: chi2dof(groups[r]) for r in searchable if r in groups}
pool = [r for r in searchable if r in chi and chi[r] < 2.0]
print(f"constant pool chi2dof(dyt)<2: {len(pool)} of {len(searchable)}; median={np.median(list(chi.values())):.2f}", flush=True)
rng = np.random.default_rng(20261213)
if len(pool) < 400:
    pool = sorted(searchable, key=lambda r: chi.get(r, np.inf))[:400]
    print("pool too small: using 400 lowest-chi2dof (recorded)", flush=True)
sel400 = sorted(rng.choice(np.array(sorted(pool)), size=min(400, len(pool)), replace=False).tolist())
sel150 = sorted(rng.choice(np.array(sel400), size=min(150, len(sel400)), replace=False).tolist())
pd.DataFrame(dict(rid=sel400)).to_csv(f"{OUT}/control_sel400.csv", index=False)
pd.DataFrame(dict(rid=sel150)).to_csv(f"{OUT}/inject_sel150.csv", index=False)
print(f"sel400 n={len(sel400)} sel150 n={len(sel150)}", flush=True)

def scramble_within_segments(g, y):
    ys = y.copy()
    fvals = g.filt.values; dvals = g.date.values
    for d in np.unique(dvals):
        for f in np.unique(fvals[dvals == d]):
            m = (dvals == d) & (fvals == f)
            if m.sum() >= 2:
                ys[m] = rng.permutation(ys[m])
    return ys

t0 = time.time()
if mode == "scramble":
    rows = []
    for j, rid in enumerate(sel400):
        g = groups[rid]; t, y, dy = g.mjd.values, g.y.values.copy(), g.dyt.values
        for s in range(5):
            ys = scramble_within_segments(g, y)
            r = ls_best(t, ys, dy, freq); r["screen_pass"] = screen_pass(r)
            r.update(rid=int(rid), seed_idx=s); rows.append(r)
        if (j+1) % 50 == 0:
            print(f"scramble {j+1}/400 elapsed {time.time()-t0:.0f}s passes={sum(x['screen_pass'] for x in rows)}", flush=True)
    pd.DataFrame(rows).to_csv(f"{OUT}/scrambles.csv", index=False)
    print(f"DONE scramble n={len(rows)} passes={sum(r['screen_pass'] for r in rows)} elapsed={time.time()-t0:.0f}s", flush=True)
elif mode == "inject":
    rows = []
    for P in (0.03, 0.05, 0.10, 0.20, 0.30):
        for Aval in (0.03, 0.05, 0.10, 0.20):
            for rid in sel150:
                g = groups[rid]; t, y, dy = g.mjd.values, g.y.values.copy(), g.dyt.values
                ph = float(rng.random())
                yi = y + Aval*np.sin(2*np.pi*(t/P + ph))
                r = ls_best(t, yi, dy, freq); sp = screen_pass(r)
                prec = int(abs(r["P_best"]-P)/P < 0.03)
                harm = int((abs(r["P_best"]-P/2)/(P/2) < 0.03 or abs(r["P_best"]-2*P)/(2*P) < 0.03) and not prec)
                # replication at recovered period (rules 2-3 of sec.5) on injected curve
                rep_pass = 0; nn = nf = -1
                if sp:
                    gi = g.assign(y=yi)
                    rep, _seg = segment_replication(gi, r["P_best"])
                    nn, nf = rep["n_nights_rep"], rep["n_filts_rep"]
                    rep_pass = int(rep["replication_pass"] and r["phase_cov"] >= 0.6)
                r.update(rid=int(rid), P_inj=P, A_inj=Aval, screen_pass=sp,
                         period_recovered=prec, harmonic_recovered=harm,
                         replication_screen_pass=rep_pass, n_nights_rep=nn, n_filts_rep=nf)
                rows.append(r)
            sub = [x for x in rows if x["P_inj"] == P and x["A_inj"] == Aval]
            print(f"inject P={P} A={Aval}: screen {sum(x['screen_pass'] for x in sub)}/{len(sub)} "
                  f"precise {sum(x['period_recovered'] for x in sub)} harmonic {sum(x['harmonic_recovered'] for x in sub)} "
                  f"screen+repl {sum(x['replication_screen_pass'] for x in sub)} elapsed {time.time()-t0:.0f}s", flush=True)
    pd.DataFrame(rows).to_csv(f"{OUT}/injections.csv", index=False)
    print(f"DONE inject n={len(rows)} screenpasses={sum(r['screen_pass'] for r in rows)} elapsed={time.time()-t0:.0f}s", flush=True)
else:
    raise SystemExit("mode must be scramble|inject")
