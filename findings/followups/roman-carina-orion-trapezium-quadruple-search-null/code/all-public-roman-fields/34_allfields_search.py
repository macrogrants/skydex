"""All-fields extension, step 4: the blind quartet search and its scrambled controls, tile by tile.

Modes
  real    [part k n] [fields ...]            cut flow on the real catalogue: "std" everywhere, "wide" where fields_plan.csv says so
  control N [part k n] [seeds a b] [fields ...]   seeds 1..N (or a..b) of C2 (astrometry shuffled within 5 arcmin cells and 0.5 mag bins; std and wide),
                                             C3 (positions moved by 20 to 60 arcsec; std) and C3W (100 to 250 arcsec; wide)
  inject  N [part k n] [fields ...]          N synthetic quartets per tile (see `inject`)
`part k n` takes every n-th unit starting at k, so that n processes share the work.

Inputs : work/trapezium/allfields/fields_plan.csv, tiles.csv, masks/, gaia/
Outputs: work/trapezium/allfields/results/real_<field>_<i>_<j>.json and _K1_<mode>.parquet, ctl_<field>_<i>_<j>.jsonl, inj_<field>_<i>_<j>.json
Run    : nice -n 19 ionice -c3 .venv/bin/python code/trapezium/34_allfields_search.py real
"""
import os, sys, json, time
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from allfields import *
RD = os.path.join(AF, "results"); os.makedirs(RD, exist_ok=True)
a = sys.argv[1:]; mode = a.pop(0)
N = int(a.pop(0)) if mode in ("control", "inject") else 0
part = (0, 1)
if a and a[0] == "part": part = (int(a[1]), int(a[2])); a = a[3:]
seeds = None
if a and a[0] == "seeds": seeds = (int(a[1]), int(a[2])); a = a[3:]          # control mode: only these seeds, written to their own file
only = [int(x) for x in a]
plan = pd.read_csv(os.path.join(AF, "fields_plan.csv")); plan = plan[plan.run == 1].set_index("field")
T = pd.read_csv(os.path.join(AF, "tiles.csv")); T = T[T.field.isin(plan.index)]
if only: T = T[T.field.isin(only)]
T = T.sort_values(["field", "i", "j"]).reset_index(drop=True); T = T.iloc[part[0]::part[1]]


def table(cat, Tq, field, i, j, mode_):
    if not len(Tq): return Tq
    Tq = Tq.copy(); Tq["field"] = field; Tq["tile_i"] = i; Tq["tile_j"] = j; Tq["mode"] = mode_
    ra, dec = tan_inverse(Tq.cx.values / 3600.0, Tq.cy.values / 3600.0, cat.wcs.crval); Tq["ra"] = ra; Tq["dec"] = dec
    for c in range(4):
        ix = Tq["i%d" % c].values
        for col, arr in (("G", cat.G), ("plx", cat.plx), ("eplx", cat.eplx), ("pmra", cat.pmra), ("pmdec", cat.pmdec), ("ruwe", cat.ruwe)): Tq["%s%d" % (col, c)] = arr[ix]
        Tq["ra%d" % c] = cat.df.ra.values[ix]; Tq["dec%d" % c] = cat.df.dec.values[ix]
    return Tq


for u in T.itertuples():
    f = int(u.field); wide = bool(plan.loc[f, "wide"]); tag = "%d_%d_%d" % (f, u.i, u.j)
    if mode == "real":
        out = os.path.join(RD, "real_%s.json" % tag)
        if os.path.exists(out): continue
        t0 = time.time(); mask = TileMask(u.i, u.j, path=os.path.join(AF, "masks", "mask_%s.npz" % tag), pad=PAD_WIDE); cat = load_tile_cat(u.i, u.j, mask, field=f, stream=bool(plan.loc[f, "stream"]))
        core = mask.in_core(cat.X, cat.Y)
        res = dict(field=f, i=int(u.i), j=int(u.j), wide=wide, n_gaia_tile_catalogue=int(cat.n), n_gaia_in_footprint=int((cat.inb & core).sum()), n_S1_in_footprint=int((cat.s1 & cat.inb & core).sum()))
        for m in (("std", "wide") if wide else ("std",)):
            cf, Tq = run(cat, mask, m); res[m] = cf
            table(cat, Tq, f, u.i, u.j, m).to_parquet(os.path.join(RD, "real_%s_K1_%s.parquet" % (tag, m)))
        res["seconds"] = time.time() - t0; json.dump(res, open(out, "w"))
        print("real", tag, {m: {k: res[m][k] for k in ("n_S2_in_footprint", "G0_cliques_in_image", "G3_size", "K1_chi2", "I1_isolated", "FINAL")} for m in ("std", "wide") if isinstance(res.get(m), dict)}, "%.0fs" % res["seconds"], flush=True)
    elif mode == "control":
        import glob
        out = os.path.join(RD, "ctl_%s.jsonl" % tag) if seeds is None else os.path.join(RD, "ctl_%s.s%d-%d.jsonl" % (tag, seeds[0], seeds[1]))
        done = set()
        for p_ in glob.glob(os.path.join(RD, "ctl_%s.jsonl" % tag)) + glob.glob(os.path.join(RD, "ctl_%s.s*.jsonl" % tag)):
            for line in open(p_):
                try: r = json.loads(line); done.add((r["control"], r["seed"]))
                except ValueError: pass
        rng_ = range(1, N + 1) if seeds is None else range(seeds[0], seeds[1] + 1)
        jobs = [(c, s) for s in rng_ for c in (("C2", "C3", "C3W") if wide else ("C2", "C3")) if (c, s) not in done]
        if not jobs: continue
        t0 = time.time(); mask = TileMask(u.i, u.j, path=os.path.join(AF, "masks", "mask_%s.npz" % tag), pad=PAD_WIDE); cat = load_tile_cat(u.i, u.j, mask, field=f, stream=bool(plan.loc[f, "stream"]))
        with open(out, "a") as fo:
            for c, s in jobs:
                cc = control(cat, c, s); r = dict(field=f, i=int(u.i), j=int(u.j), control=c, seed=s)
                for m_ in ((["std"] if c in ("C2", "C3") else []) + (["wide"] if wide and c in ("C2", "C3W") else [])):
                    r[m_], Tc = run(cc, mask, m_)
                    if len(Tc) and Tc.pass_F1.any():        # the control quartets that pass every cut: [P_false, largest separation, distance, annulus count]
                        r[m_ + "_survivors"] = [[float(x.P3), float(x.d6), float(x.dpc), int(x.N_ann)] for x in Tc[Tc.pass_F1].itertuples()]
                fo.write(json.dumps(r) + "\n"); fo.flush()
        print("control", tag, len(jobs), "runs %.0fs" % (time.time() - t0), flush=True)
    elif mode == "inject":
        if not int(plan.loc[f, "inject"]): continue
        out = os.path.join(RD, "inj_%s.parquet" % tag)
        if os.path.exists(out): continue
        t0 = time.time(); mask = TileMask(u.i, u.j, path=os.path.join(AF, "masks", "mask_%s.npz" % tag), pad=PAD_WIDE)
        base = load_tile_cat(u.i, u.j, mask, field=f, stream=bool(plan.loc[f, "stream"])); g = base.df
        rng = np.random.default_rng(777000 + 1000 * u.i + u.j)
        # random in-footprint positions inside the tile core
        ys, xs = np.nonzero(mask.m[::20, ::20]); gx = -mask.half + (xs * 20 + 0.5) * RES; gy = -mask.half + (ys * 20 + 0.5) * RES
        okc = mask.in_core(gx, gy); gx, gy = gx[okc], gy[okc]
        if len(gx) < 5: continue
        i1 = np.flatnonzero(base.s1 & np.isfinite(base.G)); order = i1[np.argsort(base.G[i1])]; Gs = base.G[order]
        cols = ["source_id", "ra", "dec", "phot_g_mean_mag"] + ASTRO_COLS; recs = []

        def shape(lo, hi):
            while True:
                p = rng.normal(size=(4, 2)); d = np.sort([np.hypot(*(p[a_] - p[b_])) for a_, b_ in PAIRS])
                if d[5] / d[0] <= 3.0:
                    d6 = rng.uniform(lo, hi); p = (p - p.mean(0)) * d6 / d[5]
                    if d[0] * d6 / d[5] >= D1MIN: return p

        for dpc in (400.0, 1000.0, 2500.0):
            plx0 = 1000.0 / dpc; ref = base.s2 & (np.abs(base.plx - plx0) < 0.25 * plx0)
            if ref.sum() < 10: ref = base.s2
            if ref.sum() < 1: continue
            pm0 = (float(np.median(base.pmra[ref])), float(np.median(base.pmdec[ref]))); sig = 1.0 / (K * dpc / 1000.0)
            for m, lo, hi in (("std", 3.0, 15.0), ("wide", 15.0, min(R_CAP, 30000.0 / dpc))):
                if m == "wide" and (not wide or hi <= lo + 1): continue
                cen = []; tries = 0
                while len(cen) < N and tries < 400:
                    tries += 1; k = rng.integers(len(gx)); x, y = gx[k], gy[k]
                    if all(np.hypot(x - c[0], y - c[1]) >= (300 if m == "std" else 900) for c in cen): cen.append((x, y))
                rows = []; quartets = []
                for qn, (X0, Y0) in enumerate(cen):
                    p = shape(lo, hi); gb = rng.uniform(11, 17.5); mags = np.r_[gb, gb + rng.uniform(0, 1.5, 3)]; ids = []
                    for s in range(4):
                        a0 = np.searchsorted(Gs, mags[s] - 0.1); a1 = np.searchsorted(Gs, mags[s] + 0.1)
                        src = order[min(rng.integers(a0, max(a1, a0 + 1)), len(order) - 1)]
                        truth = np.array([plx0, pm0[0] + rng.normal(0, sig), pm0[1] + rng.normal(0, sig)]); obs = rng.multivariate_normal(truth, base.C[src])
                        ra, dec = tan_inverse((X0 + p[s, 0]) / 3600.0, (Y0 + p[s, 1]) / 3600.0, mask.tangent); sid = -(qn * 10 + s + 1)
                        rows.append(dict(source_id=sid, ra=float(ra), dec=float(dec), phot_g_mean_mag=mags[s], parallax=obs[0], parallax_error=base.eplx[src], parallax_over_error=obs[0] / base.eplx[src],
                                         pmra=obs[1], pmra_error=base.epmra[src], pmdec=obs[2], pmdec_error=base.epmdec[src], parallax_pmra_corr=base.c12[src], parallax_pmdec_corr=base.c13[src],
                                         pmra_pmdec_corr=base.c23[src], astrometric_params_solved=base.aps[src], ruwe=base.ruwe[src]))
                        ids.append(sid)
                    quartets.append(ids)
                if not quartets: continue
                cat = strict(Cat(pd.concat([g[cols], pd.DataFrame(rows)[cols]], ignore_index=True), tangent=mask.tangent, fp=mask))
                pos = {sid: n_ for n_, sid in enumerate(cat.sid[len(g):], start=len(g))}; Q = np.array([[pos[s] for s in q] for q in quartets])
                cf, Tq = search(cat, Q=Q, return_table=True, keep="all")
                R = Tq[["d1", "d6", "ratio", "chi2", "N_iso", "N_ann", "P3", "all_s2", "all_inb", "pass_G2", "pass_G3", "pass_K1", "pass_I1", "pass_F1", "pass_I1b", "pass_F1b"]].copy()
                R["Gfaint_inj"] = np.nanmax(cat.G[Q], axis=1); R["dpc"] = dpc; R["mode"] = m; R["field"] = f; R["tile_i"] = u.i; R["tile_j"] = u.j; recs.append(R)
        if recs: pd.concat(recs, ignore_index=True).to_parquet(out)
        print("inject", tag, sum(len(r) for r in recs), "quartets %.0fs" % (time.time() - t0), flush=True)
