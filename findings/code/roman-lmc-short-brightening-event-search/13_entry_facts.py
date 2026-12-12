#!/usr/bin/env python
"""Step 13 (LMC): counts quoted in the text of the Skydex draft that are in no other single table, gathered
from the result files into work/lmcshort/results/entry_facts.json, and the two short records
positive_control.txt and v6_halfshift_diagnostic.txt for the bundle.  Nothing is typed in here."""
import os, sys, json, glob, re
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
RES = os.path.join(WORK, "results"); VET = os.path.join(WORK, "vet")
X = {}
cuts = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cuts.json")))
X["frozen_utc"] = cuts["frozen_utc"]; X["frozen_file"] = os.path.basename(sorted(glob.glob(os.path.join(RES, "cuts_frozen_*.json")))[-1])
tf = lambda s: s.astype(str) == "True"
T = pd.read_csv(os.path.join(RES, "candidates_table.csv"))
X["n_survivors"] = int(len(T)); X["verdicts"] = T.verdict.value_counts().to_dict(); X["verdicts_rules_as_frozen"] = T.verdict_rules_as_frozen.value_counts().to_dict()
pc = T[T.is_positive_control]
X["positive_control"] = None if not len(pc) else {k: (None if isinstance(v, float) and not np.isfinite(v) else (v.item() if hasattr(v, "item") else v)) for k, v in pc.iloc[0].items()}
# survivors against the list of the first LMC search (attached to the sister entry) and the variable-candidate tables
first = pd.read_csv(os.path.join(ROOT, "skydex_repo", "findings", "code", "roman-j052226-692032-hour-long-brightening", "candidates_final.csv"))
rv = pd.read_csv(os.path.join(ROOT, "work", "lmcvar", "catalogue", "positions.csv"))
rows = {}
for r in T.itertuples():
    s = np.hypot((first.ra_deg - r.ra) * np.cos(np.radians(r.dec)), first.dec_deg - r.dec) * 3600; k = int(np.argmin(s))
    s2 = np.hypot((rv.ra - r.ra) * np.cos(np.radians(r.dec)), rv.dec - r.dec) * 3600; k2 = int(np.argmin(s2))
    rows[r.name] = dict(in_first_search_list=bool(s[k] < 0.3), first_search_name=str(first.name[k]) if s[k] < 0.3 else None,
                        roman_variable_table_class=str(rv.cls[k2]) if s2[k2] < 1.0 else None, roman_variable_table_sep_arcsec=float(s2[k2]) if s2[k2] < 1.0 else None)
X["survivor_matches"] = rows
X["n_in_first_search_list"] = int(sum(v["in_first_search_list"] for v in rows.values())); X["first_search_list_size"] = int(len(first))
miss = [str(n) for n, ra, de in zip(first.name, first.ra_deg, first.dec_deg) if (np.hypot((T.ra - ra) * np.cos(np.radians(de)), T.dec - de) * 3600).min() > 0.3] if len(T) else list(first.name)
X["first_search_list_not_recovered"] = miss
# widths of real and inverted survivors
I = pd.read_csv(os.path.join(RES, "survivors_D_inv.csv")); S = pd.read_csv(os.path.join(RES, "survivors_E_real.csv"))
b = [0, 0.5, 1, 2, 4, 30]
X["width_bins_h"] = b; X["real_by_width"] = np.histogram(S.fwhm_h, b)[0].tolist(); X["inverted_by_width"] = np.histogram(I.fwhm_h, b)[0].tolist()
X["n_real_wider_than_4h"] = int((S.fwhm_h >= 4).sum()); X["n_inv_wider_than_4h"] = int((I.fwhm_h >= 4).sum()); X["n_real_narrower_than_4h"] = int((S.fwhm_h < 4).sum()); X["n_inv_narrower_than_4h"] = int((I.fwhm_h < 4).sum())
# inverted sample at pixel level
f = os.path.join(VET, "vet_summary_inv.csv")
if os.path.exists(f):
    v = pd.read_csv(f); v = v[v.get("V4_pixel_confirms").notna()] if "V4_pixel_confirms" in v else v.iloc[:0]
    X["inv_sample"] = dict(n=int(len(v)), pixel_confirmed=int(tf(v.V4_pixel_confirms).sum()), on_star=int((tf(v.V4_pixel_confirms) & tf(v.V4b_on_star)).sum()),
                           half_shift_above_97p5=int((v.half_shift_percentile > 97.5).sum()) if "half_shift_percentile" in v else None)
# latent test
f = os.path.join(RES, "latent_E.csv")
if os.path.exists(f):
    L = pd.read_csv(f); X["latent"] = dict(n=int(len(L)), verdicts=L.verdict.str.split(":").str[0].value_counts().to_dict(), with_pixels=int(L.cache_has_flags.sum()) if "cache_has_flags" in L else None,
                                           nearest_bright_pix_min=float(L.nearest_bright_pix.min()) if L.nearest_bright_pix.notna().any() else None, reach_pix_max=float(L.reach_pix.max()),
                                           bound_over_limit_max=float((L.latent_bound_nJy / L.limit_nJy).max()))
# catalogue checks
f = os.path.join(RES, "xmatch_controls.json")
if os.path.exists(f):
    c = json.load(open(f)); X["xmatch_controls_passed"] = sorted(k for k, v in c.items() if v); X["xmatch_controls_failed"] = sorted(k for k, v in c.items() if not v)
f = os.path.join(RES, "tns_mirror_check.txt")
if os.path.exists(f):
    t = open(f).read(); X["tns_control_passed"] = "2026amvp" in t.split("survivor positions")[0]; X["tns_text_tail"] = t.split("survivor positions")[-1].strip()[-600:]
# search sets and injection counts
sc = pd.read_csv(os.path.join(RES, "star_counts.csv")); X["n_sets"] = int(len(sc))
ninj = {}
for f in sorted(glob.glob(os.path.join(WORK, "search", "*_inj.parquet"))):
    n = len(pd.read_parquet(f, columns=["tE_h"])); ninj[n] = ninj.get(n, 0) + 1
X["sets_by_injection_count"] = {str(k): v for k, v in sorted(ninj.items())}
# asymmetric list
f = os.path.join(RES, "asymmetric_real.csv"); X["n_asymmetric_real"] = int(len(pd.read_csv(f))) if os.path.exists(f) else None
# image level: sets done
ij = sorted(glob.glob(os.path.join(WORK, "imginj", "search", "*_imgi.parquet"))); X["image_level_sets"] = [os.path.basename(f)[:-13] for f in ij]
vi = sorted(glob.glob(os.path.join(WORK, "imginj", "vet_img_*.csv"))); X["image_level_sets_vetted"] = [os.path.basename(f)[8:-4] for f in vi]
sat = {}
for f in sorted(glob.glob(os.path.join(WORK, "imginj", "inj_*.npz"))):
    Z = np.load(f, allow_pickle=True); sat[os.path.basename(f)[4:-4]] = dict(n=int(len(Z["sid"])), with_saturated_exposure=int(Z["satur"].any(1).sum()), ceiling_nJy_per_pixel=float(Z["ceil"]))
X["image_level_saturation"] = sat
# checks printed by the expected-event step
f = os.path.join(RES, "lens_expect.txt")
if os.path.exists(f):
    t = open(f).read()
    m = re.search(r"CHECK optical depth.*?: ([0-9.e+-]+)", t); X["tau_check"] = float(m.group(1)) if m else None
    m = re.search(r"CHECK mean Einstein-diameter crossing time computed here: ([0-9.]+)", t); X["that_check"] = float(m.group(1)) if m else None
    m = re.search(r"star-years = ([0-9.e+-]+) events even at efficiency 1", t); X["stellar_expected"] = float(m.group(1)) if m else None
    m = re.search(r"efficiency: (.*)", t); X["image_correction_note"] = m.group(1).strip() if m else None
# survivors also listed as slow variables by the Roman LMC variable search (same data)
sv = os.path.join(ROOT, "skydex_repo", "findings", "code", "roman-lmc-short-period-variable-candidates", "slow_variables.csv")
if os.path.exists(sv):
    SV = pd.read_csv(sv)
    for r in T.itertuples():
        s = np.hypot((SV.ra - r.ra) * np.cos(np.radians(r.dec)), SV.dec - r.dec) * 3600
        rows[r.name]["in_slow_variables_table"] = bool(s.min() < 1.0)
    X["n_in_slow_variables_table"] = int(sum(v.get("in_slow_variables_table", False) for v in rows.values())); X["slow_variables_table_size"] = int(len(SV))
json.dump(X, open(os.path.join(RES, "entry_facts.json"), "w"), indent=1, default=str)
# positive control record
if len(pc):
    p = pc.iloc[0]
    open(os.path.join(RES, "positive_control.txt"), "w").write(
        f"positive control named before unblinding: wfi04 date B star 46793 (Roman J052226.92-692032.8)\nrecovered by the frozen selection E: yes; trigger S/N {p.S_pos:.1f}, width at half maximum {p.fwhm_h:.3f} h, peak {100 * p.peak_frac:.1f} percent\n"
        f"verdict by the vetting rules as frozen: {p.verdict_rules_as_frozen} ({p.failed_tests_rules_as_frozen})\nverdict with the V6 amendment: {p.verdict} ({p.failed_tests})\nV6 note: {p.get('V6_note', '')}\n")
else:
    open(os.path.join(RES, "positive_control.txt"), "w").write("positive control named before unblinding: wfi04 date B star 46793\nrecovered by the frozen selection E: NO\n")
hs = sorted(glob.glob(os.path.join(VET, "halfshift_wfi04_d1_46793.txt")))
if hs: open(os.path.join(RES, "v6_halfshift_diagnostic.txt"), "w").write(open(hs[0]).read())
print(json.dumps({k: v for k, v in X.items() if k not in ("survivor_matches", "positive_control", "tns_text_tail")}, indent=1, default=str)[:2500])
