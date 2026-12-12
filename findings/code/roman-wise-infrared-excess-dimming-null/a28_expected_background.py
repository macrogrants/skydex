"""Channel A: how many stars are expected to survive every test without any circumstellar excess (inferred, not
measured star by star). Two routes:
 (1) noise: the negative tail gives the number of stars pushed past the W3 (W4) threshold by noise alone; such a star
     has no second source, so it survives the Roman rule at the rule's chance pass rate (1 - chance flag rate from the
     outer-annulus control, a19; the two ways of estimating the density give the range) and the WISE image flags at the
     pass rate of the S/N-matched non-excess control stars (a10b);
 (2) hidden chance alignment: the blend-injection control C2 counts selections caused by a catalogued AllWISE source
     within 3 arcsec of a random position; scaled by area to the Roman blind radius (0.5 arcsec for 1,029 of 1,124
     vetted stars; 0.75 and 1.0 arcsec listed for comparison). C2b/C2 = (6/3)^2 within the scatter, which supports the
     area scaling. A source inside the blind radius is invisible to the Roman rule and produces no centroid offset.
Output: expected_background.json"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "code/dyson"); from a_lib import OUT
cc = json.load(open(OUT + "/control_counts_main.json")); ch = pd.read_csv(OUT + "/rule_chance_rate.csv"); anyrow = ch[ch.criterion.str.startswith("any")].iloc[0]
C = pd.read_csv(OUT + "/wise_image_checks_offset_control.csv"); pass_img = float(((C.w3_off_w1 <= 2.0) & (C.w3_cirrus <= 0.3)).mean()); V = pd.read_csv(OUT + "/vetting_verdicts.csv")
neg3 = cc["negative_tail_MAIN"]["W3"]["neg"]; neg4 = cc["negative_tail_MAIN"]["W4"]["neg"]; p_lo = 1 - anyrow.chance_frac_global_density; p_hi = 1 - anyrow.chance_frac_per_star_density
c2 = np.array(cc["C2_MAIN"], float); c2b = np.array(cc["C2b_MAIN"], float)
o = dict(negative_tail_W3=neg3, negative_tail_W4=neg4, roman_rule_chance_pass_rate=[round(float(p_lo), 3), round(float(p_hi), 3)], observed_roman_clean_fraction=round(float((V.verdict == "ROMAN-CLEAN").sum() / (V.verdict != "UNDETERMINED").sum()), 3),
         wise_image_pass_rate_control=round(pass_img, 3), expected_noise_survivors_W3=[round(float(neg3 * p_lo * pass_img), 1), round(float(neg3 * p_hi * pass_img), 1)],
         C2_mean=round(float(c2.mean()), 1), C2_sd=round(float(c2.std(ddof=1)), 1), C2b_mean=round(float(c2b.mean()), 1), C2b_over_C2=round(float(c2b.mean() / c2.mean()), 2),
         expected_hidden_blends={"r<0.5": round(float(c2.mean() * (0.5 / 3) ** 2), 1), "r<0.75": round(float(c2.mean() * (0.75 / 3) ** 2), 1), "r<1.0": round(float(c2.mean() * (1.0 / 3) ** 2), 1)},
         survivors_of_written_rule=int(V.survivor.sum()), note="hidden blends are an upper bound on what stays unrefuted: extended hosts, AGN colours or a displaced AllWISE position expose some of them on the second look")
o["expected_unrefuted_total"] = [round(o["expected_noise_survivors_W3"][0], 1), round(o["expected_noise_survivors_W3"][1] + o["expected_hidden_blends"]["r<0.5"], 1)]
json.dump(o, open(OUT + "/expected_background.json", "w"), indent=1); print(json.dumps(o, indent=1))
