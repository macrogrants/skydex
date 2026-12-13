"""Extended chance controls for the GBM-transient cross-match (amendment A4a of work/grb/trackA_rules.txt, 2026-12-12).
Re-uses 14_gbm_xmatch.py (imported: it recomputes the real matches) and adds 35 RA rotations (10..350 deg) and 200
permutations of the trigger times among the bursts (maps kept).  Counts: pairs, distinct transients, distinct
(burst, field) pairs; per transient: real matching bursts against the control mean.
Outputs: work/grb/gbm_xmatch_controls.json, gbm_xmatch_per_transient.csv, gbm_xmatch_per_field.csv
Run    : sh code/grb/gate.sh .venv/bin/python code/grb/14b_xmatch_controls.py
"""
import os, sys, json, importlib.util
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("xm", os.path.join(os.path.dirname(os.path.abspath(__file__)), "14_gbm_xmatch.py")); xm = importlib.util.module_from_spec(spec); spec.loader.exec_module(xm)
np, pd, W, C, g = xm.np, xm.pd, xm.W, xm.C, xm.g
fid = dict(zip(C.id, C.field))


def run(shift=0.0, times=None):
    t = g.trigger_time.values if times is None else times; out = []
    for b, t0 in zip(g.itertuples(), t):
        ins = xm.inside(b, C.ra.values, C.dec.values, shift)
        for k in np.nonzero(ins)[0]:
            if any(lo <= t0 <= hi for lo, hi in xm.win[k]): out.append((b.trigger_name, C.id[k]))
    return out


def stats(m): return dict(pairs=len(m), transients=len(set(i for _, i in m)), burst_field=len(set((b, fid[i]) for b, i in m)))


real = run(); RS = stats(real); rng = np.random.default_rng(12122026); ctl = []; per = {i: [] for i in C.id}
for s in range(10, 360, 10): ctl.append(("rot%d" % s, run(shift=float(s))))
for k in range(200): ctl.append(("perm%d" % k, run(times=rng.permutation(g.trigger_time.values))))
out = dict(real=RS, n_controls=len(ctl))
for kind in ("rot", "perm"):
    cs = [stats(m) for n, m in ctl if n.startswith(kind)]
    for q in ("pairs", "transients", "burst_field"):
        v = np.array([c[q] for c in cs]); out["%s_%s" % (kind, q)] = dict(median=float(np.median(v)), p95=float(np.percentile(v, 95)), mean=float(v.mean()), frac_ge_real=float(np.mean(v >= RS[q])))
rc = pd.Series([i for _, i in real]).value_counts()
cm = {kind: pd.Series([i for n, m in ctl if n.startswith(kind) for _, i in m]).value_counts() / sum(n.startswith(kind) for n, _ in ctl) for kind in ("rot", "perm")}
P = pd.DataFrame(dict(id=C.id, field=C.field, verdict=C.verdict)); P["real_bursts"] = P.id.map(rc).fillna(0).astype(int)
for kind in ("rot", "perm"): P["ctl_mean_" + kind] = P.id.map(cm[kind]).fillna(0.0)
P = P.sort_values("real_bursts", ascending=False); P.to_csv(os.path.join(W, "gbm_xmatch_per_transient.csv"), index=False)
F = P.groupby("field").agg(n=("id", "size"), real_pairs=("real_bursts", "sum"), ctl_rot=("ctl_mean_rot", "sum"), ctl_perm=("ctl_mean_perm", "sum")).reset_index(); F.to_csv(os.path.join(W, "gbm_xmatch_per_field.csv"), index=False)
json.dump(out, open(os.path.join(W, "gbm_xmatch_controls.json"), "w"), indent=1); print(json.dumps(out, indent=1)); print(F.round(2).to_string(index=False)); print(P.head(15).round(2).to_string(index=False))
