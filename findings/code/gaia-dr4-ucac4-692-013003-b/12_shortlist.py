"""Vetting subset and shortlist (THRESHOLDS.txt Amendments 4-5), counted identically for real and control pairs.
usage: python3 12_shortlist.py <shell A|B> <n_control>
 1. Q subset of pairs_<shell>.csv / control_<shell>.csv: companion T1 or parallax_over_error >= 10 -> Q_<shell>.csv, Qctrl_<shell>.csv
 2. runs 08b_post_bulk.py on both (DR3 re-check, DR4 pair tables, Gaia-only class) -> post_Q*.csv
 3. shortlist: DR3 re-check passed, not in gbms_multiples (pair) / nss_resolved_pair, primary G <= 17,
    companion parallax_over_error >= 10, <= 2 such companions per primary -> short_<shell>.csv
 4. writes funnel_<shell>.json (real count and control mean per realisation at each step)"""
import sys, json, subprocess, os
import pandas as pd
S, NC = sys.argv[1], int(sys.argv[2])
here = os.path.dirname(os.path.abspath(__file__))
P = pd.read_csv(f"pairs_{S}.csv"); C = pd.read_csv(f"control_{S}.csv")
def q(d):
    return d[(d["T1"] == True) | (d["parallax_c"] / d["parallax_error_c"] >= 10)] if "parallax_c" in d else d[(d["T1"] == True) | (d["plx_c"] / d["plxerr_c"] >= 10)]
for d, nm in ((P, f"Q_{S}.csv"), (C, f"Qctrl_{S}.csv")):
    q(d).to_csv(nm, index=False)
    if not os.path.exists("post_" + nm):
        subprocess.run([sys.executable, os.path.join(here, "08b_post_bulk.py"), nm, "post_" + nm], check=True)
def short(d):
    d = d[(d.dr3_veto == False) & (d.in_gbms_multiples == False) & (d.in_nss_resolved_pair == False)]
    d = d[(d.G_p <= 17) & (d.plx_c / d.plxerr_c >= 10)].copy()
    key = ["prim_id"] + (["realisation"] if "realisation" in d else [])
    d["ncomp"] = d.groupby(key)["comp_id"].transform("count")
    return d[d.ncomp <= 2]
R, Q = pd.read_csv(f"post_Q_{S}.csv"), pd.read_csv(f"post_Qctrl_{S}.csv")
sr, sc = short(R), short(Q)
sr.assign(snr=sr.plx_c / sr.plxerr_c).to_csv(f"short_{S}.csv", index=False)
ab = lambda d: d[(d.a_sep == True) & (d.b_plx == True) & (d.c_pm == True) & (d.d_fainter == True)]
cnt = lambda d, ctrl: round(len(d) / NC, 2) if ctrl else len(d)
steps = [("all four pair tests", ab(P), ab(C)), ("companion T1 (ruwe<1.4, vis>=10, reliable)", ab(P)[ab(P).T1 == True], ab(C)[ab(C).T1 == True]),
         ("Q subset", R, Q), ("Q + DR3 re-check passed", R[R.dr3_veto == False], Q[Q.dr3_veto == False]),
         ("+ not in DR4 pair tables", R[(R.dr3_veto == False) & (R.in_gbms_multiples == False) & (R.in_nss_resolved_pair == False)],
          Q[(Q.dr3_veto == False) & (Q.in_gbms_multiples == False) & (Q.in_nss_resolved_pair == False)]),
         ("shortlist (Amendment 5)", sr, sc)]
out = {"shell": S, "n_control_realisations": NC, "funnel": [dict(step=s, real=cnt(r, 0), control_mean=cnt(c, 1)) for s, r, c in steps]}
json.dump(out, open(f"funnel_{S}.json", "w"), indent=1); print(json.dumps(out, indent=1))
