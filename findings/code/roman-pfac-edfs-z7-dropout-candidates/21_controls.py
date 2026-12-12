"""Control lists through the same chain as the real list: counts at each step.
  reversed  : filter labels in reverse wavelength order (a 'dropout' is then a source missing in the reddest filters).  First a random sample,
              then the remainder (label reversedB): together the whole reversed list.
  scrambled : filter labels permuted at random per source (random sample only).  Permutations that keep the true blue filters blue reproduce
              the real selection, so real dropouts reappear in this control; they are counted separately (column n_at_real_candidate).
'all red' = S/N >= 5 in every measured filter labelled redward of the drop filter, at least 3 of them: the property shared by the 10 candidates.
usage: 21_controls.py -> work/highz/sel/controls_summary.csv, controls_allred.csv"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd
D = "work/highz/sel/"; P = "work/highz/presel/"; ORDER = ["f062", "f087", "f106", "f129", "f158", "f184"]
F = pd.read_csv(D + "final_input.csv"); key = set(F.cid.str[1:]); C = pd.read_csv(D + "candidates_final.csv"); ckey = set(C.cid.str[1:])
SETS = [("1084", "real", "real_1084", P + "1084_real_q_f087.csv", P + "1084_real_q_f087.csv", P + "1084_real_pass2.csv"),
        ("1084", "reversed (sample)", "reversed_1084", P + "1084_reversed_q.csv", P + "1084_reversed_q_f087_sample.csv", P + "1084_reversed_pass2.csv"),
        ("1084", "reversed (remainder)", "reversedB_1084", P + "1084_reversed_q.csv", P + "1084_reversedB_q_f087_sample.csv", P + "1084_reversedB_pass2.csv"),
        ("1084", "scrambled (sample)", "scrambled_1084", P + "1084_scrambled_q.csv", P + "1084_scrambled_q_f087_sample.csv", P + "1084_scrambled_pass2.csv"),
        ("1062", "real (after the Euclid VIS veto)", "real_1062", P + "1062_real_q.csv", P + "1062_real_q_euclid.csv", P + "1062_real_pass2.csv"),
        ("1062", "reversed (sample)", "reversed_1062", P + "1062_reversed_q.csv", P + "1062_reversed_q_sample.csv", P + "1062_reversed_pass2.csv"),
        ("1062", "reversed (remainder)", "reversedB_1062", P + "1062_reversed_q.csv", P + "1062_reversedB_q_sample.csv", P + "1062_reversedB_pass2.csv"),
        ("1062", "scrambled (sample)", "scrambled_1062", P + "1062_scrambled_q.csv", P + "1062_scrambled_q_sample.csv", P + "1062_scrambled_pass2.csv")]
rows = []; allred = []
for prog, name, lab, full, samp, p2 in SETS:
    if not os.path.exists(D + lab + "_all.csv"): rows.append(dict(field=prog, list=name, note="not run")); continue
    nf = pd.read_csv(full, usecols=["cid", "drop"]); nf = int((nf["drop"] == "f087").sum()) if prog == "1084" else len(nf)
    ns = len(pd.read_csv(samp, usecols=["cid"])); n2 = len(pd.read_csv(p2, usecols=["cid"])); T = pd.read_csv(D + lab + "_all.csv", dtype={"prog": str}); Pp = T[T.status == "pass"].copy()
    red = lambda r: [f for f in ORDER if "sn_" + f in T and ORDER.index(f) > ORDER.index(r["drop"]) and np.isfinite(r["sn_" + f])]
    Pp["n_red"] = [len(red(r)) for _, r in Pp.iterrows()]; Pp["all_red"] = (Pp.n_det5 == Pp.n_red) & (Pp.n_red >= 3) if len(Pp) else False
    Pp["at_vetted_real"] = Pp.cid.str[1:].isin(key); Pp["set"] = lab; a = Pp[Pp.all_red] if len(Pp) else Pp
    rows.append(dict(field=prog, list=name, n_list=nf, n_measured_pass1=ns, n_pass2=n2, n_B1_B3=int((T.status != "fail").sum()), n_B1_B5=len(Pp), n_all_red=len(a),
                     n_all_red_at_real_candidate=int(a.cid.str[1:].isin(ckey).sum()) if len(a) else 0))
    if len(a): allred.append(a)
R = pd.DataFrame(rows); R.to_csv(D + "controls_summary.csv", index=False); pd.set_option("display.width", 250); print(R.to_string(index=False))
A = pd.concat(allred, ignore_index=True); A = A[~A.set.str.startswith("real")]
A[["set", "cid", "prog", "cell", "x", "y", "ra", "dec", "drop", "ref", "mag_ref", "sn_ref", "brk", "n_red", "c129_158", "c158_184", "at_vetted_real", "status"]].to_csv(D + "controls_allred.csv", index=False)
print(A[["set", "cid", "drop", "mag_ref", "sn_ref", "brk", "n_red", "at_vetted_real"]].to_string(index=False))
# reversed-control passes with every red-labelled filter detected: verdicts from the cutouts (work/highz/sel/controls_reversed_verdicts.csv,
# written by hand after looking at work/highz/stamps/<cid>.png) and cross-match with the dwarf lists
Rv = A[A.set.str.startswith("reversed")].copy(); vd = pd.read_csv(D + "controls_reversed_verdicts.csv").set_index("cid").visual
Rv["visual"] = [vd.get(c, "not inspected") for c in Rv.cid]
def near(T, rc, dc, nc, a, b):
    s_ = 3600 * np.hypot((T[rc] - a) * np.cos(np.radians(b)), T[dc] - b); i = s_.idxmin(); return "%s at %.2f arcsec" % (T.loc[i, nc], s_[i]) if s_[i] < 2 else "none within 2 arcsec"
if os.path.exists("work/skydex_index/positions.csv"):
    Px = pd.read_csv("work/skydex_index/positions.csv"); Rv["skydex_index"] = [near(Px, "ra_deg", "dec_deg", "finding_id", a, b) for a, b in zip(Rv.ra, Rv.dec)]
if os.path.exists("work/ucd/final/positions_b1.csv"):
    Ux = pd.read_csv("work/ucd/final/positions_b1.csv"); Rv["ultracool_agent_list"] = [near(Ux, "ra", "dec", "name", a, b) for a, b in zip(Rv.ra, Rv.dec)]
Rv.to_csv(D + "controls_reversed_inspected.csv", index=False); print(Rv.visual.value_counts().to_dict())
