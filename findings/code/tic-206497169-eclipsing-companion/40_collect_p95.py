"""[p95 version of 40_collect_p99.py (published with tic-121288508-eclipsing-companion); changes: sector 95, the stars given on the command line,
shared lookup files named *_p95, no Gaia FLAME MCMC run, TOI/CTOI match of the sector-95 vetted hits] Merges the per-candidate outputs for
each star into one results file and one novelty file, and the sector-level numbers (selection counts, mirrored-flux control,
blind TOI recovery, triage and pixel verdicts, all-sector check of the 5 unlisted leads, centroid-method control on 5 known TOIs
of sector 95) into search_s95.json. Differences from the p93 version: star and sector, no pre-vetting pass (the official run had no
lookup errors), Gaia DR3 FLAME parameters, the hand-run lookups (cand/extra_lookups_<tic>.json). Usage: 40_collect_p95.py <outdir> <tic> [<tic> ...]"""
import sys, os, json, glob, csv
TQ = json.load(open("chk/toi_queue.json"))  # ExoFOP TOI/CTOI match (TIC or 21 arcsec) of every pixel-vetted hit (chk/xmatch_p95.py)
o = sys.argv[1]; os.makedirs(o, exist_ok=True)
J = lambda f: json.load(open(f)) if os.path.exists(f) else "missing: " + f
rows = lambda f: list(csv.DictReader(open(f))) if os.path.exists(f) else []
def mc(f):
    x = J(f)
    if not isinstance(x, dict): return x
    return {k: v for k, v in x.items() if k not in ("b_hist",)} | dict(b_hist=x.get("b_hist"))
deep = {r["tic"]: r for r in rows("deep_a/deep.csv") + rows("deep_b/deep.csv")}; vet = {r["tic"]: r for r in rows("vetted.csv")}
for tic in sys.argv[2:]:
    R = dict(tic=int(tic), detection_sector_95=vet.get(tic), all_sector_check=deep[tic], transit_fit_grid_28=J("deep/fit_%s.json" % tic),
             density_prior_mcmc=dict(prior_TIC=mc("arch/fitmc_%s_TIC.json" % tic), free_density=mc("arch/fitmc_%s_free.json" % tic)),
             per_transit=J("cand/candidate_%s.json" % tic), per_transit_chi2_null=J("cand/pertransit_null_%s.json" % tic),
             ephemeris_timing=J("cand/timing_%s.json" % tic), secondary_odd_even=J("cand/secondary_%s.json" % tic), centroid_sky=J("cand/centroid_%s.json" % tic),
             host_cmd=J("cand/hr_p95.json").get(tic),
             stellar_TIC=[l for l in open("tic_params.txt").read().splitlines() if tic in l], stellar_gaia_dr3_flame=J("cand/flame_%s.json" % tic),
             gaia_dr4_dr3=J("gaia_dr4_p95.json")["stars"][tic], ground_archives=J("cand/archives_%s.json" % tic),
             gaia_dr4_epoch_photometry=J("cand/gaia_epochs_%s.json" % tic))
    json.dump(R, open(os.path.join(o, "results_%s.json" % tic), "w"), indent=1, default=str)
    nov = {r["tic"]: r for r in rows("novelty_p95.csv")}; NL = J("novelty_log_p95.json"); PT = J("planet_tables_p95.json"); PO = J("positional_p95.json"); DC = J("cand/dr4_cone.json")
    N = dict(tic=int(tic), per_star_lookups=nov.get(tic), lookup_controls=NL.get("controls") if isinstance(NL, dict) else NL,
             planet_lists_by_tic=next((r for r in rows("planet_lists_p95.csv") if r["tic"] == tic), None), planet_list_controls=J("planet_lists_p95_controls.json"),
             positional_60as=PO["stars"].get(tic), positional_controls=PO["controls"], vizier_planet_tables=PT["stars"].get(tic), vizier_planet_tables_controls=PT["controls"],
             gaia_dr4_cone_21as=DC["stars"][tic], gaia_dr4_cone_controls=DC["controls"], gaia_dr4_flag_control_FU_Pup=J("gaia_dr4_p95.json").get("control_FU_Pup"),
             hand_run_lookups=J("cand/extra_lookups_%s.json" % tic))
    json.dump(N, open(os.path.join(o, "novelty_%s.json" % tic), "w"), indent=1, default=str)
sel = open("select.log").read(); i = sel.index("{"); j = sel.index("\n}\n", i) + 2; S = dict(selection_mirror_recovery=json.loads(sel[i:j]))
try: S["rule_E"] = json.loads(sel.split("\n}\n")[1].strip().splitlines()[0])
except Exception: pass
S["triage"] = J("counts_triage.json"); S["vetting"] = J("counts_vet.json")
S["official_run"] = "proc_sector.sh 95 s0095 via p95_run.sh, 2026-12-12 05:30-06:02 EST: six VizieR positive controls passed before and after, kostov.csv written, 0 lookup errors"
S["clean"] = [r["tic"] for r in rows("clean.csv")]
S["tois_ctois_pixel_vetted"] = TQ
S["all_sector_check_unlisted_leads"] = [{k: r.get(k) for k in ("tic", "qlp_sectors", "P", "depth", "depth_snr", "odd_even_sigma", "secondary_sigma", "secondary_phase", "per_sector", "rp_rjup", "ruwe", "grade", "trap_T14_d", "trap_flat_fraction")} | dict(pixel_verdict=vet.get(r["tic"], {}).get("verdict"), nearest_capable_sep=vet.get(r["tic"], {}).get("nearest_capable_sep")) for r in deep.values()]
S["centroid_method_control_known_TOIs_s95"] = {}
for f in sorted(glob.glob("cand/ctrl_centroid_*.json")):
    c = json.load(open(f)); s = c["sectors"][0]; p = c["positions"][0] if c["positions"] else {}
    S["centroid_method_control_known_TOIs_s95"][str(c["tic"])] = dict(east=s.get("east_arcsec"), north=s.get("north_arcsec"), err_east=s.get("err_east"), err_north=s.get("err_north"), star_east=p.get("east"), star_north=p.get("north"), events=s.get("events"))
json.dump(S, open(os.path.join(o, "search_s95.json"), "w"), indent=1, default=str)
print("ok", os.listdir(o))
