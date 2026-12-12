---
id: roman-ucd-candidate-within-visit-variability-search-limits
name: 'Roman commissioning images: within-visit variability search of pm ultracool-dwarf candidates (Kepler and COSMOS), and its limits'
short_description: 'No claim-ready within-visit variable among 186 pm ultracool-dwarf candidates (Kepler + COSMOS); limits stated'
claim: 'A frozen within-visit (minute-scale) variability search was applied to the ultracool-dwarf (UCD) candidate lists of the earlier pm searches: program 1087 Kepler (kepler1087 final-run table) rows classed ultracool dwarf candidate (177), and program 1049 COSMOS final rows classed UCD (8) or T dwarf (1 known T5 control, flagged and excluded from any new-variable count), using only Roman Level-4 catalogue fluxes in repeat exposures within the same visit. The UCD candidates themselves are not re-claimed and their pm classifications are not re-tested. This test is distinct from the wave-2 ucdvar entry (PR 743), whose primary screen for these same pm rows was cross-visit epoch-mean variability, and from muse_wdvar (PR 842), which searched pm white-dwarf candidates within visits. No target passes the frozen primary screen in any tier and no target is claim-ready. In COSMOS, 14 target-visits are primary-testable (median per-point fractional error 1.3 per cent) and none passes primary or secondary; the combined COSMOS ensemble (45 magnitude-matched field stars plus 67 named non-UCD final rows) passes primary in 0 of 182 testable visits and secondary in 1 of 330. In Kepler each target appears in only about 2 exposures per visit cluster (about 1.5 to 2 minutes apart), so only 6 target-visits are primary-testable; 10 of 177 targets pass a frozen secondary pair screen in a single visit (9 in visit 0, 1 in visit 1), against 18 of 268 disc-dwarf control visits (6.7 per cent) passing identically, and all 10 fail the pixel aperture ratio test, so all 10 are unresolved catalogue-level pair excursions, not variables. Injected sinusoids (20 per cent semi-amplitude) are recovered by the COSMOS primary screen in 71, 65, 42, 8 and 0 per cent of trials at 5, 15, 45, 120 and 360 minute periods; 5 to 10 per cent amplitudes are never recovered anywhere. Kepler therefore supports no variability limit beyond the pair systematics measured on controls, and COSMOS is sensitive only to large (roughly 20 to 40 per cent), short-period within-visit changes.'
claim_type: null-result
status: candidate
kind: ucd-variability-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-ucd-candidate-within-visit-variability-search-limits/passer_panels.png
    label: 'Panels: eight of the ten Kepler F146 secondary-screen passers (the eight smallest screen p-values), catalogue flux divided by the visit median against minutes within the visit. Blue is visit 0 (2026-10-09/10 clusters), orange visit 1 (2026-11-03). Every passer excursion is a single-visit 2 to 3 point pair; all ten fail the pixel aperture ratio test. The other two passers (J193058.25+425339.7, J194904.38+434312.8) are tabulated in the bundle.'
  - src: findings/assets/roman-ucd-candidate-within-visit-variability-search-limits/injection_recovery.png
    label: 'Injection recovery of the frozen screens into ensemble-star light curves at the real within-visit sampling. Left: COSMOS primary screen, fraction of primary-testable visits recovered. Right: Kepler secondary pair screen, fraction of disc-dwarf control stars recovered in at least one visit. Amplitudes 0.05 and 0.10 are never recovered in either field.'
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
- Roman WFI program 1049
- Roman WFI program 1087
summary_rows:
- label: Targets searched (frozen rows)
  value: 186 (Kepler ultracool 177; COSMOS UCD 8 + known T5 control 1)
  dim: 'Read-only pm lists; UCD classifications inherited from pm, not re-claimed. The 15-row pm EDFS list has no UCD-class row and is excluded (see Evidence)'
- label: Points and primary-testable visits
  value: 'Kepler 408 points, 6 testable visits; COSMOS 84 points, 14 testable visits'
  dim: 'Kepler targets have about 2 exposures per visit cluster (~1.5-2 min apart); COSMOS UCD visit-filter groups have 2 to 4 points'
- label: Screen passers (targets)
  value: 'Primary 0 in all tiers; secondary (pair) screen: Kepler 10 targets single-visit only; COSMOS 0'
  dim: 'Controls: Kepler disc secondary 18/268 visits (6.7%); COSMOS ensemble primary 0/182 visits, secondary 1/330'
- label: Claim-ready variables
  value: 0 in all tiers
  dim: 'Frozen rules: two-visit or split-half replication, ensemble rate below 1 per cent, scramble, flag and offset sensitivity, pixel and latent checks; all 10 Kepler secondary passers fail pixels'
- label: Injection recovery
  value: 'COSMOS primary, sine 20%: 71/65/42/8/0 per cent at 5/15/45/120/360 min; sine 40%: 92/89/82/33/10 per cent; 5-10%: 0 per cent'
  dim: 'Kepler secondary, sine 40% at 5 min: 173/257 control stars recovered in >=1 visit; no period recovery is claimed at these samplings'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049 and 1087; data processed and served by the Roman Science Operations Center at STScI (MAST). Target lists: the pm search candidate tables (Kepler kepler1087 final-run table on disk; COSMOS final list), used read-only.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049 and 1087
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: No claim-ready variable; COSMOS sensitive only to large short-period changes, Kepler untestable beyond pair systematics
  plot:
    mode: line
    x_label: Injected period (minutes)
    y_label: Fraction of COSMOS primary-testable visits recovered (sine, 40% semi-amplitude)
    y_ref: 0.5
    series:
    - label: "Sine injections, COSMOS primary screen"
      color: "#257de0"
      points:
      - [5, 0.917, 0.0]
      - [15, 0.889, 0.0]
      - [45, 0.819, 0.0]
      - [120, 0.333, 0.0]
      - [360, 0.097, 0.0]
reproduce:
  command: 'See run_all.sh in the attached code bundle; it lists every step in order and rebuilds the light curves and tables from the read-only pm Level-4 products and the public bucket.'
  data_inputs: 'Read-only Level-4 detection tables from work/pm in the project repository (aggregated from the public Roman bucket); Level-2 pixel spot-checks and predecessor Level-4 catalogues by HTTP range reads from the public bucket (nothing kept); Skydex index in this repository'
---

## Evidence

The starting lists are the pm Kepler table (program 1087, kepler1087 products on disk; class "ultracool dwarf candidate", 177 rows; this is the same 177-row list screened cross-visit in the ucdvar entry PR 743) and the pm COSMOS final table (program 1049; cls "UCD" 8 rows plus cls "T dwarf (known: CFBDS J100113+022622, T5)" 1 row, flagged as a known control and excluded from any new-variable count; this final list is the published pm result and its classifications, including the distances in the pm UCD class table, are inherited here, not re-tested or re-claimed). The 15-row pm EDFS table (program 1062) contains no UCD or T class at all (M dwarf 7, halo subdwarf or cool white dwarf 3, motion not confirmed 3, white-dwarf candidate 2) and is therefore excluded from this UCD sample; the exclusion is recorded in the frozen rules so it is auditable, and it differs from ucdvar tier A6, which used all 15 rows regardless of class. The Kepler list provenance is preliminary in the pm record (second pass complete for 91.7 per cent of the tile area at the pm pause; the kepler1087 table used here is the final-run table present on disk, as in ucdvar). This search covers variability only. It is distinct from ucdvar (PR 743): that search screened these pm rows with a cross-visit epoch-mean statistic, and its only within-visit screen was applied to the separate work/ucd s1020 single-date list, not to pm rows. It is also distinct from muse_wdforced (PR 913), whose lesson is inherited here: a single-visit pair pass is unresolved, not a variable, absent repetition. Rules were frozen in a dated file (2026-12-12 22:31 UTC) before any variability statistic was computed: tiers, epoch inventories, 1.0 arcsec matching to Level-4 fluxes, no image_flags cut (the OTHER_BAD_PIXEL bit-30 fraction was measured instead: 9.8 per cent of matched points and 10.7 per cent of S/N>=10 points; DO_NOT_USE bit 0: 0.0 per cent), a constant-flux chi-square per visit-filter and per pooled visit with ensemble jitter added in quadrature, a Lomb-Scargle diagnostic on pooled groups with at least 6 points, the wdvar primary screen and secondary pair screen verbatim, and claim-ready rules requiring two-visit or split-half replication, an ensemble pass rate below 1 per cent, scramble/flag/offset sensitivity, and pixel plus latent-predecessor checks. A counts-only cadence audit before freezing (group sizes and times only, no variability statistic) showed Kepler groups are median n=2 per visit-filter, which is why the scope is a pair test with an ensemble floor in Kepler, following the wdvar/wdforced lessons. Match verification: the separation function on the known Kepler CPM pair gives 3.14 arcsec against the pm value 3.1 arcsec; median matched separations are 0.004 arcsec in all tiers except the named COSMOS controls (0.007 arcsec); COSMOS catalogue positions match their master positions to 0.002 arcsec at worst; and for six COSMOS exposure-detector combinations containing a UCD target the bucket Level-4 psf_flux reproduces the pm aggregated magnitudes and S/N exactly (delta-mag 0.0000, S/N ratio 1.000), so the pm roman_det table is used as the Level-4 source for COSMOS. Per-exposure ensemble offsets were measured before the search: of 473 exposure cells, 50 had at least 5 ensemble stars and all were within 2 per cent (no correction and no exclusions); the remaining 423 cells had too few ensemble stars to measure an offset. Jitter from ensemble residuals is 0.000 in both COSMOS filters and 3.44 per cent for Kepler F146 (median catalogue fractional errors: Kepler targets 0.48 per cent, COSMOS UCD targets 1.3 per cent).

## Measured

- **Tier K_UCD, Kepler 1087 ultracool rows (177 targets, 408 points, 2 visit clusters 2026-10-09/10 and 2026-11-03, F146 only, median magnitude AB 19.2).** 174 targets have at least one group with n>=2; 183 target-visits are secondary-testable and only 6 are primary-testable (n>=4 in a visit). Primary screen: 0 passes. Secondary pair screen (n>=2, chi2 p<1e-5, semi-range>=0.15, max deviation>4 sigma): 10 targets pass, each in one visit only -- nine in visit 0 (J191823.99+495310.9, J191922.36+505232.5, J192000.81+520847.8, J192350.33+444920.8, J193006.24+420536.2, J193058.25+425339.7, J193111.41+470618.9, J193625.58+473825.1, J193629.18+414023.9) and one in visit 1 (J194904.38+434312.8) -- i.e. 10 of 183 secondary-testable target-visits (5.5 per cent), against the disc-dwarf controls from the same file: 18 of 268 testable visits (6.7 per cent, 18 control targets) pass the identical screen, and 0 of 5 primary-testable control visits pass primary. There is no excess over controls, no passer repeats in the other visit, and the frozen ensemble rule (below 1 per cent) blocks any claim. Pixel spot-checks of all 10 passers (aperture flux change between the pair exposures against the catalogue change, pass band ratio 0.5 to 1.5): all 10 fail, with pixel/catalogue ratios 0.346, 2.874, 0.357, 0.489, 0.121, 0.055, 0.178, 0.247, -0.086 and -0.196 in the order listed above (the largest catalogue excursion, J193111.41, has catalogue fractional change 4.21 while the pixel aperture changes by only 0.75; J192350.33 at 0.489 is the closest to the pass band and still fails). Two of the ten also fail the flag-sensitivity rerun (J193111.41, J194904.38). A disc-dwarf control passer pixel-checked for calibration (J192649.33+412814.9) also fails pixels (ratio 0.106). Latent-predecessor checks for all 12 pixel-checked objects (10 targets plus 2 controls): the estimated latent fraction of the deviation is 0.0 in every case (no catalogue source within 6 px in either predecessor exposure), PASS/negligible throughout, so latents do not explain any passer. Per-object verdicts for all 177 Kepler targets are in the bundle: 10 PIXEL_FAILED, 164 NO_PASS, 3 UNTESTABLE (no group with n>=2).
- **Tier C_UCD, COSMOS 1049 UCD/T rows (9 targets including the known T5 control, 84 points, 3 visits 2026-10-24 / 11-12 / 12-08, F062+F158 catalogues of which F158 dominates at sn>=3, median magnitude AB 21.0).** Per visit a target has 2 to 4 F158 points (cadence about 110 s). 14 target-visits are primary-testable and 26 are secondary-testable; 0 pass primary and 0 pass secondary. The magnitude-matched field ensemble (45 master stars within 0.75 mag of a UCD target F158 magnitude, at least 4 F158 detections): 0 primary passes in 77 testable visits, 1 secondary-passing visit in 134 (ensemble source 29080, visit 1; its pooled pixel ratio is 0.923 but that ratio mixes F062 and F158 catalogue fluxes and is not used for any target claim). The 67 named non-UCD COSMOS final controls (WD, ambiguous and M rows): 0 passes in 105 primary-testable visits and 0 secondary passes in 196 testable visits. Combined COSMOS ensemble rates: primary 0/182 visits, secondary 1/330 visits (0.3 per cent). A scramble survey of 72 ensemble pooled groups (5 time scrambles each) gives median real Lomb-Scargle power 0.78 against median scrambled maximum 0.94 (13.9 per cent of groups have real power above all 5 scrambles): at these point counts the Lomb-Scargle maximum is saturated, so no period claim is possible and none is made. Per-object verdicts: all 9 COSMOS targets NO_PASS.
- **Catalogue checks (2026-12-12).** Skydex index (code/skydex/match.py, 5 arcsec cones) for the 10 Kepler passers: each matches exactly one finding, the PR 743 ucdvar entry table row for that same object at 0.0 arcsec -- i.e. these objects are already listed there as cross-visit screen passers (6 of the 10 were also ucdvar A4 screen passers; the table lists all 177 A4 targets) -- and no other Skydex match. Gaia DR3 cone checks (10 arcsec, TAP, read-only) were run with a must-return control first: a cone at the known Gaia source Roman J184702.27+481128.4 returned exactly its pm g_id source 2119732696070830464, confirming the query path; the same cones for the 10 passers returned 1, 2, 1, 2, 1, 0, 0, 1, 1 and 5 Gaia sources within 10 arcsec respectively (two passers have a second Gaia source inside the cone, consistent with the blend-sensitive pixel failures, but no identification is claimed from this). SIMBAD was not checked: both TAP endpoint forms tried returned HTTP 404 on the control cone, so by the frozen rule every SIMBAD result is recorded as not checked rather than as queried. VSX was not checked (no covering on-disk bycatch table was used and no live query made); no claim rests on a VSX or SIMBAD check. Nothing has been sent to any catalogue or index.

## Inferred

Injection recovery through the identical frozen screens (signal injected into real ensemble sampling and errors; noiseless-signal injections, so recovery fractions are optimistic): COSMOS primary screen recovers sinusoids of 20 per cent semi-amplitude in 71, 65, 42, 8 and 0 per cent of testable visits at periods 5, 15, 45, 120 and 360 minutes, and 40 per cent in 92, 89, 82, 33 and 10 per cent; box dips of 40 per cent depth (duty 0.25) in 54, 65, 51, 26 and 8 per cent. Amplitudes of 5 and 10 per cent are recovered in 0 per cent of trials at every period in both fields. Kepler secondary pair screen recovers a 40 per cent, 5-minute sinusoid in at least one visit for 173 of 257 disc-control stars, but only 34 of 257 at 15 minutes and 13 of 257 at 45 minutes; a 20 per cent, 5-minute sinusoid is recovered for 45 of 257. The defensible limits are therefore narrow and tier-specific. In COSMOS there is no catalogue-level within-visit excursion at or above the frozen 15 per cent semi-range in any of the 14 primary-testable UCD visits, and the search is sensitive only to changes of roughly 20 to 40 per cent or larger at periods of about 45 minutes or shorter; the few-per-cent rotation modulation typical of brown dwarfs on hour timescales is entirely unconstrained by these data. In Kepler the frozen primary test is possible for only 6 of 366 target groups, and pair differences at the 15 to 68 per cent semi-range level occur in disc controls at the same rate as in UCD candidates (6.7 versus 5.5 per cent of testable visits) and are not present in the pixels at the catalogue size, so no variability limit below those systematics can be defended there. Periods are not recovered anywhere: within-visit spans and point counts (at most 4 F158 points per COSMOS visit for these targets, 2 to 3 Kepler points) do not support a period claim, and the scramble survey shows the Lomb-Scargle maximum is saturated by construction.

## Confidence

High confidence in the zero claim-ready verdict: it does not rest on the screen alone. No target passes the primary screen in any tier; the COSMOS ensemble primary rate is 0/182; the ten Kepler secondary passers are single-visit, at or below the disc-control rate, and all ten fail the pixel ratio test (one barely, at 0.489 against a 0.5 bound, and the rest by large factors or in sign). Confidence in the COSMOS sensitivity fractions is moderate (noiseless injections measure screen sensitivity to catalogue-level signals, not pixel-level efficiency for blends). The dominant unknown is stated plainly: most Kepler exposures have too few ensemble stars to measure per-exposure offsets (423 of 473 cells), so detector-pair flux-scale differences cannot be corrected star-by-star in that field, and the pair test there is bounded by the measured 6.7 per cent control rate.

## Left out

- The pm EDFS 15-row list (no UCD-class row; see Evidence) and the work/ucd s1020/EDFS UCD lists screened within-visit as ucdvar tier B1 (92 rows): those are different target lists and are not re-tested here; if the coordinator judges the B1 test to be the same test as this one, this entry should not be published as a separate result.
- Cross-visit (epoch-mean) variability for these pm rows is out of scope by design (it is the ucdvar PR 743 design, with its Kepler per-visit flux-scale and EDFS F062 epoch-offset systematics documented there); within-visit normalisation makes the present test immune to those cross-visit offsets.
- Groups below the frozen minima (Kepler: all but 6 target-visits for the primary screen; COSMOS: groups with n=1, and F062 groups mostly below sn>=3 for these faint UCDs). The Kepler scope is therefore the pair test with its ensemble floor, as frozen.
- SIMBAD: not checked (TAP control failed with HTTP 404 on both endpoint forms; recorded as not checked). VSX: not checked. Gaia variability classifications were not used; the scope is the Roman within-visit fluxes plus the controlled Gaia cone counts reported above.
- Pixel and latent checks cover the 12 screen passers only (10 targets, 1 disc control, 1 COSMOS ensemble control); no claim rests on an unvetted source, and no target without a screen pass was pixel-vetted.
- Forced pixel photometry of single points (the muse_wdforced follow-up design) is not in the frozen rules and was not run; the ten Kepler passers are left as pixel-failed catalogue pair excursions, not as unresolved variables, because every one fails the frozen pixel ratio test.

## Open questions

- What drives the Kepler pair differences (15 to 68 per cent semi-range in about 6 per cent of stars in both UCD candidates and disc controls, mostly in visit 0, and largely absent in pixels at the catalogue size)? The pixel failures point to detector-dependent blending/deblending between the two overlapping tile exposures, as in the wdvar/wdforced Kepler findings. A per-detector-pair aperture-versus-PSF comparison on the full Kepler catalogue would settle the mechanism and could reopen the pair test.
- Would deeper COSMOS-like revisits (more exposures per visit, or visits hours apart) recover the hour-timescale rotation modulation of brown dwarfs that this search is blind to at 5 to 10 per cent amplitudes? At the present 1.3 per cent per-point errors and 2 to 4 points per visit, only the largest short-period changes are testable for COSMOS UCDs.
- Are any pm UCD candidates variable on cross-visit timescales once the ucdvar epoch-scale systematics are corrected at pixel level? That is the PR 743 open question restated; this within-visit search does not address it.

## Reproduce

The attached code bundle contains the frozen dated rules, the target and light-curve builder (read-only pm Level-4 products, with the bucket Level-4 verification and the known-pair arcsec check), the frozen statistics with ensemble offsets and jitter, the catalogue vetting with scrambles and injections, the pixel and latent-predecessor vetting (range-read Level-2 cutouts, predecessor Level-4 catalogues deleted after use), the summary/figure script and the per-target verdict builder. run_all.sh lists the main steps in order. Every number in the entry is in the attached tables bundle, including the per-object verdict for all 186 primary targets.
