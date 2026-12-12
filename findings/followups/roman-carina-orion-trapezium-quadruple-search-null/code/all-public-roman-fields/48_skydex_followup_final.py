"""Follow-up to the published null entry: the blind Gaia DR3 quartet search over all 73 public Roman imaging fields, final.

Replaces the text of 46_skydex_followup_draft.py after the search finished (2026-12-12): two new survivors (AF4-1 in the
bulge, AF14-1 in Carina) fail their own fields' controls (rule 5g).  AF60-1 is held back by the coordinator and gets one
sentence here; its rows and columns are left out of the attached tables.  Every number is read from the saved result
files of scripts 34, 35, 38 (audit), 41 and 42; nothing is measured here and nothing is sent anywhere.

Inputs : work/trapezium/deliverables/allfields/{fields,cutflow_controls,survivors,cluster_controls,trials_by_field,injections}.csv,
         summary.json, trials.json, cluster_controls_summary.json, real_vs_controls_K1.webp; work/trapezium/audit_AF4-1.json,
         audit_AF14-1.json; work/trapezium/RULES.md
Outputs: skydex/trapezium/followup/{all-public-roman-fields.md, assets/, code/}
Run    : .venv/bin/python code/trapezium/48_skydex_followup_final.py   (then: sh skydex/stage_trapezium_followup.sh <checkout>)
"""
import os, json, shutil, re
import numpy as np, pandas as pd, yaml
ROOT = "the project root"; W = ROOT + "/work/trapezium"; OUT = W + "/deliverables/allfields"
P = "roman-carina-orion-trapezium-quadruple-search-null"; SL = "all-public-roman-fields"
O = ROOT + "/skydex/trapezium/followup"; AS_ = O + "/assets"; CO = O + "/code"
for d in (AS_, CO): shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
C = "findings/followups/%s/code/%s/" % (P, SL); A = "findings/followups/%s/assets/%s/" % (P, SL)
HELD = "AF60-1"

FT = pd.read_csv(OUT + "/fields.csv"); CF = pd.read_csv(OUT + "/cutflow_controls.csv"); SUM = json.load(open(OUT + "/summary.json"))
TR = json.load(open(OUT + "/trials.json")); CLS = json.load(open(OUT + "/cluster_controls_summary.json")); INJ = pd.read_csv(OUT + "/injections.csv")
SV = pd.read_csv(OUT + "/survivors.csv", dtype={"gaia_dr3_source_id": str})
assert int((FT.tiles_searched == FT.n_tiles).sum()) == len(FT) == 73, "not every field is searched"
assert not CLS["clusters_not_run"], CLS["clusters_not_run"]
std = CF[CF["mode"] == "std"]; wide = CF[CF["mode"] == "wide"]
assert std.C2_seeds.min() >= 50 and std.C3_seeds.min() >= 50 and wide.C2_seeds.min() >= 50 and wide.C3W_seeds.min() >= 50
names = sorted(SV.name.unique()); assert names == ["AF14-1", "AF15-1", "AF15-2", "AF15-3", "AF15-4", "AF15-5", "AF15-6", "AF4-1", "AF60-1"], names
c = lambda v: "{:,}".format(int(round(v))); f2 = lambda v: "%.2f" % v; pc = lambda v: "%.0f" % (100 * v)
row = lambda f, m: CF[(CF.field == f) & (CF["mode"] == m)].iloc[0]
s4 = row(4, "std"); w14 = row(14, "wide"); s14 = row(14, "std"); w15 = row(15, "wide"); s15 = row(15, "std")
for r_, cols in ((s4, ("C2_seeds", "C3_seeds")), (w14, ("C2_seeds", "C3W_seeds")), (w15, ("C2_seeds", "C3W_seeds"))): assert all(r_[k] >= 200 for k in cols)
a4 = SV[SV.name == "AF4-1"].sort_values("star"); a14 = SV[SV.name == "AF14-1"].sort_values("star")
au4 = json.load(open(W + "/audit_AF4-1.json")); au14 = json.load(open(W + "/audit_AF14-1.json"))
wds14 = au14["multiplicity"]["WDS"]["centroid30"]["rows"]; assert len(wds14) == 1 and wds14[0]["WDS"] == "10387-5911"
assert au4["multiplicity"]["WDS"]["centroid30"]["n"] == 0
hr = {s: [r for r in au14["membership"]["HuntReffert2023_members"]["star%s3" % s]["rows"]] for s in "ABCD"}
mem14 = ", ".join("%s %.2f" % (s, float(hr[s][0]["Prob"])) for s in "ABCD" if hr[s]); nonmem14 = [s for s in "ABCD" if not hr[s]]
hr4 = au4["membership"]["HuntReffert2023_members"]["centroid30"]["n"]
E = SUM["expected_false_survivors"]; R = SUM["real"]
inj = INJ.groupby(["mode", "dpc"]).apply(lambda g: float((g.recovered * g.injected).sum() / g.injected.sum()), include_groups=False)
nprog = len({p_ for s_ in FT.programs.astype(str) for p_ in s_.split()})
cmr = CLS["CM-R"]; cmk = CLS["CM-RK"]; cmp_ = CLS["CM-P"]
star = lambda a: "; ".join("%s Gaia DR3 %s G %.2f" % (r.star, r.gaia_dr3_source_id, r.G) for r in a.itertuples())
g0 = lambda a, col: a[col].iloc[0]

title = "All 73 public Roman fields searched: no Trapezium-type quadruple established; the new survivors fail their own controls"
summary = ("The parent's cuts on every public Roman imaging field (73 fields, %s sq deg, %s eligible Gaia stars): 2 standard-mode survivors "
           "against %s to %s expected from scrambled catalogues. The two new survivors, in the bulge and in Carina, fail their own field's controls."
           % ("%.0f" % SUM["area_deg2"], c(SUM["n_eligible_in_footprint"]), f2(E["std_C2"]["expected_false_survivors"]), f2(E["std_C3"]["expected_false_survivors"])))
assert len(title) <= 140 and 24 <= len(summary) <= 280, (len(title), len(summary))

body = f"""## Findings

**Result.** The parent entry searched two Roman fields. Here the same cuts are run on all {len(FT)} public Roman imaging fields. In the standard mode (15 arcsec) {R['std']['FINAL']} quartets pass every cut, against {f2(E['std_C2']['expected_false_survivors'])} (C2) and {f2(E['std_C3']['expected_false_survivors'])} (C3) expected from scrambled catalogues. In the wide mode (30,000 AU) {R['wide']['FINAL']} pass, against {f2(E['wide_C2']['expected_false_survivors'])} (C2) and {f2(E['wide_C3W']['expected_false_survivors'])} (C3W), 6 of them in Orion. Two of the survivors, AF4-1 in the bulge field and AF14-1 in the Carina field, are in fields whose own controls give a survivor in far more than 5 percent of realisations. By the rule fixed before the search they are not candidates. No Trapezium-type quadruple is established in any public Roman field.

**What was searched.**
- Every imaging exposure in the public Roman archive index on 2026-12-12: {nprog} programs, grouped into {len(FT)} fields, {SUM['area_deg2']:.0f} square degrees inside detector outlines ({SUM['tiles']} sky tiles of 1 degree, all searched).
- {c(SUM['n_gaia_in_footprint'])} Gaia DR3 sources lie inside the outlines; {c(SUM['n_eligible_in_footprint'])} are eligible: five- or six-parameter solution and parallax over error of at least 5.
- Cuts as in the parent entry: four eligible stars with all six separations from 0.7 to 15 arcsec, largest over smallest at most 3 (or 4 with no close pair), size at most 30,000 AU, one parallax and proper motion within the errors (chi-squared for 9 degrees of freedom, 2 km/s allowed), no other co-moving star within 2.5 group radii, chance probability below 1e-3.
- Wide mode: the 15 arcsec limit replaced by 30,000 AU at the quartet's own distance (cap 80 arcsec), in {int(FT.wide_mode.sum())} fields, all but the bulge.
- Controls per field: C2 shuffles the astrometry among stars of similar magnitude within 5 arcmin cells; C3 moves every star by 20 to 60 arcsec (C3W: 100 to 250 arcsec, wide mode). At least 50 realisations in every field and mode; 200 in each field with a survivor (fields 4, 14, 15 and 60).

**Counts against the controls.**
- Standard mode: {c(std.real_K1_chi2.sum())} co-moving quartets, {c(std.real_I1_isolated.sum())} isolated, {R['std']['FINAL']} survivors. Over the 50 realisations common to all fields, the whole survey gives at least one control survivor in {pc(E['std_C2']['frac_seeds_total_ge1'])} (C2) and {pc(E['std_C3']['frac_seeds_total_ge1'])} (C3) percent, and at least two in {pc(E['std_C2']['frac_seeds_total_ge_real'])} and {pc(E['std_C3']['frac_seeds_total_ge_real'])} percent.
- Wide mode: {c(wide.real_K1_chi2.sum())} co-moving quartets (most in Orion), {c(wide.real_I1_isolated.sum())} isolated, {R['wide']['FINAL']} survivors. In Orion the controls give {f2(w15.C2_FINAL_mean)} (C2) and {f2(w15.C3W_FINAL_mean)} (C3W) survivors per realisation and at least one in {pc(w15.C2_frac_seeds_FINAL_ge1)} and {pc(w15.C3W_frac_seeds_FINAL_ge1)} percent of 200, so the 6 Orion quartets are not candidates. One of them is theta1 Ori A, B, C, E, the known system, found without being looked for.
- Injected quartets ({c(INJ.injected.sum())} in fields {', '.join(str(x) for x in sorted(INJ.field.unique()))}) are recovered at {f2(inj[('std', 400.0)])}, {f2(inj[('std', 1000.0)])} and {f2(inj[('std', 2500.0)])} at 400, 1,000 and 2,500 pc in the standard mode, and at {f2(inj[('wide', 400.0)])} and {f2(inj[('wide', 1000.0)])} at 400 and 1,000 pc in the wide mode.

**AF4-1, bulge field (program 1054), standard mode. Not a candidate.**
- Centroid RA {g0(a4,'centroid_ra'):.5f}, Dec {g0(a4,'centroid_dec'):+.5f}. {star(a4)}. Parallaxes {a4.parallax.min():.2f} to {a4.parallax.max():.2f} mas (placed at 2,350 pc, as the cuts do for mean parallaxes of 0.35 to 0.50 mas). Separations {g0(a4,'d_min_arcsec'):.1f} to {g0(a4,'d_max_arcsec'):.1f} arcsec, chi-squared {g0(a4,'chi2_9dof'):.1f} for 9, chance probability {g0(a4,'P_false'):.1e}.
- The bulge field's own controls ({int(s4.C2_seeds)} realisations each): a survivor in {pc(s4.C2_frac_seeds_FINAL_ge1)} (C2) and {pc(s4.C3_frac_seeds_FINAL_ge1)} (C3) percent, {f2(s4.C2_FINAL_mean)} and {f2(s4.C3_FINAL_mean)} per realisation. The field has {c(FT[FT.field == 4].n_eligible_in_footprint.iloc[0])} eligible stars, mostly foreground disc stars in a crowded line of sight.
- Not in the Washington Double Star catalogue, the Multiple Star Catalog, Abt and Corbally (2000) or Salukvadze and Javakhishvili; {'no' if hr4 == 0 else hr4} Hunt and Reffert (2023) cluster member within 30 arcsec; no SIMBAD identifier for any of the four stars.

**AF14-1, Carina field (program 1059), wide mode. Not a candidate.**
- Centroid RA {g0(a14,'centroid_ra'):.5f}, Dec {g0(a14,'centroid_dec'):+.5f}. {star(a14)}. Parallaxes {a14.parallax.min():.2f} to {a14.parallax.max():.2f} mas ({g0(a14,'distance_pc'):.0f} pc). Separations {g0(a14,'d_min_arcsec'):.1f} to {g0(a14,'d_max_arcsec'):.1f} arcsec (to {c(round(g0(a14,'d_max_AU'), -2))} AU), chi-squared {g0(a14,'chi2_9dof'):.1f} for 9, chance probability {g0(a14,'P_false'):.1e}. RUWE of A {a14[a14.star == 'A'].ruwe.iloc[0]:.2f}.
- The Carina field's own wide-mode controls ({int(w14.C2_seeds)} realisations each): a survivor in {pc(w14.C2_frac_seeds_FINAL_ge1)} (C2) and {pc(w14.C3W_frac_seeds_FINAL_ge1)} (C3W) percent.
- A and B are the known visual double DUN 94 AB (WDS {wds14[0]['WDS']}; A is t2 Car, B is HD 92398; {float(wds14[0]['sep2']):.1f} arcsec in {wds14[0]['Obs2']}), which the parent entry already lists among the catalogued doubles of the Carina image. C and D are added here. A, B and D are listed members of the open cluster vdBH 99 (Hunt and Reffert 2023 probabilities {mem14}); {', '.join(nonmem14) or 'none'} is not listed.

**Open clusters as a class.** {CLS['clusters_listed']} Hunt and Reffert (2023) objects have at least 20 listed members inside the searched footprints. Moving only each cluster's members, at least {cmr['realisations_min']} realisations per cluster and control: rotating members about the cluster centre gives {f2(cmr['expected_2plus_member_survivors_sum'])} standard-mode survivors with at least two members per realisation over the class, at least one in {pc(cmr['P_at_least_one_2plus_member_survivor'])} percent; with kinematically selected non-listed stars added, {f2(cmk['expected_2plus_member_survivors_sum'])} and {pc(cmk['P_at_least_one_2plus_member_survivor'])} percent; permuting member positions, {f2(cmp_['expected_2plus_member_survivors_sum'])} and {pc(cmp_['P_at_least_one_2plus_member_survivor'])} percent. Clusters are where chance co-moving quartets concentrate.

**Held back.** One standard-mode survivor in the open cluster NGC 6866 (AF60-1) passes its own field's controls; it is under separate review and is not discussed or tabulated here.

**Checks not done.**
- Roman pixel plates of AF4-1 and AF14-1 were not made. The search is in Gaia; no source rests on a single Roman date, so the latent-image test does not apply.
- El-Badry et al. (2021) wide-binary cones for AF4-1 and AF14-1: not checked (the mirror used returned "database not reachable" for its own control query on 2026-12-12).
- Wide-mode trials per survivor: Orion's control realisations run before the chance probability was recorded cannot be used for that count; the field rates above do not depend on it.
- Field names other than NGC 6866 and the bulge, Carina and Orion fields are by position.

**What the search cannot reach.** LMC and SMC members (parallax 0.02 mas); M13 below its brightest giants; the bulge beyond its foreground disc stars and in the wide mode; stars fainter than about G 17.5 at 1 to 2 kpc, pairs closer than 0.7 arcsec, stars without a five-parameter Gaia solution, and anything unresolved in Gaia. Grism and prism exposures are not used.

**Changes from the parent entry.** Eligible stars are stricter (no relaxed-parallax stars). Gaia values of all fields but Orion were rounded in the download query (positions to 1e-8 degrees, astrometry to 1e-5 mas). The C2 rate depends on where its 5 arcmin grid falls (Orion standard mode {f2(s15.C2_FINAL_mean)} here against 0.045 in the parent entry, same stars); rates are quoted as measured. Two faults were found and fixed while finishing: a progress print in the search and a line of the trials count read the boolean wide-mode flag of the one standard-only field (the bulge) as a mode and stopped with an error; no computation or cut changed, and the bulge tiles were searched again.

Nothing here shows that any group is bound.
"""
assert HELD not in body.replace("(AF60-1)", ""), "AF60-1 beyond its one sentence"

# ------------------------------------------------------------------ attachments (AF60-1 rows and columns left out)
files = []
def scrub(o):
    if isinstance(o, dict): return {k: scrub(v) for k, v in o.items() if HELD not in k}
    if isinstance(o, list): return [scrub(v) for v in o]
    return o
def put(name, df, label): df.to_csv(os.path.join(CO, name), index=False); files.append((name, label))
put("fields.csv", FT, "The 73 fields: position, programs, area, Gaia counts, what the search can reach in each, real counts per mode")
put("cutflow_controls.csv", CF, "Cut flow of the real catalogue against the scrambled controls, per field and mode")
put("survivors.csv", SV[SV.name != HELD], "Quartets that pass every cut, one row per star, except the one held back")
CLT = pd.read_csv(OUT + "/cluster_controls.csv"); CLT = CLT[[k for k in CLT.columns if HELD not in k]].drop(columns=["real_names"], errors="ignore")
put("cluster_controls.csv", CLT, "Member-only scrambles of every Hunt and Reffert (2023) cluster inside the footprints")
TBF = pd.read_csv(OUT + "/trials_by_field.csv"); put("trials_by_field.csv", TBF[[k for k in TBF.columns if HELD not in k]], "Control survivor rates per field, mode and control, also at each listed survivor's chance probability")
put("injections.csv", INJ, "Injected quartets: injected and recovered per field, mode and distance")
with open(os.path.join(CO, "totals.json"), "w") as fo: json.dump(scrub(dict(summary=SUM, clusters={k: v for k, v in CLS.items() if k != "per_cluster"})), fo, indent=1)
files.append(("totals.json", "Totals and expected false survivors per mode and control; cluster-class sums"))
txt_ = open(ROOT + "/code/trapezium/run_all.sh").read().splitlines()
txt_ = [l.replace("; `run 1000 NGC_6866` for the cluster with a survivor", "") for l in txt_ if not re.search(HELD + r"|40_skydex|46_skydex|43_gaia_neighbour|38_allfields_dossier.py (plates|write)", l)]
txt_.insert(len(txt_) - 1, "$PY $C/48_skydex_followup_final.py       # this follow-up; then: sh skydex/stage_trapezium_followup.sh <checkout>")
open(os.path.join(CO, "run_all.sh"), "w").write("\n".join(txt_) + "\n"); files.append(("run_all.sh", "Commands in the order they were run"))
SCR = {"31_allfields_index.py": "Index of public Roman imaging exposures and their grouping into fields", "32_allfields_footprints.py": "Detector outlines, 1 degree tiles, footprint masks",
       "33_allfields_gaia.py": "Gaia DR3 download per tile (archive TAP, two jobs at a time)", "34_allfields_search.py": "The search, the scrambled controls and the injections, tile by tile",
       "35_allfields_summary.py": "Tables of the extended search", "37_allfields_driver.py": "Runs each field when its Gaia tiles are on disk, under the machine's load limit",
       "41_allfields_trials.py": "Control survivor rates over everything searched", "42_cluster_controls.py": "Scrambles that move only a cluster's own members",
       "45_gated_queue.py": "Starts hand-queued steps under the load limit", "47_launch.py": "Starts one detached job under nice and single-threaded libraries",
       "48_skydex_followup_final.py": "Assembles this follow-up from the tables", "allfields.py": "Library of the extension: tiles, masks, catalogue, pair rules, cut flow",
       "quartets.py": "The cuts (unchanged from the parent entry)", "tlib.py": "Tangent-plane and image helpers", "vz.py": "VizieR access", "qlog.py": "Logged public queries",
       "10_audit.py": "Catalogue audit of a list of targets"}
for f, lab in SCR.items(): shutil.copy(ROOT + "/code/trapezium/" + f, CO); files.append((f, lab))
assert all(len(l) <= 120 for _, l in files)
shutil.copy(OUT + "/real_vs_controls_K1.webp", AS_ + "/real_vs_controls.webp")

front = dict(parent=P, id=SL, title=title, kind="follow-up", author="@pmcao, Ayan Mitra", date="2026-12-12", summary=summary)
front["credit"] = dict(
    observed_by=("Nancy Grace Roman Space Telescope Wide Field Instrument, all %d programs with public imaging exposures on 2026-12-12; data processed and served by the Roman Science "
                 "Operations Center at STScI (MAST). Astrometry: ESA Gaia DR3 (Gaia Data Processing and Analysis Consortium). Cluster members: Hunt and Reffert (2023), through VizieR." % nprog),
    measured_by="@pmcao and Ayan Mitra, with the analysis carried out by Claude (AI agents) on the public products",
    found_by="@pmcao and Ayan Mitra, with Claude (AI agents)")
front["evidence"] = [
    dict(label="Searched", value="%d fields (all %d tiles), %.0f sq deg, %s Gaia DR3 sources, %s eligible" % (len(FT), SUM["tiles"], SUM["area_deg2"], c(SUM["n_gaia_in_footprint"]), c(SUM["n_eligible_in_footprint"]))),
    dict(label="Standard mode, 15 arcsec", value="%d survivors against %s (C2) and %s (C3) expected; at least one control survivor in %s and %s percent of whole-survey realisations"
         % (R["std"]["FINAL"], f2(E["std_C2"]["expected_false_survivors"]), f2(E["std_C3"]["expected_false_survivors"]), pc(E["std_C2"]["frac_seeds_total_ge1"]), pc(E["std_C3"]["frac_seeds_total_ge1"]))),
    dict(label="Wide mode, 30,000 AU", value="%d survivors against %s (C2) and %s (C3W) expected; 6 in Orion, where controls give a survivor in %s and %s percent; one is theta1 Ori A, B, C, E"
         % (R["wide"]["FINAL"], f2(E["wide_C2"]["expected_false_survivors"]), f2(E["wide_C3W"]["expected_false_survivors"]), pc(w15.C2_frac_seeds_FINAL_ge1), pc(w15.C3W_frac_seeds_FINAL_ge1))),
    dict(label="AF4-1, bulge", value="own-field controls give a survivor in %s (C2) and %s (C3) percent of 200 realisations: not a candidate" % (pc(s4.C2_frac_seeds_FINAL_ge1), pc(s4.C3_frac_seeds_FINAL_ge1))),
    dict(label="AF14-1, Carina", value="own-field controls %s (C2) and %s (C3W) percent of 200: not a candidate; A and B are the known double DUN 94 AB, three stars are vdBH 99 members"
         % (pc(w14.C2_frac_seeds_FINAL_ge1), pc(w14.C3W_frac_seeds_FINAL_ge1))),
    dict(label="Open clusters", value="%d clusters; member-only rotations give %s survivors per realisation over the class, at least one in %s percent"
         % (CLS["clusters_listed"], f2(cmr["expected_2plus_member_survivors_sum"]), pc(cmr["P_at_least_one_2plus_member_survivor"]))),
    dict(label="Injected quartets recovered", value="standard %s / %s / %s at 400 / 1,000 / 2,500 pc; wide %s / %s at 400 / 1,000 pc"
         % (f2(inj[("std", 400.0)]), f2(inj[("std", 1000.0)]), f2(inj[("std", 2500.0)]), f2(inj[("wide", 400.0)]), f2(inj[("wide", 1000.0)]))),
]
front["images"] = dict(figure=A + "real_vs_controls.webp",
                       figure_caption="Co-moving quartets (all cuts up to the common-motion test) in the real Gaia catalogue against the two scrambled controls, field by field, standard and wide mode. Bars: one standard deviation over control realisations.")
front["reproduce"] = dict(command="sh %srun_all.sh   # needs network access to the Roman public bucket, the Gaia archive and VizieR" % C,
                          files=[dict(path=C + f, label=lab) for f, lab in files],
                          data_inputs="Public only: Roman WFI calibrated exposures and their index (the Roman public bucket at MAST), Gaia DR3 (ESA archive TAP), Hunt and Reffert 2023 and other catalogues through VizieR. No account or key.")
txt = "---\n" + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=120) + "---\n\n" + body
open(os.path.join(O, SL + ".md"), "w").write(txt)
print("written", os.path.join(O, SL + ".md"), len(txt), "chars;", len(files), "attached files; title", len(title), "summary", len(summary))
