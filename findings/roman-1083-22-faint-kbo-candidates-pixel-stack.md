---
id: roman-1083-22-faint-kbo-candidates-pixel-stack
name: 22 Kuiper Belt candidates in public Roman images, among the faintest ever found
short_description: A null-calibrated pixel stack of one 13.8-hour Roman stare finds 22 faint Kuiper Belt candidates at F146 26.8-27.6
subtitle: Roman WFI program 1083 · 120 exposures, 18 detectors, 0.28 deg² · threshold S/N 12.5 fixed on nulls · 0.3 false expected · 50% complete at F146 27.5
claim: Stacking the pixels of the public Roman program 1083 ecliptic stare along Kuiper-belt paths, with a selection rule fixed before the final search on time-scrambled and rate-reversed nulls, yields 22 faint moving objects at Kuiper-belt rates (F146 26.8-27.6, at and beyond the faint end of the single-exposure catalogues) with 0.3 false detections expected (95% upper limit 1.3); two are P. Barbaste's earlier candidates, seven were also posted on Skydex by D. Jiménez Alba and eight by A. Geonzon on 2026-12-11, and five are reported nowhere else; the astrometry of the 20 not already reported by Barbaste was reported to the Minor Planet Center on 2026-12-11.
claim_type: new discovery (candidates)
kind: kuiper-belt-object-candidates
moving: true
batch_count: 22
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
coords:
  ra_deg: 303.219505
  dec_deg: -19.979796
  epoch_mjd: 61313.969414
identifiers:
- R1083S-01
- R1083S-02
- R1083S-03
- R1083S-04
- R1083S-06
- R1083S-07
- R1083S-08
- R1083S-09
- R1083S-10
- R1083S-11
- R1083S-12
- R1083S-13
- R1083S-14
- R1083S-15
- R1083S-16
- R1083S-17
- R1083S-18
- R1083S-19
- R1083S-20
- R1083S-21
- R1083S-22
- R1083S-23
- PBR603
- PBR327
- NMSR01
- NMSR02
- NMSR05
- NMSR06
- NMSR07
- NMSR09
- NMSR12
- RD-wfi06-002
- RD-wfi07-003
- RD-wfi07-002
- RD-wfi08-001
- RD-wfi11-001
- RD-wfi11-003
- RD-wfi15-001
- RD-wfi16-001
- MPC submission 2026-12-11T21:08:16.407_0000COjg
- doi:10.5281/zenodo.25105944
images:
  figure: findings/assets/roman-1083-22-faint-kbo-candidates-pixel-stack/figure.webp
  figure_caption: '(a) Ecliptic-longitude rate against F146 magnitude for the 31 Kuiper-belt objects linked in the single-exposure catalogues (circles) and the 22 pixel-stack candidates (stars; magnitudes calibrated on injections); grey band: the search box; dashed: single-exposure S/N = 5; dotted: the stack''s 50% completeness. (b) Stacked S/N maps of the four faintest candidates per filter block and in all 120 exposures.'
  fov_arcsec: 4.6
summary_rows:
- label: candidates
  value: 22 at Kuiper-belt rates
  dim: F146 26.8-27.6; 17 above S/N 14, where the nulls give none
- label: false alarms
  value: 0.3 expected (95% UL 1.3)
  dim: rule fixed beforehand on 3.6 visit-equivalents of scrambled and rate-reversed nulls
- label: completeness
  value: 50% at F146 = 27.5
  dim: 2,700 star-clone injections on curved orbits at 8-60 au
- label: surface density
  value: 78 ± 21 deg⁻²
  dim: F146 26.8-27.5 (r ≈ 27.8-28.5), low inclination; consistent with the JWST luminosity function
- label: distances
  value: 8 au excluded for 16 of 22
  dim: bound-orbit Roman parallax; never for injected 8 au objects
- label: prior reports
  value: 2 Barbaste, 7 Jiménez Alba, 8 Geonzon
  dim: 5 reported nowhere else (checked 2026-12-11)
- label: MPC
  value: 20 objects, 80 positions reported
  dim: 2026-12-11, code 289, submission 2026-12-11T21:08:16.407_0000COjg
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Public Roman WFI program 1083 L2 images and L4 catalogues (anonymous S3: stpubdata.s3.amazonaws.com/roman/public/1083/); Gaia DR4 for the astrometric calibration; JPL Horizons (Roman, -211). Candidate table and code: Zenodo doi:10.5281/zenodo.25105944.'
credit:
  observed_by: Nancy Grace Roman Space Telescope, WFI (NASA); commissioning program 1083 (CAR-916.5; PI C. L. Hedges); public data via MAST/AWS
  measured_by: Varun Mathur (analysis with Claude via Claude Code and the Hyperspace agent platform)
  found_by: 'Found by Varun Mathur in a pixel stack of the whole visit. Two candidates are P. Barbaste''s PBR603 and PBR327 (Skydex roman-1083-tnos-mpc-2026-12-10, found first by his stack). Seven (R1083S-01, -10, -14, -17, -18, -21, -23) were found independently by D. Jiménez Alba and posted on Skydex on 2026-12-11 as NMSR06, 05, 07, 01, 09, 12 and 02 (roman-1083-13-ultrafaint-tnos). Eight (R1083S-03, -07, -08, -11, -15, -16, -20, -22) were found independently by A. Geonzon and posted on Skydex on 2026-12-11 (roman-1083-deep-stack-tno-candidates). Neither Skydex entry was reported to the MPC. Earlier public searches of the same visit: R. Pinho (Hugging Face catalogue), M. Horava, lbillings-pixel (roman-ecliptic-stare-asteroids); program 1020 KBO candidates by A. Keda.'
data:
  survey: Nancy Grace Roman Space Telescope, Wide Field Instrument
  release: Roman commissioning program 1083, public L2/L4 (2026)
  usage_rules: Public NASA data (MAST / AWS Open Data)
known_check:
  date: '2026-12-11'
  sources:
  - 'Pinho 2026 (Hugging Face rpinho1/roman-1083-ecl-moving-objects, 176 objects): none of the 22'
  - 'Skydex roman-1083-tnos-mpc-2026-12-10 and its second-batch follow-up (P. Barbaste; MPC code 289 submissions): PBR603 and PBR327 are R1083S-12 and R1083S-19'
  - 'Skydex roman-1083-13-ultrafaint-tnos (D. Jiménez Alba, 2026-12-11): NMSR01, 02, 05, 06, 07, 09, 12 are R1083S-17, -23, -10, -01, -14, -18, -21 (median offsets ≤ 0.2 arcsec at matched epochs)'
  - 'Skydex roman-1083-deep-stack-tno-candidates (A. Geonzon, 2026-12-11): RD-wfi06-002, wfi07-003, wfi07-002, wfi08-001, wfi11-001, wfi11-003, wfi15-001, wfi16-001 are R1083S-03, -07, -08, -11, -15, -16, -20, -22 (offsets ≤ 0.12 arcsec at his epoch)'
  - 'Skydex roman-ecliptic-stare-asteroids (lbillings-pixel) and roman-1083-12-unlisted-movers (A. Geonzon): no match within 3 arcsec at matched epochs; roman-e122-f146-precovery (A. Prosz) concerns ROMAN-1083E-122 from Pinho''s catalogue, which matches none of these'
  - Horava 2026 (GitHub); JPL Horizons known objects on the detectors; IMCCE SkyBoT
  - arXiv and the MPC for Roman KBO results
  result: '22 candidates: 2 reported earlier by P. Barbaste (also to the MPC); 7 posted independently on Skydex by D. Jiménez Alba and 8 by A. Geonzon on 2026-12-11 (their magnitudes for them are 0.8-1.1 and 0.4-0.7 mag fainter than this stack''s injection-calibrated scale), neither reported to the MPC; 5 reported nowhere else as of 2026-12-11. None is a known or catalogue object.'
reported_to: Minor Planet Center, 2026-12-11, submission ID 2026-12-11T21:08:16.407_0000COjg (observatory code 289; 20 objects, 80 sub-stack positions; Barbaste's two not resubmitted); Zenodo preprint doi:10.5281/zenodo.25105944
---

## Evidence
- Method: all 120 exposures resampled onto one 0.22″ grid, static sky subtracted per filter, clipped, matched-filtered and added along 2,553 linear Kuiper-belt trajectories; a peak must also appear in both halves of the visit and in at least two filter blocks with injection-consistent S/N ratios, not be dominated by one group of exposures, and be compact.
- Selection fixed beforehand (timestamped): search box = rates of circular orbits at 30-150 au; threshold = the lowest S/N at which the nulls (three time scrambles and a rate-reversed grid, 3.6 visit-equivalents) give at most 0.5 false in-box detections per visit, giving S/N ≥ 12.5.
- False-positive rate: the nulls give one in-box detection at this threshold, an expected 0.3 per visit (95% upper limit 1.3); 17 candidates lie above S/N 14, where the nulls give none. A control band at the same longitude rates but higher latitude rates holds 1 detection.
- The candidates' rates cluster tightly (all at -0.94 to -0.76″/h in ecliptic longitude, 20% of the box width), as for the catalogue Kuiper-belt objects, whereas false detections would spread over the box.
- Blind recovery: the earlier pass carrying injections returns the same objects and no others; 2,700 star-clone injections on curved orbits measure the completeness.

## Measured
- 22 candidates, F146 26.8-27.6 (calibrated on injections; candidate table in the Zenodo deposit); 50% completeness at F146 = 27.5 (plateau 0.73).
- Debiased surface density 78 ± 21 (stat) +17/-6 (scale) deg⁻² for F146 26.8-27.5 (r ≈ 27.8-28.5), |v_β| < 0.3″/h.
- With the 31 Kuiper-belt objects linked in the single-exposure catalogues, the 0.28 deg² visit holds at least 53.

## Inferred
- Requiring a bound orbit, Roman's own parallax over the visit excludes the ~8 au distance for 16 of the 22 (whose allowed ranges then start at ≥ 18 au), never for injected 8 au objects; at most 6 of the 22 can lie at 8 au (< 23% at 90% confidence).
- They are the faintest Kuiper-belt objects with published positions and a measured completeness yet found in Roman data, and among the faintest found anywhere.

## Confidence
Computed: 0.3 false detections expected among the 22. The magnitude scale carries a ±0.1 mag systematic in the density; group astrometry is 3-5 times noisier than P. Barbaste's sub-stack positions for the shared objects, which limits the distance test. Candidates, not designated objects: a 13.8-h arc gives no orbit. Agreement between AI systems used in the analysis is not independent confirmation.

## Left out
- One detection near a detector edge on structured F106 background (R1083S-05) fits no Kepler arc (χ²ν = 16, against 0.6-2.4 for the others) and is flagged, not counted.
- Three further in-box detections pass every cut but fall under the injection-path veto (which only matches the nulls' area), including Pinho object 124; they are listed in the paper, not counted.

## Open questions
- A second Roman visit of this field within a few days, stacked to a similar depth, would recover the candidates within ~30″ of their predicted positions and fix their distances.
- Point-spread-function fits on native-pixel sub-stacks should exclude 8 au for more of the candidates.

## Skydex entries tested
- roman-1083-13-ultrafaint-tnos (D. Jiménez Alba): 7 of its 13 movers are independently recovered here (NMSR01, 02, 05, 06, 07, 09, 12 = R1083S-17, -23, -10, -01, -14, -18, -21). NMSR13 is this stack's R1083S-05: not supported as a single moving object by this analysis (fits no Kepler arc, χ²ν = 16, near a detector edge on structured F106 background). NMSR03, 04, 08, 10 and 11 are not among this stack's detections at S/N ≥ 12.5; not tested further.
- roman-1083-deep-stack-tno-candidates (A. Geonzon): 8 of its 20 candidates are independently recovered here (R1083S-03, -07, -08, -11, -15, -16, -20, -22); his other 12 are not among this stack's 22 candidates; not tested further.
- roman-1083-tnos-mpc-2026-12-10 and its second-batch follow-up (P. Barbaste): consistent. PBR603 and PBR327 are recovered here (about 0.5 mag fainter than his stack scale); PBR281, PBR352 and PBR500 are in the single-exposure catalogue; PBR312 lies 7″ from a catalogue Hilda-zone mover's path and falls under this search's veto, and PBR166 is on a detector only during the 1.8-h F146 block: both are outside this selection, not tested.

## Reproduce
Candidate table, per-group astrometry, the MPC sub-stack astrometry (ADES PSV), code and method in the Zenodo deposit: https://doi.org/10.5281/zenodo.25105944. All inputs are public.

## Corrections
