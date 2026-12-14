---
id: roman-1026-gaia-dr4-pm-outlier-and-runaway-search
name: 'Gaia DR4 proper-motion outliers and runaway candidates in the Roman 1026 field'
short_description: '1026 DR4 PM outliers: 3 PM>100 mas/yr, 11 runaway candidates pass frozen gates'
claim: 'Roman program 1026 is a single 101.2 s F146 exposure (2026-10-23, MJD 61336.17); this search matches its 7,562 bright point-like sources (F146<=20, S/N>=10) to fresh cached Gaia DR4 (gaiadr4.gaia_source, canaries pass) propagated to the Roman epoch, primary <=1 arcsec both-ways nearest. Real primary matches (bright) 6602; PMOUT100 (PMtot>100 mas/yr, PM S/N>=5) real 3 vs shifted +-60as [0, 0, 0, 0]; Tier A (parallax S/N>=5) vtan>=250 km/s pre-pixel real 12 vs shifted [1, 0, 0, 0], >=400 km/s 0; margin 200-250 km/s 32. PM scramble: real TierA vtan>=250 12 vs PM-scramble mean 88.75+-6.33 (max 106, 200 perms seed 20261214); >=400 real 0 scramble mean 25.55 max 36. 11 object(s) pass ALL frozen RUNAWAY gates R1-R7 (Tier A, vtan>=250, PM S/N>=5, ruwe<=1.4, same-exposure pixel PASS, SIMBAD/Skydex) and are listed as candidates; all other PMOUT/margin objects are tabled by tier/verdict with no runaway claim beyond their tier. Roman cross-check limits: one exposure/filter/epoch, so no Roman PM, colour or latent test is possible (latent NOT CHECKED); pixel stamps prove a centred point source in this exposure only. No claim beyond frozen gates.'
claim_type: measurement
status: candidate
kind: gaia-dr4-proper-motion
moving: true
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning program 1026 (single F146 exposure), public products via STScI; Gaia DR4 read-only via ESA TAP, falling back to the AIP partner async TAP mirror while ESA was unavailable (Amendment A3) (gaiadr4.gaia_source)'
reproduce:
  command: "sh findings/code/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/run_all.sh"
  files:
    - path: findings/code/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/run_all.sh
      label: "Gated pipeline (load gate wait>=40 never>=48, 1 worker): TAP inventory (01), canaries+cone query with backoff (02), propagated matching/tiers/shifted controls/scrambles (03), same-exposure pixel stamps for prepixel runaways (04), SIMBAD+Skydex cones (05), figures/verdicts/entry (06)"
    - path: findings/code/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/01_inventory.py
      label: "TAP_SCHEMA inventory via ESA-first/AIP-async fallback (Amendment A3)"
    - path: findings/code/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/02_query.py
      label: "Barnard/Proxima/field/round-trip canaries with identical-row requirement, then 0.5-deg cone grid"
    - path: findings/code/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/03_match.py
      label: "DR4 propagation to Roman epoch, both-ways primary matching, tiers, shifted controls, PM scramble, synthetic unit check"
    - path: findings/code/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/04_pixel.py
      label: "Same-exposure L2 pixel stamps for prepixel runaway candidates (cap 40)"
    - path: findings/code/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/05_cones.py
      label: "SIMBAD Harvard cones + Skydex match.py for the PMOUT/margin/runaway union"
    - path: findings/code/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/06_make_entry.py
      label: "Figures, verdicts, tables bundle and this entry"
    - path: findings/code/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/RULES.md
      label: "Frozen rules with dated amendments A0-A3d"
    - path: findings/code/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/HANDOFF.md
      label: "Handoff with outage/resume history, staging and validator results"
    - path: findings/assets/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/tables.txt
      label: "Counts real vs shifted per stratum, canary results, frame offset, PM scramble, all bright PMOUT100/margin/runaway rows with tiers and verdicts, SIMBAD/Skydex dispositions, pixel log, frozen RULES"
    - path: findings/assets/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/fig_counts.png
      label: "Real vs shifted-mean counts for PMOUT100 and Tier A vtan>=250 pre-pixel (bright)"
    - path: findings/assets/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/fig_pm_vtan.png
      label: "DR4 PMtot vs vtan for Tier A/B primary bright matches (log vtan), 250/400 km/s and 100 mas/yr reference lines"
    - path: findings/assets/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/stamp-rid9150.png
      label: "Same-exposure L2 F146 stamp for runaway candidate rid 9150"
    - path: findings/assets/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/stamp-rid1638.png
      label: "Same-exposure L2 F146 stamp for runaway candidate rid 1638"
    - path: findings/assets/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/stamp-rid3513.png
      label: "Same-exposure L2 F146 stamp for runaway candidate rid 3513"
    - path: findings/assets/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/stamp-rid12525.png
      label: "Same-exposure L2 F146 stamp for runaway candidate rid 12525"
    - path: findings/assets/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/stamp-rid6711.png
      label: "Same-exposure L2 F146 stamp for runaway candidate rid 6711"
    - path: findings/assets/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/stamp-rid8451.png
      label: "Same-exposure L2 F146 stamp for runaway candidate rid 8451"
    - path: findings/assets/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/stamp-rid1761.png
      label: "Same-exposure L2 F146 stamp for runaway candidate rid 1761"
    - path: findings/assets/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/stamp-rid1807.png
      label: "Same-exposure L2 F146 stamp for runaway candidate rid 1807"
    - path: findings/assets/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/stamp-rid2579.png
      label: "Same-exposure L2 F146 stamp for runaway candidate rid 2579"
    - path: findings/assets/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/stamp-rid5866.png
      label: "Same-exposure L2 F146 stamp for runaway candidate rid 5866"
    - path: findings/assets/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/stamp-rid4236.png
      label: "Same-exposure L2 F146 stamp for runaway candidate rid 4236"
  data_inputs: "Roman parent read-only from sibling muse_1026orphan cache (derived from muse_1026varnative L4 single-exposure catalogue; bright n=7562). Gaia DR4 fresh ESA TAP queries cached in work (generic client name, sequential, backoff). Rules frozen 2026-12-14 before any 1026 PM ranking (RULES.md in code bundle, dated mechanics amendments A0-A1)."
discovered_date: '2026-12-14'
viewer: figure
images:
  cutouts:
    - src: findings/assets/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/stamp-rid9150.png
      caption: '1026 rid 9150 in the single F146 exposure (L2 cal stamp centred at catalogue crosshair). Same-exposure morphology only; no second epoch, colour or latent test exists in program 1026.'
    - src: findings/assets/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/stamp-rid1638.png
      caption: '1026 rid 1638 in the single F146 exposure (L2 cal stamp centred at catalogue crosshair). Same-exposure morphology only; no second epoch, colour or latent test exists in program 1026.'
    - src: findings/assets/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/stamp-rid3513.png
      caption: '1026 rid 3513 in the single F146 exposure (L2 cal stamp centred at catalogue crosshair). Same-exposure morphology only; no second epoch, colour or latent test exists in program 1026.'
    - src: findings/assets/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/stamp-rid12525.png
      caption: '1026 rid 12525 in the single F146 exposure (L2 cal stamp centred at catalogue crosshair). Same-exposure morphology only; no second epoch, colour or latent test exists in program 1026.'
    - src: findings/assets/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/stamp-rid6711.png
      caption: '1026 rid 6711 in the single F146 exposure (L2 cal stamp centred at catalogue crosshair). Same-exposure morphology only; no second epoch, colour or latent test exists in program 1026.'
    - src: findings/assets/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/stamp-rid8451.png
      caption: '1026 rid 8451 in the single F146 exposure (L2 cal stamp centred at catalogue crosshair). Same-exposure morphology only; no second epoch, colour or latent test exists in program 1026.'
    - src: findings/assets/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/stamp-rid1761.png
      caption: '1026 rid 1761 in the single F146 exposure (L2 cal stamp centred at catalogue crosshair). Same-exposure morphology only; no second epoch, colour or latent test exists in program 1026.'
    - src: findings/assets/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/stamp-rid1807.png
      caption: '1026 rid 1807 in the single F146 exposure (L2 cal stamp centred at catalogue crosshair). Same-exposure morphology only; no second epoch, colour or latent test exists in program 1026.'
    - src: findings/assets/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/stamp-rid2579.png
      caption: '1026 rid 2579 in the single F146 exposure (L2 cal stamp centred at catalogue crosshair). Same-exposure morphology only; no second epoch, colour or latent test exists in program 1026.'
    - src: findings/assets/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/stamp-rid5866.png
      caption: '1026 rid 5866 in the single F146 exposure (L2 cal stamp centred at catalogue crosshair). Same-exposure morphology only; no second epoch, colour or latent test exists in program 1026.'
    - src: findings/assets/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/stamp-rid4236.png
      caption: '1026 rid 4236 in the single F146 exposure (L2 cal stamp centred at catalogue crosshair). Same-exposure morphology only; no second epoch, colour or latent test exists in program 1026.'
  figure: findings/assets/roman-1026-gaia-dr4-pm-outlier-and-runaway-search/fig_counts.png
  figure_caption: 'Real (blue) vs shifted-control mean (orange, +-60 arcsec, error bar = sd across shifts) for bright PMOUT100 and Tier A vtan>=250 pre-pixel counts under the frozen gates.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman program 1026 single F146 exposure r0102601001001001001_0001
- Gaia DR4 gaia_source (ESA TAP), ref_epoch per source (median in tables.txt)
- Distinct from muse_gaia4pm (1049/1062/1084 DR4 high-PM census) and muse_1026orphan (1026 no-counterpart orphans); Skydex --program 1026 empty at dedup
summary_rows:
- label: headline result
  value: '11 runaway candidate(s) pass all frozen gates R1-R7; 3 bright PMOUT100 objects tabled by tier'
  dim: 'No runaway claim for Tier B/C or PMOUT alone. Latent NOT CHECKED (single exposure).'
- label: samples and matches
  value: '7,562 bright Roman sources; 6602 DR4 primary both-ways matches'
  dim: 'Frame offset median in tables.txt; faint stratum tallied separately, never headline.'
- label: controls
  value: 'Shifted +-60as PMOUT100 [0, 0, 0, 0] vs real 3; TierA250 shifted [1, 0, 0, 0] vs real 12'
  dim: 'real TierA vtan>=250 12 vs PM-scramble mean 88.75+-6.33 (max 106, 200 perms seed 20261214); >=400 real 0 scramble mean 25.55 max 36'
---

# Gaia DR4 proper-motion outliers and runaway candidates in the Roman 1026 field

## Evidence

Gaia DR4 was inventoried and canaried first (Barnard and Proxima 0.02-deg cones must contain a PMtot>1000 mas/yr row; field-centre cone at RA 282.25, Dec +38.333 and a 2-arcsec round-trip must return the same source_id; full log in tables.txt). The padded 1026 footprint (RA 281.678-282.826, Dec 38.044-38.671) was queried with overlapping 0.5-deg cones, sequential with backoff, cached and deduped by source_id. Each DR4 source was propagated from its ref_epoch to the Roman epoch (MJD 61336.17006, yr 2026.81 asserted in script). PRIMARY = propagated separation <=1 arcsec AND both-ways nearest. Bright parent = 7,562 point-like F146<=20, S/N>=10 sources from the sibling single-exposure cache (provenance in tables.txt). PMOUT100 = primary, PMtot>100 mas/yr, PM S/N>=5. Tier A = parallax S/N>=5; vtan = 4.74047 * mu_arcsec * (1000/parallax) km/s. RUNAWAY headline requires Tier A AND vtan>=250 km/s AND PM S/N>=5 AND ruwe<=1.4 AND a PASS same-exposure pixel stamp AND SIMBAD/Skydex clearance (gates R1-R7 in RULES.md, frozen before any ranking). Shifted +-60 arcsec controls rerun the identical pipeline; a 200-realisation PM scramble among Tier A primary matches destroys the mu-distance correlation (seed 20261214).

## Runaway candidates (all frozen gates R1-R7)

- rid 9150 (282.17367, +38.61971), F146 16.23, det 12, Gaia DR4 2097323893182917504: PM (-3.2, -13.9) = 14.3 mas/yr (S/N 940), parallax 0.18+-0.03 mas (S/N 6.8, Tier A, 5650 pc), vtan 382+-57 km/s, ruwe 0.99, G 16.46, matched at 0.007 arcsec, verdict RUNAWAY-CANDIDATE.
- rid 1638 (282.39830, +38.49943), F146 17.70, det 3, Gaia DR4 2097309088433717888: PM (-11.5, -11.7) = 16.3 mas/yr (S/N 643), parallax 0.23+-0.05 mas (S/N 5.1, Tier A, 4324 pc), vtan 335+-66 km/s, ruwe 0.95, G 17.59, matched at 0.008 arcsec, verdict RUNAWAY-CANDIDATE.
- rid 3513 (282.51735, +38.38452), F146 17.58, det 5, Gaia DR4 2097118976002733440: PM (-19.0, -30.7) = 36.1 mas/yr (S/N 1114), parallax 0.52+-0.06 mas (S/N 9.2, Tier A, 1915 pc), vtan 328+-36 km/s, ruwe 1.04, G 17.87, matched at 0.006 arcsec, verdict RUNAWAY-CANDIDATE.
- rid 12525 (281.71638, +38.27720), F146 17.53, det 16, Gaia DR4 2097292664478840192: PM (-0.6, 29.6) = 29.6 mas/yr (S/N 1018), parallax 0.46+-0.05 mas (S/N 9.6, Tier A, 2195 pc), vtan 308+-32 km/s, ruwe 0.96, G 17.67, matched at 0.002 arcsec, verdict RUNAWAY-CANDIDATE.
- rid 6711 (282.78175, +38.39601), F146 16.58, det 9, Gaia DR4 2097110935824004480: PM (-4.6, -13.6) = 14.4 mas/yr (S/N 827), parallax 0.23+-0.03 mas (S/N 7.8, Tier A, 4317 pc), vtan 294+-38 km/s, ruwe 1.04, G 16.61, matched at 0.003 arcsec, verdict RUNAWAY-CANDIDATE.
- rid 8451 (282.27343, +38.46522), F146 16.91, det 11, Gaia DR4 2097310222305066880: PM (-6.5, -12.4) = 14.0 mas/yr (S/N 779), parallax 0.23+-0.03 mas (S/N 7.1, Tier A, 4410 pc), vtan 292+-41 km/s, ruwe 1.02, G 16.90, matched at 0.007 arcsec, verdict RUNAWAY-CANDIDATE.
- rid 1761 (282.37390, +38.54272), F146 16.87, det 3, Gaia DR4 2097309466390841728: PM (-6.9, -12.7) = 14.5 mas/yr (S/N 753), parallax 0.25+-0.03 mas (S/N 7.4, Tier A, 4064 pc), vtan 278+-37 km/s, ruwe 1.02, G 16.98, matched at 0.006 arcsec, verdict RUNAWAY-CANDIDATE.
- rid 1807 (282.43592, +38.50649), F146 16.99, det 3, Gaia DR4 2097308401238953856: PM (-19.8, -17.3) = 26.3 mas/yr (S/N 1447), parallax 0.46+-0.03 mas (S/N 14.4, Tier A, 2186 pc), vtan 272+-19 km/s, ruwe 1.05, G 16.90, matched at 0.006 arcsec, verdict RUNAWAY-CANDIDATE.
- rid 2579 (282.44261, +38.29053), F146 16.90, det 4, Gaia DR4 2097116776979448448: PM (-1.6, 14.9) = 15.0 mas/yr (S/N 890), parallax 0.27+-0.03 mas (S/N 9.0, Tier A, 3675 pc), vtan 261+-29 km/s, ruwe 1.00, G 16.81, matched at 0.006 arcsec, verdict RUNAWAY-CANDIDATE.
- rid 5866 (282.68044, +38.25837), F146 16.67, det 8, Gaia DR4 2097102616467248768: PM (-4.3, -23.3) = 23.7 mas/yr (S/N 1292), parallax 0.43+-0.03 mas (S/N 13.7, Tier A, 2315 pc), vtan 260+-19 km/s, ruwe 0.98, G 16.83, matched at 0.002 arcsec, verdict RUNAWAY-CANDIDATE.
- rid 4236 (282.53670, +38.45609), F146 16.25, det 6, Gaia DR4 2097125298194611712: PM (-2.9, -14.9) = 15.1 mas/yr (S/N 1128), parallax 0.28+-0.02 mas (S/N 12.7, Tier A, 3535 pc), vtan 254+-20 km/s, ruwe 0.97, G 16.25, matched at 0.007 arcsec, verdict RUNAWAY-CANDIDATE.

## Bright PMOUT100 objects (context tier; no runaway claim beyond tier)

- rid 1851 (282.43481, +38.52789), F146 18.45, det 3, Gaia DR4 2097308504313799808: PM (-4.5, -150.9) = 151.0 mas/yr (S/N 496), parallax 3.57+-0.58 mas (S/N 6.2, Tier A, 280 pc), vtan 200+-32 km/s, ruwe 0.99, G 20.69, matched at 0.007 arcsec, verdict MARGIN-200-250.
- rid 7655 (282.08204, +38.31991), F146 17.22, det 10, Gaia DR4 2097284211978554368: PM (-13.3, -112.0) = 112.8 mas/yr (S/N 1409), parallax 3.81+-0.14 mas (S/N 27.8, Tier A, 262 pc), vtan 140+-5 km/s, ruwe 1.01, G 19.14, matched at 0.005 arcsec, verdict PMOUT100-TIER-A.
- rid 3428 (282.52487, +38.32249), F146 17.09, det 5, Gaia DR4 2097115436947415936: PM (-53.3, -92.1) = 106.5 mas/yr (S/N 785), parallax 6.40+-0.24 mas (S/N 26.8, Tier A, 156 pc), vtan 79+-3 km/s, ruwe 1.03, G 19.87, matched at 0.004 arcsec, verdict PMOUT100-TIER-A.

## Roman 1026 cross-check limits (stated on every row)

Program 1026 is ONE 101.2 s F146 exposure on 2026-10-23. There is no second Roman epoch or filter, so no Roman proper motion can be measured, no colour exists, and the catalogue coincidence with the PM-propagated DR4 position plus a same-exposure L2 stamp is the entire Roman cross-check. The latent/persistence predecessor test is NOT CHECKED (it needs predecessor exposures outside this program) and is never counted as a pass. Stamps, where present, prove a centred point-like source in this exposure only.

## What is not claimed

Tier B (parallax S/N 3-5) velocities are weak and never headline; Tier C has no velocity claim (distance-needed values are in tables.txt). PMOUT objects are Gaia-known movers in PM terms; novelty, for the 11 candidates above only, is the first DR4-parallax-supported runaway listing in this footprint under these gates. No Galactic-origin, traceback (beyond straight-line context, not used), binary or orbital claim is made. Sources present only in gaiadr4.all_source_astrometry were not queried (stated limitation). NED was not checked (SIMBAD/Skydex were the briefed services). SIMBAD/Skydex outcomes per object are in tables.txt; a NOT CHECKED service blocks a plain candidate verdict (see verdicts in tables.txt).

