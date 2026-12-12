"""Summary of the simulation check (cls_sim.py output): for each true class, how often each fitted class is allowed /
disfavoured / excluded / poor fit, per redshift mode, and the labels given.   usage: cls_sim_summary.py <sim.csv> [...]"""
import sys, pandas as pd, numpy as np
for f in sys.argv[1:]:
    t = pd.read_csv(f); n = t.groupby(["true_truth"]).k.nunique(); print("==", f, "| simulated objects per true class:", n.to_dict())
    for mode in ("host", "free"):
        g = t[t["mode"] == mode]; g = g.assign(verdict=g.verdict.replace({"allowed": "A", "disfavoured": "D", "excluded": "X", "poor fit": "P", "not tested": "-"}))
        tab = g.groupby(["true_truth", "cls"]).verdict.apply(lambda v: " ".join("%s%d" % (k, (v == k).sum()) for k in "ADXP-" if (v == k).sum())).unstack()
        print("mode %s: rows = true class, columns = fitted class (A allowed, D disfavoured, X excluded, P poor fit)" % mode); print(tab[[c for c in ("Ia", "II", "IIn", "SE", "SLSN") if c in tab.columns]].to_string())
        own = g[g.cls == g.true_truth]; print("   true class excluded: %d of %d;  true class not 'allowed': %d of %d" % ((own.verdict == "X").sum(), len(own), (own.verdict != "A").sum(), len(own)))
        cc = g[(g.true_truth != "Ia") & (g.cls == "Ia")]; ia = g[(g.true_truth == "Ia") & (g.cls != "Ia")]
        print("   core-collapse truths with Ia allowed: %d of %d;  Ia truths with a non-Ia class allowed: %d of %d objects" % ((cc.verdict == "A").sum(), len(cc), ia[ia.verdict == "A"].k.nunique(), ia.k.nunique()))
    lab = t.drop_duplicates(["true_truth", "k"]); print("labels:"); print(lab.groupby(["true_truth", "label"]).size().to_string())
    own = t[(t.cls == t.true_truth) & (t["mode"] == "free")]; print("free-z redshift of the true class: median |zfit - ztrue| = %.2f" % np.median(np.abs(own.zfit - own.true_z)))
