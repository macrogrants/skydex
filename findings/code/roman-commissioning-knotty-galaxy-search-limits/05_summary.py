"""Merge targets+pixstats+visual classifications; fractions vs mag/colour, controls,
injection response, clear list. Inputs: classifications_raw.csv (code,class,comment from
blind inspection) + inj_classifications_raw.csv (injcode,injclass,injcomment optional).
usage: 05_summary.py"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd

def wilson(k, n):
    if n == 0: return (0.0, 1.0)
    p = k / n; z = 1.96; den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return max(0, c - h), min(1, c + h)

T = pd.read_csv("work/muse_knotclusters/targets.csv")
P = pd.read_csv("work/muse_knotclusters/pixstats.csv")
C = pd.read_csv("work/muse_knotclusters/classifications_raw.csv")
M = T.merge(P, on="code", how="left", suffixes=("", "_pix")).merge(C, on="code", how="left")
assert M["class"].notna().all(), ("unclassified:\n" + str(M[M["class"].isna()].code.tolist()))
M.to_csv("work/muse_knotclusters/classifications.csv", index=False)
lines = []
def frac(g, classes=("clumpy",)):
    k = int(g["class"].isin(classes).sum()); n = len(g)
    lo, hi = wilson(k, n)
    return k, n, (100 * k / n if n else float("nan")), 100 * lo, 100 * hi
for kind in ("top", "control"):
    g = M[M.kind == kind]
    k, n, pc, lo, hi = frac(g)
    k2, _, pc2, _, _ = frac(g, ("clumpy", "ambiguous_knot"))
    lines.append("%s n=%d clumpy %d/%d = %.1f%% (Wilson95 %.1f-%.1f%%); clumpy+ambig %d = %.1f%%; classes %s" %
                 (kind, n, k, n, pc, lo, hi, k2, pc2, g["class"].value_counts().to_dict()))
for prog in ("1049", "1062", "1084"):
    for kind in ("top", "control"):
        g = M[(M.prog.astype(str) == prog) & (M.kind == kind)]
        if len(g):
            lines.append("prog %s %s n=%d %s A_med=%.3f S_med=%.3f nvis158_med=%s C_blue_med=%.2f" %
                         (prog, kind, len(g), g["class"].value_counts().to_dict(),
                          g.A.median(), g.S.median(), g.nvis158.median(), g.C_blue.median()))
# mag bins (inspected, by kind)
bins = [(19.0, 20.5), (20.5, 22.0), (22.0, 23.01)]
for kind in ("top", "control", "all"):
    g0 = M if kind == "all" else M[M.kind == kind]
    for lo_b, hi_b in bins:
        g = g0[(g0.m158 >= lo_b) & (g0.m158 < hi_b)]
        if len(g):
            k, n, pc, lo, hi = frac(g)
            lines.append("MAG %s %.1f-%.1f clumpy %d/%d=%.1f%% (%.1f-%.1f%%)" % (kind, lo_b, hi_b, k, n, pc, lo, hi))
# colour bins: tertiles of finite C_blue among inspected (all), applied per kind
fin = M[np.isfinite(M.C_blue.values)]
if len(fin) >= 9:
    qs = np.nanquantile(fin.C_blue.values, [1/3, 2/3])
    edges = [(-np.inf, qs[0]), (qs[0], qs[1]), (qs[1], np.inf)]
    lines.append("COLOUR tertile edges C_blue: %.3f %.3f (finite n=%d; C_blue filt mix: %s)" %
                 (qs[0], qs[1], len(fin), fin.C_blue_filt.value_counts().to_dict()))
    for kind in ("top", "control", "all"):
        g0 = M if kind == "all" else M[M.kind == kind]
        for i, (lo_b, hi_b) in enumerate(edges):
            g = g0[(g0.C_blue.values > lo_b) & (g0.C_blue.values <= hi_b)] if i else g0[(g0.C_blue.values <= hi_b)]
            if len(g):
                k, n, pc, lo, hi = frac(g)
                lines.append("COLOUR %s tertile%d clumpy %d/%d=%.1f%% (%.1f-%.1f%%) Cmed=%.2f" % (kind, i+1, k, n, pc, lo, hi, g.C_blue.median()))
    lines.append("C_mid finite n=%d median=%.2f" % (M.C_mid.notna().sum(), M.C_mid.median()))
# injection statistic response (controls only)
ctl = M[M.kind == "control"]
if len(ctl):
    a90 = ctl.A.quantile(0.9); s90 = ctl.S.quantile(0.9)
    lines.append("INJSTAT control A90=%.3f S90=%.3f; A_inject crossing: %d/%d; S_inject crossing: %d/%d" %
                 (a90, s90, int((ctl.A_inject > a90).sum()), len(ctl), int((ctl.S_inject > s90).sum()), len(ctl)))
    lines.append("mirror max |A-Amirror| = %.3g" % float(ctl.A_mirror_err.max()) if ctl.A_mirror_err.notna().any() else "mirror NA")
# visual injection recovery
try:
    I = pd.read_csv("work/muse_knotclusters/injkey.csv").merge(
        pd.read_csv("work/muse_knotclusters/inj_classifications_raw.csv"), on="injcode", how="left")
    lines.append("INJVIS blind knot-injected controls classified: %s (of %d)" %
                 (I.injclass.value_counts(dropna=False).to_dict(), len(I)))
    I.to_csv("work/muse_knotclusters/inj_classifications.csv", index=False)
except Exception as e:
    lines.append("INJVIS not classified: %s" % e)
clear = M[M["class"] == "clumpy"].copy()
clear.to_csv("work/muse_knotclusters/clear.csv", index=False)
lines.append("CLEAR clumpy n=%d" % len(clear))
if len(clear):
    lines.append(clear[["code", "prog", "kind", "rank", "ra", "dec", "m158", "C_blue", "C_mid", "semimajor", "fill", "growth04", "nvis158", "nvis106", "A", "S", "comment"]].to_string(index=False))
open("work/muse_knotclusters/summary.txt", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
