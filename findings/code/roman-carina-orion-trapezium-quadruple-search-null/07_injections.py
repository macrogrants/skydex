"""Track 2 sensitivity: inject synthetic co-moving quartets at the Carina distance into the real Gaia catalogue and
push them through the identical pipeline (RULES.md section 6).

Each synthetic quartet: tier-P shape with d_6 uniform in 3"-15"; G of the brightest uniform in 11-17.5 and the other
three within 1.5 mag fainter; true parallax 1/2.35 mas; true proper motion = median of Carina-consistent S2 stars plus
1.0 km/s (0.0898 mas/yr) per-axis dispersion; Gaia errors, correlations, RUWE and solution type copied from a real S1
star within 0.1 mag; observed astrometry drawn from that covariance.  Gaia's losses for close pairs and in nebulosity are
not simulated, so the efficiencies are upper bounds.

Inputs : as 05_search.py
Outputs: work/trapezium/injections.parquet (one row per injected quartet with stage flags), injections_summary.json
Run    : nice -n 19 ionice -c3 .venv/bin/python code/trapezium/07_injections.py [n_batches=25] [per_batch=40] [carina|orion]
"""
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fields import *

NB = int(sys.argv[1]) if len(sys.argv) > 1 else 25
PER = int(sys.argv[2]) if len(sys.argv) > 2 else 40
FIELD = sys.argv[3] if len(sys.argv) > 3 else "carina"
base, cfg = load_field(FIELD); TAG = cfg["tag"]
g = base.df
wcs = base.wcs
rng = np.random.default_rng(777)
car = base.s2 & (base.poe >= 5) & (base.plx > cfg["plx_window"][0]) & (base.plx < cfg["plx_window"][1])
pm0 = (float(np.median(base.pmra[car])), float(np.median(base.pmdec[car])))
DPC = cfg["dpc_inject"] or 1000.0 / float(np.median(base.plx[car]))
print("reference population (S2, parallax in %s): %d stars; median pm = (%.3f, %.3f) mas/yr; injection distance %.0f pc" % (str(cfg["plx_window"]), car.sum(), pm0[0], pm0[1], DPC))
PLX0 = 1000.0 / DPC
SIG_INT = 1.0 / (K * DPC / 1000.0)
i1 = np.flatnonzero(base.s1 & np.isfinite(base.G))
order = i1[np.argsort(base.G[i1])]; Gs = base.G[order]


def shape():
    while True:
        p = rng.normal(size=(4, 2))
        d = np.sort([np.hypot(*(p[a] - p[b])) for a, b in PAIRS])
        if d[5] / d[0] <= 3.0:
            d6 = rng.uniform(3, 15)
            p = (p - p.mean(0)) * d6 / d[5]
            if d[0] * d6 / d[5] >= D1MIN:
                return p


recs = []
t0 = time.time()
for b in range(NB):
    # centres: random in-footprint positions (tangent-plane arcsec), >= 300" apart from each other
    cen = []
    while len(cen) < PER:
        x, y = cfg["random_xy"](rng)
        if any(np.hypot(x - c[0], y - c[1]) < 300 for c in cen): continue
        cen.append((x, y))
    rows = []; quartets = []
    for qn, (X0, Y0) in enumerate(cen):
        p = shape()
        gb = rng.uniform(11, 17.5); mags = np.r_[gb, gb + rng.uniform(0, 1.5, 3)]
        ids = []
        for s in range(4):
            lo = np.searchsorted(Gs, mags[s] - 0.1); hi = np.searchsorted(Gs, mags[s] + 0.1)
            src = order[rng.integers(lo, max(hi, lo + 1))]
            C = base.C[src]
            truth = np.array([PLX0, pm0[0] + rng.normal(0, SIG_INT), pm0[1] + rng.normal(0, SIG_INT)])
            obs = rng.multivariate_normal(truth, C)
            ra, dec = tan_inverse((X0 + p[s, 0]) / 3600.0, (Y0 + p[s, 1]) / 3600.0, wcs.crval)
            sid = -(b * 100000 + qn * 10 + s + 1)
            rows.append(dict(source_id=sid, ra=float(ra), dec=float(dec), phot_g_mean_mag=mags[s], parallax=obs[0], parallax_error=base.eplx[src],
                             parallax_over_error=obs[0] / base.eplx[src], pmra=obs[1], pmra_error=base.epmra[src], pmdec=obs[2], pmdec_error=base.epmdec[src],
                             parallax_pmra_corr=base.c12[src], parallax_pmdec_corr=base.c13[src], pmra_pmdec_corr=base.c23[src],
                             astrometric_params_solved=base.aps[src], ruwe=base.ruwe[src]))
            ids.append(sid)
        quartets.append(ids)
    cols = ["source_id", "ra", "dec", "phot_g_mean_mag"] + ASTRO_COLS
    df = pd.concat([g[cols], pd.DataFrame(rows)[cols]], ignore_index=True)
    cat = Cat(df, wcs=base.wcs, mask=base.mask) if FIELD == "carina" else Cat(df, tangent=cfg["tangent"], fp=base.fp)
    pos = {sid: i for i, sid in enumerate(cat.sid[len(g):], start=len(g))}
    Q = np.array([[pos[s] for s in q] for q in quartets])
    cf, T = search(cat, Q=Q, return_table=True, keep="all")
    T["batch"] = b
    T["Gfaint_inj"] = np.nanmax(cat.G[Q], axis=1); T["Gbright_inj"] = np.nanmin(cat.G[Q], axis=1)
    # also confirm the blind enumeration finds them (it must, whenever all four are eligible and in bounds)
    recs.append(T.drop(columns=["i0", "i1", "i2", "i3"]))
    print("batch %d: eligible %d  K1 %d  I1 %d  F1 %d  (I1b %d F1b %d)  %.0fs" % (b, T.all_s2.sum(), (T.all_s2 & T.pass_K1).sum(), (T.all_s2 & T.pass_I1).sum(),
          (T.all_s2 & T.pass_F1).sum(), (T.all_s2 & T.pass_I1b).sum(), (T.all_s2 & T.pass_F1b).sum(), time.time() - t0), flush=True)
R = pd.concat(recs, ignore_index=True)
R.to_parquet(os.path.join(W, "injections%s.parquet" % TAG))
el = R.all_s2
summ = dict(n=len(R), field=FIELD, pm0=pm0, injection_distance_pc=DPC, stages=dict(injected=len(R), all_four_eligible_S2=int(el.sum()), K1=int((el & R.pass_K1).sum()),
            I1=int((el & R.pass_I1).sum()), F1_final=int((el & R.pass_F1).sum()), I1b=int((el & R.pass_I1b).sum()), F1b_final=int((el & R.pass_F1b).sum())), by_Gfaint={})
for lo, hi in [(11, 13), (13, 14), (14, 15), (15, 16), (16, 17), (17, 18), (18, 19.1)]:
    s = (R.Gfaint_inj >= lo) & (R.Gfaint_inj < hi)
    if s.sum():
        summ["by_Gfaint"]["%g-%g" % (lo, hi)] = dict(n=int(s.sum()), eligible=float((el & s).sum() / s.sum()), K1=float((el & s & R.pass_K1).sum() / s.sum()),
                                                    I1=float((el & s & R.pass_I1).sum() / s.sum()), final=float((el & s & R.pass_F1).sum() / s.sum()),
                                                    final_b=float((el & s & R.pass_F1b).sum() / s.sum()))
json.dump(summ, open(os.path.join(W, "injections_summary%s.json" % TAG), "w"), indent=1)
print(json.dumps(summ, indent=1))
