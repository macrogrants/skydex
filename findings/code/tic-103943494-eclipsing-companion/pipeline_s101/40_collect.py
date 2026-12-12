"""Step 40: merge the per-candidate outputs into one results file and one novelty file per star, and the sector-level counts into
search_s101.json (keeps each staged finding under the file limit). Usage: 40_collect.py <outdir>"""
import sys, os, json, csv, glob, shutil
o = sys.argv[1]; os.makedirs(o, exist_ok=True)
J = lambda f: json.load(open(f)); rows = lambda f: list(csv.DictReader(open(f)))
nov = {r["tic"]: r for r in rows("novelty.csv")}; pos = J("positional.json"); pt = J("planet_tables.json"); g4 = J("gaia_dr4.json"); cone = J("cand/dr4_cone.json"); hr = J("cand/hr.json")
pl = {r["tic"]: r for r in rows("planet_lists.csv")}; deep = {r["tic"]: r for r in rows("deep/deep.csv")}; vet = {r["tic"]: r for r in rows("vetted.csv")}
for tic in ("325018789", "103943494"):
    R = dict(tic=int(tic), detection_sector_101=vet[tic], all_sector_check=deep[tic], transit_fit=J("deep/fit_%s.json" % tic), per_transit=J("cand/candidate_%s.json" % tic),
             ephemeris_timing=J("cand/timing_%s.json" % tic), secondary_odd_even=J("cand/secondary_%s.json" % tic), centroid_sky=J("cand/centroid_%s.json" % tic),
             host_cmd=hr[tic], gaia_dr4_dr3=g4["stars"][tic], rv_and_period_rough=J("cand/extra_%s.json" % tic))
    for f in glob.glob("cand/gaia_epochs_%s*.json" % tic): R.setdefault("gaia_dr4_epoch_photometry", []).append(J(f))
    json.dump(R, open(os.path.join(o, "results_%s.json" % tic), "w"), indent=1, default=str)
    N = dict(tic=int(tic), per_star_lookups=nov[tic], lookup_controls=J("novelty_log.json")["controls"], positional_60as=pos["stars"][tic], positional_controls=pos["controls"],
             planet_tables=pt["stars"][tic], planet_table_controls=pt["controls"], planet_lists_by_tic=pl.get(tic) or {r["tic"]: r for r in rows("leads_lists.csv")}.get(tic),
             planet_list_controls=J("planet_lists_controls.json"), gaia_dr4_cone_21as=cone["stars"][tic], gaia_dr4_cone_controls=cone["controls"], gaia_dr4_variability_flag_control_FU_Pup=g4["control_FU_Pup"])
    json.dump(N, open(os.path.join(o, "novelty_%s.json" % tic), "w"), indent=1, default=str)
    shutil.copy("cand/epochs_%s.csv" % tic, o); shutil.copy("cand/fold_%s.csv" % tic, o)
S = dict(sector=101, search=J("tls_counts.json"), triage=J("counts_triage.json"), pixel_vetting=J("counts_vet.json"),
         planet_lists_on_clean={r["tic"]: dict(toi=r["toi"], ctoi=r["ctoi"], ea=r["ea"], listed=r["listed"]) for r in rows("planet_lists.csv")},
         failed_vetting_leads_listing={r["tic"]: dict(toi=r["toi"], ctoi=r["ctoi"], ea=r["ea"], listed=r["listed"]) for r in rows("leads_lists.csv")},
         centroid_method_control_known_tois_s101=[J(f) for f in sorted(glob.glob("cand/ctrl_centroid_*.json"))])
json.dump(S, open(os.path.join(o, "search_s101.json"), "w"), indent=1, default=str)
keep = ["tic", "ra", "dec", "tmag", "teff", "rad", "P", "t0", "dur", "depth", "sde", "snr", "ntr", "oe", "sec_sigma", "gaia_source_id", "gaia_ruwe", "verdict", "signal_minus_wcs_arcsec", "signal_half_split_arcsec", "nearest_capable_sep", "ap104_depth", "ap104_snr", "other_sector", "other_P", "other_depth", "other_depth_snr"]
with open(os.path.join(o, "vetted_s101.csv"), "w") as fh:
    w = csv.DictWriter(fh, fieldnames=keep, extrasaction="ignore"); w.writeheader(); w.writerows(rows("vetted.csv"))
shutil.copy("deep/deep.csv", os.path.join(o, "deep_s101.csv"))
print(sorted(os.listdir(o)))
