"""Decision after pass 1 of the pixel photometry (drop filter and bluer filters only): which stage-A sources go on to pass 2 (all filters).
This is rule B3 applied first, plus a loose version of B2 that uses the catalogue flux of the reference filter:
  - the drop filter D must have a valid pixel measurement (otherwise 'D not covered in the pixels');
  - every measured filter blueward of D: S/N < sn_blue (r = 0.2 arcsec) and < sn_blue4 (r = 0.4 arcsec); if none is measured, D itself;
  - m(D) - m(ref) >= break_min - 0.3, with the D flux replaced by 2 sigma when below it and the reference flux from the catalogue.
Filter labels follow the stage-A relabelling (controls).
usage: 08a_pass1.py <pass-1 stack tag> <stage-A csv> <out csv> [column naming the filters measured in pass 1; default p1]   (out: the stage-A rows that pass, with column p2 = filters still to measure)"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, numpy as np, pandas as pd
RU = json.load(open("work/highz/RULES_stageB.json")); EE = json.load(open("work/highz/ee_fractions.json"))
ORDER = ["f062", "f087", "f106", "f129", "f158", "f184", "f213"]
PCOL = sys.argv[4] if len(sys.argv) > 4 else "p1"       # column of the stage-A list naming the filters already measured
S = pd.read_parquet("work/highz/phot/%s_stack.parquet" % sys.argv[1]); A = pd.read_csv(sys.argv[2], dtype={"prog": str})
for c in ("f4", "e4"):
    if c not in S: S[c] = np.nan
ph = {}
for t in S.itertuples(): ph.setdefault(t.cid, {})[t.filt] = (t.f2 / EE[t.filt][1], t.e2 / EE[t.filt][1], t.f4 / EE[t.filt][2], t.e4 / EE[t.filt][2])
keep = []; why = {}
for a in A.itertuples():
    rl = dict(x.split(">") for x in a.relabel.split(";")); inv = {lab: tr for tr, lab in rl.items()}; D = a.drop; tD = inv[D]
    p = ph.get(a.cid, {})
    if tD not in p: why["D not covered in the pixels"] = why.get("D not covered in the pixels", 0) + 1; continue
    blue = [inv[l] for l in ORDER[:ORDER.index(D)] if l in inv and inv[l] in p]; chk = blue if blue else [tD]
    bad = [f for f in chk if p[f][0] / p[f][1] >= RU["sn_blue"] or (np.isfinite(p[f][2]) and p[f][3] > 0 and p[f][2] / p[f][3] >= RU["sn_blue4"])]
    if bad: why["B3 (blue flux)"] = why.get("B3 (blue flux)", 0) + 1; continue
    tref = inv[a.ref]; fref = getattr(a, "f2_" + a.ref) / EE[tref][1]
    brk = -2.5 * np.log10(max(p[tD][0], 2 * p[tD][1]) / fref) if fref > 0 else -9
    if brk < RU["break_min"][D].get(a.ref, 9e9) - 0.3: why["B2 loose (break)"] = why.get("B2 loose (break)", 0) + 1; continue
    keep.append((a.Index, ",".join(t for t in rl if t not in str(getattr(a, PCOL)).split(","))))
O = A.loc[[k[0] for k in keep]].copy(); O["p2"] = [k[1] for k in keep]; O.to_csv(sys.argv[3], index=False)
print(sys.argv[1], ": stage A", len(A), "-> pass 2:", len(O), "| rejected:", why, "| by class:", O["drop"].value_counts().to_dict() if len(O) else {})
os.makedirs("work/highz/sel", exist_ok=True)
with open("work/highz/sel/pass1_log.txt", "a") as f: f.write("%s stageA=%d pass2=%d rejected=%s\n" % (sys.argv[1], len(A), len(O), json.dumps(why)))
