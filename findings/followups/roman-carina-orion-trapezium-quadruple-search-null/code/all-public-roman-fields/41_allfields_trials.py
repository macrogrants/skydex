"""All-fields extension, amendment 6a: trials over everything searched.

Modes
  orion [part k n]   run the Orion (field 15) standard-mode controls C2 and C3 again, seeds 1 to 200, recording the chance
                     probability of every control survivor (the first Orion control records were written before that
                     was recorded).  The survivor counts must reproduce the recorded ones; `sum` checks this.
  sum                (i) real survivors against the control totals, per mode and control: the whole-survey fraction over
                     the seeds common to all fields, and the per-field rates with all their seeds, fields independent;
                     (ii) for each real survivor with chance probability P, the same counting only control survivors
                     with a chance probability of at most P.

Inputs : work/trapezium/allfields/results/{real_*.json, ctl_*.jsonl, ctlstd_15_*.jsonl}; deliverables/allfields/survivors.csv
Outputs: results/ctlstd_15_<i>_<j>.jsonl; deliverables/allfields/trials.json, trials_by_field.csv
Run    : nice -n 19 ionice -c3 .venv/bin/python code/trapezium/41_allfields_trials.py orion ; ... sum
"""
import os, sys, json, glob, time
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from allfields import *
RD = os.path.join(AF, "results"); DEL = os.path.join(W, "deliverables", "allfields")
a = sys.argv[1:]; mode = a.pop(0)
plan = pd.read_csv(os.path.join(AF, "fields_plan.csv")); plan = plan[plan.run == 1].set_index("field")
TL = pd.read_csv(os.path.join(AF, "tiles.csv")); TL = TL[TL.field.isin(plan.index)]

if mode == "orion":
    part = (int(a[1]), int(a[2])) if a and a[0] == "part" else (0, 1)
    T = TL[TL.field == 15].sort_values(["i", "j"]).iloc[part[0]::part[1]]
    for u in T.itertuples():
        out = os.path.join(RD, "ctlstd_15_%d_%d.jsonl" % (u.i, u.j)); done = set()
        if os.path.exists(out):
            for line in open(out):
                try: r = json.loads(line); done.add((r["control"], r["seed"]))
                except ValueError: pass
        jobs = [(c, s) for s in range(1, 201) for c in ("C2", "C3") if (c, s) not in done]
        if not jobs: continue
        t0 = time.time(); mask = TileMask(u.i, u.j, path=os.path.join(AF, "masks", "mask_15_%d_%d.npz" % (u.i, u.j)), pad=PAD_WIDE); cat = load_tile_cat(u.i, u.j, mask, field=15)
        with open(out, "a") as fo:
            for c, s in jobs:
                cc = control(cat, c, s); r = dict(field=15, i=int(u.i), j=int(u.j), control=c, seed=s)
                r["std"], Tc = run(cc, mask, "std")
                r["std_survivors"] = [[float(x.P3), float(x.d6), float(x.dpc), int(x.N_ann)] for x in Tc[Tc.pass_F1].itertuples()] if len(Tc) else []
                fo.write(json.dumps(r) + "\n"); fo.flush()
        print("orion std controls", u.i, u.j, len(jobs), "runs %.0fs" % (time.time() - t0), flush=True)

elif mode == "sum":
    from scipy.stats import poisson
    recs = {}
    for p in sorted(glob.glob(os.path.join(RD, "ctl_*.jsonl"))):
        for line in open(p):
            try: r = json.loads(line)
            except ValueError: continue
            recs.setdefault((r["field"], r["i"], r["j"], r["control"], r["seed"]), r)
    extra = {}
    for p in sorted(glob.glob(os.path.join(RD, "ctlstd_15_*.jsonl"))):
        for line in open(p):
            try: r = json.loads(line)
            except ValueError: continue
            extra[(r["field"], r["i"], r["j"], r["control"], r["seed"])] = r
    # check: the re-run Orion counts reproduce the recorded ones; then use the re-run records for the survivor lists
    n_cmp = 0; n_diff = 0
    for k, r in extra.items():
        if k in recs and "std" in recs[k]:
            n_cmp += 1; n_diff += int(recs[k]["std"]["FINAL"] != r["std"]["FINAL"] or recs[k]["std"]["K1_chi2"] != r["std"]["K1_chi2"])
            recs[k]["std_survivors"] = r["std_survivors"]; recs[k]["std_survivors_recorded"] = True
    real = {}
    for p in glob.glob(os.path.join(RD, "real_*.json")):
        r = json.load(open(p))
        for m in ("std", "wide"):
            if isinstance(r.get(m), dict): real[(r["field"], m)] = real.get((r["field"], m), 0) + r[m]["FINAL"]
    S = pd.read_csv(os.path.join(DEL, "survivors.csv")).drop_duplicates(["name", "mode"])
    ntile = TL.groupby("field").size().to_dict(); rows = []; out = dict(orion_rerun_records_compared=n_cmp, orion_rerun_records_differing=n_diff)
    for m, ctls in (("std", ("C2", "C3")), ("wide", ("C2", "C3W"))):
        for c in ctls:
            per = {}                                            # field -> seed -> [count, list of P, number of tiles, survivors recorded]
            for (f, i, j, cc, s), r in recs.items():
                if cc != c or m not in r: continue
                d = per.setdefault(f, {}).setdefault(s, [0, [], 0, True]); d[0] += r[m]["FINAL"]; d[2] += 1
                if r[m]["FINAL"] > 0:
                    if (m + "_survivors") in r: d[1] += [x[0] for x in r[m + "_survivors"]]
                    else: d[3] = False
            fields = sorted(per); tot_real = sum(real.get((f, m), 0) for f in fields); mu = 0.0; lognone = 0.0; common = None; npool = 0; nsv = 0
            surv = S[S["mode"] == m]; thr = {n_: float(P_) for n_, P_ in zip(surv.name, surv.P_false)}
            mu_t = dict.fromkeys(thr, 0.0); ln_t = dict.fromkeys(thr, 0.0); unrec = dict.fromkeys(thr, 0)
            for f in fields:
                seeds = {s: d for s, d in per[f].items() if d[2] == ntile[f]}          # seeds complete over the field's tiles
                if not seeds: continue
                n = len(seeds); cnt = np.array([d[0] for d in seeds.values()]); rf = float((cnt > 0).mean()); mu += cnt.mean(); lognone += np.log(max(1e-300, 1 - rf)); npool += n; nsv += int(cnt.sum())
                common = set(seeds) if common is None else common & set(seeds)
                row = dict(mode=m, control=c, field=f, seeds=n, real_survivors=real.get((f, m), 0), control_survivors_mean=float(cnt.mean()), frac_seeds_with_survivor=rf)
                for n_, P_ in thr.items():
                    hit = np.array([any(x <= P_ for x in d[1]) for d in seeds.values()]); nu = sum(1 for d in seeds.values() if not d[3])
                    mu_t[n_] += float(np.mean([sum(x <= P_ for x in d[1]) for d in seeds.values()])); ln_t[n_] += np.log(max(1e-300, 1 - hit.mean())); unrec[n_] += nu
                    row["frac_seeds_with_survivor_P<=%s" % n_] = float(hit.mean())
                rows.append(row)
            common = sorted(common or [])
            tot_seed = np.array([sum(per[f][s][0] for f in fields if s in per[f]) for s in common])
            o = dict(fields=len(fields), real_survivors=int(tot_real), expected_false_survivors=float(mu), P_at_least_one_fields_independent=float(1 - np.exp(lognone)),
                     poisson_P_at_least_real=float(poisson.sf(tot_real - 1, mu)) if tot_real > 0 else 1.0,
                     common_seeds=len(common), whole_survey_frac_at_least_one=float((tot_seed > 0).mean()) if len(common) else None,
                     whole_survey_frac_at_least_real=float((tot_seed >= tot_real).mean()) if len(common) else None,
                     control_survivors_pooled=nsv, field_realisations_pooled=npool, per_survivor={})
            for n_, P_ in thr.items():
                ws = [any(x <= P_ for f in fields if s in per[f] for x in per[f][s][1]) for s in common]
                o["per_survivor"][n_] = dict(P_false=P_, expected_control_survivors_as_good=float(mu_t[n_]), P_at_least_one_as_good_fields_independent=float(1 - np.exp(ln_t[n_])),
                                             whole_survey_frac_as_good=float(np.mean(ws)) if common else None, realisations_with_survivors_but_no_recorded_P=int(unrec[n_]))
            out["%s_%s" % (m, c)] = o
    pd.DataFrame(rows).to_csv(os.path.join(DEL, "trials_by_field.csv"), index=False, float_format="%.5g")
    json.dump(out, open(os.path.join(DEL, "trials.json"), "w"), indent=1); print(json.dumps(out, indent=1))
