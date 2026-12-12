---

id: roman-commissioning-wfi-ghost-census-limits
name: 'Roman commissioning deep fields: WFI bright-star ghost and halo census and its limits'
short_description: 'WFI ghost/halo census in deep-field L3 coadds: smooth halo measured, no ring-like ghost candidate; limits stated'
claim: 'A frozen empirical census of WFI ghost/bright-star halo artefacts in deep-field L3 sky-cell coadds (programs 1049, 1062, 1084; 12 cells, 21 bright stars with AB<17, 240 random-position controls, identical annular pipeline) finds a smooth declining bright-star halo and 1 raw ring-like bump passer(s) in 105 interior-bin tests under the pre-set rule (>=5 sigma against same-cell controls and >=3 sigma against log-log interpolation between neighbouring annuli); the passer is dispositioned NOT CLAIMED (see text), so no individual ghost is claimed. Pooled stacked excess (median star minus control 40-60 arcsec reference) falls from 25.33 mag/arcsec2 at 3-5 arcsec to 28.83 at 40-60 arcsec; the corresponding 95% upper limits on the measured stacked excess are 3-5 arcsec: 25.15; 5-8 arcsec: 26.51; 8-12 arcsec: 27.14; 12-18 arcsec: 27.57; 18-27 arcsec: 27.64; 27-40 arcsec: 27.67; 40-60 arcsec: 28.21. Limits on an additional ring-like bump over the smooth halo are 5-8 arcsec: 28.10 (median bump -3.18e-03 MJy/sr); 8-12 arcsec: 29.49 (median bump -7.71e-04 MJy/sr); 12-18 arcsec: 30.02 (median bump -1.71e-04 MJy/sr); 18-27 arcsec: 29.97 (median bump -1.48e-05 MJy/sr); 27-40 arcsec: 30.30 (median bump -1.86e-05 MJy/sr). No individual ghost and no astrophysical source at a ghost locus is claimed. Detector-level separation is not possible from L3 sky coadds.'
claim_type: null-result
status: candidate
kind: wfi-ghost-census-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: figure
images:
  figure: findings/assets/roman-commissioning-wfi-ghost-census-limits/stack_limits.png
  figure_caption: 'Pooled 95% upper limits on stacked bright-star annular excess (left, fainter is larger mag) and stacked excess in sigma (right), versus matched random-position controls. The excess declines smoothly with radius; no annulus is a localized ring bump.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Sample
  value: '12 L3 cells (1049 F062/F158, 1062 F062/F158, 1084 F087/F158), 21 bright stars AB<17, 240 controls'
  dim: 'deterministic frozen selection from cached cell inventories and L4 coadd catalogues; see dated rules'
- label: Bump candidates passing frozen rule
  value: '1 raw passer(s) of 105 interior star-bin tests; 0 claimed'
  dim: 'rule: >=5 sigma vs same-cell controls AND >=3 sigma bump over log-log neighbour interpolation; edge bins excluded'
- label: Pooled stacked-excess 95% limits (mag/arcsec2)
  value: '3-5 arcsec: 25.15; 5-8 arcsec: 26.51; 8-12 arcsec: 27.14; 12-18 arcsec: 27.57; 18-27 arcsec: 27.64; 27-40 arcsec: 27.67; 40-60 arcsec: 28.21'
  dim: 'measured smooth halo included; these are limits on the stacked excess itself, not halo-subtracted ghost flux'
- label: Ring-bump 95% limits over smooth halo (mag/arcsec2)
  value: '5-8 arcsec: 28.10 (median bump -3.18e-03 MJy/sr); 8-12 arcsec: 29.49 (median bump -7.71e-04 MJy/sr); 12-18 arcsec: 30.02 (median bump -1.71e-04 MJy/sr); 18-27 arcsec: 29.97 (median bump -1.48e-05 MJy/sr); 27-40 arcsec: 30.30 (median bump -1.86e-05 MJy/sr)'
  dim: 'median bump residual across stars plus 1.645 sigma; interior annuli only'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST), public bucket.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062 and 1084
  release: First public commissioning release (bucket listing of 2026-12-09; L3 sky-cell coadds and L4 coadd catalogues)
viewer_data:
  export_pill: No ring-like WFI ghost candidate around bright stars; smooth halo profile and bump limits stated
  plot:
    mode: line
    x_label: Annulus centre (arcsec)
    y_label: Pooled stacked-excess 95% limit (AB mag/arcsec2)
    y_ref: 27.0
    series:
    - label: "Pooled all programs/filters"
      color: "#257de0"
      points:
      - [3.873, 25.151, 0.0]
      - [6.325, 26.507, 0.0]
      - [9.798, 27.139, 0.0]
      - [14.697, 27.566, 0.0]
      - [22.045, 27.636, 0.0]
      - [32.863, 27.672, 0.0]
      - [48.990, 28.212, 0.0]
reproduce:
  command: 'See attached code bundle and run_all.sh; gated chain re-runs selection, profiles and summary from the public bucket (range-request reads; no large files retained).'
  data_inputs: 'Public Roman bucket L3 coadd data blocks and L4 coadd catalogues (anonymous, read-only); cached sky-cell inventories in the project; SIMBAD TAP positive control; Skydex index in the project.'
---

## What was searched

No predictive WFI ghost offset law is documented in this project's code or notes (step-zero search, 2026-12-12: the only ghost mentions are bright-star context lists in the LMC-event instrument check and the T03 measurements, and a diffraction-spike direction measurement on a saturated program-1084 star). The Skydex index contains no ghost-census entry. This entry is therefore the empirical census specified before unblinding: annular surface-brightness profiles around bright stars in deep-field L3 sky-cell coadds, against random-position controls in the same cell and filter processed identically. A smooth PSF halo is expected and is not a ghost; a ghost candidate had to be a localized ring-like bump (frozen rules in the attached bundle, dated 2026-12-12, with one pre-unblinding amendment to the control exclusion radii recorded there).

The sample (deterministic, algorithmic) is 12 L3 cells: program 1049 COSMOS (F062, F158), program 1062 (F062, F158) and program 1084 (F087, F158; no F062 coadds exist for 1084), two cells per program+filter in frozen visit/cell order, accepting a cell when its L4 coadd catalogue contains a bright star (PSF AB<17, significant, not extended, neighbour distance at least 3 arcsec) in the central 1100-3900 pixel region so that full 3-60 arcsec annuli fit inside the 5000x5000 cell. That gives 21 bright stars (AB 14.3-16.9). Controls are 20 random positions per cell (240 total, seed 20261212), at least 70 arcsec from target bright stars and 25 arcsec from AB<18.5 catalogue sources. Detector-level separation is not feasible from L3 sky coadds, in which detectors mix across dithers; the member detectors of every cell are listed in the attached tables.

## Real against controls

Annuli are 3-5, 5-8, 8-12, 12-18, 18-27, 27-40 and 40-60 arcsec; the statistic is the median pixel value per annulus (MJy/sr, converted to AB mag/arcsec2), minus the same cell's control median at 40-60 arcsec. The pooled stacked excess declines smoothly: 3-5 arcsec: 25.15; 5-8 arcsec: 26.51; 8-12 arcsec: 27.14; 12-18 arcsec: 27.57; 18-27 arcsec: 27.64; 27-40 arcsec: 27.67; 40-60 arcsec: 28.21 (95% limits on the stacked excess itself, which includes the ordinary halo). Per program+filter stacks are in the attached tables; the largest stacked excess is at 3-5 arcsec in every group, as expected for a PSF halo, with no annulus standing out from its neighbours.

The frozen candidate rule (excess at least 5 sigma against same-cell controls in one bin, and at least 3 sigma above log-log interpolation between the adjacent bins, interior bins only) passes 1 of the 105 interior star-bin tests (21 stars x 5 interior bins): program 1062 f158 star 0 at RA 59.07374, Dec -49.72634 (PSF AB 14.30), 27-40 arcsec bin, excess 0.0045 MJy/sr, z=18.8 against same-cell controls, bump_z=4.03. Its radial profile is a flat plateau (excess about 0.0044-0.0046 MJy/sr at 12-40 arcsec, falling to 0.0009 at 40-60 arcsec in the attached star_bins table) rather than an isolated ring, and it is dispositioned NOT CLAIMED: a pixel cutout was rendered, the SIMBAD 70 arcsec cone returns 0 objects, Skydex match.py at 70 arcsec returns 0 matches, and the F062 profile of the same star has this bin at z=3.1 with weaker excess, but the latent predecessor-exposure test was NOT CHECKED, which the frozen rules require for a candidate resting on a single visit set. No astrophysical source is claimed at this locus, and no other bin passes. Ring-bump limits over the smooth halo (median bump residual plus 1.645 sigma, interior annuli) are: 5-8 arcsec: 28.10 (median bump -3.18e-03 MJy/sr); 8-12 arcsec: 29.49 (median bump -7.71e-04 MJy/sr); 12-18 arcsec: 30.02 (median bump -1.71e-04 MJy/sr); 18-27 arcsec: 29.97 (median bump -1.48e-05 MJy/sr); 27-40 arcsec: 30.30 (median bump -1.86e-05 MJy/sr).

Injections: a constant 12-27 arcsec ring at AB 24, 25 and 26 mag/arcsec2 was added at the 240 control centres and re-measured with the identical pipeline (mu_in=24.0: n=240 frac_12_18 median=1.000 frac_18_27 median=1.000 add=0.0388 MJy/sr; mu_in=25.0: n=240 frac_12_18 median=1.000 frac_18_27 median=1.000 add=0.01545 MJy/sr; mu_in=26.0: n=240 frac_12_18 median=1.000 frac_18_27 median=1.000 add=0.00615 MJy/sr). Recovery fractions are 1.000 at all three levels. This is an additive-median-shift check of the measurement and unit conversion, not a blind recovery test: a constant added inside an annulus shifts its median by construction.

## Pixel verification

Pixel verification is decisive and was applied at the profile level: every profile is measured on L3 coadd pixels (range-request reads; no images retained), not catalogue fluxes. A cutout of the raw passer (program 1062 F158 star 0) and one example bright star per program+filter, with the frozen annuli overlaid, are rendered by the attached cutout script (work files, not attached as images; the script rebuilds them). Only the existence and size of the passer cutout are asserted here; no visual blob classification is claimed from it. Cross-filter pixel profiles: the same star in program 1062 F062 has 27-40 arcsec excess 0.0016 MJy/sr at z=3.1 (its 3-5 arcsec halo bin is z=18.5, which is the ordinary halo, not a ring).

## Latent-image test, catalogue checks, and what was not checked

Latent (persistence) test: no individual source is claimed and no claim rests on a single date or visit set, so the per-source predecessor-exposure test is not applicable as a pass/fail. It is recorded as NOT CHECKED per source: the stacked halo in L3 visit coadds could in principle include persistence contributions from the visit's own exposures, which is one reason no halo excess is interpreted as a ghost.

Catalogue checks: SIMBAD CONTROL OK via https://simbad.harvard.edu/simbad/sim-tap/sync: M31 cone 600arcsec returned 4762 rows first=[MMD2006]  879 otype=PN? (2026-12-12)
SKYDEX match.py stdout head: skydex commit: bc40040bc20dd6038abe8e65b5ea01042d4f53dc 2026-12-12T20:31:28Z
1 query position(s), radius 70.0 arcsec: 0 match(es) in 0 Skydex finding(s)
NED: not checked (no NED TAP path attempted in this script; recorded NOT CHECKED 2026-12-12) Skydex index: no ghost-census entry exists in the project index (grep, 2026-12-12); match.py at 70 arcsec on the raw passer returns 0 matches (attached log). SIMBAD cone at the passer (70 arcsec, Harvard TAP, positive control OK) returns 0 objects, so no catalogued galaxy is identified at the locus; this is a cone result, not a NED check. NED was not checked (recorded in the attached log).

Not checked: (1) offset ghosts that are not centred on the star — a centred radial census dilutes or misses a ghost at a fixed detector offset, and L3 sky coadds mix detectors and rolls, so this entry sets no limit on offset ghost blobs; (2) detector-by-detector ghost geometry (impossible from sky coadds; would need L2 exposures in detector coordinates); (3) radii inside 3 arcsec (saturation/bleed, excluded) and beyond 60 arcsec; (4) programs and filters outside the frozen sample, including 1084 F062 (no such coadds) and the wide/time-domain programs; (5) the per-source latent predecessor-exposure test, above; (6) NED checks at the raw passer locus (not checked, above).

## Reproduce

The attached bundle contains the dated frozen rules (with the pre-unblinding control-radius amendment), the catalogue-only selection script, the L3 range-read profile script (copied range-read helper included), the summary/limits script, the SIMBAD/Skydex check script, the cutout/cross-filter verification script, the disposition script, this entry generator, and run_all.sh plus the load-gated launcher. Each step is single-threaded (thread environment set before numpy import, nice/ionice, one worker, load-gated). Outputs are rebuilt from the public bucket; the selection step reads the project's cached sky-cell inventories (read-only) which are themselves built from the bucket listing.
