---
id: roman-gaia-pm-anomaly-census-measurement
name: "Roman-Gaia proper-motion anomaly rate in COSMOS (1049) and EDFS (1062): measurement census"
batch_count: 4
short_description: "Gaia-to-Roman anomaly tail: 10/1229 (1049) and 8/972 (1062) vs 0.008 expected; pm_all tail larger"
claim: "Measurement, not a candidate list. Propagating Gaia DR3 5/6-parameter positions linearly to each Roman object epoch (2016.0 to about 2026.8) and removing a 60-nearest-star local frame offset, 10 of 1229 matched stars in program 1049 and 8 of 972 in program 1062 fall in the predeclared tail S>=5 (empirical per-G-bin sigma) and |A|>=2 mas/yr: 8.1 and 8.2 per 1000, against 0.008 Gaussian-expected in total. The excess tail is dominated by crowding: stars with a Gaia neighbour within 2.5 arcsec enter the tail at about 90 per 1000 vs about 7 per 1000 isolated, and every |A|>20 mas/yr anomaly has a Roman neighbour within 0.5 arcsec. The independent galaxy-tied measurement (pm_all minus Gaia) has a larger tail (41/1830 and 46/1792): most of what a two-epoch Roman pm search would call a 5-sigma bright-star anomaly is first-epoch centroid/blend error. No individual anomaly star is claimed; pixel-checked passers are follow-up notes only."
claim_type: measurement
status: candidate
kind: astrometric-census
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1049 (COSMOS) and 1062 (Euclid Deep Field South), public products via STScI MAST; Gaia DR3; pm-search products read-only (roman_master, pm_all)"
reproduce:
  command: "sh findings/code/roman-gaia-pm-anomaly-census-measurement/run_all.sh"
  files:
    - path: findings/code/roman-gaia-pm-anomaly-census-measurement/run_all.sh
      label: "Gated pipeline: field audit (01), known-pair canary (02), Method A+B census with shifted/injection controls (03), candidate inspection (04), pixel checks (05), figures (06), pixel fill (09), entry bundle build (07)"
    - path: findings/assets/roman-gaia-pm-anomaly-census-measurement/tables_bundle.txt
      label: "All tables: field audit, anomaly rates (Methods A and B), magnitude/crowding/RUWE/parallax splits, shifted-match and injection controls, A/B agreement, tail inspection, pixel verdicts, canary, frozen rules and canary amendment"
  data_inputs: "Read-only pm-search products in work/pm (roman_master and pm_all for 1049/1062; Gaia DR3 cone tables gaia_cosmos.csv and gaia_edfs1062.csv); Roman L2 cal images for pixel stamps via the public bucket. Rules frozen 2026-12-12 before any Method-A residual was computed (bundle)."
discovered_date: "2026-12-12"
viewer: figure
images:
  cutouts: []
  figure: findings/assets/roman-gaia-pm-anomaly-census-measurement/fig_anomaly.webp
  figure_caption: "Left/centre: Method-A anomaly amplitude vs Gaia G (red lines at 2 and 5 mas/yr). Right: Method A vs Method B anomaly in 1049; most Method-B tail points do not lie on the 1:1 line."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman programs 1049, 1062
- Distinct from PR 737 (wide co-moving pairs in pm lists), PR 698 (runaway tail of pm lists) and PR 825 (bright Roman sources with no Gaia counterpart); this entry measures the Gaia-Roman difference distribution itself
summary_rows:
- label: "Method-A headline tail (ALL)"
  value: "10/1229 (1049), 8/972 (1062)"
  dim: "S>=5 empirical-sigma and |A|>=2 mas/yr; Gaussian expectation 0.008 stars total; pooled 18/2201 = 8.2 per 1000."
- label: "Method-A headline tail (CLEAN isolated)"
  value: "3/261 (1049), 2/347 (1062)"
  dim: "No Gaia neighbour within 2.5 arcsec and Roman nn>2.5 arcsec; small-N rates 11.5 and 5.8 per 1000."
- label: "Method B (pm_all minus Gaia) tail"
  value: "41/1830 (1049), 46/1792 (1062)"
  dim: "Same frozen tail on the galaxy-tied two-epoch measurement; 22.4 and 25.7 per 1000, larger than Method A in both fields."
- label: "sample limits"
  value: "Gaia G effectively 17-20.5 (1049), 18-20.5 (1062)"
  dim: "Unsaturated Roman cuts (F158>=17.5, F106>=18.0) exclude brighter Gaia stars; the rate for saturated G<17 stars is not measured."
---

# Roman-Gaia proper-motion anomaly census: measurement in programs 1049 and 1062

Measurement only. No new proper-motion candidate list and no individual anomaly star is claimed.

## What was audited and the final scope

Programs 1049, 1062, 1084, 1061, 1089 and 1020 were audited for the three pm products on disk (roman_master, pm_all, Gaia 5/6-parameter table). Only 1049 (COSMOS) and 1062 (EDFS) have all three in work/pm. Programs 1084, 1061, 1089 and 1020 have no pm field folder, consistent with the project note that 1084/1089/1020/NEP were not run by the pm search, so the final scope is 1049+1062. Kepler 1087 pm products exist but are outside the audited program list and are excluded.

## Method (frozen 2026-12-12 before residuals)

Method A (primary): Gaia DR3 sources with 5/6-parameter solutions (params 31/95) and G<=20.5 were propagated linearly in the tangent plane from ref_epoch 2016.0 to each matched Roman object weighted-mean epoch (dt about 10.8 yr; pmra is Gaia pm_ra*, cos-dec included; parallax not applied and split out as a diagnostic; radial velocity assumed zero). Roman positions are the pm roman_master positions (point-like, nexp>=4, edge and flag cuts; unsaturated primary-filter magnitude cuts F158>=17.5 for 1049 and F106>=18.0 for 1062). Matches are unique within 0.5 arcsec both ways. A local frame offset (median of the 60 nearest G<19.5 reference stars within 10 arcmin, target excluded) is subtracted; the anomaly A (mas/yr) is the residual offset divided by dt. Sigma is the per-field, per-G-bin (1 mag) MAD of A. Headline tail (predeclared): S>=5 and |A|>=2 mas/yr. A known-pair canary (synthetic 10-arcsec pairs plus a real Gaia pair, 11.498 arcsec at 2016.0, 11.433 arcsec propagated, 11.426 arcsec in Roman) passed before the census ran; see the bundle.

Method B (cross-check): the pm_all galaxy-tied two-epoch proper motion minus the Gaia proper motion, same tail definition, per-field empirical sigma. Baselines differ: ACS-to-Roman about 22 yr in 1049 (sigma about 0.6 mas/yr) but Euclid-to-Roman about 2 yr in 1062 (sigma about 4.2 mas/yr), so Method B in 1062 can only see large anomalies.

Controls: shifted Gaia positions (+/-30 arcsec Dec, +30 arcsec RA) rematched identically (chance-match rate); catalogue-level injections of 2/5/10 mas/yr anomalies into 5 percent of CLEAN stars (recovery by amplitude); positive control from Method B slopes (1049: 0.991 RA, 0.994 Dec; 1062: 0.997 RA, 1.000 Dec) and the top-30 highest-Gaia-motion CLEAN stars (0/30 in the Method-A tail in each field, so fast movers are not flagged merely for moving).

## Measured anomaly rates

- Method A, ALL: 1049 10/1229 = 8.1 per 1000 (Wilson 4.4 to 14.9); 1062 8/972 = 8.2 per 1000 (4.2 to 16.2). Gaussian (S>=5, 2-D) expectation 0.008 stars in total. Pooled excess about 8.2 per 1000 with Poisson error about 1.9 per 1000 (full table in the bundle).
- Method A, CLEAN isolated subset: 1049 3/261, 1062 2/347. The isolated rate is not significantly below the ALL rate; isolation alone does not remove the tail.
- Method B: 1049 41/1830 = 22.4 per 1000; 1062 46/1792 = 25.7 per 1000 at the same frozen tail. B exceeds A in both fields (in 1062 despite its 4.2 mas/yr sigma), so the pm_all two-epoch measurement carries its own roughly 2 percent bright-star anomaly tail from the first-epoch catalogue. This matches the pm search own Gaia control in 1049 (25/1260 outliers at a fixed 0.35 mas/yr term).
- Crowding dominates the extremes: stars with a Gaia neighbour within 2.5 arcsec enter the Method-A tail at 95 per 1000 (2/21, 1049) and 83 per 1000 (1/12, 1062) vs 6.6 and 7.3 per 1000 with no Gaia neighbour. Every |A|>20 mas/yr anomaly has a Roman neighbour within 0.5 arcsec (blend/mismatch class) and is excluded from follow-up by the frozen multiplicity rules. RUWE 1.0-1.4 stars carry most clean tail members; parallax and saturation-proximity splits show no comparable effect (small numbers; full tables in the bundle).
- Injections (catalogue level): recovery in the headline tail is 0.14 (1049) / 0.53 (1062) at 2 mas/yr and 1.00 at 5 and 10 mas/yr in both fields (8-24 injected per cell). The 2 mas/yr floor is therefore only partly complete, mainly where the empirical sigma approaches 1 mas/yr (faint G bin); rates at |A|>=5 mas/yr are in the bundle table.
- Shifted-match controls: 0-3 chance matches per 30-arcsec shift out of about 4500-5000 input stars (fraction at most 0.0007), and any chance match lands in the tail by construction; chance matching cannot explain the observed tail counts (10 and 8 in the real match).

## Follow-up notes (not claims)

Only CLEAN tail stars passing catalogue multiplicity (no Gaia neighbour within 2.5 arcsec, Roman nn>2.5 arcsec, at least two filters with >=2 exposures each, not contradicted by Method B) were pixel-checked on Roman L2 stamps (single-peak and second-peak-flux criteria frozen in the rules; stamps are the webp files attached with this draft). Latent/persistence does not apply: every candidate rests on the multi-exposure, multi-filter master position, not a single date.

- 1049_cosmos Gaia 3836031696617309824 (Roman rid 45842, RA 150.06820 Dec 1.76291): pixel verdict PASS; filter f158 det 15 exp r0104902002001002002_0002_f158; main peak 0.094 arcsec from the Roman position; second peak 0.056 of the main peak at 0.26 arcsec from the Roman position; Gaia-propagated minus Roman separation 0.062 arcsec.
- 1049_cosmos Gaia 3836256954767403776 (Roman rid 13526, RA 149.71847 Dec 2.31994): pixel verdict PASS; filter f158 det 9 exp r0104903003001002002_0002_f158; main peak 0.026 arcsec from the Roman position; second peak 0.027 of the main peak at 0.33 arcsec from the Roman position; Gaia-propagated minus Roman separation 0.029 arcsec.
- 1049_cosmos Gaia 3836291009562948608 (Roman rid 101597, RA 150.09332 Dec 2.59123): pixel verdict PASS; filter f158 det 9 exp r0104903003001002001_0001_f158; main peak 0.015 arcsec from the Roman position; second peak 0.049 of the main peak at 0.36 arcsec from the Roman position; Gaia-propagated minus Roman separation 0.028 arcsec.
- 1062_edfs Gaia 4829770885622136960 (Roman rid 471424, RA 59.02825 Dec -49.72282): pixel verdict PASS; filter f106 det 16 exp r0106201002001002002_0002_f106; main peak 0.038 arcsec from the Roman position; second peak 0.017 of the main peak at 0.33 arcsec from the Roman position; Gaia-propagated minus Roman separation 0.039 arcsec.
- 1062_edfs Gaia 4829772053853193088 (Roman rid 89474, RA 58.87308 Dec -49.75560): pixel verdict FAIL; filter f106 det 17 exp r0106202001001002002_0002_f106; main peak 0.011 arcsec from the Roman position; second peak 0.133 of the main peak at 0.36 arcsec from the Roman position; Gaia-propagated minus Roman separation 0.043 arcsec.

- 1049_cosmos Gaia 3836031696617309824 G 20.25: anomaly A=(3.02, -5.12) mas/yr, |A|=5.94 mas/yr, S_A=6.0; pixel verdict PASS. Follow-up note only, not a claim.
- 1049_cosmos Gaia 3836256954767403776 G 19.72: anomaly A=(-2.47, 1.43) mas/yr, |A|=2.85 mas/yr, S_A=5.6; pixel verdict PASS. Follow-up note only, not a claim.
- 1049_cosmos Gaia 3836291009562948608 G 19.90: anomaly A=(-2.52, 0.32) mas/yr, |A|=2.54 mas/yr, S_A=5.3; pixel verdict PASS. Follow-up note only, not a claim.
- 1062_edfs Gaia 4829770885622136960 G 18.92: anomaly A=(-2.08, 2.75) mas/yr, |A|=3.45 mas/yr, S_A=14.7; pixel verdict PASS. Follow-up note only, not a claim.
- 1062_edfs Gaia 4829772053853193088 G 20.29: anomaly A=(0.91, -3.92) mas/yr, |A|=4.02 mas/yr, S_A=5.3; pixel verdict FAIL. Follow-up note only, not a claim.

## Implications for pm candidate searches

1. A bright-star two-epoch Roman pm search should budget a false-anomaly tail of order 20 per 1000 at 5 empirical sigma from the first epoch alone (Method B), before any astrophysical movers. Third-epoch and band/pixel tests, as used by the pm search, are what remove this.
2. Direct Gaia-to-Roman propagation (Method A) is the cleaner anomaly test (about 8 per 1000, sigma 0.2-1.0 mas/yr depending on G bin), but the tail is still about 2000 times the Gaussian expectation: it is a real mixture of blends, close neighbours, astrometric binaries and catalogue errors, not noise. Any individual Gaia-Roman anomaly needs the multiplicity+pixel vetting used here; the >20 mas/yr tail is entirely close-neighbour blends in these two fields.
3. Crowding flags are the cheapest strong predictor: a Gaia or Roman neighbour inside about 2.5 arcsec raises the tail rate by an order of magnitude. pm candidate lists that do not carry a neighbour flag will be dominated by this class at the bright end.

## Limits and not checked

- Saturated bright stars (Gaia G<17 in 1049, G<18 in 1062 within the unsaturated Roman cuts) are excluded; their anomaly rate is not measured. The effective G range is stated in the summary rows.
- Parallax is not applied in the propagation (split diagnostic only); perspective acceleration from radial velocity is assumed negligible.
- Injections are catalogue-level (offsets injected into propagated positions), not pixel-level; pixel centroid systematics enter only through the empirical sigma and the stamp checks of five stars.
- SIMBAD and known-object checks were not run for the follow-up notes: they are not claimed as new objects. Skydex novelty was checked by text search (no prior Roman-Gaia anomaly census; boundaries PR 698, PR 737 and PR 825 stated in the identifiers).
- Programs 1084/1061/1089/1020 have no pm products on disk and are out of scope (audit table in the bundle); Kepler 1087 excluded as outside the audited list.
