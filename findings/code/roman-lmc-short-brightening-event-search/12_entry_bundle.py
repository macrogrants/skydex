#!/usr/bin/env python
"""Step 12 (LMC): collect the code and tables attached to the Skydex draft into skydex/lmcshort/code/.
Minor tables are concatenated into one text file with a '### <original name>' line before each; bulky row dumps
(evaluated tables, light-curve matrices, strips) stay out: the scripts rebuild them.  Files that do not exist are
listed as missing and the script stops, so the entry cannot name a file that was never made."""
import os, sys, glob, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
RES = os.path.join(ROOT, "work", "lmcshort", "results"); VET = os.path.join(ROOT, "work", "lmcshort", "vet")
D = os.path.join(ROOT, "skydex", "lmcshort"); C = os.path.join(D, "code")
shutil.rmtree(C, ignore_errors=True); os.makedirs(C)
missing = []
def cp(src, name=None, optional=False):
    if not os.path.exists(src):
        if not optional: missing.append(src)
        return
    shutil.copy(src, os.path.join(C, name or os.path.basename(src)))
def bundle(name, parts, head):
    with open(os.path.join(C, name), "w") as f:
        f.write(head.rstrip() + "\n")
        for p in parts:
            if not os.path.exists(p): continue
            f.write(f"\n### {os.path.basename(p)}\n" + open(p).read().rstrip() + "\n")
SCRIPTS = ["common.py", "calcut.py", "vizier.py", "pixlib.py", "lcsearch.py", "strip.py", "imginj.py", "latent.py", "gated_queue.py", "run_imginj.sh", "run_imgvet.sh", "final_chain.sh", "13_entry_facts.py", "03_search.py", "04_select.py", "05_efficiency.py", "06_imgeff.py",
           "07_vet.py", "07b_halfshift_diag.py", "07c_v6_check.py", "08_crossmatch.py", "08b_event_lists.py", "09_lens_expect.py", "10_candidates.py", "11_entry_assets.py", "12_entry_bundle.py", "cuts.json", "run_all.sh"]
for s in SCRIPTS: cp(os.path.join(HERE, s))
for f in ("plot_series.json", "numbers.json", "make_entry.py", "text_blocks.py", "body.md", "text.json", "LITERATURE.txt", "survivors.csv"): cp(os.path.join(D, f))
cp(os.path.join(D, "asymmetric_list.csv"), optional=True)
for f in ("cutflow_E.csv", "cutflow_E_by_date.csv", "efficiency.txt", "eff_E_star_hours.csv", "star_counts.csv", "lens_expect.txt", "lens_expect.csv", "imginj_efficiency.txt", "candidates.txt", "entry_facts.json"): cp(os.path.join(RES, f))
# inverted survivors: the columns that describe the dimming (the full fit table is rebuilt by 04_select.py)
import pandas as pd
_i = pd.read_csv(os.path.join(RES, "survivors_D_inv.csv"))
_i[["det", "date", "sid", "ra", "dec", "mag", "S_pos", "dchi2", "peak_frac", "fwhm_h", "t0_h", "tE", "u0", "nn"]].round({"ra": 6, "dec": 6, "mag": 3, "S_pos": 2, "dchi2": 1, "peak_frac": 4, "fwhm_h": 3, "t0_h": 3, "tE": 4, "u0": 4, "nn": 3}).to_csv(os.path.join(C, "survivors_D_inv.csv"), index=False)
fz = sorted(glob.glob(os.path.join(RES, "cuts_frozen_*.json"))); cp(fz[-1])
cp(os.path.join(VET, "vet_summary_E.csv"), "pixel_vetting_survivors.csv")
cp(os.path.join(VET, "vet_summary_inv.csv"), "pixel_vetting_inverted_sample.csv", optional=True)
cp(os.path.join(RES, "latent_E.csv"), "latent_image_test.csv"); cp(os.path.join(RES, "v6_check_E.csv"), "v6_catalogue_centroid_check.csv")
bundle("minor_tables.txt", [os.path.join(RES, f) for f in ("survivors_Escr_scr.csv", "eff_E_tE_mag_dateA.csv", "eff_E_tE_mag_dateB.csv", "eff_E_fwhm_snr_dateA.csv", "eff_E_fwhm_snr_dateB.csv",
       "imginj_eff_date0.csv", "imginj_eff_date1.csv", "imginj_summary.json", "imginj_response.txt", "xmatch_summary.csv", "xmatch_querylog.csv", "xmatch_controls.json", "xmatch_input_event_lists.txt",
       "xmatch_input_event_lists.csv", "tns_mirror_check.txt", "skydex_match.txt", "pilot_tune.txt", "positive_control.txt", "search_sets.txt", "latent_E.txt", "v6_halfshift_diagnostic.txt", "v6_check_inv.csv")],
       "Minor tables and logs of the LMC short-brightening search, concatenated. Each part starts with a line '### <original file name>'.")
n = len(os.listdir(C)); tot = sum(os.path.getsize(os.path.join(C, f)) for f in os.listdir(C))
big = [(f, os.path.getsize(os.path.join(C, f))) for f in os.listdir(C) if os.path.getsize(os.path.join(C, f)) > 500 * 1024]
print(n, "files", tot // 1024, "KB; over 500 KB:", big)
if missing or big: sys.exit("MISSING: " + ", ".join(missing) + " ; TOO BIG: " + str(big))
