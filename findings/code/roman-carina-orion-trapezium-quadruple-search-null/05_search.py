"""Track 2, step 2: blind search for Trapezium-type quartets among Gaia DR3 sources inside the release image,
with the cut flow of work/trapezium/RULES.md.

Inputs : work/trapezium/gaia_all.parquet, deliverables/roman_release_wcs.json, work/trapezium/coverage_mask.npz
Outputs: work/trapezium/search_real_cutflow.json, work/trapezium/search_real_K1.parquet (every quartet that passes the
         geometric and kinematic cuts, with isolation / false-alarm measurements and pass flags)
Run    : nice -n 19 ionice -c3 .venv/bin/python code/trapezium/05_search.py [carina|orion]   (orion outputs carry the suffix _orion)
"""
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fields import *

FIELD = sys.argv[1] if len(sys.argv) > 1 else "carina"
t0 = time.time()
cat, cfg = load_field(FIELD); TAG = cfg["tag"]
print("S0 %d  S1 %d  S2 %d (relaxed %d)  S2 in image bounds %d" % (cat.n, cat.s1.sum(), cat.s2.sum(), cat.relaxed.sum(), (cat.s2 & cat.inb).sum()))
cf, T = search(cat, return_table=True)
cf["n_S0"] = int(cat.n); cf["n_S1"] = int(cat.s1.sum()); cf["n_S2"] = int(cat.s2.sum()); cf["n_S2_in_image"] = int((cat.s2 & cat.inb).sum())
json.dump(cf, open(os.path.join(W, "search_real_cutflow%s.json" % TAG), "w"), indent=1)
T.to_parquet(os.path.join(W, "search_real_K1%s.parquet" % TAG))
print(json.dumps(cf, indent=1)); print("%.0f s" % (time.time() - t0))
