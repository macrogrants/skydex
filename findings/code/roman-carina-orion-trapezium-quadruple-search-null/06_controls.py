"""Track 2 controls: run the identical search on control catalogues (RULES.md section 6).

  C1  astrometric records shuffled among 5/6-parameter stars in 0.25-mag bins of G, whole field
  C2  the same within 5' x 5' cells and 0.5-mag bins
  C3  positions scrambled by 20"-60" (astrometry stays with the star)

Inputs : as 05_search.py
Outputs: work/trapezium/controls_<C>.json  (list of cut-flow dicts, one per seed)
Run    : nice -n 19 ionice -c3 .venv/bin/python code/trapezium/06_controls.py C1 1 20 [carina|orion]    (control, first seed, last seed, field)
"""
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fields import *

which = sys.argv[1]; s0 = int(sys.argv[2]); s1 = int(sys.argv[3])
FIELD = sys.argv[4] if len(sys.argv) > 4 else "carina"
cat, cfg = load_field(FIELD)
out = os.path.join(W, "controls_%s%s.json" % (which, cfg["tag"]))
res = json.load(open(out)) if os.path.exists(out) else []
done = {r["seed"] for r in res}
for seed in range(s0, s1 + 1):
    if seed in done: continue
    t0 = time.time()
    rng = np.random.default_rng(1000 * {"C1": 1, "C2": 2, "C3": 3}[which] + seed)
    if which == "C1": c = control_shuffle(cat, rng, mag_bin=0.25)
    elif which == "C2": c = control_shuffle(cat, rng, mag_bin=0.5, cell_arcsec=300.0)
    else: c = control_scramble(cat, rng)
    cf, T = search(c, return_table=True)
    cf["seed"] = seed; cf["control"] = which; cf["n_S2_in_image"] = int((c.s2 & c.inb).sum())
    # keep the final survivors' basic properties for later comparison with the real ones
    if len(T):
        fin = T[T.pass_F1 | T.pass_F1b]
        cf["final_rows"] = fin[["d1", "d6", "ratio", "tier", "chi2", "pbar", "carina", "Gfaint", "Gbright", "N_ann", "N_ann_b", "P3", "P3_b", "pass_F1", "pass_F1b", "nrelaxed"]].to_dict("records")
    res.append(cf)
    json.dump(res, open(out, "w"), indent=0, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print(which, seed, {k: cf[k] for k in ("G0_cliques_in_image", "G2_any_tier", "K1R_relaxed_ok", "I1_isolated", "FINAL", "FINALb")}, "%.0fs" % (time.time() - t0), flush=True)
