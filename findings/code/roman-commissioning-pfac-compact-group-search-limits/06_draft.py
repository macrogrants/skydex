import os, json, shutil
import numpy as np, pandas as pd
ID="roman-commissioning-pfac-compact-group-search-limits"
SRC=f"skydex/muse_compactgroups/{ID}"; ATT=os.path.join(SRC,"attach"); os.makedirs(ATT,exist_ok=True)
for f in ["montage10.webp","fig_real_vs_controls.webp","zoom_edge.webp"]:
    p=f"work/muse_compactgroups/figs/{f}"
    if os.path.exists(p): shutil.copy(p, os.path.join(SRC,f))
res=json.load(open("work/muse_compactgroups/group_summary.json")); p=res["P21"]; p22=res["P22"]
sec=json.load(open("work/muse_compactgroups/secondary_summary.json")); s49=sec["1049"]; s62=sec["1062"]
S=pd.read_csv("work/muse_compactgroups/system_verdicts_checked.csv") if os.path.exists("work/muse_compactgroups/system_verdicts_checked.csv") else pd.DataFrame()
npass=int((S.verdict=="PASS-GROUP").sum()) if len(S) else 0
nfail=int((S.verdict=="FAIL-ARTEFACT").sum()) if len(S) else 0
nsplit=int((S.verdict=="FAIL-SPLIT").sum()) if len(S) else 0
namb=int((S.verdict=="AMBIGUOUS").sum()) if len(S) else 0
nchecked=len(S)
chk=""; n_simbad=0; n_members=0; susp=[]
if os.path.exists("work/muse_compactgroups/pixel_verdicts_checked.csv"):
    V=pd.read_csv("work/muse_compactgroups/pixel_verdicts_checked.csv")
    U=V.drop_duplicates("sid"); n_members=len(U)
    n_simbad=int(U.simbad_10as.astype(str).str.contains("main_id").sum())
    if "known_group_suspect" in S.columns:
        susp=[int(x) for x in S[S.known_group_suspect].sysidx.tolist()]
    chk=f"SIMBAD matched {n_simbad} of {n_members} unique checked members within 10 arcsec; known-group-suspect groups (member or 60 arcsec centroid cone): {susp if susp else 'none'}."
    matched=U[U.simbad_10as.astype(str).str.contains("main_id")]
    ex="; ".join(f"sid {int(r.sid)}: {str(r.simbad_10as)[:180]}" for r in matched.itertuples()) if len(matched) else "no SIMBAD counterparts within 10 arcsec for checked members"
else:
    chk="catalogue checks not completed at draft time (see attached log)."; ex=""
for fn in ["grid_vs_C1.csv","system_verdicts_checked.csv","pixel_verdicts_checked.csv","summary.txt","simbad_log.txt","verify.csv","secondary_summary.json","group_summary.json"]:
    src=f"work/muse_compactgroups/{fn}"
    if os.path.exists(src): shutil.copy(src, os.path.join(ATT,fn))
for fn in ["grid_real_P21.csv","grid_real_P22.csv"]:
    src=f"work/muse_compactgroups/{fn}"
    if os.path.exists(src): shutil.copy(src, os.path.join(ATT,fn))
shutil.copy("work/muse_compactgroups/RULES.md", os.path.join(ATT,"RULES.md"))
with open(os.path.join(ATT,"minor_tables.txt"),"w") as fh:
    fh.write("### skydex_matches.csv (match.py 10 arcsec cones on unique members, existing index)\n")
    try: fh.write(open("work/muse_compactgroups/skydex_matches.csv").read())
    except Exception: fh.write("(none)\n")
    fh.write("\n### pixel_ranked_subset.csv (all P21 primary groups; cap 40 not reached)\n")
    try: fh.write(open("work/muse_compactgroups/pixel_ranked_subset.csv").read())
    except Exception: fh.write("(none)\n")
    fh.write("\n### secondary_groups_1049.csv (angular-only, ranked by Dmax; catalogue-only, not pixel-checked)\n")
    try: fh.write(open("work/muse_compactgroups/secondary_groups_1049.csv").read())
    except Exception: fh.write("(none)\n")
    fh.write("\n### secondary_groups_1062.csv (angular-only, ranked by Dmax; catalogue-only, not pixel-checked)\n")
    try: fh.write(open("work/muse_compactgroups/secondary_groups_1062.csv").read())
    except Exception: fh.write("(none)\n")
for s in ["01_verify.py","02_groups.py","02b_secondary.py","03_pixel.py","03b_zoom.py","03c_verdicts.py","04_summary.py","05_checks.py","06_draft.py","07_figs.py","30_stage.py","photlib.py","run_all.sh"]:
    shutil.copy(f"code/muse_compactgroups/{s}", os.path.join(ATT,s))
att=sorted(os.listdir(ATT))
repro="".join(f"  - path: findings/code/{ID}/{f}\n    label: attached file {f}\n" for f in att)
G=pd.read_csv("work/muse_compactgroups/grid_vs_C1.csv")
g=G[G.tier=="P21"].groupby("Dmaxbin",sort=False)[["real","C1_mean"]].sum()
pts_real="[0,%d],[20,%d]" % (int(g.loc["<20","real"]), int(g.loc["20-40","real"]))
pts_c1="[0,%.1f],[20,%.1f]" % (float(g.loc["<20","C1_mean"]), float(g.loc["20-40","C1_mean"]))
excess=p["primary"]-p["C1_mean"]
sigma=(excess/p["C1_sd"] if p["C1_sd"] else 0.0)
ul95=max(0.0,excess)+1.645*np.sqrt(max(p["primary"],1)+p["C1_sd"]**2)
maxcell=G[G.tier=="P21"].sort_values("sigma_C1",ascending=False).iloc[0] if len(G) else None
maxsig=f"{float(maxcell['sigma_C1']):.2f} sigma (real {int(maxcell['real'])}, Nbin {maxcell['Nbin']}, Dmax {maxcell['Dmaxbin']}, isolated {maxcell['isolated']}, z {maxcell['zbin']})" if maxcell is not None else "n/a"
md=f"""---
id: {ID}
name: 'Roman PFAC (program 1084): Hickson-style compact galaxy group (N>=4) search and its limits'
short_description: 'PFAC compact-group census (N>=4, photo-z): no excess over randomised-z controls; limits only'
claim: 'A statistical census of Hickson-style compact galaxy groups (at least four members) in the PFAC field (program 1084) using the wave-3 colour photo-z values finds no excess of photo-z-consistent compact groups over randomised-redshift controls. In the validated bright tier (F158<=21, z_phot 0.06-0.49, non-outlier colours; {p["Nraw"]} raw sources, {p["Ndedup"]} after collapsing <0.5 arcsec duplicates) the frozen primary definition (a connected component of primary-pair edges with 4-9 members, diameter <=40 arcsec, minimum pairwise separation >=1.5 arcsec, magnitude range <=3 mag, and surface density at least 20 times the tier field density) gives {p["primary"]} groups against {p["C1_mean"]:.1f}+/-{p["C1_sd"]:.1f} expected when photo-z values are permuted among the same positions (200 permutations): an excess of {excess:.1f} groups. The randomised-z control preserves spatial clustering exactly, so chance groups assembled from clustered pairs are the background it measures. All {p["primary"]} primary groups were pixel-checked (the frozen cap was 40): {npass} show at least four distinct galaxies at the catalogue positions, {namb} are ambiguous on a frozen 3-pixel offset criterion, and none is claimed here as a physical group, because distinct projected groups with similar photo-z occur at the randomised-z rate and no spectroscopic confirmation exists. A secondary angular-only census in COSMOS and the Euclid Deep Field South (no photo-z, catalogue-only) likewise shows no excess over magnitude-shuffled controls.'
claim_type: null-result
status: candidate
kind: galaxy-compact-group-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutouts:
  - src: findings/assets/{ID}/montage10.webp
    label: 'L3 F158 (left) and F106 (right) stamps for all pixel-checked PFAC primary compact groups ranked by diameter (red crosses = catalogue positions, sid labels); panel-truncated and cross-cell members are quant-checked in their own cell and in zooms'
  - src: findings/assets/{ID}/zoom_edge.webp
    label: 'Own-cell 71px zoom stamps for panel-truncated, edge and cross-cell members (red cross = catalogue position): centred galaxies confirm the truncated members except the two offset-fail members in the AMBIGUOUS groups'
  crosshair: false
  fov_arcsec: 30
  scale_label: 'Montage panels are per-group F158/F106 stamps of varying half-width (see attached verdicts)'
  figure: findings/assets/{ID}/fig_real_vs_controls.webp
  figure_caption: 'Real compact-group counts (first bar in each set) versus control means: PFAC randomised-z (200 permutations, same positions) matches the real count; displaced controls sit lower because they also destroy ordinary clustering. Secondary angular-only counts match magnitude-shuffled controls.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1084
- Roman WFI programs 1049 and 1062 (secondary angular-only census)
- DESI DR1 (via wave-3 photo-z training)
summary_rows:
- label: Photo-z input (wave-3, reused read-only)
  value: '54,088 extended sources; held-out NMAD 0.086, slope 0.24 (z 0.06-0.49)'
  dim: 'kNN colour estimator trained/tested on DESI in PFAC; valid only inside the training range and, for group matching, only in the bright tiers below'
- label: Primary group sample P21 (deduplicated)
  value: '{p["Nraw"]} raw -> {p["Ndedup"]} deduplicated sources'
  dim: 'z_phot [0.06,0.49], m_F158<=21, ncol>=3, not a colour outlier; <0.5 arcsec duplicates collapsed; secondary tier m<=22: {p22["Nraw"]} raw -> {p22["Ndedup"]} deduplicated'
- label: Primary groups, real vs randomised-z
  value: '{p["primary"]} real vs {p["C1_mean"]:.1f} +/- {p["C1_sd"]:.1f} randomised (excess {excess:.1f})'
  dim: '4-9 members, diameter <=40 arcsec, magnitude range <=3 mag, surface density >=20x field; displaced control {p["C2a_mean"]:.1f} +/- {p["C2a_sd"]:.1f} also destroys clustering; isolated {p["primary_iso"]} real vs {p["C1_iso_mean"]:.1f} randomised'
- label: Photo-z scatter sensitivity
  value: 'perturbed primary count {p.get("C3_sigma0.086_mean",0):.1f} +/- {p.get("C3_sigma0.086_sd",0):.1f} (sigma=0.086)'
  dim: 'adding Gaussian scatter of the held-out NMAD to each z_phot; approximate 95% upper bound on excess over randomised-z ~{ul95:.0f} groups'
- label: Pixel-checked groups (all of them, cap 40)
  value: '{nchecked} groups: {npass} PASS-GROUP, {nfail} FAIL-ARTEFACT, {nsplit} FAIL-SPLIT, {namb} AMBIGUOUS'
  dim: 'PASS means distinct projected galaxies at the crosses, not a common redshift; the randomised-z result shows such groups arise at the chance rate'
- label: Secondary angular-only census (catalogue-only)
  value: 'COSMOS {s49["primary"]} vs magnitude-shuffle {s49["D2_magshuffle_mean"]:.1f}; EDFS {s62["primary"]} vs {s62["D2_magshuffle_mean"]:.1f}'
  dim: 'sample2 catalogues, m_F158<=21, no photo-z and no extendedness (stars retained), no pixel verification; displaced controls {s49["D1_displaced_mean"]:.1f} and {s62["D1_displaced_mean"]:.1f}'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1084 (PFAC deep field), 1049 (COSMOS) and 1062 (Euclid Deep Field South demo field); data processed by the Roman Science Operations Center at STScI (MAST). DESI DR1 (NOIRLab Data Lab) supplied the wave-3 training redshifts.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1084 (wave-3 photo-z table reused read-only), 1049 and 1062 (PR 700 sample2 catalogues reused read-only)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: No photo-z-consistent compact-group excess over randomised-z controls in PFAC ({p["primary"]} vs {p["C1_mean"]:.1f} expected)
  plot:
    mode: scatter
    x_label: Diameter bin lower edge (arcsec)
    y_label: Primary groups (P21, all grid cells summed)
    series: [{{"label":"real","points":[{pts_real}]}},{{"label":"randomised-z mean","points":[{pts_c1}]}}]
reproduce:
  command: 'See attach/ scripts and run_all.sh in the attached code bundle; step 01 verifies the wave-3 photo-z table and the secondary catalogues read-only and the remaining steps rebuild every table in the bundle.'
  files:
{repro}---

## What was searched

This is a compact-group census: it asks whether at least four galaxies that form a compact system on the sky (diameter at most 40 arcsec) also have agreeing wave-3 photometric redshifts, a magnitude range within 3 mag, and a surface density at least 20 times the tier field density, more often than chance. It is the N>=4 extension of the PR 819 pair census and the PR 854 triplet census (exactly 3 galaxies), and it is distinct from the wave-1 cluster search PR 700 (red-sequence overdensities in a 90 arcsec aperture with at least 15 slice sources, no photo-z pair edges and no diameter requirement). Components with 10 or more members, or diameter above 40 arcsec, are reported as excluded-large systems and are not counted as compact groups here. The input is the wave-3 photo-z table for PFAC (54,088 extended sources), reused read-only after verification (attached verify.csv). The wave-3 estimator is a kNN in colour space trained on DESI galaxies and tested on held-out DESI galaxies at z=0.06-0.49: bias +0.033, NMAD 0.086, correlation 0.50, slope 0.24, permuted-redshift control NMAD 0.094, a weak prior valid only inside the training range.

## Sample and group definition (frozen before counting)

Frozen rules were written on 2026-12-13 before any group was counted (attached RULES.md). Because the kNN estimator can only emit z_phot inside its training range (full table 0.067-0.463), group counting uses tier P21: z_phot in [0.06,0.49], F158<=21, at least 3 colours, not a colour outlier, {p["Nraw"]} raw sources, collapsed to {p["Ndedup"]} after removing <0.5 arcsec duplicate detections (following PR 854). A primary compact group is a connected component of the PR 819 primary-pair graph (every edge 1.5-20 arcsec, projected separation <=100 kpc at the pair mean photo-z, |dz| <= 2x0.086x(1+z)) with 4-9 members, diameter (maximum pairwise separation) <=40 arcsec, minimum pairwise separation >=1.5 arcsec, magnitude range <=3.0 mag (the Hickson within-3-mag rule), and member surface density N/(pi R_G^2) at least 20 times the tier field density, where R_G is the maximum centroid-to-member distance and the mean surface brightness mu_G is reported per group (the classic Hickson mu_G<=26 criterion is a low-redshift photographic criterion and is not used as a gate at z~0.25, where these groups have mu_G 25.2-26.7 by construction; see attached verdicts). The Hickson isolation idea is reported as a sub-flag: no other tier member within 3 R_G of the centroid with magnitude <= brightest+3. The complete frozen grid (member count [4,5,6-9] x diameter [<20,20-40] arcsec x isolation x z-mean [0.06,0.20,0.35,0.49], 36 cells) was counted in full for P21 and for the secondary m<=22 tier ({p22["Ndedup"]} deduplicated; labelled magnitude-extrapolated).

## Real against controls (the headline result)

In deduplicated P21 there are {p["spatial_pairs_lt40"]} spatial pairs within 40 arcsec and {p["comps_ge4"]} primary-graph components with at least 4 members. Of those, {p["N_ge10"]} have >=10 members and {p["Dmax_gt40"]} have diameter >40 arcsec (overlapping diagnostics; see summary.txt), leaving {p["primary"]} primary compact groups ({p["primary_iso"]} isolated). The randomised-z control (200 permutations of z_phot among the fixed deduplicated positions, preserving clustering, magnitudes, geometry and the z_phot distribution exactly, the relevant null because chance groups assembled from clustered pairs are the background) gives {p["C1_mean"]:.1f} +/- {p["C1_sd"]:.1f} primary groups (maximum {p["C1_max"]}): excess {excess:.1f} groups. Displaced-position controls (per-source 300 arcsec displacements, 20 realisations: {p["C2a_mean"]:.1f} +/- {p["C2a_sd"]:.1f}) sit far below, but they destroy galaxy clustering below 300 arcsec as well, so they measure clustering, not groups specifically. No P21 grid cell reaches the frozen 3.5-sigma trial threshold (largest: {maxsig}; see attached grid_vs_C1.csv). Perturbing each z_phot by Gaussian scatter 0.086 (200 realisations) moves the primary count to {p.get("C3_sigma0.086_mean",0):.1f} +/- {p.get("C3_sigma0.086_sd",0):.1f}. The approximate 95% upper bound on a true excess over the randomised-z rate is ~{ul95:.0f} groups in P21. The secondary m<=22 tier: {p22["primary"]} real vs {p22["C1_mean"]:.1f} +/- {p22["C1_sd"]:.1f} randomised-z (displaced {p22["C2a_mean"]:.1f} +/- {p22["C2a_sd"]:.1f}; isolated {p22["primary_iso"]} vs {p22["C1_iso_mean"]:.1f}). In short, with NMAD 0.086 and slope 0.24 this photo-z cannot identify physical compact groups statistically in PFAC; individual projected groups exist (below) but at the chance assembly rate.

## Secondary angular-only census (COSMOS and EDFS, catalogue-only)

Using the PR 700 sample2 catalogues cut at F158<=21 ({s49["N_mle21"]} sources in COSMOS program 1049, {s62["N_mle21"]} in EDFS program 1062; no photo-z, no cell positions, no extendedness, so stars are retained and no pixel verification was attempted, both stated limits), the same angular gates (4-9 members, diameter <=40 arcsec, magnitude range <=3 mag, surface density >=20x field, edges 1.5-20 arcsec) give {s49["primary"]} groups in COSMOS and {s62["primary"]} in EDFS. Magnitude-shuffled controls (200 permutations of F158 magnitudes among fixed positions, the available analogue of randomised-z; positions and clustering preserved) give {s49["D2_magshuffle_mean"]:.1f} +/- {s49["D2_magshuffle_sd"]:.1f} (COSMOS) and {s62["D2_magshuffle_mean"]:.1f} +/- {s62["D2_magshuffle_sd"]:.1f} (EDFS): no excess. Displaced controls (300 arcsec, 20 realisations) give {s49["D1_displaced_mean"]:.1f} and {s62["D1_displaced_mean"]:.1f}, lower because they destroy clustering. No randomised-z control is possible without redshifts and none is pretended; no secondary system is claimed, and the ranked secondary lists are attached in minor_tables.txt as projected angular systems at the control rate.

## Pixel verification

All {p["primary"]} P21 primary groups were pixel-checked (frozen cap 40, not reached, so no truncation). Per member, own-cell F158 stamp quant measures (peak offset <=3 px, r=5 px aperture S/N>=5) and F158/F106 panels were inspected, with own-cell zooms for panel-truncated and cross-cell members. Verdicts: {npass} PASS-GROUP, {nfail} FAIL-ARTEFACT, {nsplit} FAIL-SPLIT, {namb} AMBIGUOUS. The two AMBIGUOUS groups each have one member whose peak offset is 3.6 px, above the frozen 3 px criterion (groups 4 and 8 in the attached verdicts). PASS confirms distinct projected galaxies, not a common redshift; given the randomised-z result none is claimed as a physical group. Per-group evidence (diameter, minimum separation, R_G, magnitude range, mu_G, surface-density ratio, dz range, isolation, members, verdict, colour differences, latent applicability) is in the attached system and pixel verdict tables; members are multi-visit linked catalogue sources, with the latent-image test NOT_APPLICABLE for ncov_F158>=2 members and NOT_CHECKED for single-visit members (stated per row; no claim rests on a single visit).

## Catalogue checks

{chk} Matches within 10 arcsec: {ex}. Centroid cones of 60 arcsec find SIMBAD ClG/CGG counterparts for groups {susp if susp else 'none'} (see attached log for the exact identifications); such groups are flagged KNOWN-GROUP-SUSPECT and are not claimed in any case. Skydex index cones (10 arcsec, existing index at the version recorded in RULES.md) are in the attached minor_tables.txt; PR 700 candidate overlaps (centroid within 90 arcsec of a candidates3_1084 position) and PR 854 member overlaps and muse_mergers 1084 overlaps are flagged per group/member in the attached checked verdict tables.

## What was not checked / limits

- Photo-z extrapolation is the limiting factor: slope 0.24, permuted-z NMAD 0.094 vs real 0.086, z_phot bounded in [0.067,0.463] by construction. No z>0.5 validation exists, and the m<=22 tier is labelled magnitude-extrapolated throughout.
- The secondary census is angular-only and catalogue-only: no photo-z, no extendedness (stars retained in sample2), no cell pixel verification (sample2 carries no cell or x,y), and its field-density denominator uses a bounding-rectangle footprint. It is a control-rate statement, not a candidate list.
- Pixel verification covers the P21 primary tier only (all {p["primary"]} groups). P22 groups and excluded-large components were not individually imaged.
- No injection test: the census is a deterministic count against permuted/displaced/scattered controls; a physical-group injection would need true redshifts this field does not have for these sources.
- SIMBAD coverage is incomplete at these magnitudes; absence of a match is not evidence of novelty. NED was not checked (SIMBAD path worked; recorded as not checked in RULES.md). VizieR was not checked.
- Deduped counts are not directly comparable in absolute terms to PR 819 raw pair counts (duplicates collapsed here); the excess test principle is unchanged because controls share the same deduplicated list.

## Reproduce

The attached bundle contains the frozen rules, verification, PFAC group-counting and control, secondary angular census, pixel, summary, catalogue-check, figure and draft scripts (run_all.sh rebuilds every table), plus reduced tables (grid counts real and vs controls, per-group and per-member pixel verdicts with catalogue checks, secondary summary, summaries, verification, SIMBAD log). Full component lists are in the repository work tables but not bundled beyond the reduced tables named here; run_all.sh rebuilds them starting from the wave-3 photo-z table and the PR 700 sample2 catalogues verified read-only in step 01. L3 coadd images are not bundled; the pixel scripts range-read only the needed sky cells and delete them after rendering stamps.
"""
open(os.path.join(SRC,ID+".md"),"w").write(md)
print("wrote entry",len(md),"attach",att,"short len",len("PFAC compact-group census (N>=4, photo-z): no excess over randomised-z controls; limits only"))
