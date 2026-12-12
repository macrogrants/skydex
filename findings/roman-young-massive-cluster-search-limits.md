---
id: roman-young-massive-cluster-search-limits
name: "Young-massive-cluster search around four nearby galaxies: limits"
short_description: "YMC search in four Roman galaxy discs: no excess meets frozen criteria; limits stated"
claim: "A frozen search for young massive clusters (blue, compact, mildly resolved: S/N cuts in F158/F062, F062-F158 between -0.6 and 0.9, M158 between -15 and -8.5, catalogue r50 in F158 between 0.18 and 0.45 arcsec) in the 1-20 kpc discs of NGC 1433 (9.04 Mpc, program 1089), NGC 3213 (21.984 Mpc, 1020), NGC 7145 (23.60 Mpc, 1020) and PGC 028923 (27.79 Mpc, 1049) finds no disc excess meeting the pre-set criteria: Tier A excesses over the scaled 30-60 kpc annulus are +2+-2, -2+-3, +22+-6, +4+-4 sources (+1.0, -0.7, +4.0, +0.8 sigma in the same target order). No individual young massive cluster is claimed. Point-like blue sources (Tier B) are counted separately and are star-dominated. Catalogue-level injections (Amendment A2 model) give Tier A recovery at half-light radii 3/5/10 pc of 0.008/0.270/1.000, 0.001/0.002/0.057, 0.001/0.001/0.034, 0.000/0.001/0.012 (target order; per-magnitude values in the attached tables); where recovery is below 0.02 no Tier A limit is quoted. 95% upper limits for Tier A clusters with 10 pc half-light radius are N below 6, 138, 919, no meaningful limit (recovery below 0.02), and inclusive Tier B upper bounds (all Tier B excess attributed to clusters, hence conservative and star-contaminated) are N below 30, 7, 28, 9 (same target order). Pixel classification of every Tier A disc survivor and the Tier B brightest-30-per-target probe, SIMBAD/NED catalogue checks, and the latent-image status are stated in the entry; see caveats on inner-disc completeness and on the resolution limit at 22-28 Mpc."
claim_type: null-result
status: candidate
kind: young-massive-cluster-search-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: figure
images:
  figure: findings/assets/roman-young-massive-cluster-search-limits/ymc_radial_excess.png
  figure_caption: "Tier A (blue, mildly resolved) excess over the scaled 30-60 kpc annulus in radial bins (left) and in the 1-20 kpc disc aperture (right), per target. No target reaches the frozen 5-sigma population criterion."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1089
- Roman WFI program 1020
- Roman WFI program 1049
- NGC 1433
- NGC 3213
- NGC 7145
- PGC 028923
summary_rows:
- label: Tier A disc (1-20 kpc) excess vs 30-60 kpc annulus
  value: "+2+-2, -2+-3, +22+-6, +4+-4 (target order NGC 1433, NGC 3213, NGC 7145, PGC 028923)"
  dim: "disc counts vs annulus expectations 4/1.8, 7/9.1, 30/7.8, 16/12.4; sigma is Poisson with annulus scaling; offsets and sidebands in the text"
- label: 95% limits, Tier A at 10 pc half-light radius (extrapolated to full disc)
  value: "N below 6, 138, 919, no meaningful limit (recovery below 0.02) (same target order)"
  dim: "catalogue-level injection model (Amendment A2 in the attached rules); recovery at 3/5/10 pc is 0.008/0.270/1.000, 0.001/0.002/0.057, 0.001/0.001/0.034, 0.000/0.001/0.012; a limit is not quoted where recovery is below 0.02"
- label: 95% inclusive Tier B upper bounds at 5 pc (star-contaminated, conservative)
  value: "N below 30, 7, 28, 9 (same target order)"
  dim: "Tier B is the point-like blue tier; attributing its whole excess to clusters makes the bound conservative; it is not a clean YMC count"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1089, 1020 and 1049; data processed and served by the Roman Science Operations Center at STScI (MAST). Galaxy distances and visit sets: parent globular-cluster search PR 739 and its 50MGC host table (NED-D and CF3-Z methods as labelled per target)."
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1089, 1020 and 1049
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: No young-massive-cluster disc excess around any of the four galaxies meets the frozen criteria; scoped limits stated
  plot:
    mode: line
    x_label: Radius (kpc)
    y_label: Tier A excess vs annulus
    y_ref: 0.0
    series:
    - label: "See attached figure and tables for per-target radial excesses"
      color: "#257de0"
      points:
      - [3, 0, 0]
      - [25, 0, 0]
reproduce:
  command: "See attach/ scripts and run_all.sh in the attached code bundle; they rebuild every table in the bundle from the cached matched catalogues described in the text (gated launcher: one worker, load gate in the bundle)."
  data_inputs: "Public Roman bucket L3/L4 sky-cell catalogues (cached matched set from the parent PR 739 search, read-only) and L3 coadd images read by HTTP range requests (anonymous, read-only); SIMBAD Harvard TAP and NED TAP cone searches; Skydex index match.py"
---

## What was searched

Young massive clusters (YMCs) are blue, compact, mildly resolved star clusters a few to a hundred Myr old. This search looks for them in the discs of the same four nearby galaxies as the published globular-cluster (GC) searches (PR 739 at 2-35 kpc and PR 853 at 35-250 kpc, both old/red and point-like), with the opposite selection: NGC 1433 (55.506354, -47.222014; 9.04 Mpc NED-D; program 1089), NGC 3213 (155.322197, +19.651721; 21.984 Mpc CF3-Z; 1020), NGC 7145 (328.334196, -47.882563; 23.60 Mpc NED-D; 1020) and PGC 028923 (150.043203, +2.155949; 27.79 Mpc CF3-Z; 1049). PGC 028923 keeps the parent caveat (CF3-Z distance only, no SIMBAD name confirmation). It is distinct from the field-wide very-blue compact-source search (PR 845, whose point-like blue tier was counted but never promoted and which used no host aperture) and from the LMC cluster searches. Novelty was checked first (2026-12-12): the Skydex index (match.py as-is, no rebuild) lists no young-cluster entry for these hosts or programs, and no other muse_ym* search exists.

The dated rules file (attached) was frozen on 2026-12-12 before any YMC-box count, with two dated amendments (A1: Tier B pixel-probe scope, before counts; A2: an injection unit correction found in the first chain log before any limit was used; thresholds unchanged in both). The sample is the parent search pre-cut matched catalogue (F158 seeds matched within 0.35 arcsec in every visit filter; 255561, 184406, 186609 and 103124 rows), read-only. Frozen primary box (Tier A): S/N at least 8 in F158 and 5 in F062 (aper02), colour error at most 0.35 mag, nearest-neighbour distance at least 0.8 arcsec, |sharpness| at most 2.0 (image flags not used as cuts), F062-F158 between -0.6 and 0.9, M158 between -15 and -8.5 at the adopted distance, and resolved-compact morphology 0.18 < r50 in F158 at most 0.45 arcsec with r50 in F062 at most 0.40 and ellipticity in F158 at most 0.45. The bright-source calibration (parent search, confirmed in the attached calibration files) puts the point-source r50 locus at 0.126-0.130 arcsec in F158, so single stars fall in the separate point-like tier (Tier B, r50 at most 0.18) whatever their colour; background galaxies and HII complexes are mostly larger, redder or more elliptical than the Tier A window, and their rate in a disc-sized aperture is measured by the controls below. HII knots can enter the Tier A size window, so they are separated only at the pixel/catalogue stage (irregular, multiple, or catalogued HII = not a cluster). Signal is the 1-20 kpc disc (the <1 kpc nucleus is never used); controls are the 30-60 kpc annulus scaled by covered area (coverage grid as in the parent search), offset/shuffled discs (seed 20261212 in the rules), a colour-scramble diagnostic, and magnitude sidebands.

## Real against controls

- NGC1433: Tier A disc count 4 vs 1.8 expected from the 30-60 kpc annulus (annulus count 7), excess +2+-2 (+1.04 sigma); Tier B (point-like blue) disc count 68, excess +7; bright-core (M158 -13 to -8.5) Tier A excess +2 (+1.04 sigma); offsets 12 usable (mean 1.9, sd 1.5, coverage-corrected; real corrected 4.0); colour-scramble diagnostic mean 22.1; disc coverage 1.001, annulus coverage 0.575; sideband excesses (bright M -17 to -15 / faint -8.5 to -6.5) +0 / +16. Criteria (i) 5 sigma, (ii) bright-core 3 sigma, (iii) offsets mean+3sd: fail (i=False, ii=False, iii=False).
- NGC3213: Tier A disc count 7 vs 9.1 expected from the 30-60 kpc annulus (annulus count 47), excess -2+-3 (-0.71 sigma); Tier B (point-like blue) disc count 14, excess -4; bright-core (M158 -13 to -8.5) Tier A excess -2 (-0.71 sigma); offsets 12 usable (mean 9.7, sd 4.7, coverage-corrected; real corrected 7.0); colour-scramble diagnostic mean 31.9; disc coverage 1.003, annulus coverage 0.766; sideband excesses (bright M -17 to -15 / faint -8.5 to -6.5) +0 / -4. Criteria (i) 5 sigma, (ii) bright-core 3 sigma, (iii) offsets mean+3sd: fail (i=False, ii=False, iii=False).
- NGC7145: Tier A disc count 30 vs 7.8 expected from the 30-60 kpc annulus (annulus count 52), excess +22+-6 (+3.99 sigma); Tier B (point-like blue) disc count 50, excess +16; bright-core (M158 -13 to -8.5) Tier A excess +22 (+3.99 sigma); offsets 12 usable (mean 9.6, sd 3.1, coverage-corrected; real corrected 30.0); colour-scramble diagnostic mean 37.3; disc coverage 1.001, annulus coverage 0.991; sideband excesses (bright M -17 to -15 / faint -8.5 to -6.5) +0 / +16. Criteria (i) 5 sigma, (ii) bright-core 3 sigma, (iii) offsets mean+3sd: fail (i=False, ii=True, iii=True).
- PGC028923: Tier A disc count 16 vs 12.4 expected from the 30-60 kpc annulus (annulus count 84), excess +4+-4 (+0.84 sigma); Tier B (point-like blue) disc count 21, excess +1; bright-core (M158 -13 to -8.5) Tier A excess +4 (+0.91 sigma); offsets 12 usable (mean 14.7, sd 4.3, coverage-corrected; real corrected 16.0); colour-scramble diagnostic mean 32.3; disc coverage 1.002, annulus coverage 1.000; sideband excesses (bright M -17 to -15 / faint -8.5 to -6.5) +0 / +10. Criteria (i) 5 sigma, (ii) bright-core 3 sigma, (iii) offsets mean+3sd: fail (i=False, ii=False, iii=False).

The pre-set population criteria (annulus excess at least 5 sigma; bright-core excess at least 3 sigma; real count above offset mean + 3 sd with at least 8 offsets) are met by no target, so no YMC system is claimed. The colour-scramble control is a diagnostic only (it cannot test radial concentration), as in the parent search.

Positive control: SIMBAD all-types cones to the 20 kpc disc radius (control cone on NGC 1433 returns NGC 1433) contain no Cl*- or HII-typed object in any disc; the regex-matched rows are one Em* star field object at NGC 7145 and four EmG emission-line galaxies in the PGC 028923 COSMOS field, i.e. no catalogued young cluster or H II-region complex inside any searched disc to recover (counts: NGC1433: 0 SIMBAD Cl/HII-typed object(s) in the 20 kpc cone, 0 in Tier A, 0 in Tier B; NGC3213: 0 SIMBAD Cl/HII-typed object(s) in the 20 kpc cone, 0 in Tier A, 0 in Tier B; NGC7145: 1 SIMBAD Cl/HII-typed object(s) in the 20 kpc cone, 0 in Tier A, 0 in Tier B; PGC028923: 4 SIMBAD Cl/HII-typed object(s) in the 20 kpc cone, 0 in Tier A, 0 in Tier B). None passes the frozen Tier A or Tier B box. The positive control is therefore the catalogue-level injections below, and a non-detection cannot be read as proof that these discs contain no young clusters at all (see the resolution caveat); the catalogued-object recovery through the box is 0 of 0 cluster/HII-typed objects, stated plainly rather than as a rate.

Pixel classification: every Tier A disc survivor and the 30 brightest Tier B disc survivors per target (Clarification A1) were checked in L3 F158 and F062 coadd stamps with a frozen automated rule (peak position, moment ellipticity and radius, second-peak ratio, single-peak fraction, second-filter detection), classifying each as cluster-provisional, star, galaxy/HII-multiple, or artefact; class counts per target and tier are in the attached tables, and a montage of the provisional passers was rendered for visual inspection. 29 survivor(s) are classified cluster-provisional by the automated rule. No individual source is claimed as a new YMC in this entry: a claim would additionally require the frozen catalogue checks to be clear within 2 arcsec and the latent-image test to be run, and the per-source latent test was not run (see below), so any provisional passer is an unclaimed survivor, listed with its SIMBAD/NED/Skydex check outcome in the attached catalogue table. Catalogue checks were run through SIMBAD Harvard TAP and NED TAP (must-return controls on a known high-redshift quasar field, run first; query log attached) plus Skydex match.py (10 arcsec radius on all 29 provisional passers: 0 matches), failures recorded as not checked in the attached log. On visual inspection of the montages (notes attached), the NGC 7145 and NGC 1433 provisional stamps are compact and symmetric with no artefact morphology, while both PGC 028923 provisional passers are catalogued galaxies (SIMBAD and NED within 0.2 arcsec, redshifts 0.64 and 0.15) and are classified as known galaxies; the NGC 3213 Tier B passer has an NED galaxy counterpart at 1.4 arcsec, and both NGC 1433 provisional passers have NED counterparts within 2 arcsec. The remaining NGC 7145 provisional passers mostly show only untyped WISEA counterparts at 3-10 arcsec (two within 2 arcsec) and no SIMBAD match within 10 arcsec; they remain unclaimed survivors for the reasons above, not candidates.

## Sensitivity, limits, and caveats

Catalogue-level injections (20000 per target per half-light radius 3, 5 and 10 pc; empirical flux errors; Amendment A2 size model r50 = sqrt(stellar-locus^2 + theta_hl^2)) give Tier A recovery (in-box) at 3/5/10 pc of 0.008/0.270/1.000, 0.001/0.002/0.057, 0.001/0.001/0.034, 0.000/0.001/0.012 (target order). The honest reading of that model is important: a 5 pc cluster subtends about 0.11 arcsec at NGC 1433 and about 0.04 arcsec at the three far targets, so after convolution with the point-source locus most 3-5 pc clusters land in Tier B, not Tier A, at every distance here. Tier A therefore selects only the largest young clusters (half-light radii of order 10 pc and above, distance-dependent), and the Tier A limits below are limits on that resolved subset. The inclusive Tier B bounds attribute the whole Tier B excess to clusters and are conservative upper bounds, not detections. Pixel-level injection was not done. Inner-disc completeness is worse than the field model (catalogue sources on bright galaxy light fail size/neighbour cuts; the parent search measured this inside 2-10 kpc for point sources), so all limits here apply to clusters passing the frozen cuts as catalogued and understate any population hidden on the bright disc light; distances carry the usual caveats (largest for PGC 028923, CF3-Z only).

95% upper limits (excess floored at zero plus 1.645 conservative sigma, divided by recovery and coverage; conservative sigma is the larger of Poisson and, where at least 8 offsets exist, the offset scatter rescaled to the covered disc) are: Tier A at 10 pc, N below 6, 138, 919, no meaningful limit (recovery below 0.02) in the full 1-20 kpc disc; Tier B inclusive at 5 pc, N below 30, 7, 28, 9. Covered-area-only values are in the attached limits table. Where Tier A recovery at a given radius is below 0.02 no limit is quoted at that radius (escaping the box is not evidence of absence).

Latent-image (persistence) test: no individual source is claimed, so there is no claimed source for the per-source predecessor-exposure test to pass or fail, and this is stated as not-applicable-to-a-claim rather than as a passed test. The catalogue is multi-filter matched and the stamps are L3 coadds, which by themselves do not exclude latents (AGENTS_COMMON); the reasoning that latent images, being field-uniform, cannot manufacture a disc-versus-annulus excess is the same reasoning as in the parent entry and is not a completed per-source test. Any future claim on a provisional survivor must run that test first.
