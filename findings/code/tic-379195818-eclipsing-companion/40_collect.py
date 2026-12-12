"""Step 40 (sector-103 version of the sector-101 collector): merge the per-candidate outputs into one results file and one novelty file
for the staged star, and the sector-level counts, controls and verdicts into search_s103.json / vetted_s103.csv / deep_s103.csv
(keeps the staged finding under the file limit). Usage: 40_collect.py <tic> <outdir>"""
import sys, os, json, csv, glob, shutil
tic, o = sys.argv[1], sys.argv[2]; os.makedirs(o, exist_ok=True)
J = lambda f: json.load(open(f)); rows = lambda f: list(csv.DictReader(open(f)))
vet = {r["tic"]: dict(r, vetting_pass="first pass (catalogue triage done)") for r in rows("run2/vetted.csv")}
vet.update({r["tic"]: dict(r, vetting_pass="pending-lookup stars (VizieR triage failed; pixel-vetted first)") for r in rows("pend/vetted.csv")})
deep = {r["tic"]: r for r in rows("deep/deep.csv")}
R = dict(tic=int(tic), detection_sector_103=vet[tic], all_sector_check=deep[tic], transit_fit=J("deep/fit_%s.json" % tic), impact_parameter_posterior=J("cand/bpost_%s.json" % tic),
         per_transit=J("cand/candidate_%s.json" % tic), ephemeris_timing=J("cand/timing_%s.json" % tic), secondary_odd_even=J("cand/secondary_%s.json" % tic),
         centroid_sky=J("cand/centroid_%s.json" % tic), host_cmd=J("cand/hr.json")[tic], gaia_dr4_dr3=J("gaia_dr4.json")["stars"][tic], rv_and_period_rough=J("cand/extra_%s.json" % tic),
         ground_archives=J("cand/archives_%s.json" % tic))
for f in glob.glob("cand/gaia_epochs_%s*.json" % tic): R.setdefault("gaia_dr4_epoch_photometry", []).append(J(f))
json.dump(R, open(os.path.join(o, "results_%s.json" % tic), "w"), indent=1, default=str)
nov = {r["tic"]: r for r in rows("novelty.csv")}; pos = J("positional.json"); cone = J("cand/dr4_cone.json"); pl = {r["tic"]: r for r in rows("planet_lists.csv")}; v = J("cand/viz21.json")
N = dict(tic=int(tic), note="VizieR rows of per_star_lookups (09_novelty_final.py) are NOT used: its FU Pup positive control came back empty on 2026-12-11; the VizieR result is vizier_bracketed_21as (43_viz_bracketed.py)",
         per_star_lookups=nov[tic], lookup_controls=J("novelty_log.json")["controls"], positional_60as=pos["stars"][tic], positional_controls=pos["controls"],
         planet_lists_by_tic=pl[tic], planet_list_controls=J("planet_lists_controls.json"), gaia_dr4_cone_21as=cone["stars"][tic], gaia_dr4_cone_controls=cone["controls"],
         gaia_dr4_variability_flag_control_FU_Pup=J("gaia_dr4.json").get("control_FU_Pup"), vizier_bracketed_21as=dict(run_utc=v["run_utc"], mirror=v["mirror"], tables=v["tables"], result=v["stars"][tic]))
for extra in ("viz_rerun.json", "wide_surv.csv", "kostov_surv.csv"):
    if os.path.exists(extra): N[extra] = J(extra) if extra.endswith(".json") else rows(extra)
json.dump(N, open(os.path.join(o, "novelty_%s.json" % tic), "w"), indent=1, default=str)
shutil.copy("cand/epochs_%s.csv" % tic, o); shutil.copy("cand/fold_%s.csv" % tic, o)
S = dict(sector=103, search=J("tls_counts.json"), triage_first_pass=J("counts_triage.json"), pixel_vetting_first_pass=J("run2/counts_vet.json"), pixel_vetting_pending_lookup=J("pend/counts_vet.json"),
         rescued_by_activity_amendment={"295316075": "pixel-vetted: signal 77 arcsec off target (V2), dropped"},
         planet_lists_on_survivors={r["tic"]: dict(toi=r["toi"], ctoi=r["ctoi"], ea=r["ea"], tce=r["tce"], listed=r["listed"]) for r in rows("planet_lists.csv")},
         centroid_method_control_known_tois_s103=[J(f) for f in sorted(glob.glob("cand/ctrl_centroid_*.json"))],
         held_344585824=dict(all_sector=deep.get("344585824"), fit=J("deep/fit_344585824.json"), bpost=J("cand/bpost_344585824.json"), centroid=J("cand/centroid_344585824.json"),
                             secondary=J("cand/secondary_344585824.json"), v7_recheck=J("cand/v7_344585824.json"), archives=J("cand/archives_344585824.json")["target"], host=J("cand/hr.json")["344585824"]))
json.dump(S, open(os.path.join(o, "search_s103.json"), "w"), indent=1, default=str)
keep = ["tic", "ra", "dec", "tmag", "teff", "rad", "P", "t0", "dur", "depth", "sde", "snr", "ntr", "oe", "sec_sigma", "gaia_source_id", "gaia_ruwe", "verdict", "signal_minus_wcs_arcsec", "signal_half_split_arcsec", "nearest_capable_sep", "ap104_depth", "ap104_snr", "other_sector", "other_P", "other_depth", "other_depth_snr", "vetting_pass"]
with open(os.path.join(o, "vetted_s103.csv"), "w") as fh:
    w = csv.DictWriter(fh, fieldnames=keep, extrasaction="ignore"); w.writeheader(); w.writerows(vet.values())
shutil.copy("deep/deep.csv", os.path.join(o, "deep_s103.csv"))
print(sorted(os.listdir(o)))
