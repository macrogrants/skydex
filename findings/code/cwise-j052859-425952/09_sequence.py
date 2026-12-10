# Empirical ultracool sequence from the UltracoolSheet v2.1.0 (Best et al.; Zenodo 10.5281/zenodo.15802304):
# median M_W2 in bins of J-W2 (M6-L9) and of W1-W2 (T dwarfs), from single objects with parallax S/N > 10.
# usage: 09_sequence.py <UltracoolSheet Main.csv> <out.json>
import csv, json, sys, math, statistics as st
def f(x):
    try:
        v = float(x); return v if math.isfinite(v) else None
    except Exception: return None
rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8", errors="replace")))
pts = []
for r in rows:
    plx, e = f(r["plx_formula"]), f(r["plxerr_formula"]); w1, w2 = f(r["W1"]), f(r["W2"]); spt = f(r["sptnum_formula"])
    j = f(r["J_2MASS"]) if f(r["J_2MASS"]) is not None else f(r["J_MKO"])
    if None in (plx, e, w2, spt, j) or plx <= 0 or plx / e < 10: continue
    if r["multiplesystem_unresolved_in_this_table"].strip().upper() in ("Y", "YES", "TRUE", "1"): continue
    if r.get("grav_opt", "").strip() in ("beta", "gamma", "delta") or r.get("grav_ir", "").strip() in ("VL-G", "INT-G"): continue
    pts.append((spt, j - w2, (w1 - w2) if w1 is not None else None, w2 + 5 * math.log10(plx / 100.0), j + 5 * math.log10(plx / 100.0)))
def binned(sel, xi, edges):
    out = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        v = sorted(p[3] for p in sel if p[xi] is not None and lo <= p[xi] < hi)
        s = sorted(p[0] for p in sel if p[xi] is not None and lo <= p[xi] < hi)
        if len(v) >= 6:
            q = lambda a, t: a[min(len(a) - 1, int(t * len(a)))]
            out.append(dict(lo=lo, hi=hi, n=len(v), M_W2_med=st.median(v), M_W2_p16=q(v, 0.16), M_W2_p84=q(v, 0.84), sptnum_med=st.median(s), sptnum_p16=q(s, 0.16), sptnum_p84=q(s, 0.84)))
    return out
ML = [p for p in pts if 6 <= p[0] < 20]; T = [p for p in pts if p[0] >= 20]
res = dict(source="UltracoolSheet v2.1.0", n_ML=len(ML), n_T=len(T),
           jw2_ML=binned(ML, 1, [0.9, 1.1, 1.25, 1.4, 1.55, 1.7, 1.9, 2.1, 2.3, 2.5, 2.8, 3.2]),
           w1w2_T=binned(T, 2, [0.4, 0.8, 1.2, 1.6, 2.0, 2.4, 2.8, 3.3, 4.0]),
           sptnum_note="sptnum: 6 = M6, 10 = L0, 20 = T0")
json.dump(res, open(sys.argv[2], "w"), indent=1)
for k in ("jw2_ML", "w1w2_T"):
    print(k)
    for b in res[k]: print("  %.2f-%.2f n=%3d  M_W2 %.2f (%.2f..%.2f)  spt %.1f (%.1f..%.1f)" % (b["lo"], b["hi"], b["n"], b["M_W2_med"], b["M_W2_p16"], b["M_W2_p84"], b["sptnum_med"], b["sptnum_p16"], b["sptnum_p84"]))
