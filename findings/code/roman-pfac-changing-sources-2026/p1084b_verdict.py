"""Verdict per object under TESTS_2026-12-12.txt (with amendments AM1 and AM2, each marked) from tests.csv, ring.csv and persistence.csv.
 transient candidate        R1, R2, R3, R5 pass and either nothing at the reference dates or >= 3 flat reference dates (chi2 probability
                            > 1 per cent, in F158 or F184) followed by >= 2 change dates (>= 3 sigma, all filters counted)
 variable-source candidate  R1, R2, R3, R5 pass but the reference level is not established (fewer than 3 reference dates, or not flat)
 fails                      otherwise, with the failing test
usage: p1084b_verdict.py -> work/transients2/p1084_b/verdicts.csv, verdicts.txt"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p1084b_lib as B
T = pd.read_csv(B.OUT + "tests.csv").set_index("id"); R = pd.read_csv(B.OUT + "ring.csv"); PS = pd.read_csv(B.OUT + "persistence_summary.csv").set_index("id"); rows = []
for cid in B.IDS:
    t = T.loc[cid]; r = R[(R.id == cid) & (R.filt == "f158")]; d = dict(id=cid)
    d["R1"] = t.R1; r1 = str(t.R1).startswith("pass")
    ring_ok = bool(len(r) and r.AM2c.iloc[0]); d["ring_f158"] = "own change %+.0f nJy, ring mean %+.1f, rms %.1f (%d points)" % (r.own_change.iloc[0], r.ring_mean.iloc[0], r.ring_rms.iloc[0], r.n_ring.iloc[0]) if len(r) else "not measured"
    ra = R[R.id == cid]; d["ring_all_filters"] = "; ".join("%s %s (own %+.0f, ring rms %.0f, largest ring point %.1f sigma)" % (q.filt.upper(), "pass" if q.AM2c else "not passed", q.own_change, q.ring_rms, q.ring_max_abs_sigma) for q in ra.itertuples())
    spikes = str(t.spike_dates)
    if str(t.R2).startswith("pass"): d["R2"] = t.R2; r2 = True
    elif t.R2_AM1 == "pass": d["R2"] = "pass through AM1 only (one filter changes inside a roll block; changed level at >= 2 roll angles; second filter above reference)"; r2 = True
    elif t.changed_level_roll_angles_all_filters >= 2 and spikes == "none" and ring_ok: d["R2"] = "pass through AM2 only (changed level at %d roll angles; no spike predicted; ring test passed)" % t.changed_level_roll_angles_all_filters; r2 = True
    else:
        why = [] if t.changed_level_roll_angles_all_filters >= 2 else ["changed level at one roll angle only"]
        if spikes != "none": why.append("predicted spike on %s" % spikes)
        if not ring_ok: why.append("ring test not passed")
        d["R2"] = "%s; AM2 not met: %s" % (t.R2, "; ".join(why)); r2 = False
    ps = PS.loc[cid]; half = ps.n_star_within_5px >= 0.5 * max(ps.n_change_exposures, 1); inlist = ps.n_in_sibling_latent_list > 0
    d["R3"] = "%d change-date exposures, %d preceding exposures checked (%d not checked): star within 5 px of the source's pixel in %d; rows in the latent list %d; 0.4/0.2 arcsec ratio of the varying light: %s%s" % (
        ps.n_change_exposures, ps.n_preceding_checked, ps.n_not_checked, ps.n_star_within_5px, ps.n_in_sibling_latent_list, ps.aperture_ratio_04_02 if isinstance(ps.aperture_ratio_04_02, str) else "not measured",
        "; brightest-pixel share %s" % ps.brightest_pixel_share if isinstance(ps.brightest_pixel_share, str) else "")
    broad = ps.n_filters_broad >= 2 and t.changed_level_dates_all_filters <= 1
    r3 = not (half or inlist or broad); d["R3"] = ("pass: " if r3 else "FAIL (latent image%s): " % ("; in the latent list" if inlist else "")) + d["R3"]
    d["R4"] = t.R4; d["R5"] = "%s (%s)" % (t.R5, t.R5_other_filters_sigma); r5 = t.R5 == "pass"
    nothing = cid in ("P1084_T71", "P1084_T73")
    flat = any((t.get("ref_n_" + f, 0) >= 3) and (t.get("ref_p_" + f, 0) > 0.01) for f in ("f158", "f184")); d["reference"] = "nothing at the reference dates" if nothing else t.reference_flatness
    nchg = int(t.changed_level_dates_all_filters)
    if not (r1 and r2 and r3 and r5): d["verdict"] = "fails: " + "; ".join(n for n, ok in (("R1", r1), ("R2", r2), ("R3", r3), ("R5", r5)) if not ok)
    elif (nothing or flat) and nchg >= 2: d["verdict"] = "passes as a transient candidate" + (" (R2 through an amendment)" if "only" in d["R2"] else "")
    else: d["verdict"] = "passes as a variable-source candidate" + (" (R2 through an amendment)" if "only" in d["R2"] else "") + ": " + ("fewer than 2 change dates" if (nothing or flat) else "reference level not established (%s)" % ("fewer than 3 reference dates" if max(t.get("ref_n_f158", 0), t.get("ref_n_f184", 0)) < 3 else "reference dates not flat"))
    rows.append(d)
o = pd.DataFrame(rows); o.to_csv(B.OUT + "verdicts.csv", index=False)
Lx = ["%s\n  %s" % (r["id"], "\n  ".join("%s: %s" % (k, v) for k, v in r.items() if k != "id")) for r in rows]; open(B.OUT + "verdicts.txt", "w").write("\n".join(Lx) + "\n"); print("\n".join(Lx))
