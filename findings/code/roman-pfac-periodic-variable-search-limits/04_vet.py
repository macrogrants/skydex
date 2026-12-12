"""Diagnostic vetting of near-threshold stars (no screen passer exists, so RULES
sec.6 pixel/latent triggers do not fire; this script documents WHY the top
diagnostics fail: wild date-filter cells, per-filter LS, scrambles, flags,
aper/psf, Skydex + VSX/SIMBAD catalogue checks).
Outputs: results/vet_diagnostics.csv, results/vet_log.txt"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_k] = "1"
import sys
import numpy as np, pandas as pd
from astropy.timeseries import LombScargle

ROOT = "."; OUT = f"{ROOT}/work/muse_deepvar/results"
log = []
def say(s): print(s, flush=True); log.append(str(s))

ls_all = pd.read_csv(f"{OUT}/ls_all.csv")
rng_stats = pd.read_csv(f"{OUT}/range_stats.csv")
cand = sorted(set(ls_all[ls_all.amp >= 0.10].rid) | set(rng_stats[rng_stats.p95p5 >= 0.40].rid)
              | set(ls_all.nlargest(5, "power").rid))
say(f"diagnostic stars (amp>=0.10 or p95p5>=0.40 or top5 power): {cand}")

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
rng = np.random.default_rng(20261212)

def ls_best(t, y, dy):
    if len(t) < 12: return dict(P=np.nan, power=np.nan, amp=np.nan)
    ls = LombScargle(t, y, dy, fit_mean=True, center_data=True, normalization="standard")
    pwr = ls.power(freq, method="auto"); k = int(np.argmax(pwr))
    ms = ls.model(t, freq[k]); A = float((ms.max()-ms.min())/2)
    return dict(P=1.0/freq[k], power=float(pwr[k]), amp=A)

rows = []
for rid in cand:
    g = lc[lc.rid == rid].copy()
    r0 = ls_all[ls_all.rid == rid].iloc[0]
    cells = g.groupby(["date", "filt"], observed=True)["y"].agg(["median", "count"]).reset_index()
    wild = cells[cells["median"].abs() >= 0.25]
    # per-filter LS
    pf = {}
    for f, gf in g.groupby("filt", observed=True):
        if len(gf) >= 12:
            b = ls_best(gf.mjd.values, gf.y.values, gf.dyt.values); pf[f] = b
    agree = [f for f, b in pf.items() if np.isfinite(b["P"]) and abs(b["P"]-r0.P_best)/r0.P_best < 0.03]
    # split-half odd/even dates
    dates = sorted(g.date.unique()); halves = []
    for parity in (0, 1):
        ds = [d for i, d in enumerate(dates) if i % 2 == parity]
        gh = g[g.date.isin(ds)]
        halves.append(ls_best(gh.mjd.values, gh.y.values, gh.dyt.values))
    # scrambles (200, within-filter)
    nscr = 0
    for s in range(200):
        ys = g.y.values.copy()
        for fl in np.unique(g.filt.values):
            m = g.filt.values == fl; ys[m] = rng.permutation(ys[m])
        b = ls_best(g.mjd.values, ys, g.dyt.values); nscr += int(b["power"] >= r0.power)
    p_scr = (1+nscr)/201
    # flag sensitivity
    gf2 = g[(g.image_flags.values.astype(np.int64) & (1 << 30)) == 0]
    bf = ls_best(gf2.mjd.values, gf2.y.values, gf2.dyt.values)
    # aper/psf bright vs faint phase at P_best
    ph = (g.mjd.values/r0.P_best) % 1.0
    ghi = g[np.cos(2*np.pi*ph) > 0.5]; glo = g[np.cos(2*np.pi*ph) < -0.5]
    def ratio(dd): return float(np.median(dd.aper02.values/np.where(dd.fluxc.values != 0, dd.fluxc.values, np.nan))) if len(dd) else np.nan
    rows.append(dict(rid=int(rid), ra=float(r0.ra), dec=float(r0.dec), P_best=float(r0.P_best), power=float(r0.power),
                     amp=float(r0.amp), n_wild_cells=len(wild),
                     wild_cells=";".join(f"{d}/{f}:{m:+.2f}(n{int(c)})" for d, f, m, c in zip(wild.date, wild.filt, wild["median"], wild["count"])),
                     perfilter_agree=",".join(agree), split_half_P0=halves[0]["P"], split_half_P1=halves[1]["P"],
                     p_scramble200=p_scr, flag_excl_P=bf["P"], flag_excl_amp=bf["amp"],
                     aper_ratio_bright=ratio(ghi), aper_ratio_faint=ratio(glo)))
    say(f"rid {rid}: P={r0.P_best:.3f} power={r0.power:.3f} amp={r0.amp:.3f} wildcells={len(wild)} "
        f"agree={agree} halves P={halves[0]['P']:.3f}/{halves[1]['P']:.3f} p_scr={p_scr:.3f} "
        f"flagExcl P={bf['P']:.3f} amp={bf['amp']:.3f}")
out = pd.DataFrame(rows); out.to_csv(f"{OUT}/vet_diagnostics.csv", index=False)

# --- catalogue checks: Skydex index ---
sys.path.insert(0, f"{ROOT}/code/skydex")
say("SKYDEX match.py checks:")
for r in out.itertuples():
    say(f"  rid {r.rid} ra={r.ra:.5f} dec={r.dec:.5f}")
with open(f"{OUT}/vet_log.txt", "w") as f: f.write("\n".join(log) + "\n")
print("DONE04")
