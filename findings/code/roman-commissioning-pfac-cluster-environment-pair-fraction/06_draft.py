import os, json, shutil
import numpy as np, pandas as pd
ID="roman-commissioning-pfac-cluster-environment-pair-fraction"
SRC=f"skydex/muse_clusterpairs/{ID}"; ATT=os.path.join(SRC,"attach"); os.makedirs(ATT,exist_ok=True)
from PIL import Image
for src,dst in [("work/muse_clusterpairs/pixel_montage16.png","montage16.webp"),("work/muse_clusterpairs/figs/fig_real_vs_C1_P21.png","fig_real_vs_C1.webp"),("work/muse_clusterpairs/figs/fig_env_P21.png","fig_env.webp")]:
    if os.path.exists(src):
        im=Image.open(src).convert("RGB"); im.save(os.path.join(SRC,dst),quality=82)
for fn in ["env_fractions.csv","stratified.csv","diag_perenv.csv","offset_apertures.csv","system_verdicts.csv","pixel_verdicts_checked.csv","summary.txt","simbad_log.txt","verify.csv","RULES.md","secondary1061.json","planted.json"]:
    shutil.copy(f"work/muse_clusterpairs/{fn}", os.path.join(ATT,fn))
with open(os.path.join(ATT,"minor_tables.txt"),"w") as fh:
    fh.write("### skydex_matches.csv (match.py 10 arcsec cones, existing index)\n")
    try: fh.write(open("work/muse_clusterpairs/skydex_matches.csv").read())
    except Exception: fh.write("(none)\n")
    fh.write("\n### systems_core.csv\n"+open("work/muse_clusterpairs/systems_core.csv").read())
    fh.write("\n### clusters_used.csv\n"+open("work/muse_clusterpairs/clusters_used.csv").read())
for s in ["01_verify.py","02_envpairs.py","02b_diag1061.py","03_pixel.py","03b_zoom.py","03c_verdicts.py","04_summary.py","05_checks.py","06_draft.py","07_figs.py","30_stage.py","photlib.py","run_all.sh"]:
    shutil.copy(f"code/muse_clusterpairs/{s}", os.path.join(ATT,s))
att=sorted(os.listdir(ATT))
repro="".join(f"  - path: findings/code/{ID}/{f}\n    label: attached file {f}\n" for f in att)
F=pd.read_csv("work/muse_clusterpairs/env_fractions.csv"); p21=F[F.tier=="P21"].set_index("env")
S=pd.read_csv("work/muse_clusterpairs/system_verdicts.csv")
npass=int((S.verdict=="PASS-DISTINCT").sum()); nfail=int((S.verdict=="FAIL-ARTEFACT").sum()); nsplit=int((S.verdict=="FAIL-SPLIT").sum()); namb=int((S.verdict=="AMBIGUOUS").sum())
def g(e):
    r=p21.loc[e]; return f"{int(r.primary_pairs)} pairs on {int(r.Ngal)} galaxies ({r.pairs_per_gal:.3f} +/- {r.pairs_per_gal_err:.3f} pairs per galaxy; involved fraction {r.involved_frac:.2f}) against within-environment randomised-z {r.C1env_mean:.1f} +/- {r.C1env_sd:.2f} (excess {r.C1env_excess:+.1f})"
pts=",".join(str([i,int(p21.loc[e,"primary_pairs"])]) for i,e in enumerate(["CORE","NEAR","MID","FIELD"]))
pts2=",".join(str([i,round(float(p21.loc[e,"C1env_mean"]),1)]) for i,e in enumerate(["CORE","NEAR","MID","FIELD"]))
md=f"""---
id: {ID}
name: "Roman PFAC (program 1084): close galaxy-pair fraction versus cluster environment"
short_description: "PFAC pair fraction by clustercentric radius: raw core excess is density; no randomised-z excess in any environment"
claim: "Using the wave-3 PFAC photo-z table (program 1084) with the frozen PR 819 pair definition, the close-pair fraction is measured separately inside and outside the three verified PFAC clusters ([SPD2011] 11001, NSC J173609+723758, NSC J174442+734146; jellyfish-wave centres). In the validated bright deduplicated tier (2267 sources; frozen rules attached) the raw pair rate rises toward the cores - CORE: {g("CORE")}; NEAR (180-600 arcsec): {g("NEAR")}; MID (600-1800 arcsec): {g("MID")}; FIELD (at least 1800 arcsec from every frozen centre): {g("FIELD")} - but the excess over randomised-z controls computed within each environment is zero in CORE and within about one sigma elsewhere, and the secondary m<=22 tier agrees. The raw core-field difference is a spatial-density effect: every spatial 1.5-20 arcsec pair in CORE, NEAR and FIELD already passes the photo-z cuts (31/31, 56/56, 129/129), because the photo-z values are concentrated near 0.29 (medians 0.290-0.294 per environment) against a dz tolerance of about 0.22. With this photo-z the test therefore cannot separate true cluster pairs from projected clustered neighbours: the measured fractions and excess upper bounds are the deliverable, and no environment-dependent physical-pair enhancement or suppression is claimed. Pixel checks of all 16 CORE systems find {npass} PASS-DISTINCT, {nsplit} FAIL-SPLIT, {nfail} FAIL-ARTEFACT and {namb} AMBIGUOUS (attached verdicts); known-group SIMBAD flags are recorded per member and no system is claimed as a new object."
claim_type: null-result
status: candidate
kind: galaxy-pair-environment-measurement
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: data-plot
images:
  cutout: null
  cutouts:
  - src: findings/assets/{ID}/montage16.webp
    label: "L3 F158 (left) and F106 (right) stamps for all 16 CORE-environment primary systems (red crosses = catalogue positions, sid labels), ranked by minimum separation; wide systems are truncated in the panel and completed by own-cell member zooms in the work tables"
  - src: findings/assets/{ID}/fig_env.webp
    label: "Pairs per galaxy by environment (P21): real (points) against within-environment randomised-z and displaced-position controls (left), and real against randomised-z counts (right); the raw rate rises to the cores while the randomised-z counts match the real counts"
  crosshair: false
  fov_arcsec: 30
  scale_label: "Montage panels are per-system F158/F106 stamps of varying half-width (see attached verdicts)"
  figure: findings/assets/{ID}/fig_real_vs_C1.webp
  figure_caption: "Real in-bin primary pairs (blue) versus within-environment randomised-z means (orange) by environment, P21 tier: the randomised-z control matches the real counts in every environment, including CORE."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1084
- DESI DR1 (via wave-3 photo-z training)
- "[SPD2011] 11001"
- NSC J173609+723758
- NSC J174442+734146
summary_rows:
- label: Environments (frozen, angular)
  value: "CORE r<180 arcsec; NEAR 180-600; MID 600-1800; FIELD >=1800 (nearest of 3 verified PFAC cluster centres)"
  dim: "No cluster redshift is verified in the frozen centre list, so no physical radius or cluster-z window is used; r_proj uses the pair photo-z mean as in PR 819"
- label: P21 deduplicated sample by environment
  value: "CORE 83, NEAR 320, MID 1136, FIELD 728 galaxies (2267 total)"
  dim: "PR 819 P21 tier (2431 raw) with <0.5 arcsec duplicate detections collapsed; raw primary count 395, deduplicated 353"
- label: Raw pairs per galaxy (P21)
  value: "{p21.loc[chr(67)+chr(79)+chr(82)+chr(69),chr(112)+chr(97)+chr(105)+chr(114)+chr(115)+chr(95)+chr(112)+chr(101)+chr(114)+chr(95)+chr(103)+chr(97)+chr(108)]:.3f} CORE vs {p21.loc[chr(70)+chr(73)+chr(69)+chr(76)+chr(68),chr(112)+chr(97)+chr(105)+chr(114)+chr(115)+chr(95)+chr(112)+chr(101)+chr(114)+chr(95)+chr(103)+chr(97)+chr(108)]:.3f} FIELD"
  dim: "Poisson errors only on the ratio; this raw difference is expected from the higher galaxy density in core apertures and is not a physical-pair enhancement"
- label: Excess over within-environment randomised-z
  value: "CORE {p21.loc[chr(67)+chr(79)+chr(82)+chr(69),chr(67)+chr(49)+chr(101)+chr(110)+chr(118)+chr(95)+chr(101)+chr(120)+chr(99)+chr(101)+chr(115)+chr(115)]:+.1f} pairs; NEAR {p21.loc[chr(78)+chr(69)+chr(65)+chr(82),chr(67)+chr(49)+chr(101)+chr(110)+chr(118)+chr(95)+chr(101)+chr(120)+chr(99)+chr(101)+chr(115)+chr(115)]:+.1f}; MID {p21.loc[chr(77)+chr(73)+chr(68),chr(67)+chr(49)+chr(101)+chr(110)+chr(118)+chr(95)+chr(101)+chr(120)+chr(99)+chr(101)+chr(115)+chr(115)]:+.1f}; FIELD {p21.loc[chr(70)+chr(73)+chr(69)+chr(76)+chr(68),chr(67)+chr(49)+chr(101)+chr(110)+chr(118)+chr(95)+chr(101)+chr(120)+chr(99)+chr(101)+chr(115)+chr(115)]:+.1f}"
  dim: "200 permutations of photo-z within each environment; 95% excess upper bounds in attached env_fractions.csv (CORE about 9 pairs)"
- label: Pixel-checked CORE systems
  value: "16 systems: {npass} PASS-DISTINCT, {nsplit} FAIL-SPLIT, {nfail} FAIL-ARTEFACT, {namb} AMBIGUOUS"
  dim: "PASS means distinct galaxies at catalogue positions, not a common redshift; known-group flags per member in attached tables"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1084 (PFAC deep field); data processed by the Roman Science Operations Center at STScI (MAST). Spectroscopic redshifts for the wave-3 training: DESI DR1 (NOIRLab Data Lab). Cluster centres: wave-1 cluster peaks with SIMBAD nearest ClG names (jellyfish frozen list)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, program 1084 (wave-3 photo-z table reused read-only)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Cluster-environment pair fractions measured in PFAC: raw core rate higher, randomised-z excess zero in every environment (test has no discriminating power with this photo-z)"
  plot:
    mode: scatter
    x_label: Environment (0=CORE,1=NEAR,2=MID,3=FIELD)
    y_label: In-bin primary pairs (P21 deduplicated)
    series: [{{"label":"real","points":[{pts}]}},{{"label":"within-env randomised-z mean","points":[{pts2}]}}]
reproduce:
  command: "See attach/ scripts and run_all.sh in the attached code bundle; step 01 verifies the wave-3 photo-z table read-only and the remaining steps rebuild every table in the bundle."
  files:
{repro}---

"""
md+=f"""
## What was measured and why it is distinct

PR 819 (muse_galaxypairs) measured the field-wide PFAC close-pair fraction and found no excess over randomised-z controls (395 raw pairs). This entry splits the same frozen measurement by clustercentric environment around the three verified PFAC clusters, asking whether the close-pair fraction is enhanced or suppressed in cluster cores at fixed magnitude and photo-z agreement. It is distinct from the wave-2 jellyfish search (member morphology in 19 clusters, PR 746) and from muse_mergers (morphology ranking, no photo-z or environment split, PR 741). The headline answer, stated plainly: the raw pair rate per galaxy is higher in the core apertures, but at exactly the rate expected from the higher spatial density and the concentrated photo-z distribution; there is no measurable photo-z-consistent excess in any environment, and with the wave-3 photo-z this test cannot in principle separate physical cluster pairs from projected clustered neighbours (see Limits).

## Sample, environments and pair definition (frozen before counting)

Frozen rules (attached RULES.md, 2026-12-12 20:33 UTC, before any environment pair was counted) reuse the PR 819 tiers and pair definition exactly: P21 primary (z_phot 0.06-0.49, F158<=21, at least 3 colours, not a colour outlier; 2431 raw sources) and P22 secondary (m<=22; 7722 raw), pairs at 1.5-20 arcsec with r_proj<=100 kpc at the pair mean photo-z and |dz|<=2x0.086x(1+z_mean). Two stated deviations: environments are assigned per galaxy by angular separation to the nearest of the three frozen PFAC cluster centres (jellyfish-wave list, machine-copied; CORE <180, NEAR 180-600, MID 600-1800, FIELD >=1800 arcsec; pairs counted in-bin only, cross-bin pairs reported separately: 3 in P21), and <0.5 arcsec duplicate detections are collapsed before counting (P21 2431 to 2267 sources, primary pairs 395 to 353; raw counts are in the attached tables so the difference is visible). No cluster redshift is verified for these three clusters (SIMBAD Harvard TAP probes on 2026-12-12, control NGC 6543 returned, gave the ClG entries with no usable redshift column), so environments are angular, there is no cluster-z membership window, and physical core radii may differ between clusters. COSMOS (1049) clusters are excluded from the primary measurement because no validated photo-z table exists for that field; the field control is the PFAC far-field bin plus offset core-size apertures (attached offset_apertures.csv; several offsets fall off the PFAC footprint and are recorded with zero galaxies, and one retained aperture lies about 610 arcsec from a true centre and is identifiable in the table by its coordinates).

## Real against controls, per environment

"""
md+=f"""Raw P21 deduplicated pairs per galaxy rise toward the centres (CORE {p21.loc[chr(67)+chr(79)+chr(82)+chr(69),chr(112)+chr(97)+chr(105)+chr(114)+chr(115)+chr(95)+chr(112)+chr(101)+chr(114)+chr(95)+chr(103)+chr(97)+chr(108)]:.3f} +/- {p21.loc[chr(67)+chr(79)+chr(82)+chr(69),chr(112)+chr(97)+chr(105)+chr(114)+chr(115)+chr(95)+chr(112)+chr(101)+chr(114)+chr(95)+chr(103)+chr(97)+chr(108)+chr(95)+chr(101)+chr(114)+chr(114)]:.3f}, FIELD {p21.loc[chr(70)+chr(73)+chr(69)+chr(76)+chr(68),chr(112)+chr(97)+chr(105)+chr(114)+chr(115)+chr(95)+chr(112)+chr(101)+chr(114)+chr(95)+chr(103)+chr(97)+chr(108)]:.3f} +/- {p21.loc[chr(70)+chr(73)+chr(69)+chr(76)+chr(68),chr(112)+chr(97)+chr(105)+chr(114)+chr(115)+chr(95)+chr(112)+chr(101)+chr(114)+chr(95)+chr(103)+chr(97)+chr(108)+chr(95)+chr(101)+chr(114)+chr(114)]:.3f}; involved-galaxy fractions {p21.loc[chr(67)+chr(79)+chr(82)+chr(69),chr(105)+chr(110)+chr(118)+chr(111)+chr(108)+chr(118)+chr(101)+chr(100)+chr(95)+chr(102)+chr(114)+chr(97)+chr(99)]:.2f} vs {p21.loc[chr(70)+chr(73)+chr(69)+chr(76)+chr(68),chr(105)+chr(110)+chr(118)+chr(111)+chr(108)+chr(118)+chr(101)+chr(100)+chr(95)+chr(102)+chr(114)+chr(97)+chr(99)]:.2f}), and the full-S galaxy density confirms the core apertures are dense (980 of 54088 S sources in the three r<180 arcsec discs). Against the headline control - 200 permutations of photo-z within each environment, preserving positions, clustering and each bin marginal distribution - the excess is CORE {p21.loc[chr(67)+chr(79)+chr(82)+chr(69),chr(67)+chr(49)+chr(101)+chr(110)+chr(118)+chr(95)+chr(101)+chr(120)+chr(99)+chr(101)+chr(115)+chr(115)]:+.1f} pairs (control {p21.loc[chr(67)+chr(79)+chr(82)+chr(69),chr(67)+chr(49)+chr(101)+chr(110)+chr(118)+chr(95)+chr(109)+chr(101)+chr(97)+chr(110)]:.1f}), NEAR {p21.loc[chr(78)+chr(69)+chr(65)+chr(82),chr(67)+chr(49)+chr(101)+chr(110)+chr(118)+chr(95)+chr(101)+chr(120)+chr(99)+chr(101)+chr(115)+chr(115)]:+.1f}, MID {p21.loc[chr(77)+chr(73)+chr(68),chr(67)+chr(49)+chr(101)+chr(110)+chr(118)+chr(95)+chr(101)+chr(120)+chr(99)+chr(101)+chr(115)+chr(115)]:+.1f}, FIELD {p21.loc[chr(70)+chr(73)+chr(69)+chr(76)+chr(68),chr(67)+chr(49)+chr(101)+chr(110)+chr(118)+chr(95)+chr(101)+chr(120)+chr(99)+chr(101)+chr(115)+chr(115)]:+.1f}; the 95% excess upper bound in CORE is about 9 pairs on 83 galaxies. The global-permutation diagnostic and the displaced-position control (which destroys clustering; CORE mean {p21.loc[chr(67)+chr(79)+chr(82)+chr(69),chr(67)+chr(50)+chr(97)+chr(95)+chr(109)+chr(101)+chr(97)+chr(110)]:.1f}) are in attached env_fractions.csv, as are the env by z-mean and env by theta stratified tables (no cell approaches the frozen 3.5-sigma single-cell threshold; the largest deviations are in P22 at 2.4 sigma and below and are reported, not claimed) and the per-cluster CORE breakdown (9-12 primary pairs in each of the three cores, on 26-30 galaxies each). A planted-pair code test recovers 200/200 synthetic 10-arcsec same-z pairs through the counter. The secondary m<=22 tier shows the same pattern (CORE excess -0.5 pairs against within-environment randomised-z).

"""
md+=f"""
## Why the randomised-z test is empty here (the central caveat)

In P21, every spatial pair at 1.5-20 arcsec passes the dz and r_proj cuts in CORE (31/31), NEAR (56/56) and FIELD (129/129), and 134/136 in MID. The photo-z medians per environment are 0.290-0.294 with IQR about 0.25-0.32, against a tolerance |dz|<=about 0.22: permuting photo-z almost never changes a pass into a fail (control sd 0.0-0.9 pairs). This is the PR 819 photo-z limitation (held-out NMAD 0.086, regression slope 0.24, permuted-z NMAD 0.094) expressed per environment: z agreement within 2U is nearly guaranteed for any two P21 galaxies, clustered or not, in cores or in the field. Consequently (a) the raw core-field pair-rate difference measures galaxy density and clustering, not physical pairing; (b) a genuine physical-pair enhancement in cores, if present at the few-pair level, is below the stated excess upper bounds and could not be isolated with this photo-z; (c) projection is uncontrolled - core apertures contain foreground and background galaxies whose photo-z agree by construction of the tolerance. Spectroscopic redshifts or a validated cluster membership window around a verified cluster redshift would be required for a sharper test; neither exists for these fields in the products searched.

## Pixel verification of the ranked CORE subset

All 16 deduplicated CORE primary systems (31 in-bin pairs; systems of 2-4 galaxies across the three clusters) were checked in L3 F158/F106 stamps, ranked by minimum separation as frozen (attached montage; own-cell member zooms for panel-truncated members are in the work tables). Verdicts: {npass} PASS-DISTINCT, {nsplit} FAIL-SPLIT, {nfail} FAIL-ARTEFACT, {namb} AMBIGUOUS (per-system notes attached). PASS means distinct galaxies at the catalogue crosses, not a common redshift, and given the control result most of these are chance clustered projections; one CORE system (sids 2378651/2378678) is the same projected pair already listed in PR 819 and is not re-claimed. Members are multi-visit linked catalogue sources; the latent-image test is NOT_APPLICABLE for ncov_F158>=2 members and NOT_CHECKED for single-visit members (per row attached; in this CORE subset only 2 of 42 members are NOT_APPLICABLE). SIMBAD cones (Harvard TAP, 10 arcsec, control first, 2026-12-12) and Skydex index cones are attached with a KNOWN-GROUP flag on any member matched to a ClG entry; mergers-catalogue dedupe at 10 arcsec is in the attached checked table. No system is claimed here as a new object or a known-group discovery.

## Abell 3128 (1061): scope statement with numbers

A dz-consistent pair fraction for Abell 3128 is not feasible with validated products: program 1061 has no wave-3-style 5-filter photo-z table (its sample2 catalogue carries F158, one short filter and F184 only), and the PFAC-trained estimator cannot be applied to it as a validated measurement. As a clearly labelled projection-only diagnostic (attached secondary1061.json), the angular close-neighbour rate (1.5-20 arcsec, m_F158 19-23, no dz cut) is 11.88 pairs per galaxy inside r<600 arcsec of the ACT-CL J0330.9-5228 centre vs 6.29 pairs per galaxy at r>780 arcsec within the same footprint - again a density statement, with no dz, membership or physical-separation meaning. The frozen +/-3600 arcsec offset apertures contain zero galaxies (the 1061 catalogue footprint spans only about 4460x3640 arcsec), so no offset control exists for 1061; this is recorded as a failed feasibility check, not silently dropped.

## What was not checked / limits

- No cluster redshifts, distances or membership windows (see above); environment comparisons mix clusters of possibly different physical core sizes and include projected interlopers.
- FIELD here means at least 1800 arcsec from these three centres only; PFAC contains other structures, so FIELD is a far-field sample, not a certified empty field (its spatial pair rate is indeed higher than MID).
- Photo-z discriminating power is essentially nil at the frozen tolerance (above); excess upper bounds (about 9-19 pairs per environment in P21) are the quantitative deliverable, not a detection of enhancement or suppression.
- Pixel verification covers CORE systems only (16/16, by the frozen rule); NEAR, MID and FIELD systems were counted but not imaged.
- NED and VizieR were not queried (SIMBAD plus Skydex plus mergers dedupe only); SIMBAD non-matches at these magnitudes are not evidence of novelty.
- Only a minority of the 12 offset apertures land on the PFAC footprint with galaxies in P21, so the offset-aperture control is weak; the within-environment randomised-z control is the headline null.
"""
open(os.path.join(SRC,ID+".md"),"w").write(md)
print("draft written",ID,"pass split fail amb",npass,nsplit,nfail,namb)
