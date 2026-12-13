---
id: roman-m13-wd-sequence-cmd-search-limits
name: 'M13 white-dwarf CMD-sequence search in Roman program 1055: limits'
short_description: 'M13 WD CMD box (1055): no cluster excess in tiers A/B; 3 blue passers unresolved, none claimed'
claim: 'A frozen white-dwarf CMD box (F062-F213 in [-2.20,-0.35] and F106-F213 in [-1.60,-0.35], frozen 2026-12-13 from step-zero CMD audit aggregates and blackbody colours before any box count) was applied to the program-1055 M13 colour catalogues (visit-2 F062/F087/F106/F129/F146/F184/F213 coadds matched at 0.12 arcsec to the F146 light-curve reference stars; 183539 date-1 quality stars, 154086 in the amended clean sample of dated Amendment A1). Cluster distance is stated as distance modulus about 14.3 (7.1-7.4 kpc, E(B-V)=0.02); the box therefore tests hot cluster white dwarfs at F146 23.0-26.0 (tier A 23.0-24.5, tier B 24.5-26.0) in the cluster zone (r at most 8 arcmin) against colour-shifted boxes, colour scrambles, an extended-source gauge, and an offset field zone (r at least 15 arcmin) with the same cuts. Tier A: 3 real cluster-zone passers versus shifted controls 11 (+0.7 mag) and 2 (-0.7 mag), mean 6.5 (ratio 0.46), versus 14 raw field-zone passers (4.8 expected in the cluster zone by occupied-area scaling) — no excess. Tier B: 0 real, 0 shifted, 0 field. No candidate is claimed. The 3 tier-A cluster passers are real point sources on pixels (3/3 pixel pass, blue again in visit-1 colours, no SIMBAD row within 5 arcsec, no Skydex entry within 2 arcsec) but they fail the frozen tier-excess rule, have no Gaia proper-motion membership, and all lie at r 5.8-7.3 arcmin with none in the crowded core, so they are listed as unresolved blue passers, possibly field white dwarfs projected on the cluster outskirts. Positive controls: SIMBAD white-dwarf candidates in the field (31 within 0.75 deg) recover 2 in the box (both tier C); a strict Gaia white-dwarf subset (50 in the parent) recovers 27 in the box, all at bright foreground tiers. A catalogue-level completeness model gives recovery about 0.84-0.86 at F146 23.5 for 6000-12000 K, falling to zero by F146 24.5 because the F213 error cut fails — tier B is effectively blind and the searchable range is the hot end only. This is distinct from the M13 periodic-variable search (PR607, with tier-B follow-ups PR652/PR653) and the M13 eclipsing-binary BLS census (PR903), which select on variability, not CMD locus position, and from the field white-dwarf CMD searches PR856/PR980 in programs 1062/1084/1049, which did not search 1055.'
claim_type: null-result
status: candidate
kind: m13-wd-sequence-cmd-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-m13-wd-sequence-cmd-search-limits/cmd.png
    label: 'Program 1055 CMD (amended clean sample, cluster zone r at most 8 arcmin): F062-F213 versus F146. Red outline is the frozen WD box in tier A; blue circles are the strict Gaia white-dwarf positive control in the box (all bright tier C, foreground); red squares are the 3 tier-A cluster passers, unresolved and not claimed. The main-sequence locus at F146 23-25 sits at F062-F213 about +1.3 to +1.5, far redward of the box.'
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-m13-wd-sequence-cmd-search-limits/counts.png
  figure_caption: 'Tier A/B box counts in the cluster zone: real versus colour-shifted controls, with raw field-zone counts. No tier shows an excess.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1055 (M13)
summary_rows:
- label: Parent and clean samples
  value: '183539 date-1 quality stars; amended clean 154086 (cluster zone 119515, field zone 7546)'
  dim: 'Startable F146 reference stars (read-only) with 0.12 arcsec colour matches; clean = finite F062/F106/F213 with mag errors <0.15. Frozen v1 clean (with is_ext and saturation cuts) was 34033 and rejected all positive controls (Amendment A1)'
- label: Tier A (F146 23.0-24.5) real vs controls, cluster zone
  value: '3 real of 26124 clean; shifted +0.7/-0.7 = 11/2 (mean 6.5, ratio 0.46); scramble mean 0.0; field raw 14'
  dim: 'Field expected in cluster zone 4.8 by occupied-area scaling (221 vs 642 one-arcmin cells) and 130.9 by per-clean scaling (biased denominator, stated); no excess under either scaling'
- label: Tier B (F146 24.5-26.0)
  value: '0 real of 1405 clean; shifted 0/0; field 0 of 606 clean'
  dim: 'Completeness model recovery is zero at F146 at least 24.5 (F213 error cut), so tier B is blind, not a useful null'
- label: Positive controls
  value: 'SIMBAD WD candidates: 5/31 matched to clean stars, 2 in box (tier C). Strict Gaia WDs: 27/48 clean in box (tier C/out, foreground)'
  dim: 'PSR J1641+3627F companion (SIMBAD WD, r=0.95 arcmin): no clean match within 0.5 arcsec (nearest quality star 0.99 arcsec), recovery 0 for that object, stated'
- label: Pixel verification (13-target demo/control sample, cap 36)
  value: '9/13 pass: cluster A 3/3, field demo 3/3, inter demo 1/2, PC1 SIMBAD 2/2, PC2 Gaia 0/3 (comparison-star growth not obtained on wfi14)'
  dim: 'Growth, centroid, second-peak and catalogue-level latent-predecessor tests per target in tables; crowding in the core is the stated systematics'
- label: Completeness (catalogue-level model)
  value: 'Recovery about 0.84-0.86 at F146 23.5 (6000-12000 K); zero by 24.5'
  dim: 'Colour-catalogue error-versus-magnitude relations plus empirical clean fractions; pixel stage excluded, stated'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1055; data processed and served by the Roman Science Operations Center at STScI (MAST). Parent light-curve and colour catalogues are read-only project products; SIMBAD was queried read-only with a must-return control.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1055
  release: First public commissioning release (bucket listing of 2026-12-09)
reproduce:
  command: sh findings/code/roman-m13-wd-sequence-cmd-search-limits/run_all.sh
  files:
  - path: findings/code/roman-m13-wd-sequence-cmd-search-limits/tables.txt
    label: 'Concatenated result tables (summary, counts versus all controls, positive-control recovery, pixel vetting, SIMBAD and Skydex checks, completeness model, audits)'
  - path: findings/code/roman-m13-wd-sequence-cmd-search-limits/run_all.sh
    label: 'Full chain in order (1 worker, load gate per dated rules)'
  - path: findings/code/roman-m13-wd-sequence-cmd-search-limits/01_audit.py
    label: 'Step-zero inventory and locus audit (1 arcsec join; crowding lesson)'
  - path: findings/code/roman-m13-wd-sequence-cmd-search-limits/01b_audit2.py
    label: 'Audit on the 0.12 arcsec startable colours (locus aggregates, radial zones, SIMBAD WD matches)'
  - path: findings/code/roman-m13-wd-sequence-cmd-search-limits/02_select.py
    label: 'Frozen v1 selection and controls (is_ext/saturation clean; reported verbatim)'
  - path: findings/code/roman-m13-wd-sequence-cmd-search-limits/02b_select.py
    label: 'Amended A1 selection and controls (primary results)'
  - path: findings/code/roman-m13-wd-sequence-cmd-search-limits/03_pixel.py
    label: 'Level-2 pixel verification and latent-predecessor estimate (Amendment A2 sample)'
  - path: findings/code/roman-m13-wd-sequence-cmd-search-limits/04_simbad.py
    label: 'Controlled SIMBAD Harvard TAP cones on the pixel sample'
  - path: findings/code/roman-m13-wd-sequence-cmd-search-limits/05_inject.py
    label: 'Catalogue-level completeness model (synthetic cluster white dwarfs)'
  - path: findings/code/roman-m13-wd-sequence-cmd-search-limits/06_summary.py
    label: 'Counts figure, CMD figure and summary text'
  - path: findings/code/roman-m13-wd-sequence-cmd-search-limits/07_make_tables.py
    label: 'Tables bundle builder'
  - path: findings/code/roman-m13-wd-sequence-cmd-search-limits/RULES.md
    label: 'Dated frozen rules with Amendments A1 and A2'
  - path: findings/code/roman-m13-wd-sequence-cmd-search-limits/calcut.py
    label: 'Level-2 ranged-read cutouts (copied read-only from the M13 project code)'
  - path: findings/code/roman-m13-wd-sequence-cmd-search-limits/common.py
    label: 'Shared M13 project helpers (copied read-only)'
---

## Evidence

Rules were frozen in a dated file on 2026-12-13 before any white-dwarf box count, after a step-zero audit of the program-1055 exposures and on-disk catalogues (1600 exposures of 66.4 s: F146 1468, F213 28, F087 28, F158 28, F062/F106/F129/F184 12 each; visit-2 sky-cell coadd colour catalogues F062 to F213 on disk in the M13 project products) and after aggregate-only locus calibration. Two dated amendments are recorded in the rules and in the tables bundle: A1 (2026-12-13, after the v1 counts and positive controls, before any pixel read) drops the is_ext and saturation cuts from the clean sample because in this deep crowded reference table is_ext is True for 73 per cent of quality stars (98 per cent of the Gaia white-dwarf control) and the frozen v1 clean sample recovered 0 of 50 strict Gaia white dwarfs; the box, tiers and zones are unchanged and the v1 counts are reported verbatim. A2 (2026-12-13, after the A1 counts) re-scopes the pixel stage to a labelled 13-target demonstration/control sample because no tier passed the excess rule, so no candidate was claim-eligible. Novelty: PR607 (M13 periodic variables) and its PR652/PR653 follow-ups select on F146 variability, PR903 (M13+bulge eclipsing-binary BLS limits) selects on periodic eclipses, and PR856/PR980 select white dwarfs by CMD locus in programs 1062/1084/1049 only; the on-disk M13 CMD figure was a diagnostic for the periodic search with no white-dwarf box frozen and no white-dwarf candidates listed. No duplicate M13 white-dwarf CMD-sequence search was found. Cluster parameters stated throughout: centre 250.4218, +36.4599; distance modulus about 14.3 (7.1-7.4 kpc); E(B-V)=0.02, so reddening shifts in F062-F213 are below about 0.03 mag and absorbed in the box margins. No per-object distance is claimed for any passer.

## Measured

- **Box counts versus controls (Amendment A1 clean sample).** Tier A (F146 23.0-24.5), cluster zone: 26124 clean, 3 real in the box; shifted controls +0.7 mag give 11 and -0.7 mag give 2 (mean 6.5, ratio 0.46, excess -1.1 sigma); the +1.4 shift gives 36 (the red locus tail); the joint shift gives 18. Independent C1 scrambles (20 permutations) give mean 0.0 in cluster tier A — the 3 passers do have jointly blue C1 and C2, unlike permuted colours — but the shifted-box and field controls, which preserve real stars, show the same count is expected without any cluster sequence. Field zone (r at least 15 arcmin, same cuts): 2794 clean in tier A, 14 raw box passers. Scaled to the cluster zone that is 4.8 passers by occupied-area scaling (221 vs 642 occupied one-arcmin cells) and 130.9 by per-clean-star scaling; the per-clean scaling is stated as biased because the cluster-zone clean denominator is dominated by cluster main-sequence stars that have no field counterpart, but the tier fails under both scalings, so the conclusion does not depend on the choice. Tier B (24.5-26.0): cluster 1405 clean, 0 real, shifted 0/0, scramble 0.0; field 606 clean, 0 raw. Extended-source gauge (is_ext True stars, same colour cuts): tier A/B box counts 0/0 in the cluster zone and 12/0 in the field zone, so extended galaxies do not populate the tier A/B box in the cluster zone; in tier C they dominate (12712 cluster), as expected. Tier C (18.0-23.0, control tier, never claimed): 14332 of 87983 clean cluster passers, concentrated at bright magnitudes (F146 18-19) and in the core (6372 of 10354 clean at r under 2 arcmin) — the blue horizontal branch, a stated contamination for bright blue boxes and the reason tier C cannot nominate cluster white dwarfs at this distance modulus.
- **Radial dependence (crowding systematics).** Tier-A clean stars by radial zone: r0-2 arcmin 0 (no clean tier-A star exists in the core at all), r2-5 9365 with 0 box passers, r5-8 16759 with the 3 passers, r8-15 11644 with 4, r15+ 2794 with 14. The search is therefore blind in the inner 2 arcmin at tier-A magnitudes and diluted at 2-5 arcmin; all 3 cluster passers lie at r 5.8-7.3 arcmin, outside the half-light region where a cluster white-dwarf sequence should be most concentrated. This radial pattern, plus the higher field-zone rate, is evidence against a cluster-sequence reading of the 3 passers.
- **The 3 tier-A cluster passers (unresolved, not claimed).** (1) RA 250.504036, Dec 36.377383, F146 23.587, F062-F213 -1.199, F106-F213 -0.981, r 6.35 arcmin, nn 1.15 arcsec, wfi13 sid 9960. (2) RA 250.328335, Dec 36.520305, F146 23.857, F062-F213 -0.858, F106-F213 -1.026, r 5.79 arcmin, nn 1.90 arcsec, wfi15 sid 15135. (3) RA 250.271146, Dec 36.460540, F146 23.699, F062-F213 -0.742, F106-F213 -0.857, r 7.27 arcmin, nn 1.42 arcsec, wfi18 sid 9014. All three: pixel point-source PASS (growth 1.20-1.52 against same-exposure comparison medians 1.53-1.66, centroids within 0.42 px, second-peak fraction at most 0.05, catalogue-level latent fraction 0), visit-1 colours blue again (F087-F213 on date 0 between -1.51 and -0.73), no SIMBAD row within 5 arcsec (Harvard TAP, control cone on KIC 8462852 returned the expected star at 1.1 arcsec), no Skydex entry within 2 arcsec (index commit 70f1cc9 of 2026-12-13; control cone on AT 2026amvp returned it), Gaia proper-motion membership not available (no Gaia match, classed no_pm in the parent table — too faint for Gaia astrometry at these magnitudes). They fail frozen claim rule 2 (tier excess) outright, so they are not claimed as M13 white dwarfs; field white dwarfs projected on the cluster outskirts remain a viable reading, consistent with the 14 field-zone tier-A passers at similar colours and magnitudes.
- **Positive controls.** PC1, SIMBAD white-dwarf candidates from the on-disk 0.75-degree field query (31 objects: 10 WD*, 21 WD?): 5 matched to an amended-clean quality star within 0.5 arcsec, 2 of those in the frozen box (both tier C: Gaia DR3 1328081437853105024 at F062-F213 -1.82, inter zone; Gaia DR3 1328105283517446016 at -1.41, cluster zone, r 4.79 arcmin — see tables for exact identifiers), giving recovery 2/31 overall and 2/12 within 25 arcmin in the box. The SIMBAD WD companion of PSR J1641+3627F (r 0.95 arcmin) has no clean match within 0.5 arcsec (nearest quality star 0.99 arcsec in the core), so its recovery is 0/1, stated plainly; most PC1 objects lie outside the light-curve footprint. PC2, strict Gaia white dwarfs in the parent (parallax over 3 mas, parallax S/N over 5, G under 21, BP-RP under 1.0, M_G over 9.5; n=50): 48 in the amended clean sample, 27 in the box (56 per cent of clean), all at bright tiers C/out (foreground white dwarfs, as expected at their parallaxes) and none in tiers A/B. The box therefore recovers known foreground white dwarfs at the bright end (as in PR856) but the cluster-distance tiers contain no comparable known population to recover.
- **Pixels and latents.** The Amendment-A2 sample (13 targets, frozen cap 36 not reached) reads OK on Level-2 F146 pixels for all 13: 9 pass the frozen pixel criteria (cluster A 3/3, field demonstration 3/3, intermediate demonstration 1/2 with one growth failure, PC1 SIMBAD controls 2/2). The 3 PC2 Gaia demonstration targets on wfi14 do not pass because no same-exposure comparison-star growth median was obtained on that detector (recorded as NaN, a stated failure mode of the comparison selection in the crowded core, not a target blend measurement); their own growth ratios are 1.61-1.96. Catalogue-level latent-predecessor fractions are 0 for all tier-A targets (no catalogued neighbour within 6 px in the reference catalogue) and at most 6e-5 for the PC2 targets — no pixel-checked source is a latent image at catalogue level. A numeric Level-2 predecessor-pixel latent re-measurement was not run (catalogue-level test only, stated). Pixels confirm point sources; they do not make them cluster members.
- **Completeness (catalogue-level model, Amendment sec.9 of the rules).** Synthetic cluster white dwarfs (blackbody colours at 6000/8000/10000/12000 K placed at the cluster distance modulus) through the colour-catalogue error relations and the empirical clean fractions: recovery in the cluster zone is 0.84-0.86 at F146 23.5 for all temperatures, 0.84 (6000 K) and 0.86 (8000 K) at 24.0 but 0.0 at 24.0 for 10000-12000 K (the F213 magnitude error reaches 0.15 mag), and 0.0 at F146 24.5 and fainter for every temperature. The F213 error cut, not the box, sets the faint limit: the searchable cluster white-dwarf range in these coadds is F146 at most about 24.3, i.e. only the hottest, youngest cluster white dwarfs. The empirical clean fraction also collapses (cluster zone: 0.86 at F146 23.5-24.0, 0.36 at 24.5, 0.007 at 25.0), so tier B (24.5-26.0) contains almost no clean stars of any colour (1405 cluster) and its zero count carries no useful limit.

## Inferred

There is no detectable excess of hot white-dwarf-colour point sources in the M13 cluster zone at F146 23.0-24.5 over the shifted-box and field backgrounds (3 observed against 6.5 shifted-mean and 4.8 field-area background), and tier B is blind by the F213 error cut. The derived limit is therefore: fewer than about 5 excess cluster-zone white-dwarf-box sources in tier A (observed 3 on an expected background of about 5-7; a Poisson excess of more than about 5 at 95 per cent would have produced a passing tier), with catalogue-level recovery about 0.85 at the bright end of the tier, i.e. of order 6 or fewer recoverable hot (above about 8000 K) cluster white dwarfs in the searched footprint at F146 23.0-24.5 — stated as an inference from the counts above, not a measured cooling-sequence census. Cooler cluster white dwarfs (below about 6000 K, F146 beyond about 26 at this distance modulus) are outside the colour coadds entirely; the deep F146 light-curve reference magnitudes reach fainter, but without F062/F106/F213 colours at those depths a CMD-sequence selection cannot be formed, and that limitation is the main sensitivity bound of this search. The 3 unresolved tier-A passers are most parsimoniously field white dwarfs (or blue field stars) projected at r 6-7 arcmin, given the higher field-zone rate, their lack of Gaia membership information, and their outer radii; a cluster origin cannot be excluded for any one of them individually, which is why they are listed with full measurements rather than discarded.

## Confidence

High confidence in the tier-A null: the shifted controls, both field scalings, the radial pattern and the extended gauge all agree that there is no cluster excess, and the 3 passers are accounted for by the field rate. Confidence in the tier-B statement is limited to blindness (recovery zero by construction of the error cut), not to an absence of cool white dwarfs. Positive-control fractions rest on small samples (PC1 matched n=5, PC2 n=50) and on 0.5 arcsec matching in a crowded core, which is stated as a limitation. Pixel confidence applies only to the 13 sampled positions.

## Left out

- Cooler cluster white dwarfs (Teff below about 6000 K) and any cluster white dwarf fainter than F146 about 24.5 in the colour coadds (tier B blindness, above).
- The inner 2 arcmin at tier-A magnitudes (zero clean tier-A stars; crowding completeness is zero there in these catalogues) and reduced completeness at 2-5 arcmin.
- Tier-C passers (14332 cluster) are unvetted at pixel level except for the PC1/PC2 controls; the tier-C blue population is dominated by the horizontal branch and foreground white dwarfs and is reported as counts and control recovery only.
- SIMBAD was checked live (Harvard TAP, control passed) only for the 13 pixel-sample positions; for all tier-A/B passers the on-disk SIMBAD field file was used (no tier-A/B passer within 2 arcsec of a PC1 object except the 2 catalogued PC1 box objects in tier C, which is stated in the tables). Skydex cones (2 arcsec, index commit 70f1cc9) were run on all 21 tier-A/B passers: 0 matches.
- A numeric Level-2 latent-predecessor pixel re-measurement was not run; the latent test is catalogue-level (reference-catalogue neighbours within 6 px), stated in Measured.
- Visit-1 colour confirmation exists only for the 3 cluster passers and 2 intermediate passers (field-zone passers have no visit-1 colours in the parent table, recorded per passer in the tables).

## Open questions

- Are the 3 unresolved tier-A passers field white dwarfs? Gaia DR4 astrometry or a spectrum would settle membership; at F146 23.6-23.9 they are beyond Gaia DR3 proper-motion sensitivity in this parent table.
- Would a colour selection using the deep F146 light-curve magnitudes with forced F062/F106 photometry at those positions (rather than coadd catalogue detections) extend the sequence to tier B? That is a different, unfrozen search and is not claimed here.
- What is the expected number of hot cluster white dwarfs at F146 23.0-24.5 from M13 cooling models given the crowding completeness in the core? The present limit (of order 6 recoverable) is an observational bound, not a model comparison.

## Reproduce

The attached code bundle contains the dated frozen rules with Amendments A1 and A2, the step-zero audit scripts, the frozen v1 and amended selections with shifted, scramble, extended and field controls, the positive-control recovery, the Level-2 pixel verification (range reads, nothing retained except small tables), the controlled SIMBAD cones, the Skydex cones, the catalogue-level completeness model, and the summary/table/figure scripts. run_all.sh lists the commands in order. Parent catalogues (startable table and colour coadds) are read-only project products built from the public program-1055 release; every number in the entry is in the attached tables bundle.
