import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, shutil
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_lmcbar"); S=os.path.join(ROOT,"skydex/muse_lmcbar")
ID="roman-lmc-bar-disc-cmd-census-measurement"; D=os.path.join(S,ID); os.makedirs(D,exist_ok=True)
reg=pd.read_csv(os.path.join(W,"regional_counts.csv")); bvr=pd.read_csv(os.path.join(W,"bar_vs_rot90.csv"))
glob=pd.read_csv(os.path.join(W,"global_controls.csv")); matched=pd.read_csv(os.path.join(W,"matched_radius_bar_rot.csv"))
chi=pd.read_csv(os.path.join(W,"chi2_tests.csv")); det=pd.read_csv(os.path.join(W,"per_detector_counts.csv")); halves=pd.read_csv(os.path.join(W,"bar_halves.csv"))
def R(nm): return reg[reg.region==nm].iloc[0]
bar=R("ellipse_bar_a035"); rot=R("ellipse_rot90_a035"); rot45=R("ellipse_rot45_a035"); whole=R("whole_field")
def B(box,col): return float(bvr[bvr.box==box][col].iloc[0])
m030=matched[(matched.annulus=="r015_030")]
def M(box,col):
    s=m030[m030.box==box]; return float(s[col].iloc[0]) if len(s) else np.nan
lines=[]
for regionname,nm in [("Bar ellipse (PA121.26, a=0.35, q=0.54, C_lit)","ellipse_bar_a035"),("Rotated +90 ellipse (PA211.26)","ellipse_rot90_a035"),("Rotated +45 ellipse (PA166.26)","ellipse_rot45_a035"),("Whole field","whole_field")]:
    r=R(nm); lines.append(f"- **{regionname}:** parentP {int(r.n_parentP)}, hull area {r.hull_area_deg2_approx:.3f} deg2 (approx), density {r.surfden_parentP_per_deg2_approx:.0f}/deg2, G {int(r.n_G)} ({r.frac_G:.4f}), H {int(r.n_H)}/{int(r.n_parentP_Hwin)} ({r.frac_H_inwin:.4f}), H-rededge {int(r.n_Hrededge)} ({r.frac_Hred_inwin:.4f}), RC-core {int(r.n_RCcore)}/{int(r.n_parentP_RCwin)} ({r.frac_RC_inwin:.4f})")
region_lines="\n".join(lines)
ann_lines=[]
for nm in ["circann_lit_r0_015","circann_lit_r015_030","circann_lit_r030_045","circann_lit_r045_060","circann_lit_r_gt060"]:
    r=R(nm); ann_lines.append(f"- {nm}: parentP {int(r.n_parentP)}, density {r.surfden_parentP_per_deg2_approx:.0f}/deg2, G fraction {r.frac_G:.4f}, H in-window {r.frac_H_inwin:.4f}, RC-core {r.frac_RC_inwin:.4f}")
ann_text="\n".join(ann_lines)
gp=glob[glob.tier=="P"].iloc[0]; gs=glob[glob.tier=="S"].iloc[0]
md=f"""---
id: {ID}
name: "Roman commissioning LMC field (1018/1006): bar-vs-disc density and CMD slice census within one field, with footprint limits"
short_description: "LMC bar-vs-disc slice census (1018/1006): HB fraction equal bar vs rotated; other differences footprint-confounded"
claim: "A catalogue-level bar-versus-disc census was measured in the Roman LMC field (program 1018 F146 plus program 1006 colours) with geometry and boxes frozen on 2026-12-12 before any regional CMD count, reusing read-only the whole-field RGB box G of the earlier RGB/AGB census and the HB box H and red-edge partition of the earlier HB census. Only the unsaturated Tier P is claimed (both-epoch saturated fraction at most 0.2 and F158 18-23; 1018 saturates brightward of about F158 17.5-18). The operational central-bar ellipse (centre (80.8958,-69.7561), PA 121.26 deg, q 0.54, semimajor 0.35 deg; literature full semimajor 2.46 deg exceeds this field) contains {int(bar.n_parentP)} Tier P sources at a hull-approximate density of {bar.surfden_parentP_per_deg2_approx:.0f} per deg2, against {int(rot.n_parentP)} and {rot.surfden_parentP_per_deg2_approx:.0f} per deg2 in the same ellipse rotated by 90 deg (density ratio {B('density_parentP_hullapprox_ratio_bar_over_rot','diff_frac'):.2f}, formal Poisson z on the log ratio {B('density_parentP_hullapprox_ratio_bar_over_rot','z'):.0f}; hull areas are approximate and the footprint truncates both ellipses). The HB fraction in its magnitude window does not differ: {B('H_inwin','frac_bar'):.4f} in the bar ellipse versus {B('H_inwin','frac_rot'):.4f} in the rotated ellipse (difference {B('H_inwin','diff_frac'):+.4f}, z={B('H_inwin','z'):.2f}), and {M('H','frac_bar'):.4f} versus {M('H','frac_rot'):.4f} within the only informative matched annulus (r 0.15-0.30 deg, z={M('H','z'):.2f}). The G and red-clump-like slice fractions are formally lower in the bar ellipse (G {B('G','frac_bar'):.4f} versus {B('G','frac_rot'):.4f}, z={B('G','z'):.1f}; RC-core slice {B('RCcore_inwin','frac_bar'):.4f} versus {B('RCcore_inwin','frac_rot'):.4f}, z={B('RCcore_inwin','z'):.1f}), but these slices are impure near-IR locus slices with strong radial and per-detector trends, the SE half of the bar ellipse contains 1 Tier P source, three azimuth sectors about the centre are empty in the footprint, and a +45 deg rotated ellipse has a higher hull density than the bar ellipse. The density and non-HB slice differences are therefore reported as within-footprint measurements with footprint/radial limits, not as a detected bar population excess or deficit. No individual star is claimed as new."
claim_type: null-result
status: candidate
kind: lmc-bar-disc-cmd-census-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: figure
images:
  figure: findings/assets/{ID}/map_cmd_overview.png
  figure_caption: "Left: Tier P unsaturated CMD (F106-F158 vs F158, 250000-source sample; red = RGB box G from the earlier RGB/AGB census, cyan = HB box H from the earlier HB census, orange dashed = RC-core slice frozen here). Right: Tier P sky density about the adopted LMC centre (80.8958,-69.7561); red = operational bar ellipse (PA 121.26 deg, a=0.35 deg, q=0.54), cyan = same ellipse rotated +90 deg. Both ellipses run into empty sky east/south-east of the centre: the footprint is truncated there."
  cutouts:
  - src: findings/assets/{ID}/regional_fractions.png
    label: "Left: bar versus rotated-ellipse fractions for G, H, H-rededge and the RC-core slice (Tier P denominators per box). Right: G and RC-core fractions versus circular annulus about the LMC centre, showing the strong radial trends that dominate the slice fractions."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1018
- Roman WFI program 1006
summary_rows:
- label: "Geometry (frozen, literature provenance)"
  value: "Centre (80.8958,-69.7561); bar PA 121.26 deg, q 0.54 (literature); operational a=0.35 deg (full literature a=2.46 deg exceeds field)"
  dim: "PA/q/semimajor 2.13 kpc from Jimenez-Arranz et al. 2024 Gaia DR3 red-clump aggregate; centre consistent with the in-repo (80.9,-69.75) aggregate. Step-zero second moments (PA 7-18 deg) are footprint-dominated and were not adopted. The literature bar offset (0.76 kpc) is not modelled (stated limit)."
- label: "Bar vs rotated ellipse, Tier P H fraction"
  value: "H in-window {B('H_inwin','frac_bar'):.4f} (bar) vs {B('H_inwin','frac_rot'):.4f} (rot90), diff {B('H_inwin','diff_frac'):+.4f}, z={B('H_inwin','z'):.2f}"
  dim: "No HB-fraction bar excess in this field; matched-annulus (r 0.15-0.30) diff z={M('H','z'):.2f}. Denominators and all regions are in the attached regional table."
- label: "Density (hull-approximate, footprint-truncated)"
  value: "Bar {bar.surfden_parentP_per_deg2_approx:.0f}/deg2 vs rot90 {rot.surfden_parentP_per_deg2_approx:.0f}/deg2 (ratio {B('density_parentP_hullapprox_ratio_bar_over_rot','diff_frac'):.2f}); rot45 {rot45.surfden_parentP_per_deg2_approx:.0f}/deg2"
  dim: "Projected grid-hull areas (detector gaps inflate area; labelled approximate). SE half of the bar ellipse has {int(halves[halves.half=='bar_u_pos_SE'].n_parentP.iloc[0])} Tier P source; sectors 045-180 deg about the centre are empty. Density asymmetry is footprint/gradient dominated."
- label: "G and RC-like slice fractions (impure, radial trends)"
  value: "G {B('G','frac_bar'):.4f} vs {B('G','frac_rot'):.4f} (z={B('G','z'):.1f}); RC-core {B('RCcore_inwin','frac_bar'):.4f} vs {B('RCcore_inwin','frac_rot'):.4f} (z={B('RCcore_inwin','z'):.1f})"
  dim: "Formal z values are counting statistics only. G fraction falls from 0.0252 (r<0.15) to 0.0052 (r 0.30-0.45) about the centre and RC-core from 0.618 to about 0.34-0.41; per-detector G fractions span 0.003-0.023. Not interpreted as a bar deficit."
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1018 and 1006; data processed and served by the Roman Science Operations Center at STScI (MAST). Epoch colours and saturation fractions are from earlier LMC/LMC-variable and whole-field CMD census products in this repository, used read-only."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1018 and 1006
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Measurement only: within-one-field bar-vs-disc slice fractions/densities with footprint limits; no new-object claim"
reproduce:
  command: "See run_all.sh in the attached code bundle; it lists every step in order: step-zero density audit, dated frozen rules, frozen regional census, radial-matched descriptive diagnostic (Amendment A1), figures and this entry, all from read-only earlier LMC products."
  data_inputs: "Read-only earlier RGB/AGB census matched_all (lmcmira positional 1018 epoch means with per-star saturation fractions positional-joined to lmcvar 1006 eight-filter colours on date-B sid), read-only lmcbe chosen pointing via that product, read-only saturation tables from the earlier RGB/AGB and HB censuses, and read-only PR898 crowding recovery tables (caveat scale only)."
---

## Evidence

Program 1018 has 865 exposures, all F146, and gives no colour alone; colours come from program 1006 (visit 01001001 idx 047). The matched flow is reused read-only from the earlier RGB/AGB census (1861129 date-B rows, 815526 common, 745251 common-valid, Tier P parent 639434 and Tier S parent 684535; step-zero reproduced here). Rules were frozen in a dated file on 2026-12-12 before any regional CMD box was counted, after a step-zero that used only parent positions/densities and the prior saturation tables. Saturation is the governing limit: the both-epoch unsaturated fraction is 0.000 below mean F146 17.5 and 0.005 at 17.5-18.0 in the earlier census, and by F158 magnitude 0.035 at 17.5-18.0, 0.929 at 18.0-18.5 and 0.993-0.996 at 18.5-20.5. Only unsaturated Tier P (per-star both-epoch saturated fraction at most 0.2, F158 18-23) is used for any claim here; Tier S is reported diagnostically with its saturated fractions (in the RGB box G the Tier S saturated-either fraction is {gs.frac_sat_either_inG:.3f}, which is why no bright/Tier S count is claimed).

Geometry provenance is stated in the frozen rules. The centre (80.8958,-69.7561) is the standard aggregate centre, consistent with the (80.9,-69.75) centre already used in this repository. The bar position angle (121.26 deg east of north), axis ratio (0.54) and semimajor axis (2.13 kpc) are the Jimenez-Arranz et al. 2024 Gaia DR3 red-clump aggregate. At DM 18.48 that semimajor axis is 2.46 deg and contains the whole field, so the frozen operational ellipse uses a=0.35 deg at the literature PA/q and is labelled operational, not the full bar. Step-zero second moments of the field positions (PA 7-18 deg) are footprint-dominated and were not adopted. The literature bar offset from the disc centre (0.76 kpc) is not modelled. Three limits of this one field dominate the interpretation and are visible in the map figure: the footprint lies almost entirely north-west of the adopted centre along the bar axis (the SE half of the bar ellipse contains {int(halves[halves.half=='bar_u_pos_SE'].n_parentP.iloc[0])} Tier P source), azimuth sectors 045-180 deg about the centre at r 0.15-0.60 deg are empty, and the rotated ellipse is empty beyond r 0.30 deg. Boxes are read-only reuse: G is the earlier RGB/AGB census red box (F106-F158 0.15-0.70, F129-F158 0.08-0.45), H is the earlier HB census box (F158 18.5-20.5, F106-F158 -0.65..+0.15, F129-F158 -0.38..+0.10) with its frozen red-edge partition, and the RC-core slice (F158 18.0-19.0, F106-F158 0.05-0.35, F129-F158 0.00-0.25) is an operational slice frozen before counting. None of these near-IR slices is pure (the earlier censuses quantified the locus overlap); they are measured as defined slices, not converted into pure RGB, HB or red-clump populations. This entry is distinct from the two whole-field censuses (no regions), from single-band cluster-density entries (no colour, and the bar gradient appears there only as a control caveat), and from barred-galaxy morphology work in other fields.

## Measured

- **Primary regions (Tier P).**
{region_lines}
  The bar-versus-rotated density ratio is {B('density_parentP_hullapprox_ratio_bar_over_rot','diff_frac'):.2f} on hull-approximate areas, but the +45 deg rotated ellipse density ({rot45.surfden_parentP_per_deg2_approx:.0f}/deg2) exceeds the bar density, and circular-annulus densities about the centre rise outward (below), so the density asymmetry follows the field interior/gradient rather than the bar PA uniquely. Hull areas are in projected coordinates here (the earlier censuses' RA/Dec hull areas overstate sky area by 1/cos(dec) and were labelled approximate); gaps still inflate them.
- **Population-slice fractions, bar versus rotated.** G: {B('G','frac_bar'):.4f} versus {B('G','frac_rot'):.4f} (diff {B('G','diff_frac'):+.4f}, z={B('G','z'):.1f}); H in-window: {B('H_inwin','frac_bar'):.4f} versus {B('H_inwin','frac_rot'):.4f} (diff {B('H_inwin','diff_frac'):+.4f}, z={B('H_inwin','z'):.2f}); H-rededge: {B('Hred_inwin','frac_bar'):.4f} versus {B('Hred_inwin','frac_rot'):.4f} (z={B('Hred_inwin','z'):.1f}); RC-core in-window: {B('RCcore_inwin','frac_bar'):.4f} versus {B('RCcore_inwin','frac_rot'):.4f} (diff {B('RCcore_inwin','diff_frac'):+.4f}, z={B('RCcore_inwin','z'):.1f}). The z values are binomial counting errors only, before the footprint, radial, magnitude-mix and per-detector systematics below.
- **Radial-matched descriptive diagnostic (Amendment A1, after the primary census).** Within r 0.15-0.30 deg about the centre — the only annulus where both ellipses are populated beyond the identical central circle — H is {M('H','frac_bar'):.4f} (bar) versus {M('H','frac_rot'):.4f} (rotated), z={M('H','z'):.2f}, while G is {M('G','frac_bar'):.4f} versus {M('G','frac_rot'):.4f} (z={M('G','z'):.1f}) and RC-core {M('RC','frac_bar'):.4f} versus {M('RC','frac_rot'):.4f} (z={M('RC','z'):.1f}). The bar and rotated segments in that annulus are different azimuths (north-west versus south-west) on different detector tiles, so this does not isolate a bar effect either.
- **Disc annuli about the centre (Tier P).**
{ann_text}
  Formal chi-square tests against a constant fraction reject constancy for G, RC-core and (weakly, in absolute terms) H across annuli and sectors; the tables give the values and they are labelled deviation diagnostics because magnitude mix, crowding and footprint coverage differ per bin. Per-detector G fractions span {det.frac_G.min():.3f}-{det.frac_G.max():.3f}, and the two centre detectors contribute most of both ellipses (one lies in both ellipses entirely), which is the tile-level expression of the same confounding.
- **Controls (whole field, Tier P).** G {int(gp.n_G)} (shift +0.30: {int(gp.n_Gshift_p030)}, shift -0.30: {int(gp.n_Gshift_m030)}); H {int(gp.n_H)} (shift +0.30: {int(gp.n_Hshift_p030)}, shift -0.30: {int(gp.n_Hshift_m030)}, magnitude-shift +2: {int(gp.n_H_magshift_p20)}, red mirror: {int(gp.n_H_redmirror)}); RC-core {int(gp.n_RC)}. Tier S diagnostic totals are in the tables with saturated fractions and are not claimed. No completeness correction is applied; the PR898 catalogue recovery (0.906-0.960 at true F146 20.25-23.75, read-only) is a caveat scale for the 1018 sample, not a correction to these 1006-colour slices.

## Inferred

The defensible result is narrow and mostly a limit. Within this single field, the HB-box fraction does not differ between the operational bar ellipse and its 90-degree rotated control, overall or in the one matched annulus, so there is no measured HB-slice bar excess here. The parent-source density is higher inside the bar ellipse than inside the rotated ellipse on hull-approximate areas, but a +45 degree ellipse is denser still, densities rise away from the adopted centre toward the field interior, the SE bar half is essentially unsampled, and three sectors are empty: the asymmetry is a footprint/gradient effect at the level this field can measure, not a bar density measurement. The G and red-clump-like slice fractions are formally lower in the bar ellipse, but they are impure slices whose fractions move by factors of several with radius and by detector tile, so a bar population deficit is not established; at most, this field rules out a large HB-slice bar excess (the in-window H difference is {B('H_inwin','diff_frac'):+.4f} +- {B('H_inwin','se_diff'):.4f} counting error, before systematics that are larger). A decisive bar-versus-disc test needs a field (or mosaic) that samples both bar arms and the rotated control at matched radius and detector coverage, which 1018/1006 does not.

## Confidence

High confidence in the counting (cut flow reproduced, boxes exactly as frozen, denominators tabulated per region) and in the saturation tier rule (measured fractions above; Tier S G counts are majority-saturated and are not claimed). High confidence that the H bar-versus-rotated difference is small compared with the G/RC formal differences. Low confidence in any bar interpretation of the density ratio or the G/RC differences, by design of the geometry: truncated ellipses, empty sectors, radial trends and per-detector variation are all measured and tabulated, and they are larger than the formal errors. No uncertainty beyond counting statistics is claimed for the regional tables; Poisson/binomial errors can be derived from the counts.

## Left out

- The full literature bar (semimajor 2.46 deg, offset 0.76 kpc from the disc centre): outside this field and not modelled; the operational a=0.35 deg ellipse is a central-region slice at the literature PA/q, labelled as such.
- Pure RGB, HB or red-clump populations: not achievable with these near-IR boxes alone (locus overlap quantified in the earlier whole-field censuses); G/H/RC-core are defined slices.
- Bright populations at F158 below 18: saturated in 1018 (both-unsaturated 0.035 at 17.5-18.0 by F158); Tier S tables are diagnostic only.
- A matched-coverage bar/disc comparison: impossible in this footprint (SE bar half: {int(halves[halves.half=='bar_u_pos_SE'].n_parentP.iloc[0])} source; rot90 empty at r>0.30 deg; sectors 045-180 deg empty); stated as the main limit, not hidden.
- Pixel verification and latent-image tests: not applicable to a catalogue-level census with no individual claims (multi-epoch medians over at least 150 and 450 exposures). No per-source Skydex/TNS/SIMBAD checks: no sources are claimed.

## Open questions

- What do G/H/RC slice fractions and parent density look like in a mosaic that covers both bar arms and the rotated control at matched radius (the test this field cannot make)?
- How much of the radial G/RC fraction trend about the centre is magnitude-mix/crowding (completeness by magnitude and detector) rather than stellar population, if matched per magnitude bin per region?
- Does the small H fraction variation across annuli/sectors persist after matching magnitude mix, or is it the same footprint effect seen in G/RC?

## Reproduce

The attached code bundle contains the dated frozen rules (with Amendment A1), the step-zero density audit, the frozen regional census, the radial-matched descriptive diagnostic, figures, and this entry generator. run_all.sh lists the commands in order. Every number in the entry is in the attached tables bundle.
"""
open(os.path.join(D,f"{ID}.md"),"w").write(md)
# tables bundle
parts=[]
for fn in ["regional_counts.csv","bar_vs_rot90.csv","matched_radius_bar_rot.csv","bar_halves.csv","global_controls.csv","chi2_tests.csv","per_detector_counts.csv"]:
    parts.append(f"### {fn}\n"+open(os.path.join(W,fn)).read())
open(os.path.join(D,"tables.txt"),"w").write("\n".join(parts))
for f in ["map_cmd_overview.png","regional_fractions.png"]:
    shutil.copy(os.path.join(W,"fig",f),os.path.join(D,f))
print("wrote",ID, "short_desc_len", len("LMC bar-vs-disc slice census (1018/1006): HB fraction equal bar vs rotated; other differences footprint-confounded"))
print("DONE03 entry")
