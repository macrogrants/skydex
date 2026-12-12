"""Open the key after grading: tables of visual grades by kind (real / known / injection / blue control / red-null control).
usage: 10_unblind.py <prog>
Reads work/lens/view/<prog>/key.csv, grades_pass1.csv (vid,grade,reason) and, if present, grades_pass2.csv (final grades of
objects re-viewed enlarged). Writes graded.csv and unblind.txt."""
import os, sys
import numpy as np, pandas as pd
prog = sys.argv[1]
D = "work/lens/view/%s/" % prog
key = pd.read_csv(D + "key.csv")
g1 = pd.read_csv(D + "grades_pass1.csv", quotechar='"')
g1.columns = ["vid", "grade1", "reason1"]
d = key.merge(g1, on="vid", how="left")
d["final"] = d.grade1
if os.path.exists(D + "grades_pass2.csv"):
    g2 = pd.read_csv(D + "grades_pass2.csv", quotechar='"'); g2.columns = ["vid", "grade2", "reason2"]
    d = d.merge(g2, on="vid", how="left")
    d["final"] = d.grade2.fillna(d.grade1)
d.to_csv(D + "graded.csv", index=False)
L = ["program %s: %d panels graded (%d without a grade)" % (prog, d.final.notna().sum(), d.final.isna().sum())]
L.append("first-pass grades by kind:\n" + pd.crosstab(d.kind, d.grade1.fillna("-")).to_string())
L.append("final grades by kind:\n" + pd.crosstab(d.kind, d.final.fillna("-")).to_string())
inj = d[d.kind == "inj"].copy()
if len(inj):
    inj["ab"] = inj.final.isin(["A", "B"]); inj["abc"] = inj.final.isin(["A", "B", "C"])
    L.append("injections (all passed the machine stage): eye A/B %d of %d, A/B/C %d of %d" % (inj.ab.sum(), len(inj), inj.abc.sum(), len(inj)))
    L.append(inj.groupby(pd.cut(inj.mag, [21.5, 22.5, 23.5, 24.5, 25.5]), observed=True)[["ab", "abc"]].agg(["sum", "count"]).to_string())
    L.append(inj.groupby(pd.cut(inj.beta / inj.thE, [0, 0.3, 0.6, 1.0]), observed=True)[["ab", "abc"]].agg(["sum", "count"]).to_string())
open(D + "unblind.txt", "w").write("\n".join(L) + "\n")
print("\n".join(L))
print(d[d.final.isin(["A", "B", "C"])][["vid", "kind", "cell", "idx", "ra", "dec", "mgrade", "grade1", "final"]].to_string())
