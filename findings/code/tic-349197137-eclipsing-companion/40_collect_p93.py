"""[p93 version of 40_collect.py] Merges the per-candidate outputs for TIC 349197137 into one results file and one novelty file, and the
sector-level numbers (selection counts, mirrored-flux control, blind TOI recovery, pre-vetting of all 205 periodic hits, official
triage and pixel verdicts, all-sector check of the 7 unlisted pixel-clean stars, centroid-method control on 5 known TOIs) into
search_s93.json. Usage: 40_collect_p93.py <outdir>"""
import sys, os, json, glob, csv
o = sys.argv[1]; os.makedirs(o, exist_ok=True); tic = "349197137"
J = lambda f: json.load(open(f)) if os.path.exists(f) else "missing: " + f
rows = lambda f: list(csv.DictReader(open(f))) if os.path.exists(f) else []
def mc(f):
    x = J(f)
    if not isinstance(x, dict): return x
    return {k: v for k, v in x.items() if k not in ("b_hist",)} | dict(b_hist=x.get("b_hist"))
deep = {r["tic"]: r for r in rows("deep/deep.csv")}; vet = {r["tic"]: r for r in rows("vetted.csv")}; pre = {r["tic"]: r for r in rows("preview/vetted.csv")}
R = dict(tic=int(tic), detection_sector_93=vet.get(tic) or pre.get(tic), all_sector_check=deep[tic], transit_fit_grid_28=J("deep/fit_%s.json" % tic),
         density_prior_mcmc=dict(prior_TIC=mc("arch/fitmc_%s_TIC.json" % tic), prior_Gaia_radius=mc("arch/fitmc_%s_Gaia.json" % tic), free_density=mc("arch/fitmc_%s_free.json" % tic)),
         per_transit=J("cand/candidate_%s.json" % tic), per_transit_first_run_log=open("cand_%s.log" % tic).read().replace("findfont: Font family", "").splitlines()[-12:],
         per_transit_chi2_null=J("cand/pertransit_null_%s.json" % tic), ephemeris_timing=J("cand/timing_%s.json" % tic), secondary_odd_even=J("cand/secondary_%s.json" % tic),
         centroid_sky=J("cand/centroid_%s.json" % tic), host_cmd=J("cand/hr_pre7.json")[tic] if isinstance(J("cand/hr_pre7.json"), dict) else None,
         stellar=J("cand/stellar_%s.json" % tic), gaia_dr4_dr3=J("gaia_dr4.json")["stars"][tic], rv_bound_rough_and_box_timing=J("cand/extra_%s.json" % tic),
         ground_archives=J("cand/archives_%s.json" % tic), gaia_dr4_epoch_photometry=J("cand/gaia_epochs_%s.json" % tic))
json.dump(R, open(os.path.join(o, "results_%s.json" % tic), "w"), indent=1, default=str)
nov = {r["tic"]: r for r in rows("novelty.csv")}; nr = {r["tic"]: r for r in rows("novelty_%s_r.csv" % tic)}
N = dict(tic=int(tic), per_star_lookups_0855utc=nov.get(tic), per_star_lookups_retry=nr.get(tic), lookup_controls=J("novelty_log.json")["controls"], lookup_controls_retry=(J("novelty_log_%s_r.json" % tic) or {}).get("controls") if isinstance(J("novelty_log_%s_r.json" % tic), dict) else "missing",
         planet_lists_by_tic=next((r for r in rows("planet_lists_pre7.csv") if r["tic"] == tic), None), planet_list_controls=J("planet_lists_pre7_controls.json"),
         positional_60as=J("positional_pre7.json")["stars"].get(tic), positional_controls=J("positional_pre7.json")["controls"],
         vizier_planet_tables_first=J("planet_tables.json")["stars"].get(tic), vizier_planet_tables_first_controls=J("planet_tables.json")["controls"], vizier_planet_tables_retry=J("planet_tables_%s.json" % tic),
         gaia_dr4_cone_21as=J("cand/dr4_cone.json")["stars"][tic], gaia_dr4_cone_controls=J("cand/dr4_cone.json")["controls"], gaia_dr4_flag_control_FU_Pup=J("gaia_dr4.json").get("control_FU_Pup"),
         skydex=J("skydex_search_%s.json" % tic))
json.dump(N, open(os.path.join(o, "novelty_%s.json" % tic), "w"), indent=1, default=str)
sel = open("select.log").read(); i = sel.index("{"); j = sel.index("\n}\n", i) + 2; S = dict(selection_mirror_recovery=json.loads(sel[i:j]))
try: S["rule_E"] = json.loads(sel.split("\n}\n")[1].strip().splitlines()[0])
except Exception: pass
S["prevetting_all_205"] = J("preview/counts_vet.json"); S["official_triage"] = J("counts_triage.json"); S["official_vetting"] = J("counts_vet.json")
S["unlisted_pixel_clean_leads"] = [{k: r.get(k) for k in ("tic", "qlp_sectors", "P", "depth", "depth_snr", "odd_even_sigma", "secondary_sigma", "secondary_phase", "per_sector", "grade", "trap_T14_d", "trap_flat_fraction")} for r in rows("deep/deep.csv")]
S["centroid_method_control_known_TOIs_s93"] = {}
for f in sorted(glob.glob("cand/ctrl_centroid_*.json")):
    c = json.load(open(f)); s = c["sectors"][0]; p = c["positions"][0] if c["positions"] else {}
    S["centroid_method_control_known_TOIs_s93"][str(c["tic"])] = dict(east=s.get("east_arcsec"), north=s.get("north_arcsec"), err_east=s.get("err_east"), err_north=s.get("err_north"), star_east=p.get("east"), star_north=p.get("north"))
S["official_run"] = "proc_sector.sh re-run accepted 05:20 EST (p93_rerun.sh): VizieR controls ok, kostov.csv written, 0 lookup errors; the 03:53 run had 80 lookup errors and no Kostov list"
S["official_clean"] = [r["tic"] for r in rows("clean.csv")]
S["official_triage_of_unlisted_leads"] = {r["tic"]: dict(status=r["status"], why=r["why"]) for r in rows("triage.csv") if r["tic"] in ("349197137", "276672401", "384268936", "231090584", "150145456", "260981962", "33864608")}
json.dump(S, open(os.path.join(o, "search_s93.json"), "w"), indent=1, default=str)
print("ok", os.listdir(o))
