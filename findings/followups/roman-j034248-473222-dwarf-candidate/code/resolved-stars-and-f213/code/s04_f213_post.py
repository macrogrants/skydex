"""Addendum to s03_f213.py: robust statistics of the F2 injections and the empirical error of the F213-F184 difference.
The same comparison apertures are measured in both filters, so sources inside them largely cancel in d = F213 - R x F184;
the robust scatter of d over the comparison apertures is the error of the object's d.  R = 0.93 (the catalogued
low-surface-brightness galaxy DES 15208 in the same field, similar F158/F184) and R = 1.15 (median of the extended objects).
usage: s04_f213_post.py    output: appended to work/dwarfgal/sbf/f213_tests.txt"""
import pandas as pd, numpy as np
O = "work/dwarfgal/sbf"; I = pd.read_csv(O + "/f213_injections.csv"); mad = lambda v: 1.4826 * np.median(np.abs(v - np.median(v))); L = ["", "F2 addendum (robust statistics; the plain rms above is dominated by a few apertures on bright sources)"]
txt = open(O + "/f213_tests.txt").read(); obj = {}
for l in txt.split("\n"):
    p = l.split()
    if len(p) == 7 and p[0] in ("e1", "e2") and p[1] in ("f184", "f213"): obj[p[0], p[1]] = float(p[2])
for e, k in I.groupby("epoch"):
    L.append("    %s: comparison apertures (%d): F213 median %+.2f, robust rms %.2f uJy; F184 median %+.2f, robust rms %.2f; injected models recovered at median %.2f of %.2f injected" % (e, len(k), k.f213_blank.median(), mad(k.f213_blank), k.f184_blank.median(), mad(k.f184_blank), k.f213_inj.median(), k.f_in_2re.iloc[0]))
    for R in (0.93, 1.15):
        d = k.f213_blank - R * k.f184_blank; do = obj[e, "f213"] - R * obj[e, "f184"]; L.append("        d = F213 - %.2f x F184: comparison apertures median %+.2f, robust rms %.2f; object %+.2f -> %.1f sigma low; fraction of comparison apertures as low: %.2f" % (R, d.median(), mad(d), do, -(do - d.median()) / mad(d), float((d - d.median() <= do - d.median()).mean())))
if "F2 addendum" not in txt: open(O + "/f213_tests.txt", "a").write("\n".join(L) + "\n")
print("\n".join(L))
