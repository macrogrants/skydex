---
id: roman-commissioning-published-mover-colours-measurement
name: 'Catalogue colours of published Roman movers vs same-exposure stars: F062-F158 measurement, no colour outlier'
batch_count: 11
short_description: 'Aper04 F062-F158 colours of 11 published Roman movers vs same-exposure stars; no outlier'
claim: 'Measured catalogue colours (aperture fluxes, consistently for movers and stars) for the 11 Skydex-published Roman distant movers (CT1, MOV-1049-A/B, MOV-1020-A to G, SH-R1020-007; 13 visits, 168 detection-exposures, programs 1020 and 1049) from the on-disk L4 catalogues, compared per visit and filter pair with brightness-matched isolated stars in the same exposures (median locus N=1010 per pair). Headline F062-F158 (11 of 13 visits; MOV-1020-E and SH-R1020-007 fail the frozen aper04 S/N>=3 gate in F062): mover weighted-mean colour 0.676+-0.062 mag, median offset from the same-exposure stellar locus 0.03 sigma, largest |z|=1.49. Adjacent-filter pairs (39 visit-pairs): largest |z|=2.08. No visit-pair meets the frozen outlier rule (|z|>=3.5, colour error <=0.30 mag, locus N>=30), so no colour-outlier mover is listed and no pixel check was triggered. PSF-flux colours differ from aper04 colours by a median of +0.021 mag (Tier A, 50 pairs), the stated trailing-bias diagnostic. This is a measurement on already-published movers: no new mover, orbit or distance is claimed.'
claim_type: measurement
status: candidate
kind: trans-neptunian-object-colour-measurement
moving: true
discoverer: '@pmcao, Anna Cao, Alex Cao'
credit:
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1020 (ecliptic stares) and 1049 (COSMOS), public products via STScI MAST; published mover tables PR 406 (CT1), PR 515 (eight movers), PR 534 (two-visit object), PR 591 follow-up (SH-R1020-007); on-disk L4 catalogue caches from the mover searches'
reproduce:
  command: 'sh findings/code/roman-commissioning-published-mover-colours-measurement/run_all.sh'
  files:
    - path: findings/code/roman-commissioning-published-mover-colours-measurement/run_all.sh
      label: 'Pipeline driver: assemble (01), L4 match (02), per-visit colours (03), same-exposure stellar locus (04), frozen-outlier pixel check (05), summary and figures (06), entry build (07)'
    - path: findings/assets/roman-commissioning-published-mover-colours-measurement/tables_bundle.txt
      label: 'Frozen dated rules, sample assembly, per-filter means, per-visit and per-object colours (aper04 primary, aper08/psf diagnostics), stellar-locus comparison, class summary, bias diagnostics, pixel-check status (per-exposure star rows are rebuilt by script 04 and not bundled)'
    - path: findings/assets/roman-commissioning-published-mover-colours-measurement/tables_bundle2.txt
      label: Per-object and per-visit colour tables (all filter pairs), locus sanity and bias diagnostics (per-exposure measurements.csv is rebuilt by script 02 and not bundled)
    - path: findings/assets/roman-commissioning-published-mover-colours-measurement/forest_headline.png
      label: 'Tier A F062-F158 mover colours vs same-exposure stellar locus median +- robust sigma, per visit'
    - path: findings/assets/roman-commissioning-published-mover-colours-measurement/bias_psf_vs_aper04.png
      label: 'PSF-minus-aper04 colour difference vs source-table rate for all measured visit-pairs'
  data_inputs: 'Published mover detection tables listed in credit plus the on-disk L4 _cat.parquet caches used by the mover searches (programs 1020 and 1049); L2 _cal.asdf would be downloaded only for a frozen colour outlier (none occurred) and deleted after use'
discovered_date: '2026-12-12'
viewer: figure
images:
  figure: findings/assets/roman-commissioning-published-mover-colours-measurement/forest_headline.png
  figure_caption: 'Headline F062-F158 aper04 colour per Tier A visit (points, 1-sigma errors) against the brightness-matched isolated-star locus from the same exposures (blue bar: median +- robust sigma). MOV-1020-E and SH-R1020-007 are absent: frozen aper04 S/N gate in F062.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- CT1 (PR 406, roman-cosmos-distant-object-ct1)
- MOV-1049-A, MOV-1049-B, MOV-1020-A to MOV-1020-F (PR 515, roman-eight-distant-mover-candidates)
- MOV-1020-G (PR 534, roman-1020-two-visit-object-52au)
- SH-R1020-007 (PR 591 follow-up binary-candidate on roman-1020-kbo-candidates; blended binary total)
summary_rows:
- label: sample
  value: '11 objects, 13 visits, 168 detection-exposures (all 168 matched to L4 rows)'
  dim: 'Programs 1020/1049 only; plus a separate Tier B sensitivity sample of 16 tabulated ADD tracklets (117 rows) in the bundle'
- label: headline colour F062-F158
  value: '0.676 +- 0.062 mag (weighted mean, 11 visits)'
  dim: 'MOV-1020-E and SH-R1020-007 excluded by the frozen F062 aper04 S/N>=3 gate (see missing table in bundle)'
- label: vs same-exposure stars
  value: 'median z 0.03, max |z| 1.49 (headline); adjacent pairs max |z| 2.08'
  dim: '0 of 50 Tier A visit-pairs meet the frozen outlier rule; no pixel check triggered'
- label: aperture bias diagnostic
  value: 'psf minus aper04 colour median +0.021 mag (Tier A, n=50)'
  dim: 'Robust scatter 0.150 mag; Spearman vs rate 0.12. Aperture fluxes are primary for this reason'
- label: pixel check
  value: 'NOT TRIGGERED'
  dim: 'No frozen colour outlier; max |z| over all 108 locus visit-pairs (Tier A+B) is 2.52'
---

# Catalogue colours of the published Roman movers, measured the same way as the stars next to them. This entry reports a measurement on movers already published in PR 406, PR 515, PR 534 and the PR 591 follow-up. It claims no new mover, no orbit and no distance. Novelty, checked first: the movers8 tables list per-filter mean magnitudes, muse_spin (PR 735) measures only within-visit rotation and states colour/variability degeneracy for single-exposure-per-filter visits, muse_activeast (PR 857) measures only aperture growth, and the movers_r141 entry states colours are not interpreted. No in-project mover colour measurement with errors against a stellar locus existed.

## Evidence

Frozen sample and rules (dated 2026-12-12, written before any mover colour was computed; full text in the bundle): Tier A is the 11 published tracklets above (13 visits, 168 rows; expected counts verified at assembly). All 168 Tier A rows matched an on-disk L4 catalogue row within 1.5 px on the same detector (CT1 within 1 arcsec by sky position; same-date CT1 vs MOV-1049-A separation 0.1375 deg, the known-pair units check). A Tier B sensitivity sample (16 tabulated ADD tracklets from the movers_r141/movers-candidates products, 117 rows after the activeast deduplication) is measured identically and reported separately in the bundle; it is not pooled into the Tier A headline. Programs are 1020 and 1049 only: the mover tables on disk contain no program-1084 mover detections. Class labels are quoted from the source tables only (no refit): six Tier A objects carry a TNO range with main-belt none, MOV-1049-A carries centaur range with TNO/main-belt none, CT1 is the published distant-object candidate, MOV-1020-G the published two-visit object, and SH-R1020-007 the KBO-candidate parent entry (a 0.19 arcsec binary candidate; its catalogue flux is the blended total). No Tier A source-table row is labelled main-belt.

Method. Primary flux is aper04_flux for movers and stars alike. The catalogue psf_flux is not used for headline colours: it assumes a point-source PSF, so for trailed movers it can be biased per filter (the trail is of order the PSF width at these 1-3 arcsec/h rates), while a fixed circular aperture applied identically to stars and movers makes the locus comparison like-for-like. Residual aperture loss for trailed sources is stated as a bias and measured: psf colours minus aper04 colours have Tier A median +0.021 mag (robust sigma 0.150, n=50 visit-pairs, Spearman with rate 0.12), and aper08 minus aper04 colours median -0.066 mag (robust sigma 0.314, n=27). Per visit and filter, fluxes are inverse-variance weighted means with errors inflated by sqrt(chi2/dof) when n>=3; a filter enters a colour only at mean S/N>=3. Colour is -2.5log10(Fa/Fb) with propagated error. Primary pairs are F062-F158 (headline) and the adjacent wavelength pairs; F213 is excluded from the primary (only 2 per-filter rows exist in the sample tables). Stellar controls are, per visit-pair, catalogue rows matched between the nearest-in-time Fa/Fb exposures of that visit within 0.5 arcsec, not extended, isolated (nearest neighbour >2.97 arcsec), aper04 S/N>=8 in both filters, and within a factor 4 of the mover mean flux in each filter (median locus N=1010 stars). Control sanity: the median fraction of locus stars beyond |z|>3 is 0.011 (leave-in, per pair), so the robust locus sigma is not grossly underestimated.

## Results

Headline F062-F158 (Tier A, aper04): weighted-mean mover colour 0.676+-0.062 mag over 11 visits; per-visit colours and locus offsets are in the figure and bundle table. The two excluded visits are MOV-1020-E (F062 aper04 mean S/N 2.52) and SH-R1020-007 (F062 aper04 S/N 1.07, its aper04 per-filter means are scatter-dominated whereas its psf S/N is high; as a blended 0.19 arcsec binary its aperture colour is in any case not a single-body colour). Adjacent pairs (39 Tier A visit-pairs) give a pooled mover colour near zero as expected for adjacent bands, with the same locus agreement. Tier B (secondary, for sensitivity only): headline weighted mean 0.429+-0.090 mag over 7 visits, adjacent max |z|=2.52; 6 Tier B visits fail the same frozen S/N gate for the headline pair. No class has enough objects for a population claim beyond the per-object table: the source-labelled TNO-range group (6 objects, 6 visits) has headline colour 0.806+-0.083 mag, CT1 0.573+-0.138 (2 visits pooled), MOV-1020-G 0.531+-0.169 (2 visits pooled), MOV-1049-A 0.338+-0.201 (1 visit).

Two-visit consistency (measured, not an outlier claim): CT1 headline colours are 0.416+-0.170 and 0.877+-0.237 mag on its two visits (difference 1.58 sigma); MOV-1020-G is 0.171+-0.220 and 1.055+-0.266 mag (difference 2.56 sigma). Both visits of each object sit within about 1.5 sigma of their own same-exposure stellar locus, so the inter-visit differences are not colour outliers against stars; they are consistent with the quoted errors plus unmodelled visit/filter systematics at the few-tenths-mag level, and no variability claim is made from two visits.

## Colour outliers and pixel check

Frozen outlier rule: |z|>=3.5 against the same-exposure locus, colour error <=0.30 mag, locus N>=30, aper04 S/N>=3 in both filters. Over all 108 locus visit-pairs (Tier A headline+adjacent and Tier B), the largest |z| is 2.52, so none qualifies and no pixel check was triggered (pixel_check.csv: NOT TRIGGERED). No mover is listed as a colour outlier in this entry, pixel-checked or otherwise. Separately, several movers sit at extreme locus percentiles (below 1 percent or above 99 percent) while their z is unremarkable because their colour errors are large; percentiles without the error term are not used for outlier claims here.

## Measured versus inferred; biases and not checked

Measured: per-visit aper04 colours with errors for the published movers, their offsets from same-exposure brightness-matched star loci, and the psf/aper08 colour differences. Inferred, narrowly: at the few-tenths-mag precision of these faint (AB 24-26) catalogue fluxes, the Tier A movers colours are indistinguishable from the same-exposure field-star colours in every measured pair; there is no detected colour separation between the source-table classes at this precision, and no object is colour-flagged. Stated biases: (1) psf_flux trailing bias, quantified above and avoided by the aper04 primary; (2) fixed-aperture trail loss, common-mode to the locus comparison only insofar as stars are untrailed, bounded by the aper08 diagnostic at the few-tenths-mag level per pair; (3) the brightness-matched faint locus mixes stars and unresolved galaxies differently by field (locus medians for F062-F158 range 0.24-0.92 mag by visit), which is why every comparison is per visit, never to a global locus; (4) filter exposures within a visit are hours apart for the 7.6 h stares, so a genuinely variable mover would alias into colour (muse_spin found no within-visit period; the CT1/MOV-1020-G inter-visit differences above are the visible scale of this); (5) SH-R1020-007 colours are blended-binary totals.

Not checked: pixel forced photometry (not triggered; no catalogue colour outlier exists to verify); F213 colours (only 2 sample rows, excluded by the frozen rule); per-exposure (non-visit-averaged) colours, which would be dominated by the roughly 10 percent single-exposure errors; any orbit, distance or absolute-magnitude inference from colour; MPC or any external reporting (none made).

## Reproduction

run_all.sh in the staged code rebuilds the assembly, catalogue matches, colours, stellar loci, summary tables and figures from the published tables and on-disk L4 caches named above, behind the load gate (one worker, nice/ionice, single-threaded). The 118938 pooled star-colour rows are rebuilt by script 04 and are not bundled.
