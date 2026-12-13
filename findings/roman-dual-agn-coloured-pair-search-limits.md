---
id: roman-dual-agn-coloured-pair-search-limits
name: 'Roman fields: dual AGN-coloured point-source pair search and its limits (1062/1084)'
short_description: 'Both-members AGN-coloured pairs at 1-10 arcsec in 1062/1084: no population excess; 31 tentative pixel-pass pairs'
claim: 'Search for pairs in which BOTH members are point-like and pass the frozen qsolocus PR931 z~1-2.5 quasar colour box (1062P: F062-F158 [-0.40,+1.05], F106-F158 [-0.35,+0.50], F158-F184 [-0.35,+0.45]; 1084A: F087-F158 [-0.50,+0.60] with the same F106/F184 cuts), at 1.0-10.0 arcsec, in Roman programs 1062 and 1084 (tiers A/B, m158 19-25, deduped <0.5 arcsec: 2379 and 4111 members). Real pairs: 1062 2056 vs label-permutation (C1a, clean positions, N fixed) 350+/-43, uniform-in-footprint (C1b) 113+/-10, 300-arcsec displaced 207, colour-scrambled 345+/-37 and shifted-box 336; 1084 516 vs C1a 654+/-24, C1b 553+/-29, displaced 398, colour-scrambled 690+/-36 and shifted-box 1234. 1084 shows no excess (real below C1a/C1b/C3). The 1062 excess is traced to two adjacent faint cells (057m50x37y49/50: 437 of 2454 raw members, 78-86% in-box, median m158 24.2-24.4; excluding them the raw pair count falls 2072 to 106) and no pixel-sample system lies in them, so it is clustering of the box-selected population, not a dual-AGN population. Pixel verification (L3, frozen brightest-first cap 40 systems, both members m158>=20) finds two distinct point sources (PASS-TWO-POINT: both peaks within 3 px, saddle <0.5x min peak, both compact/centred/present in F158+primary) in 35 of 40; dispositions: 31 uncatalogued AGN-coloured pair candidates (no redshift claimed), 2 known-QSO-plus-companion systems, 2 NED-galaxy-associated systems, 3 FAIL-BLEND/SINGLE and 2 cross-cell AMBIGUOUS complete the 40. Known z=1-2.5 QSO positive controls in-box (29 in 1062, 11 in 1084 matched <2 arcsec) form no 1-10 arcsec pair. No dual AGN is claimed for any system: colour-box membership alone is contamination-dominated for singles (qsolocus PR931), and the pixel test proves two point sources, not two AGN.'
claim_type: null-result
status: candidate
kind: dual-agn-pair-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-dual-agn-coloured-pair-search-limits/controls.webp
    label: 'Real 1-10 arcsec pair counts (log) against label-permutation, uniform, displaced, colour-scrambled and shifted-box controls, per family'
  - src: findings/assets/roman-dual-agn-coloured-pair-search-limits/skymaps.webp
    label: 'Box members (tiers A/B) per field with pixel-sample systems circled; magenta cross in 1062 marks the centre of the two dense faint cells that drive the pair excess'
  - src: findings/assets/roman-dual-agn-coloured-pair-search-limits/montage40.webp
    label: 'All 40 pixel-checked systems (F158 left, primary filter right for member a): 35 PASS-TWO-POINT, 3 FAIL-BLEND/SINGLE, 2 cross-cell AMBIGUOUS'
  - src: findings/assets/roman-dual-agn-coloured-pair-search-limits/DA0001.webp
    label: 'DA0001 pixel-pass cutout, theta=6.74 arcsec, disposition: uncatalogued AGN-coloured pair candidate (pixel PASS-TWO-POINT; no redshift)'
  - src: findings/assets/roman-dual-agn-coloured-pair-search-limits/DA0003.webp
    label: 'DA0003 pixel-pass cutout, theta=3.78 arcsec, disposition: uncatalogued AGN-coloured pair candidate (pixel PASS-TWO-POINT; no redshift)'
  - src: findings/assets/roman-dual-agn-coloured-pair-search-limits/DA0006.webp
    label: 'DA0006 pixel-pass cutout, theta=1.03 arcsec, disposition: uncatalogued AGN-coloured pair candidate (pixel PASS-TWO-POINT; no redshift)'
  - src: findings/assets/roman-dual-agn-coloured-pair-search-limits/DA0018.webp
    label: 'DA0018 pixel-pass cutout, theta=3.20 arcsec, disposition: uncatalogued AGN-coloured pair candidate (pixel PASS-TWO-POINT; no redshift)'
  - src: findings/assets/roman-dual-agn-coloured-pair-search-limits/DA0021.webp
    label: 'DA0021 pixel-pass cutout, theta=1.50 arcsec, disposition: uncatalogued AGN-coloured pair candidate (pixel PASS-TWO-POINT; no redshift)'
  - src: findings/assets/roman-dual-agn-coloured-pair-search-limits/DA0032.webp
    label: 'DA0032 pixel-pass cutout, theta=1.34 arcsec, disposition: uncatalogued AGN-coloured pair candidate (pixel PASS-TWO-POINT; no redshift)'
  crosshair: false
  fov_arcsec: 6.0
  survey: auto
  blink_surveys: []
  scale_label: 'cutouts in attached candidate panels'
  figure: findings/assets/roman-dual-agn-coloured-pair-search-limits/controls.webp
  figure_caption: 'Real pairs 1-10 arcsec (both members in the frozen qsolocus box, tiers A/B, deduped) against five controls per family (log scale)'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Searched (masters, tiers A/B)
  value: '1062: 2454 raw / 2379 deduped box members; 1084A: 4534 / 4111'
  dim: 'highz masters read-only; clean+box counts reproduce qsolocus PR931 funnel exactly (9/9 cells)'
- label: Real pairs 1-10 arcsec vs C1a label-permutation
  value: '1062: 2056 vs 350+/-43; 1084A: 516 vs 654+/-24'
  dim: '1062 excess is two faint dense cells (see claim); 1084 no excess'
- label: Pixel verification (frozen cap 40)
  value: '35 PASS-TWO-POINT, 3 FAIL-BLEND/SINGLE, 2 cross-cell AMBIGUOUS'
  dim: 'both members m158>=20, brightest mean first; two-peak saddle test in F158'
- label: Dispositions of PASS systems
  value: '31 uncatalogued candidates, 2 known-QSO+companion, 2 NED-galaxy-associated'
  dim: 'SIMBAD/NED 10 arcsec cones (canary-confirmed 2026-12-12/13), qsopair parents <2 arcsec, Skydex match.py'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-object positions: SIMBAD (Harvard TAP), NED (TAP), qsopair Milliquas/DESI/Gaia-QSO parent lists.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1062 and 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
reproduce:
  command: 'See attach/ scripts and run_all.sh in the attached code bundle; they rebuild every table from the public bucket catalogues via the cached highz masters (read-only) and range-read L3 coadds for pixel checks (not retained).'
  data_inputs: 'Public Roman bucket L3/L4 products via cached masters; SIMBAD Harvard TAP, NED TAP (read-only, canary-confirmed); qsopair parents.csv and known-dual lists (read-only).'
---

## What was searched

Pairs at 1.0-10.0 arcsec in which BOTH members are point-like (ext_f158<0.20, ext_f106<0.50, ndet_f158>=2, S/N cuts as qsolocus PR931) and independently pass the frozen qsolocus AGN colour box (1062P and 1084A tiers; tiers A/B m158 19-25 only for candidates). Members within 0.5 arcsec are collapsed before counting (overlapping-cell duplicates). Rules were frozen in a dated file before any pair counting in this search; one dated amendment replaced a vacuous first control (position permutation among members, which leaves the position set unchanged) with label permutation at fixed N and a uniform-in-footprint control, after seeing only that the first control returned the real count exactly.

Boundaries, checked before freezing: distinct from galaxypairs PR819 (both members EXTENDED photo-z galaxies, 1084 only, no AGN colour), from qsolocus PR931 (SINGLE isolated point sources; its box is reused here, its isolation cuts are not), from xray PR761 (counterparts of archival X-ray sources by position; here Roman-only colours), from the close-quasar-pair search (known quasar parent plus companion, companion AGN evidence not required; here neither member needs a known parent and both must pass the box), and from lensedqso/lensedgal (multiples around a lens galaxy; no lens is required or claimed here, and a lens interpretation remains untested for every system below).

## Real against controls

Attached controls figure and tables give every count. In 1084A the real count (516) is BELOW label-permutation (654+/-24), uniform-in-footprint (553+/-29), colour-scramble (690+/-36) and shifted-box (1234) controls, and above only the 300-arcsec-displaced control (398), which destroys ordinary clustering: no excess. In 1062P the real count (2056) exceeds every control (label-permutation 350+/-43, uniform 113+/-10, displaced 207, colour-scramble 345+/-37, shifted-box 336), but a diagnostic run after the frozen counts shows the excess is entirely two adjacent cells, 057m50x37y49 (288 raw members) and x37y50 (149), where 78-86% of clean point sources pass the box (field average about 31%) at median m158 24.2-24.4: excluding those two cells the raw pair count falls from 2072 to 106, and none of the 40 pixel-sample systems lies in them. That is spatial clustering of the box-selected (mostly stellar) population in a faint dense concentration, not evidence for dual AGN at the bright magnitudes that can be followed up. The 1084B weaker tier and tier C (m158 25-26.5) are reported in the tables for completeness and are never candidate-eligible (qsolocus: 1084B contamination-dominated, tier C point-like flag not trusted).

Positive controls: known z=1-2.5 QSOs (qsopair parents) matched to deduped box members within 2 arcsec number 29 (1062) and 11 (1084A); none forms a 1-10 arcsec pair with another known QSO, so there is no known-dual recovery in these fields (the only in-footprint known-dual list entries for 1062 are the DES J0352-4928 lens-galaxy images, none within 2 arcsec of a pair member; 1084 has none). A planted catalogue test (synthetic members at 1,2,5,9 arcsec from isolated real members, run through the same finder) recovers 160/160 at 2-9 arcsec and 15/40 at exactly 1.0 arcsec (tangent-plane offsets whose spherical separation falls below the 1.0 arcsec cut); this is a pipeline unit test, not a pixel-level completeness measurement, and no completeness claim is made.

## Pixel verification and dispositions

The frozen sample is the brightest-first 40 systems with both members m158>=20.0 (cap 40 of 525 primary systems; remainder catalogue-only). Each member was checked in L3 coadds (F158 + F062/F087) for compactness/centring (centroid offset <=0.15 arcsec, PSF-like growth against a same-coadd star), presence in both filters, no third bright neighbour within 1.2 arcsec (partner excluded), no spike wedge toward a >50x neighbour, and not on an edge; same-cell systems additionally had to show two peaks within 3 px of the catalogue positions with a saddle below 0.5x the fainter peak in F158. Result: 35 PASS-TWO-POINT, 3 FAIL-BLEND/SINGLE, 2 AMBIGUOUS (cross-cell, saddle not checkable). Latent-image test: all PASS members except one are detected in F158 on 2-9 distinct dates (multi-visit masters), so the predecessor-exposure latent test is NOT_APPLICABLE for them; the single exception is a known Gaia-QSO member (DA0007b, one date, two visits), whose system is dispositioned known and not claimed.

Non-candidate PASS systems:

| system | field | theta (arcsec) | disposition | member a | member b |
|---|---|---|---|---|---|
| DA0005 | 1062 | 5.33 | NED-galaxy-associated pair (not uncatalogued) | a: known galaxy (NED G, 1.07as) / NED galaxy APMUKS(BJ) B035116.72-492830.9 type=G z=nan sep=1.07 | b: uncatalogued (no match) / NED counterpart APMUKS(BJ) B035116.72-492830.9 type=G z=nan sep=4.27 |
| DA0007 | 1062 | 5.88 | known QSO + companion (not a new dual) | a: known galaxy (NED G, 0.92as) / NED galaxy APMUKS(BJ) B035318.66-492723.5 type=G z=nan sep=0.92 | b: known QSO F09_00077 z=1.0358274 (gaiaqso, 0.05as) / known QSO F09_00077 z=1.0358274 (gaiaqso, 0.05as); NED counterpart APMUKS(BJ) B035318.66-492723.5 type=G z=nan sep=5.00 |
| DA0014 | 1062 | 2.16 | NED-galaxy-associated pair (not uncatalogued) | a: known galaxy (NED G, 1.13as) / NED galaxy MRSS 201-104710 type=G z=nan sep=1.13 | b: known galaxy (NED G, 1.64as) / NED galaxy MRSS 201-104710 type=G z=nan sep=1.64 |
| DA0029 | 1084 | 8.51 | known QSO + companion (not a new dual) | a: known QSO F34_00285 z=0.998694 (gaiaqso|wise_c75|wise_r90, 0.02as) / known QSO F34_00285 z=0.998694 (gaiaqso|wise_c75|wise_r90, 0.02as); NED counterpart WISEA J173221.89+730111.6 type=nan z=nan sep=0.13 | b: uncatalogued (no match) / NED counterpart WISEA J173221.89+730111.6 type=nan z=nan sep=8.62 |

The remaining 31 PASS systems have no SIMBAD match within 10 arcsec for either member, no qsopair parent within 2 arcsec, and no NED galaxy within 2.5 arcsec (several members have unclassified WISEA NED counterparts, noted per member in the tables; SIMBAD returned no match within 10 arcsec for any of the 70 PASS members). They are listed below as tentative AGN-coloured pair candidates for spectroscopic follow-up ONLY. Given the population-level result (no excess in 1084; 1062 excess explained by a faint dense concentration outside this sample) and the qsolocus PR931 single-source null (the same box shows no excess over shifted/scrambled controls for singles, i.e. it captures the ordinary stellar locus), the expected interpretation of most or all of these is chance projections of field stars/galaxies, stellar pairs, or galaxy pairs - not dual AGN. No redshift is measured for any member, and no system is claimed as a dual AGN, a physical pair, or a lens.

| system | field | theta (arcsec) | RA a | Dec a | m158 a | RA b | Dec b | m158 b | catalogue notes |
|---|---|---|---|---|---|---|---|---|---|
| DA0001 | 1084 | 6.74 | 263.526130 | +73.138514 | 20.07 | 263.527948 | +73.136719 | 20.67 | nan nan |
| DA0002 | 1084 | 9.51 | 263.846001 | +73.251925 | 20.59 | 263.842637 | +73.254382 | 20.63 | NED counterpart WISEA J173524.22+731502.3 type=nan z=nan sep=6.89 NED counterpart WISEA J173520.09+731518.9 type=nan z=nan sep=9.74 |
| DA0003 | 1084 | 3.78 | 263.836465 | +73.329145 | 20.00 | 263.833628 | +73.328480 | 21.30 | nan nan |
| DA0004 | 1084 | 4.31 | 264.015190 | +73.268456 | 20.59 | 264.019311 | +73.268612 | 20.83 | nan nan |
| DA0006 | 1062 | 1.03 | 58.478477 | -49.264341 | 20.38 | 58.478056 | -49.264424 | 21.12 | NED counterpart WISEA J035355.38-491545.9 type=G z=nan sep=7.84 NED counterpart WISEA J035355.38-491545.9 type=G z=nan sep=8.75 |
| DA0008 | 1084 | 5.06 | 263.956715 | +73.365722 | 20.28 | 263.951807 | +73.365755 | 21.31 | NED counterpart WISEA J173549.21+732157.5 type=nan z=nan sep=1.95 NED counterpart WISEA J173549.21+732157.5 type=nan z=nan sep=3.46 |
| DA0010 | 1084 | 8.26 | 265.048798 | +73.292524 | 20.70 | 265.051122 | +73.290328 | 21.18 | nan nan |
| DA0011 | 1084 | 6.39 | 263.392125 | +73.175428 | 20.31 | 263.398010 | +73.174924 | 20.79 | nan nan |
| DA0012 | 1084 | 9.78 | 265.077168 | +72.978091 | 20.93 | 265.072235 | +72.975790 | 21.23 | NED counterpart WISEA J174019.27+725843.8 type=nan z=nan sep=4.28 NED counterpart WISEA J174017.20+725833.8 type=nan z=nan sep=1.17 |
| DA0013 | 1084 | 7.75 | 263.648533 | +73.186071 | 20.53 | 263.647411 | +73.188198 | 21.74 | NED counterpart WISEA J173435.53+731108.1 type=nan z=nan sep=1.81 NED counterpart WISEA J173435.53+731108.1 type=nan z=nan sep=9.42 |
| DA0016 | 1084 | 6.49 | 263.769399 | +73.106830 | 20.05 | 263.775601 | +73.106768 | 22.42 | nan nan |
| DA0017 | 1084 | 8.69 | 264.349012 | +73.020194 | 20.50 | 264.347378 | +73.022561 | 22.01 | NED counterpart WISEA J173723.60+730111.3 type=nan z=nan sep=1.51 NED counterpart WISEA J173722.43+730128.4 type=nan z=nan sep=8.33 |
| DA0018 | 1084 | 3.20 | 262.739788 | +73.238274 | 21.19 | 262.742768 | +73.238502 | 21.39 | NED counterpart WISEA J173057.05+731420.9 type=nan z=nan sep=3.79 NED counterpart WISEA J173057.05+731420.9 type=nan z=nan sep=5.71 |
| DA0019 | 1084 | 3.53 | 262.697797 | +73.204008 | 21.21 | 262.695367 | +73.204692 | 21.45 | nan nan |
| DA0020 | 1084 | 4.15 | 264.321580 | +73.283323 | 20.87 | 264.319218 | +73.284256 | 21.91 | nan nan |
| DA0021 | 1062 | 1.50 | 59.378201 | -49.376430 | 20.74 | 59.378221 | -49.376013 | 22.04 | nan nan |
| DA0022 | 1084 | 8.18 | 264.143997 | +73.147856 | 20.99 | 264.150755 | +73.149007 | 21.83 | NED counterpart WISEA J173635.50+730850.9 type=nan z=nan sep=4.32 NED counterpart WISEA J173636.10+730900.5 type=nan z=nan sep=4.18 |
| DA0023 | 1084 | 2.99 | 264.866360 | +73.187535 | 21.21 | 264.867529 | +73.186776 | 21.64 | NED counterpart WISEA J173927.88+731114.0 type=nan z=nan sep=1.05 NED counterpart WISEA J173927.88+731114.0 type=nan z=nan sep=2.20 |
| DA0024 | 1084 | 4.22 | 263.365115 | +73.227761 | 20.50 | 263.364598 | +73.228924 | 22.36 | nan nan |
| DA0025 | 1084 | 9.68 | 264.739935 | +72.957188 | 21.09 | 264.749112 | +72.957142 | 21.80 | nan nan |
| DA0026 | 1084 | 3.91 | 263.537307 | +73.008110 | 20.10 | 263.534091 | +73.008654 | 22.79 | nan nan |
| DA0028 | 1062 | 6.38 | 58.416961 | -49.053444 | 20.47 | 58.418227 | -49.055011 | 22.49 | NED counterpart WISEA J035340.68-490319.2 type=nan z=nan sep=9.10 NED counterpart WISEA J035340.68-490319.2 type=nan z=nan sep=3.24 |
| DA0030 | 1084 | 9.31 | 265.035841 | +73.126863 | 21.60 | 265.027426 | +73.126011 | 21.38 | nan nan |
| DA0031 | 1062 | 8.27 | 59.333289 | -49.368132 | 21.26 | 59.329773 | -49.368311 | 21.72 | NED counterpart WISEA J035719.55-492207.8 type=nan z=nan sep=4.93 NED counterpart WISEA J035719.55-492207.8 type=nan z=nan sep=4.47 |
| DA0032 | 1062 | 1.34 | 58.724244 | -49.268667 | 20.68 | 58.724426 | -49.268314 | 22.39 | nan nan |
| DA0033 | 1084 | 6.11 | 264.247134 | +73.289372 | 21.04 | 264.248110 | +73.291047 | 22.04 | NED counterpart WISEA J173700.40+731728.8 type=nan z=nan sep=8.52 NED counterpart WISEA J173700.40+731728.8 type=nan z=nan sep=3.85 |
| DA0034 | 1084 | 3.04 | 264.126507 | +73.291809 | 20.04 | 264.128786 | +73.292343 | 23.05 | NED counterpart WISEA J173631.84+731736.6 type=nan z=nan sep=8.85 NED counterpart WISEA J173631.84+731736.6 type=nan z=nan sep=5.82 |
| DA0035 | 1084 | 3.67 | 262.911870 | +73.001887 | 21.19 | 262.910060 | +73.002759 | 21.45 | NED counterpart WISEA J173138.15+725958.4 type=nan z=nan sep=8.92 nan |
| DA0038 | 1084 | 8.62 | 263.039619 | +73.092220 | 21.09 | 263.036562 | +73.094443 | 22.13 | nan nan |
| DA0039 | 1084 | 6.80 | 264.873168 | +73.191990 | 20.75 | 264.874952 | +73.190171 | 22.54 | NED counterpart WISEA J173930.29+731135.8 type=nan z=nan sep=5.62 nan |
| DA0040 | 1084 | 3.70 | 265.358228 | +73.314598 | 20.05 | 265.359079 | +73.313600 | 23.26 | nan nan |

## Known-object checks

Skydex index via match.py (no rebuild) on pixel-sample members; local qsopair parents (Milliquas/DESI/DR16Q/Gaia-QSO/WISE-class lists in parents.csv) within 2 and 10 arcsec; SIMBAD Harvard TAP and NED TAP 10-arcsec cones for PASS members, each canary-confirmed first with a must-return high-redshift cone (ULAS J1120+0641 region; SIMBAD 4 rows, NED 40 rows, 2026-12-12/13); known-dual lists (qsopair known_in_footprint.csv: 352 rows, 6 in F09/1062 and none in F34/1084; close-quasar-pair positive_controls.csv likewise has no F09/F34 row) matched to all primary pairs. Query failures would be recorded as not checked; all 70 PASS-member cones answered. Unmatched here means unmatched in those services within the stated radii, not certified new.

## What was not checked / limits

- No spectroscopy, redshift, variability, X-ray or radio evidence is used for any candidate; AGN membership rests only on the qsolocus colour box, which is contamination-dominated for singles.
- Pixel checks cover only the frozen brightest-first 40 of 525 systems (both members m158>=20); the remaining 485 systems are catalogue-only and no individual claim is made for them. The 1062 dense-cell concentration (437 raw members in two cells) is characterised only by counts, magnitudes and one SIMBAD cone at its centre (2 rows: NAME E 1 and a Gaia DR3 source); its nature is not identified here.
- Cross-cell systems (2 of the pixel sample) cannot pass the two-peak saddle test and are AMBIGUOUS by construction.
- No pixel-level injection efficiency is measured; the planted test is catalogue-level only. No forced photometry: sources not catalogued at the S/N cuts cannot enter.
- A lensed-quasar interpretation (two images of one AGN) is not tested for any system (no lens search was done); neither is a physical-pair (common-redshift) interpretation, which would need redshifts.
- 1049 is out of scope (single colour, never pooled) and 1084B/tier C are counts-only secondaries.

## Reproduce

The attached bundle contains the build (funnel-reproduction asserting qsolocus counts), pair finder with all controls and the planted test, the two-point-source pixel verifier, catalogue-check and disposition scripts, figure maker and this generator, plus the dated rules file (with Amendment A1) and all output tables bundled into one text file. run_all.sh lists the commands in order. L3 coadds are range-read and not retained.
