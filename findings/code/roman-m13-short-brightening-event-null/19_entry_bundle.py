#!/usr/bin/env python
"""Step 19: collect the code and tables attached to the two Skydex drafts into skydex/m13var/code/ and skydex/m13null/code/.
Minor tables are concatenated into one text file with a '### <original name>' line before each; bulky row dumps stay out
(the scripts rebuild them).  The flare candidate of the same search is carried by another entry and is removed from the
copied lists.   usage: 19_entry_bundle.py var | null"""
import os, re, sys, shutil, glob, io
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
RES = os.path.join(ROOT, "work", "m13", "results"); VET = os.path.join(ROOT, "work", "m13", "vet"); EXT = os.path.join(ROOT, "work", "m13", "ext")
which = sys.argv[1]; D = os.path.join(ROOT, "skydex", "m13" + which); C = os.path.join(D, "code")
shutil.rmtree(C, ignore_errors=True); os.makedirs(C)
def cp(src, name=None): shutil.copy(src, os.path.join(C, name or os.path.basename(src)))
DROPPED = []
_fl = pd.read_csv(os.path.join(RES, "vetlist_flare.csv")).iloc[0]          # the flare-selection survivor: detector, date, star id
FLARE_ROW = re.compile(rf"{_fl.det}\D{{1,4}}{int(_fl.date)}\D{{1,3}}{int(_fl.sid)}\b")
def noflare(path):
    """Text of a file without the rows of the flare candidate (named M13-FLARE..., or its detector, date and star id)."""
    keep = []
    for l in open(path):
        if "M13-FLARE" in l or FLARE_ROW.search(l): DROPPED.append((os.path.basename(path), l[:30])); continue
        keep.append(l)
    return "".join(keep)
def bundle(name, parts, head):
    with open(os.path.join(C, name), "w") as f:
        f.write(head.rstrip() + "\n")
        for p in parts:
            txt = noflare(p) if isinstance(p, str) else p[1]; nm = os.path.basename(p) if isinstance(p, str) else p[0]
            f.write(f"\n### {nm}\n" + txt.rstrip() + "\n")
COMMON = ["common.py", "calcut.py", "vizier.py", "pixlib.py", "perlib.py", "lcsearch.py", "01_build_lc.py", "01b_quicklook.py", "03_search.py", "03_run_all.py", "04_select.py", "04b_tune.py",
          "05_startable.py", "05b_efficiency.py", "08_datamap.py", "12b_inline_tables.py", "cuts.json", "run_all.sh", "19_entry_bundle.py"]
if which == "var":
    scripts = COMMON + ["02_known_variables.py", "02b_coadd_colors.py", "02c_extra_catalogues.py", "02d_retry_catalogues.py", "06_variables.py", "09_vet_periodic.py", "10_candidates.py", "11_crossmatch.py",
                        "11b_vsx_live.py", "12_final_tables.py", "13_figures.py", "14_known_limits.py", "15_entry_tables.py", "16_entry_assets.py", "17_v55.py"]
    for f in ("objects.csv", "independent_recoveries.csv", "excluded.csv", "lightcurves_tierA.csv", "lightcurves_tierB.csv", "lightcurves_tierC.csv", "lightcurves_recovered.csv",
              "fold_tier_C.webp", "fold_recovered.webp", "assets.json", "plot_series.json", "make_entry.py"): cp(os.path.join(D, f))
    for f in ("candidates_final.csv", "bycatch_dips_final.csv", "gaia_dr3_shortperiod_check.csv", "v55_roman_only.txt", "known_recovery.csv", "efficiency.txt", "datamap.txt", "xmatch_periodic.csv"): cp(os.path.join(RES, f))
    cp(os.path.join(RES, "cuts_frozen_20261211T224959Z.json")); cp(os.path.join(VET, "per_summary_final.csv"), "pixel_vetting_periodic.csv")
    bundle("minor_tables.txt", [os.path.join(D, "counts.txt")] + [os.path.join(RES, f) for f in ("var_PR_threshold.csv", "var_freq_veto.csv", "known_recovery_summary.csv", "known_limits.csv", "precision_vs_mag.csv",
           "astrometry_check.txt", "v55_roman_only.csv", "xmatch_periodic_querylog.txt", "xmatch_vsx_live.csv", "tns_mirror_check.txt", "skydex_match_entry.txt")] +
           [os.path.join(EXT, "query_log_retry.txt"), os.path.join(EXT, "deras2019_arxiv_positions.csv")],
           "Minor tables and logs of the M13 periodic-variable search, concatenated. Each part starts with a line '### <original file name>'.")
else:
    scripts = COMMON + ["05b_efficiency.py", "07_vet.py", "18_lens_scale.py", "20_null_assets.py"]
    for f in ("plot_series.json", "make_entry.py", "LITERATURE.txt", "near_misses.csv", "leftover_two_date_changes.csv", "leftover_one_date_sources.csv", "leftover_unchecked_dips.csv"): cp(os.path.join(D, f))
    for f in ("cutflow_E.csv", "cutflow_E_by_date.csv", "efficiency.txt", "lens_scale.txt", "lens_scale.csv", "datamap.txt", "survivors_D_inv.csv", "vetlist_event.csv"): cp(os.path.join(RES, f))
    cp(os.path.join(RES, "cuts_frozen_20261211T224959Z.json")); cp(os.path.join(VET, "vet_summary_event.csv"), "pixel_vetting_events.csv")
    bundle("minor_tables.txt", [os.path.join(RES, f) for f in ("precision_vs_mag.csv", "astrometry_check.txt", "datamap_sets.csv", "survivors_E_real.csv", "survivors_Escr_scr.csv", "cutflow_DL.csv", "nearmiss_positions.csv", "xmatch_nearmiss.csv", "xmatch_nearmiss_querylog.txt", "tns_mirror_nearmiss.txt")] +
           sorted(glob.glob(os.path.join(RES, "tune_*.txt"))),
           "Minor tables and logs of the M13 short-event search, concatenated. Each part starts with a line '### <original file name>'. The tune_*.txt parts are the "
           "control and injection counts printed at each tuning step before the cuts were frozen; the xmatch and tns parts are the catalogue checks of the six near-miss positions.")
for s in dict.fromkeys(scripts): cp(os.path.join(HERE, s))
n = len(os.listdir(C)); tot = sum(os.path.getsize(os.path.join(C, f)) for f in os.listdir(C))
big = [(f, os.path.getsize(os.path.join(C, f))) for f in os.listdir(C) if os.path.getsize(os.path.join(C, f)) > 500 * 1024]
print(which, n, "files", tot // 1024, "KB; over 500 KB:", big, "; flare rows dropped:", DROPPED)
