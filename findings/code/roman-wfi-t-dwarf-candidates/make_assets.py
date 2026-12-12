"""Cutouts and attached tables of the draft entry (run from the project root, after code/ucd/60_products.py):
  python skydex/ucd/roman-wfi-t-dwarf-candidates/make_assets.py [n_panels]
 * panel_NN.webp  nine-panel cutouts (code/ucd/50_panels.py) of the n_panels brightest new candidates (default 10)
 * sheet_NN.webp  contact sheets of every kept candidate in catalogue order, 8 per sheet (code/ucd/51_sheets.py)
 * tables         copied from the work directory into code/ here; minor tables and the shell wrappers are concatenated into three bundle
                  files, each file after a line '### <original name>'
Every file is checked against the Skydex limits again by skydex/stage_ucd.sh."""
import os, sys, glob, shutil, subprocess
import pandas as pd
D = "skydex/ucd/roman-wfi-t-dwarf-candidates/"; W = "work/ucd/"; F = W + "final/"; PY = ".venv/bin/python"; TAG = "b1"
NPAN = int(sys.argv[1]) if len(sys.argv) > 1 else 10
os.makedirs(D + "code", exist_ok=True)
for f in glob.glob(D + "*.webp"): os.remove(f)
C = pd.read_csv(F + "catalog.csv")
# ---- panels ----
new = C[C.status != "known"].sort_values("m_f129").head(NPAN); tmp = F + "panels_entry"; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
plist = []
for k, (_, c) in enumerate(new.iterrows()):
    subprocess.run(["nice", "-n", "19", PY, "code/ucd/50_panels.py", c.field, TAG, tmp, c["name"]], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    src = "%s/%s.webp" % (tmp, c["name"].replace(" ", "_").replace("+", "p")); dst = "panel_%02d.webp" % (k + 1); shutil.copy(src, D + dst)
    plist.append(dict(file=dst, no=int(c.no), name=c["name"], field=c.field, m_f129=c.m_f129, type_best=c.type_best)); print(dst, c["name"], os.path.getsize(D + dst), flush=True)
pd.DataFrame(plist).to_csv(D + "code/panels_index.csv", index=False)
# ---- contact sheets ----
C[["name", "field", "no", "m_f129", "type_best"]].to_csv(F + "sheet_list.csv", index=False)
subprocess.run(["nice", "-n", "19", PY, "code/ucd/51_sheets.py", TAG, F + "sheet_list.csv", tmp, "1", "70000", "8"], check=True, stderr=subprocess.DEVNULL)
for f in sorted(glob.glob(tmp + "/sheet_*.webp")): shutil.copy(f, D + os.path.basename(f))
shutil.copy(tmp + "/sheets_index.csv", D + "code/sheets_index.csv")
# ---- tables ----
single = [(F + "catalog.csv", "catalog.csv"), (F + "stageA_all.csv", "stageA_all.csv"), (F + "fields.csv", "fields.csv"), (F + "fields.txt", "fields.txt"), (F + "completeness_all.csv", "completeness_all.csv"),
          (W + "RULES_preregistered_2026-12-11.txt", "RULES_preregistered_2026-12-11.txt"), (W + "RULES.json", "RULES.json"), (W + "visual_%s.csv" % TAG, "visual_checks.csv"),
          (W + "expected/expected.txt", "expected.txt"), (F + "colour_colour.png", "colour_colour.png")]
for s, d in single:
    if os.path.exists(s): shutil.copy(s, D + "code/" + d)
    else: print("MISSING", s)
B1 = [W + "expected/area.csv", W + "expected/density.csv", W + "expected/expected_with_completeness.csv", W + "known/recovery_summary.txt", W + "known/simbad_TY_footprint.txt", W + "known/recovery.csv", W + "known/contaminant_control.txt",
      F + "novelty_%s_controls.txt" % TAG, W + "pm/pm_%s.csv" % TAG, W + "pm/pm_%s_noise_model.csv" % TAG, W + "ext/euclid_coverage.csv",
      W + "synth/dwarf_colours_by_type.csv", W + "synth/absmag_by_type.csv", W + "synth/check_vs_sanghi2024.csv", W + "synth/euclid_vs_roman_scale_check.csv", W + "synth/euclid_dr1_aper_scale.csv", W + "synth/euclid_dr1_aper_noise.csv",
      W + "synth/model_index_used.csv", W + "pm/catwise_motion.csv", W + "pm/catwise_neighbours.csv", W + "expected/overlap.csv", W + "ext/program_info.csv", W + "expected/expected_by_mag.csv", W + "known/external_lists.txt", F + "latent_summary_all.csv", F + "latent_rejected_b1.csv", F + "exposure_consistency_b1.csv"]
pd.concat([pd.read_csv(f) for f in sorted(glob.glob(W + "*/latent_b1_summary.csv"))], ignore_index=True).to_csv(F + "latent_summary_all.csv", index=False)
SH = ["code/ucd/" + f for f in ("gate.sh", "10_batch.sh", "11_batch.sh", "20_launch.sh", "20_fields.sh", "20_chain.sh", "20_chain2.sh", "21_field.sh", "21_follow.sh", "22_fields.sh", "90_final_build.sh")]
B2 = sorted(glob.glob(W + "*/stageA_cutflow.txt")) + sorted(glob.glob(W + "*/stageB_%s_summary.txt" % TAG)) + [W + "edfs1062/stageA_cutflow_prereg.txt"]
for out, names in (("minor_tables.txt", B1), ("cutflows_per_field.txt", B2), ("shell_wrappers.txt", SH)):
    with open(D + "code/" + out, "w") as fo:
        fo.write("Minor files of this entry, concatenated to stay under the Skydex file-count limit. Each file follows a line '### <original name>'.\n")
        for n in names:
            if not os.path.exists(n): print("MISSING", n); continue
            lab = n.replace(W, "").replace("code/ucd/", ""); fo.write("\n### %s\n" % lab); s = open(n).read(); fo.write(s if s.endswith("\n") else s + "\n")
    print(out, os.path.getsize(D + "code/" + out) // 1024, "KB")
for f in sorted(os.listdir(D + "code")):
    if os.path.getsize(D + "code/" + f) > 500_000: print("OVER 500 KB:", f, os.path.getsize(D + "code/" + f))
print("webp:", len(glob.glob(D + "*.webp")), "files,", sum(os.path.getsize(f) for f in glob.glob(D + "*.webp")) // 1024, "KB")
