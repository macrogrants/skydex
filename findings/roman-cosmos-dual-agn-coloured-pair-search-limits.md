---
id: roman-cosmos-dual-agn-coloured-pair-search-limits
name: 'Roman COSMOS (1049): dual AGN-coloured point-source pair search and its limits'
short_description: '1049 COSMOS both-members AGN-coloured pairs 1-10 arcsec: no excess over controls; 22 pixel-pass pairs all catalogued'
claim: 'Search for pairs in program 1049 (COSMOS) in which BOTH members are point/compact (ext_f158<0.50, ndet_f158>=2, S/N>=8 in F158 and >=3 in F062) and independently pass the single available qsolocus colour box F062-F158 in [-0.40,+1.05] (aper02 EE-corrected magnitudes; tiers A/B m158 19-25), at 1.0-10.0 arcsec, deduped <0.5 arcsec (6797 raw / 4449 deduped members from the 589,695-row redcompact parent; counts reproduce the qsolocus 1049 funnel exactly). Real pairs: 355 vs label-permutation controls (C1a, clean positions, N fixed) 609+/-23, uniform-in-footprint (C1b) 357+/-19, 300-arcsec displaced 288, colour-scramble 609+/-15 (degenerate with C1a for a single colour) and shifted-box (+0.7 mag) 1123 pairs: the real count is BELOW the primary label-permutation control, so there is no population excess of dual-coloured pairs, as expected for a contamination-dominated single colour (qsolocus singles: real 3119/3678 vs shifted +0.7 5273/6810 in tiers A/B). Pixel verification (L3, frozen brightest-first cap 40 systems of 293, both members m158>=20) finds two distinct point sources (PASS-TWO-POINT) in 22 of 40, 5 FAIL-BLEND/SINGLE, 1 FAIL-ARTEFACT and 12 AMBIGUOUS (10 cross-cell, 2 with a third bright neighbour). All 44 members of the 22 PASS systems are already catalogued objects (SIMBAD within 2 arcsec for 42/44, NED for 44/44: mostly COSMOS2015 galaxies, one SIMBAD AGN, one stellar entry; 2 systems are qsopair-parent-associated), so NO new pair candidate is claimed. No dual AGN is claimed for any system: one colour cannot establish AGN membership, and no redshift or spectroscopy is used.'
claim_type: null-result
status: candidate
kind: dual-agn-pair-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-cosmos-dual-agn-coloured-pair-search-limits/controls.webp
    label: 'Real 1-10 arcsec pair counts (log) against label-permutation, uniform, displaced, colour-scrambled (degenerate with C1a for one colour) and shifted-box controls in 1049'
  - src: findings/assets/roman-cosmos-dual-agn-coloured-pair-search-limits/skymaps.webp
    label: 'Box members (tiers A/B) in 1049 with pixel-sample systems circled'
  - src: findings/assets/roman-cosmos-dual-agn-coloured-pair-search-limits/montage40.webp
    label: 'All 40 pixel-checked systems (F158 left, F062 right for member a): 22 PASS-TWO-POINT, 5 FAIL-BLEND/SINGLE, 1 FAIL-ARTEFACT, 12 AMBIGUOUS'
  - src: findings/assets/roman-cosmos-dual-agn-coloured-pair-search-limits/DC0001.webp
    label: 'DC0001 pixel cutout, theta=3.85 arcsec, disposition: catalogued galaxy/star-associated pair (not uncatalogued)'
  - src: findings/assets/roman-cosmos-dual-agn-coloured-pair-search-limits/DC0004.webp
    label: 'DC0004 pixel cutout, theta=1.82 arcsec, disposition: known AGN/QSO-associated pair (not new)'
  - src: findings/assets/roman-cosmos-dual-agn-coloured-pair-search-limits/DC0005.webp
    label: 'DC0005 pixel cutout, theta=9.39 arcsec, disposition: known AGN/QSO-associated pair (not new)'
  - src: findings/assets/roman-cosmos-dual-agn-coloured-pair-search-limits/DC0022.webp
    label: 'DC0022 pixel cutout, theta=8.19 arcsec, disposition: catalogued galaxy/star-associated pair (not uncatalogued)'
  crosshair: false
  fov_arcsec: 6.0
  survey: auto
  blink_surveys: []
  scale_label: 'cutouts in attached candidate panels'
  figure: findings/assets/roman-cosmos-dual-agn-coloured-pair-search-limits/controls.webp
  figure_caption: 'Real pairs 1-10 arcsec (both members in the frozen single-colour box, tiers A/B, deduped) against five controls in 1049 (log scale)'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
summary_rows:
- label: Searched (parent, tiers A/B)
  value: '6797 raw / 4449 deduped single-colour box members (parent 589,695 rows)'
  dim: 'redcompact sample_1049 read-only; clean+box counts reproduce qsolocus 1049 funnel exactly (3/3 mag tiers, incl. shifted-box counts)'
- label: Real pairs 1-10 arcsec vs C1a label-permutation
  value: '355 vs 609+/-23 (C1b uniform 357+/-19; shifted box 1123)'
  dim: 'real is below the primary control: no population excess'
- label: Pixel verification (frozen cap 40)
  value: '22 PASS-TWO-POINT, 5 FAIL-BLEND/SINGLE, 1 FAIL-ARTEFACT, 12 AMBIGUOUS'
  dim: 'both members m158>=20, brightest mean first, of 293 systems; remainder catalogue-only'
- label: Dispositions of PASS systems
  value: '0 uncatalogued candidates; 2 known-AGN/QSO-associated, 20 catalogued galaxy/star-associated'
  dim: 'all 44 PASS members catalogued (SIMBAD <2 arcsec 42/44; NED 44/44); latent NOT_APPLICABLE multi-date for all 80 pixel members'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning program 1049; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard TAP), NED (TAP), qsopair Milliquas/DESI/Gaia-QSO parent lists.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, program 1049 (COSMOS)
  release: First public commissioning release (bucket listing of 2026-12-09)
reproduce:
  command: 'See attached code bundle and run_all.sh; they rebuild every table from the cached redcompact sample_1049 parent (read-only) and range-read L3 coadds for pixel checks (not retained).'
  data_inputs: 'Public Roman bucket L3/L4 products via cached sample_1049; SIMBAD Harvard TAP, NED TAP (read-only, canary-confirmed 2026-12-13); qsopair parents.csv and known-dual lists (read-only).'
---

## What was searched

Pairs at 1.0-10.0 arcsec in program 1049 (COSMOS, full footprint: parent RA 149.63-150.86, Dec +1.66 to +2.89, 396 cells) in which BOTH members are point/compact and independently pass the frozen qsolocus 1049S single-colour box. This is the COSMOS remainder of the 1062/1084 dual-coloured-pair search (PR1027 family), which excluded 1049 because it has only F062 and F158: the F106/F184 legs of the three-colour boxes cannot be mirrored and were not invented. Clean cuts are the qsolocus 1049 definition (aper02 EE-corrected magnitudes, S/N>=8 in F158, >=3 in F062, ext_f158<0.50, ndet_f158>=2); tiers A/B (m158 19-25) are candidate-eligible, tier C (432 raw members, 10 pairs) is counts-only. Members within 0.5 arcsec are collapsed before counting (6797 raw to 4449 deduped; the parent contains overlapping-cell duplicate detections, 1555 deduped of 3119 raw in tier A). Rules were frozen in a dated file before any 1049 pair counting in this search.

Boundaries, checked before freezing (Skydex index commit 732db32d via match.py --program 1049, plus on-disk searches): distinct from the 1062/1084 dualagn search (1049 explicitly excluded there); from qsolocus (SINGLE isolated sources — its 1049S box is reused here, its isolation cuts are not, and its singles result was contamination-dominated); from the close-quasar-pair search (known quasar parent plus companion, companion AGN evidence not required — here neither member needs a known parent and both must pass the box); from the sub-arcsecond dual-nucleus entry (known multi-wavelength AGN parents, 0.72-1.08 arcsec nuclei inside resolved hosts — here catalogue point sources at 1-10 arcsec selected by Roman colour alone; its two named 1049 systems are flagged in dedupe below, with zero matches); from muse_galaxypairs (extended photo-z galaxy pairs, 1084 only) and wave-2 muse_mergers morphology (1049 targets flagged below, zero overlaps); and from muse_tdenuc (single-date nuclear brightenings of extended galaxies). A wave-10 sibling named muse_pfacagnvar had no folders on disk when checked 2026-12-13 (recorded as not found).

## Real against controls

Attached controls figure and tables give every count. Real deduped pairs (355) lie BELOW label-permutation (609+/-23, 200 realisations at fixed N over clean positions — the primary chance estimate, which preserves the clean-sample clustering), at the uniform-in-footprint level (357+/-19), above the 300-arcsec-displaced control (288+/-18, which destroys ordinary clustering), equal to colour-scramble (609+/-15; for a single colour this control is mathematically the same random-subset construction as C1a and is reported only as a seed-consistency check), and far below the shifted-box control (1123 pairs for a +0.7 mag shifted box with 8105 deduped members). By the frozen excess criterion (real > C1a mean + 3 sd AND real > max(C2, C3, C4)) there is no population excess; the scoped conclusion is that both-member single-colour pairs occur at or below the chance rate implied by the clean population. Separation bins (deduped): 0.5-1 arcsec 5, 1-3: 28, 3-5: 54, 5-10: 273, 10-20: 989. No dense-cell concentration drives the count (largest cell contributes 45 of 6797 raw members).

Positive controls: qsopair parents with z=1-2.5 in the 1049 field F19 number 1541; 99 match a tier A/B box member within 2 arcsec (97 distinct positions) and 0 pair among themselves at 1-10 arcsec — singles are recovered into the box, but no known-QSO pair exists to recover. A planted catalogue test (synthetic members at 1,2,5,9 arcsec from isolated real members through the same finder) recovers 13/20 at 1.0 arcsec (tangent-plane boundary effect, as in PR1027) and 20/20 at 2, 5 and 9 arcsec; this is a pipeline unit test, not a pixel completeness measurement, and no completeness claim is made.

## Pixel verification and dispositions

The frozen sample is the brightest-first 40 systems with both members m158>=20.0 (cap 40 of 293 systems; remainder catalogue-only). Each member was checked in L3 coadds (F158 + F062) for compactness/centring (centroid offset <=0.15 arcsec, PSF-like growth against a same-coadd star), presence in both filters, no third bright neighbour within 1.2 arcsec (partner excluded), no spike wedge toward a >50x neighbour, and not on an edge; same-cell systems additionally had to show two peaks within 3 px of the catalogue positions with a saddle below 0.5x the fainter peak in F158. Orientation was verified on the brightest source per filter (peak offsets 1.4 px in F158, 1.0 px in F062). Result: 22 PASS-TWO-POINT, 5 FAIL-BLEND/SINGLE (centroid/growth failures in F158), 1 FAIL-ARTEFACT (spike wedge), 12 AMBIGUOUS (10 cross-cell, for whom the saddle test cannot be applied by construction, and 2 with a third bright neighbour). Latent-image test: all 80 pixel-sample members are detected in F158 on >=2 distinct dates (ndates>=2 in the parent sample), so the predecessor-exposure latent test is NOT_APPLICABLE for every pixel-checked member.

COSMOS is a heavily catalogued field and this decides every PASS system: all 44 PASS members have a NED counterpart within 2 arcsec and 42/44 have a SIMBAD match within 2 arcsec, mostly COSMOS2015 galaxies (one SIMBAD AGN in DC0005a, independently a qsopair parent at z=2.74; DC0004's members both lie within 2 arcsec of the single qsopair parent F19_00049, i.e. a known object plus a close companion detection, not two new objects; one member, DC0022a, is a SIMBAD stellar entry). Under the frozen rules a candidate requires BOTH members uncatalogued, so the candidate count is ZERO. The 22 PASS systems are nevertheless two distinct point sources in Roman pixels; their SIMBAD redshifts (mostly photometric, differing between members in most systems) indicate projected pairs of catalogued galaxies/objects rather than a physical dual system, and no physical-pair or dual-AGN claim is made for any of them.

| system | theta (arcsec) | RA a | Dec a | m158 a | RA b | Dec b | m158 b | disposition | catalogue notes |
|---|---|---|---|---|---|---|---|---|---|
| DC0001 | 3.85 | 150.344053 | +2.386031 | 20.55 | 150.343846 | +2.387080 | 20.42 | catalogued galaxy/star-associated pair (not uncatalogued) | SIMBAD galaxy COSMOS2015 717808 type=G z=0.16 sep=0.04 | SIMBAD galaxy COSMOS2015 718432 type=G z=0.05 sep=0.32 |
| DC0003 | 7.08 | 150.271798 | +2.788223 | 21.34 | 150.270401 | +2.789611 | 20.82 | catalogued galaxy/star-associated pair (not uncatalogued) | SIMBAD galaxy COSMOS2015 976772 type=G z=0.06 sep=0.23 | SIMBAD galaxy COSMOS2015 978422 type=G z=0.15 sep=0.08 |
| DC0004 | 1.82 | 150.799558 | +2.240689 | 20.63 | 150.799687 | +2.241177 | 21.63 | known AGN/QSO-associated pair (not new) | qsopair parent F19_00049 z=0.45167074 (gaiaqso, 0.04as); SIMBAD galaxy COSMOS2015 620637 type=G z=0.04 sep=0.04 | qsopair parent F19_00049 z=0.45167074 (gaiaqso, 1.78as); SIMBAD galaxy COSMOS2015 619790 type=G z=2.43 sep |
| DC0005 | 9.39 | 150.704154 | +2.297438 | 20.91 | 150.702719 | +2.299616 | 21.61 | known AGN/QSO-associated pair (not new) | qsopair parent F19_00379 z=2.74005353 (desi|marchesi|milliquas, 0.02as); SIMBAD AGN COSMOS2015 657703 type=AGN z=2.53 sep=0.16 | SIMBAD galaxy COSMOS2015 658706 type=G z=0.08 sep=0.28 |
| DC0008 | 8.22 | 149.902031 | +2.077460 | 20.77 | 149.902161 | +2.079740 | 22.29 | catalogued galaxy/star-associated pair (not uncatalogued) | SIMBAD galaxy COSMOS2015 513228 type=G z=0.12 sep=0.18 | SIMBAD galaxy COSMOS2015 512608 type=G z=2.98 sep=0.04 |
| DC0009 | 8.01 | 150.114977 | +2.090514 | 22.49 | 150.117199 | +2.090653 | 20.59 | catalogued galaxy/star-associated pair (not uncatalogued) | SIMBAD galaxy COSMOS2015 519388 type=G z=0.2 sep=0.10 | SIMBAD galaxy COSMOS2015 520469 type=G z=0.18 sep=0.04 |
| DC0011 | 7.00 | 150.178587 | +2.186406 | 21.09 | 150.177141 | +2.187706 | 22.11 | catalogued galaxy/star-associated pair (not uncatalogued) | SIMBAD galaxy COSMOS2015 583293 type=G z=0.15 sep=0.24 | SIMBAD galaxy COSMOS2015 583776 type=G z=2.81 sep=0.17 |
| DC0013 | 8.08 | 149.949258 | +1.881697 | 21.64 | 149.951055 | +1.883043 | 22.01 | catalogued galaxy/star-associated pair (not uncatalogued) | SIMBAD galaxy COSMOS2015 388738 type=G z=1.5148 sep=0.21 | SIMBAD galaxy COSMOS2015 389033 type=G z=0.0228 sep=0.18 |
| DC0014 | 4.52 | 149.944749 | +2.150407 | 22.24 | 149.943652 | +2.151022 | 21.44 | catalogued galaxy/star-associated pair (not uncatalogued) | SIMBAD galaxy COSMOS2015 558686 type=G z=0.2 sep=0.23 | SIMBAD galaxy COSMOS2015 559437 type=G z=0.16 sep=0.23 |
| DC0016 | 3.60 | 150.018807 | +2.568933 | 21.73 | 150.019794 | +2.569095 | 22.11 | catalogued galaxy/star-associated pair (not uncatalogued) | SIMBAD galaxy COSMOS2015 836762 type=G z=0.14 sep=0.07 | SIMBAD galaxy COSMOS2015 836838 type=G z=2.57 sep=0.06 |
| DC0017 | 8.42 | 150.388024 | +2.601396 | 22.52 | 150.388569 | +2.603669 | 21.47 | catalogued galaxy/star-associated pair (not uncatalogued) | SIMBAD galaxy COSMOS2015 857934 type=G z=0.28 sep=0.28 | SIMBAD galaxy COSMOS2015 860106 type=G z=0.15 sep=0.21 |
| DC0018 | 5.11 | 150.400082 | +2.217450 | 22.19 | 150.401383 | +2.218022 | 21.89 | catalogued galaxy/star-associated pair (not uncatalogued) | SIMBAD galaxy COSMOS2015 604087 type=G z=0.0923 sep=0.18 | SIMBAD galaxy COSMOS2015 604807 type=G z=0.0198 sep=0.14 |
| DC0019 | 9.24 | 150.798902 | +2.246365 | 22.10 | 150.797247 | +2.248325 | 22.01 | catalogued galaxy/star-associated pair (not uncatalogued) | SIMBAD galaxy COSMOS2015 623292 type=G z=0.13 sep=0.13 | SIMBAD galaxy COSMOS2015 625449 type=G z=0.16 sep=0.13 |
| DC0022 | 8.19 | 150.106420 | +2.412360 | 20.27 | 150.108691 | +2.412183 | 24.01 | catalogued galaxy/star-associated pair (not uncatalogued) | SIMBAD stellar COSMOS 1971718 type=* z=0.0471 sep=0.13 | SIMBAD galaxy CANDELS COSMOS F160W J100026.09+022443.8 type=G z=2.03 sep=0.15 |
| DC0023 | 5.52 | 150.611998 | +2.141718 | 21.11 | 150.613523 | +2.141894 | 23.20 | catalogued galaxy/star-associated pair (not uncatalogued) | SIMBAD galaxy COSMOS2015 554311 type=G z=0.14 sep=0.27 | SIMBAD galaxy COSMOS2015 553209 type=G z=0.0555 sep=0.11 |
| DC0024 | 8.30 | 150.644837 | +2.226251 | 21.41 | 150.646257 | +2.228067 | 23.03 | catalogued galaxy/star-associated pair (not uncatalogued) | SIMBAD galaxy COSMOS2015 610269 type=G z=0.16 sep=0.10 | SIMBAD galaxy COSMOS2015 610901 type=G z=0.18 sep=0.16 |
| DC0025 | 9.86 | 150.305765 | +2.328497 | 23.34 | 150.307123 | +2.330876 | 21.16 | catalogued galaxy/star-associated pair (not uncatalogued) | SIMBAD galaxy COSMOS2015 677404 type=G z=2.9514 sep=0.12 | SIMBAD galaxy COSMOS2015 680504 type=G z=0.1 sep=0.15 |
| DC0027 | 8.94 | 150.300117 | +2.795910 | 22.06 | 150.302299 | +2.797099 | 22.52 | catalogued galaxy/star-associated pair (not uncatalogued) | SIMBAD galaxy COSMOS2015 981620 type=G z=0.0537 sep=0.23 | SIMBAD galaxy COSMOS2015 982174 type=G z=0.396 sep=0.15 |
| DC0031 | 6.34 | 150.383886 | +2.256122 | 21.39 | 150.384351 | +2.257820 | 23.45 | catalogued galaxy/star-associated pair (not uncatalogued) | SIMBAD galaxy COSMOS2015 630194 type=G z=0.005 sep=0.07 | SIMBAD galaxy COSMOS2015 630810 type=G z=2.95 sep=0.10 |
| DC0034 | 8.40 | 150.488912 | +2.261715 | 23.43 | 150.491230 | +2.261988 | 21.48 | catalogued galaxy/star-associated pair (not uncatalogued) | SIMBAD galaxy COSMOS2015 633411 type=G z=0.18 sep=0.13 | SIMBAD galaxy COSMOS2015 634710 type=G z=0.16 sep=0.09 |
| DC0038 | 6.96 | 150.181109 | +2.255007 | 22.90 | 150.181245 | +2.256937 | 22.08 | catalogued galaxy/star-associated pair (not uncatalogued) | SIMBAD stellar COSMOS J100043.47+021518.1 type=* z=0.058 sep=0.09 | SIMBAD stellar COSMOS J100043.50+021525.1 type=* z=0.06 sep=0.13 |
| DC0039 | 6.36 | 150.242629 | +2.806470 | 22.30 | 150.244274 | +2.807121 | 22.71 | catalogued galaxy/star-associated pair (not uncatalogued) | NED counterpart SDSS J100058.24+024823.5 type=G z=2.54 sep=0.30 | NED counterpart COSMOS 3026017 type=nan z=2.45 sep=0.14 |

Dedupe, all checked at <2 arcsec on pixel-sample members: muse_dualagn 1062/1084 systems — zero overlaps (nearest 295,992 arcsec; different field, as expected); muse_galaxypairs systems — zero (nearest 300,087 arcsec); wave-2 muse_mergers 1049 targets (30 rows) — zero within 10 arcsec; sub-arcsecond dual-nucleus named 1049 cores (J100047.67+020406.7 pair and CID-42) — zero within 2 arcsec (nearest 114 arcsec); qsopair known_in_footprint F19 list (257 rows) — zero hits against all 355 primary pairs. Skydex match.py (no rebuild) on pixel members returned only incidental table rows (close-quasar-pair control samples, a JWST transient control row, faint-proper-motion catalogue rows), none of which is a dual-AGN claim on these systems.

## Known-object checks

SIMBAD Harvard TAP and NED TAP 10-arcsec cones for the 44 PASS members, each canary-confirmed first with a must-return high-redshift cone (ULAS J1120+0641 region; SIMBAD 4 rows, NED 40 rows, 2026-12-13T16:10Z); all 88 cones answered. Local qsopair parents (Milliquas/DESI/DR16Q/Gaia-QSO/WISE-class lists) matched within 2 and 10 arcsec (4 pixel members within 2 arcsec of a parent, 11 within 10 arcsec). Unmatched in those services within the stated radii is the candidate criterion used here; every PASS member is matched, hence zero candidates.

## What was not checked / limits

- No spectroscopy, redshift measurement, variability, X-ray or radio evidence is used; AGN membership would rest only on one colour (F062-F158), which qsolocus showed is contamination-dominated for singles in 1049 (real singles below shifted-box counts in both tiers). Any future candidate from this parent needs additional bands before AGN language beyond "colour-consistent" is warranted.
- Pixel checks cover only the frozen brightest-first 40 of 293 systems (both members m158>=20); the remaining 253 systems are catalogue-only and no individual claim is made for them. Cross-cell systems (10 of the pixel sample) cannot pass the two-peak saddle test and are AMBIGUOUS by construction.
- No pixel-level injection efficiency is measured; the planted test is catalogue-level only. No forced photometry: sources below the S/N cuts cannot enter.
- A lensed-quasar interpretation is not tested for any system (no lens search was done), and neither is a common-redshift physical-pair interpretation, which would need redshifts (catalogued photometric redshifts differ between the members of most PASS systems).
- SIMBAD/NED cones were run only for PASS-TWO-POINT members (frozen scope); non-PASS pixel members and the 253 catalogue-only systems were not cone-checked individually beyond the local-list matches above. The Skydex index was not rebuilt (match.py on the 2026-12-13 index only).
- muse_pfacagnvar (named wave-10 sibling) had no folders on disk at check time; if it appears, its listed objects should be cross-flagged per object. Tier C and m158<19 sources are outside candidate scope by the frozen rules.

## Reproduce

The attached bundle contains the build (funnel-reproduction asserting qsolocus 1049 counts), pair finder with all controls and the planted test, the two-point-source pixel verifier, catalogue-check/dedupe and disposition scripts, figure maker and this generator, plus the dated rules file and all output tables bundled into one text file. run_all.sh lists the commands in order. L3 coadds are range-read and not retained.
