"""Concatenate the minor attached tables into two text files so the entry stays under Skydex's 100-files-per-pull-request limit. Nothing is dropped: each table follows a '### <original name>' line. Run after a30_skydex_draft.py and before a31_make_entry.py.
usage (from the project root): python code/dyson/a31_bundle.py"""
import os
T = "skydex/dyson/roman-wise-infrared-excess-dimming-null/attach"
BUNDLE = {"A_minor_tables.txt": ["A_area_by_region.csv", "A_pointings_by_region.csv", "A_concentration_locus.txt", "A_locus.csv", "A_calib.json", "A_sigma_widths.csv", "A_controls_excess_full.csv", "A_cutflow_A.csv", "A_growth_reference.csv", "A_survivors_growth.csv", "A_survivors_gaia_blend.csv", "A_survivors_notes.csv", "A_survivors.csv", "A_survivors_simbad_refs.csv", "A_hephaistos_legacy_neighbours.csv", "A_hephaistos_reference.md", "A_wise_image_checks_controls.csv", "A_skydex_matches_cand.csv", "A_control_negative_tail.csv", "A_roman_neighbour_counts.csv", "A_controls_list.csv"],
          "B_minor_tables.txt": ["B_m13_final_flagged_inv.csv", "B_m13_final_flagged_real.csv", "B_m13_final_flagged_scr.csv", "B_m13_ogle_shape_control.csv", "B_lmc_cuts_used.json", "B_m13_cuts_used.json", "B_lmc_cutflow.csv", "B_m13_cutflow.csv", "B_fixedpix_dateA.csv", "B_fixedpix_dateA_control.csv", "B_dateA_flagged_on_dateB.csv", "B_vet_summary_dateA.csv", "B_vet_summary_anom.csv", "B_lmc_final_flagged_scr.csv", "B_lmc_final_flagged_inv.csv", "B_flagged_all_skydex_match.txt", "B_lmc_final_star_counts.csv", "B_m13_final_star_counts.csv", "B_lmc_A3_deep_flat_single_dips.csv", "B_flagged_all_tns_mirror.txt", "B_flagged_all_sage.csv"]}
for out, names in BUNDLE.items():
    have = [n for n in names if os.path.exists(os.path.join(T, n))]
    if not have: continue
    with open(os.path.join(T, out), "w") as fo:
        fo.write("Minor tables of this entry, concatenated to stay under the 100-file limit per pull request. Each table follows a line '### <original file name>'.\n")
        for n in have:
            fo.write("\n### %s\n" % n); s = open(os.path.join(T, n)).read(); fo.write(s if s.endswith("\n") else s + "\n")
    for n in have: os.remove(os.path.join(T, n))
    print(out, len(have), "tables,", os.path.getsize(os.path.join(T, out)) // 1024, "KB")
