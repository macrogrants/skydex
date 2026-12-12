import os, json
import numpy as np, pandas as pd
OUT="./work/muse_orionyso"; SK="./skydex/muse_orionyso/roman-orion-yso-colour-census-limits"
os.makedirs(SK,exist_ok=True)
summ=json.load(open(os.path.join(OUT,"census_summary.json"))); diag=json.load(open(os.path.join(OUT,"diag_control_decomp.json")))
pix=pd.read_csv(os.path.join(OUT,"pixel_top60.csv")); surv=pd.read_csv(os.path.join(OUT,"survivors.csv"))
cf=summ["cutflow"]; ct=summ["controls"]; st=summ["strata"]
npix=int(pix.pixel_pass.sum()); ntop=len(pix)
ul=lambda n: 3.0/n if n else float("nan")
pixfail_txt = ("all 60 pass: the survivors are genuinely red on-sky sources, not catalogue artefacts" if npix==ntop else f"{ntop-npix} fail the frozen rule (pixel colour disagreeing with catalogue by more than 0.40 mag, or below 0.90 mag)")
entry=f"""---
id: roman-orion-yso-colour-census-limits
name: 'Roman commissioning images: Orion young-stellar-object colour census and its limits (programs 1083/1028)'
short_description: 'Frozen Roman colours recover no known Orion YSOs (0/1159); 901 red survivors are mostly uncatalogued'
claim: 'A frozen colour census was applied to the Roman Orion mosaic of 2026-10-08 (program 1083: 8 pointings, five filters F062/F106/F146/F158/F213, three subexposures each, 18 detectors; 2160 detector-exposures) with the same-night program 1028 F146 epoch used only as a repeat-agreement flag. From 3762493 master sources, a Tier-B quality sample (n>=3 in F106/F146/F158/F213, saturated in <50% of detections, psf_flags==0, median SNR>=20, not extended, 14.0<=F213<=23.5 AB) leaves {cf["SAMPLE"]} sources. The frozen primary red-excess box (F106-F213>=1.20, F146-F213>=0.55, F158-F213>=0.35; strong tier 1.80/0.90/0.50) selects {summ["primary"]} sources ({summ["strong"]} strong). Positive control through the identical cuts fails completely: 0 of {ct["Y*O"]["n_matched_master_1arcsec"]} SIMBAD Y*O (young stellar objects) matched within 1 arcsec in a 1.0-deg cone at the Orion Nebula Cluster are recovered (95% upper limit on the recovery rate {100*ul(ct["Y*O"]["n_matched_master_1arcsec"]):.2f}%), and 0 of 856 TT*, 0 of 449 Y*?, and 0 of 1910 Or* loose types. The failure is at the quality stage, not the colour stage: a post-freeze diagnostic shows the colour box alone is met by 156 of the 1159 strict YSOs, but n>=3 in F106 and saturation remove them first (known YSOs are bright, median F213 AB 15.6, or faint and embedded). Of the {summ["primary"]} survivors, 896 have no SIMBAD object within 1 arcsec, 4 match an IR source and 1 an X-ray source; none matches a known YSO type. The box density is only modestly concentrated (mid stratum {100*st["mid_0.15_0.60"]["frac"]:.1f}% vs far stratum {100*st["far_gt0.60"]["frac"]:.1f}% of the sample) and a box shifted blueward by 0.80/0.40/0.25 mag selects {summ["shift_blue_box"]} sources against {summ["shift_red_box"]} for the redder shift, so the survivors sit on a continuous field locus, not an isolated YSO island. Pixel aperture colours on L2 images pass {npix} of the top {ntop} survivors under the frozen rule ({pixfail_txt}). No new YSO is claimed: Roman colours to 2.13 um alone do not isolate the YSO class in this crowded, reddened field.'
claim_type: null-result
status: candidate
kind: orion-yso-colour-census-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-orion-yso-colour-census-limits/colour_locus.png
    label: 'Tier-B sample colour-colour locus (F106-F213 vs F146-F213, subsample shown). Black lines are the frozen primary box corner; survivors (red) form the red tail of a continuous locus, not an island. Dashed lines are the shifted-blue box corner.'
  - src: findings/assets/roman-orion-yso-colour-census-limits/pixel_check_top60.png
    label: 'Top-60 primary survivors by colour-excess significance: pixel aperture F106-F213 against catalogue colour on L2 cutouts. Frozen pass requires agreement within 0.40 mag and pixel colour >=0.90.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1083
- Roman WFI program 1028 (F146 epoch, repeat flag only)
summary_rows:
- label: Tier-B quality sample
  value: {cf["SAMPLE"]}
  dim: 'of {cf["master"]} master sources; n>=3 in F106/F146/F158/F213, sat<50%, psf_flags==0, median SNR>=20, ext<0.5, 14.0<=F213<=23.5'
- label: Primary box survivors
  value: '{summ["primary"]} ({summ["strong"]} strong)'
  dim: 'F106-F213>=1.20, F146-F213>=0.55, F158-F213>=0.35; shifted-blue box {summ["shift_blue_box"]}, shifted-red box {summ["shift_red_box"]}'
- label: Positive control (strict Y*O)
  value: '0 of {ct["Y*O"]["n_matched_master_1arcsec"]} recovered'
  dim: 'SIMBAD cone 1.0 deg at ONC, matched <=1 arcsec; 95% UL on recovery {ul(ct["Y*O"]["n_matched_master_1arcsec"])*100:.2f}%; loose types also 0'
- label: Pixel verification (top 60)
  value: '{npix} of {ntop} pass'
  dim: 'forced L2 aperture colour within 0.40 mag of catalogue and >=0.90'
- label: SIMBAD disposition of survivors
  value: '896 uncatalogued, 4 IR, 1 X'
  dim: 'no survivor matches Y*O/Y*?/TT*/Or*; 1028 F146 repeat median dm {summ["f146_1028_repeat"].get("median_dm",float("nan")):.3f} mag on {summ["f146_1028_repeat"]["n_survivors_matched"]} matched'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1083 and 1028; data processed and served by the Roman Science Operations Center at STScI (MAST). Per-exposure L4 catalogues, master source list and detection table reused read-only from the earlier irvar Orion search in the project repository.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1083 and 1028
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: No known YSO recovered through frozen cuts (0/1159); survivors uncatalogued red sources, pixel {npix}/{ntop}
  plot:
    mode: line
    x_label: SIMBAD control type
    y_label: Fraction recovered through frozen cuts
    y_ref: 0.5
    series:
    - label: "Strict Y*O (0/1159)"
      color: "#257de0"
      points:
      - [0, 0.0, 0.0026]
      - [1, 0.0, 0.0035]
      - [2, 0.0, 0.0016]
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the step-zero audit, SIMBAD cone, census, controls, pixel check, figures and this entry from the read-only irvar L4 products and the public bucket.'
  data_inputs: 'Read-only work/irvar master/detection tables for program 1083; 36 program-1028 F146 L4 catalogues in work/muse_orionvars/l4_1028 (read-only here); L2 pixel cutouts by HTTP range reads from the public bucket (nothing kept); SIMBAD TAP cone via the Harvard mirror (CDS host returned 404, recorded); Skydex index read-only'
---

## Evidence

Novelty first. The Orion field already has three published in-project results this census does not repeat: the archival-versus-Roman large-amplitude search (irvar, PR 840: one confirmed deep dimmer, no colour selection), the within-night same-filter variability search (muse_orionvars, PR 930 boundary: 6687 catalogue passers, 0 of 50 pixel-verified; its F106-F213>=1.0 red subset was a variability subset, never a YSO census and with no recovery rate), and the Trapezium Gaia multiplicity work (PR 584/PR 882: theta1 Ori A-E are saturated in Roman). The distinct question here is a colour-selected YSO census (not variability, not multiplicity) with a known-YSO positive control. Rules, box, quality cuts, controls and verification were frozen in a dated file (2026-12-12T22:32:40Z) after a metadata-only step-zero audit and before any Roman colour was counted; one dated diagnostic amendment (A1) decomposes the zero recovery without changing any frozen cut.

Data inventory (step-zero audit, frozen in RULES). Program 1083 Orion mosaic, 2026-10-08 07:40-18:58 UTC: 8 pointings x F062/F106/F146/F158/F213 x 3 subexposures x 18 detectors = 2160 detector-exposures (432 per filter, 24 unique exposures per filter), reused read-only through the irvar master list (3762493 sources linked at 0.08 arcsec; per-filter median PSF fluxes). Program 1028 adds exactly 2 F146 exposures at the Trapezium the same night (36 L4 catalogues); having only F146 it cannot add a colour and is used only as a repeat-agreement flag. The mosaic covers RA 82.73-85.03, Dec -6.47 to -4.28.

## Measured

- **Why these colours, and the degeneracy.** Disk-bearing young stars add thermal emission longward of 1 um (F213 excesses of roughly 0.5-2 mag in disk models), so F106-F213, F146-F213 and F158-F213 should all be red. But extinction reddens F106-F213 by about 0.27 mag per unit A_V, so A_V=5 alone mimics a disk; unreddened late-M photospheres already reach F106-F213 about 1.0; and background galaxies and carbon stars/AGB are red in the same colours. With no band beyond 2.13 um the box below is a red-excess screen, not a YSO classifier.
- **Frozen sample.** Tier B (n>=3 in F106/F146/F158/F213): {cf["tierB"]}; plus per-filter saturation/psf_flags/SNR>=20 quality: {cf["tierB_quality"]}; plus extendedness cut: {cf["plus_ext"]}; plus magnitude limits: {cf["SAMPLE"]} (Tier A full-colour subset {cf["tierA_in_sample"]}). Only 3 sample sources lie within 0.15 deg of the ONC centre: the quality cuts empty the crowded, saturated core before colour is ever applied.
- **Frozen box.** Primary (1.20/0.55/0.35): {summ["primary"]} survivors, {summ["strong"]} strong (1.80/0.90/0.50), {summ["bluer_tier"]} in the bluer tier. Survivors have median F213 AB {float(surv.mag_f213.median()):.2f}, median F106-F213 {float(surv.c106_213.median()):.2f}, and {100*float((surv.nearest_master_sep<2).mean()):.0f}% have another master source within 2 arcsec.
- **Positive control: zero recovery.** SIMBAD cone (centre 83.88,-5.37, radius 1.7 deg, 19144 objects, Harvard mirror; the CDS host returned 404 and that failure is recorded) matched within 1.0 arcsec to master sources within 1.0 deg of the ONC: strict Y*O {ct["Y*O"]["n_matched_master_1arcsec"]} matched, 0 recovered (95% upper limit {100*ul(ct["Y*O"]["n_matched_master_1arcsec"]):.2f}%); Y*? 0/449; TT* 0/856; Or* 0/1910. Failure reasons (strict): n_f106<3 for 871, saturation for 108, other quality/magnitude for the rest, and only 1 strict YSO even reaches the colour stage. Amendment A1 diagnostic: ignoring quality, the colour box alone is met by 156/1159 strict YSOs (33% of those with all-NIR flux) vs 123/3214 ordinary stars and 7/856 TT* (median F106-F213 0.07, i.e. mostly diskless Class III/foreground T Tauri types in SIMBAD). The box enriches YSOs several-fold among usable fluxes, but the frozen quality stage that a blind census needs removes the known population first.
- **Controls.** Shifted boxes on the same sample: blueward shift {summ["shift_blue_box"]} (4.7x the primary count), redward shift {summ["shift_red_box"]}. ONC strata: core (<0.15 deg) 1 box survivor of only 3 sample sources; mid (0.15-0.60 deg) {st["mid_0.15_0.60"]["n_primary"]}/{st["mid_0.15_0.60"]["n_sample"]} ({100*st["mid_0.15_0.60"]["frac"]:.1f}%); far (>0.60 deg) {st["far_gt0.60"]["n_primary"]}/{st["far_gt0.60"]["n_sample"]} ({100*st["far_gt0.60"]["frac"]:.1f}%). A genuine isolated YSO population would show orders-of-magnitude core concentration; a factor below two is a field locus with mild reddening enhancement.
- **Catalogue disposition.** Of {summ["primary"]} survivors: 896 have no SIMBAD object within 1 arcsec, 4 match an IR source, 1 an X-ray source, and none matches Y*O/Y*?/TT*/Or* or a galaxy/AGB type within 1 arcsec. {summ["skydex_within10arcsec"]} survivors lie within 10 arcsec of a Skydex index entry. The 1028 F146 repeat ({summ["f146_1028_repeat"]["n_survivors_matched"]} survivors matched within 0.3 arcsec) has median offset {summ["f146_1028_repeat"].get("median_dm",float("nan")):.3f} mag with none beyond 0.5 mag, supporting that the fluxes are not single-epoch artefacts, without identifying the class.
- **Pixel verification.** Top 60 survivors by colour-excess significance were re-measured by forced aperture photometry on L2 cutouts in F106 and F213 (same exposure as a usable catalogue detection). {npix} of {ntop} pass the frozen rule (pixel colour within 0.40 mag of catalogue and >=0.90); {pixfail_txt}. Pixel colours therefore confirm the survivors are genuinely red sources on the sky, while the positive control shows redness in this field is not YSO-specific.

## Inferred

Scoped limit, stated narrowly: with Roman bands only to 2.13 um, a frozen red-excess box plus the quality cuts a blind census requires recovers **none** of the 1159 known strict YSOs in this field (recovery <0.26% at 95% confidence), while selecting 901 red sources that are overwhelmingly uncatalogued and distributed like the field locus (far-stratum rate 3.9%). The colours therefore cannot isolate the YSO class here: bright known YSOs are removed by saturation and detection-count cuts in F106, embedded ones are faint in F106 at SNR>=20, diskless T Tauri types are photospheric in these colours, and reddened field stars, background galaxies and AGB stars occupy the same box. The 901 survivors (full table in the bundle) are dispositioned red-excess candidates for follow-up with longer wavelengths (Spitzer/WISE slopes or MIR bands), spectroscopy, or X-ray/H-alpha selection; none is claimed as a YSO.

## Confidence

High confidence in the zero-recovery accounting (every control failure has a named cut, and the SIMBAD path was confirmed on two known objects) and in the disposition counts. Moderate confidence in the pixel pass count as a stability check only: a single aperture exposure per filter cannot separate blends at 0.1-arcsec scales in the ONC core. The Amendment A1 colour-only numbers (156/1159) show the box itself is not empty of YSOs; the limit is on the end-to-end blind census, which is the deliverable asked for.

## Left out

- Survivors ranked below the top 60 by excess significance (841 of 901): catalogued and dispositioned, but not pixel-checked (frozen cap). No class claim rests on them.
- Known YSOs inside the ONC core (<0.15 deg): the frozen quality sample contains only 3 sources there (saturation/crowding), so the census is blind in the core by construction; the Trapezium A-E have no usable Roman flux (see muse_orionvars).
- The relaxed colour-only diagnostic (Amendment A1) does not define a candidate list and was not pixel-checked; a relaxed-tier census would need its own dated rules.
- TNS mirror: not checked (no transient-like survivor). Gaia alerts: not checked. Live VSX: not queried (disposition is by SIMBAD otype only, as frozen).

## Open questions

- What fraction of the 156 colour-box strict YSOs (ignoring quality) survive a pixel-level forced-photometry rebuild that replaces catalogue linking in the core? That is the plausible route to a real census, at substantially higher cost.
- Are the 901 survivors mostly reddened background stars or background galaxies? Their F213 magnitude distribution (median AB {float(surv.mag_f213.median()):.1f}) and far-stratum density favour a background mix; a WISE/Spitzer slope or a MIR band would separate disk excess from reddening directly.
- What quality stage (SNR, n>=3, saturation handling) maximises blind YSO recovery at fixed contamination? The zero here is specific to the frozen stage documented above.

## Reproduce

Scripts in the attached code bundle, run in the order given in run_all.sh: step-zero audit, SIMBAD cone fetch, frozen census with shifted-box/ONC-strata/positive controls, Amendment A1 diagnostic, pixel verification by range-read L2 cutouts (copied reader in the bundle), figures, tables bundle and this entry builder. The dated RULES file with Amendment A1 is in the bundle. Every number in the entry is in the attached tables bundle.

## Corrections

"""
open(os.path.join(SK,"roman-orion-yso-colour-census-limits.md"),"w").write(entry)
print("entry bytes",len(entry))
