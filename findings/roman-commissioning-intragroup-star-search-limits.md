---
id: roman-commissioning-intragroup-star-search-limits
name: 'Roman commissioning fields: resolved intragroup-star search around known clusters and its limits'
short_description: 'Resolved point-source counts between galaxies in 19 clusters vs annulus/offset controls: limits by colour tier'
claim: 'Point-like source counts outside masked galaxy bodies around Abell 3128 and 18 known clusters (programs 1049, 1061, 1062, 1084), measured against same-field annulus backgrounds and eight offset controls per cluster with offset-scatter errors, show no resolved intragroup-star excess claimed under the frozen rule (a fraction is claimed only for a tier with at least two passing clusters, or the primary Abell 3128 passing in that tier). Pass counts by tier: tier all: 0 PASS — not claimed (fewer than 2, primary does not pass); tier blue: 0 PASS — not claimed (fewer than 2, primary does not pass); tier mid: 0 PASS — not claimed (fewer than 2, primary does not pass); tier red: 0 PASS — not claimed (fewer than 2, primary does not pass). Largest all-tier significances: [KLI2012] 123 2.49 sigma; NSC J173609+723758 1.10 sigma; NSC J174442+734146 1.02 sigma (valid real centres only). Abell 3128 (all tier): 0.78 sigma, f95 0.217. Per-cluster, per-tier 95% limits on the excess fraction of aperture point-source counts are stated in the summary and tables. Catalogue-level clump injections give the recovery floor reported below.'
claim_type: null-result
status: candidate
kind: intragroup-star-search
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/roman-commissioning-intragroup-star-search-limits/aperture_excess.webp
    label: 'Primary-aperture excess counts (all tier) per cluster with offset-scatter errors; red rings mark frozen-criteria passes'
  - src: findings/assets/roman-commissioning-intragroup-star-search-limits/radial_profiles.webp
    label: 'Radial excess point-source density profiles (all tier), annulus-subtracted, with offset-scatter errors'
  - src: findings/assets/roman-commissioning-intragroup-star-search-limits/injection_recovery.webp
    label: 'Recovery of injected catalogue clumps at offset centres vs injected number, by colour tier'
  crosshair: false
  fov_arcsec: 240
  survey: auto
  blink_surveys: []
  scale_label: 240 arcsec across
  figure: null
  figure_caption: null
coords:
  ra_deg: 52.7347
  dec_deg: -52.4720
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1061
- Roman WFI program 1062
- Roman WFI program 1084
- Abell 3128 (ACT-CL J0330.9-5228)
summary_rows:
- label: Tier all — passing clusters
  value: '0 of 19 passing'
  dim: 'pass needs >3 sigma vs offset scatter, >=2 inner bins >2 sigma, >=3/4 quadrants positive, >2 sigma above offset mean; fractions claimed only where >=2 pass or Abell 3128 passes in that tier'
- label: Tier all — excess fractions (passing, claimed only under frozen rule)
  value: '- (none)'
  dim: excess counts over primary-aperture point-source counts (usable area only)
- label: Tier all — 95% limits (non-passing)
  value: '- [KLI2012] 1340 (program 1049, tier all): excess -17 counts, -0.07 sigma (offset scatter), f95 0.72, aperture 30-180 arcsec, coverage 0.82
- [KLI2012] 490 (program 1049, tier all): excess -375 counts, -1.41 sigma (offset scatter), f95 1.65, aperture 30-180 arcsec, coverage 0.85
- [KLI2012] 9 (program 1049, tier all): excess -250 counts, -1.94 sigma (offset scatter), f95 0.984, aperture 30-180 arcsec, coverage 0.84
- XMMXCS J100012.3+021246.7 (program 1049, tier all): excess 91 counts, 0.27 sigma (offset scatter), f95 1.09, aperture 30-180 arcsec, coverage 0.84
- AK3 J095940.32+023112 (program 1049, tier all): excess 147 counts, 0.42 sigma (offset scatter), f95 1.14, aperture 30-180 arcsec, coverage 0.79
- [KLI2012] 935 (program 1049, tier all): excess 6 counts, 0.05 sigma (offset scatter), f95 0.839, aperture 30-180 arcsec, coverage 0.84
- [KLI2012] 681 (program 1049, tier all): excess -208 counts, -0.53 sigma (offset scatter), f95 3.36, aperture 30-180 arcsec, coverage 0.83
- [KLI2012] 123 (program 1049, tier all): excess 749 counts, 2.49 sigma (offset scatter), f95 1.12, aperture 30-180 arcsec, coverage 0.87
- HIROCS J100103.2+024546 (program 1049, tier all): excess -229 counts, -2.68 sigma (offset scatter), f95 0.388, aperture 30-180 arcsec, coverage 0.83
- [FGH2007] 84 (program 1049, tier all): excess 197 counts, 0.57 sigma (offset scatter), f95 1.19, aperture 30-180 arcsec, coverage 0.84
- [KLI2012] 631 (program 1049, tier all): excess 325 counts, 1.60 sigma (offset scatter), f95 0.74, aperture 30-180 arcsec, coverage 0.66 [COVERAGE-INVALID real centre: limit not valid, reported for provenance only]
- [KLI2012] 1216 (program 1049, tier all): excess -212 counts, -0.60 sigma (offset scatter), f95 2.95, aperture 30-180 arcsec, coverage 0.86
- [KLI2012] 112 (program 1049, tier all): excess -21 counts, -0.07 sigma (offset scatter), f95 1.78, aperture 30-180 arcsec, coverage 0.84
- [KLI2012] 176 (program 1049, tier all): excess -43 counts, -0.16 sigma (offset scatter), f95 0.979, aperture 30-180 arcsec, coverage 0.83
- ACT-CL J0330.9-5228 (program 1061, tier all): excess 103 counts, 0.78 sigma (offset scatter), f95 0.217, aperture 60-360 arcsec, coverage 0.51
- NAME RRB2014 RM J035250.8-492809.2 (program 1062, tier all): excess -117 counts, -0.87 sigma (offset scatter), f95 0.349, aperture 30-180 arcsec, coverage 0.62 [COVERAGE-INVALID real centre: limit not valid, reported for provenance only]
- [SPD2011] 11001 (program 1084, tier all): excess 14 counts, 0.41 sigma (offset scatter), f95 0.225, aperture 30-180 arcsec, coverage 0.59
- NSC J173609+723758 (program 1084, tier all): excess 61 counts, 1.10 sigma (offset scatter), f95 0.671, aperture 30-180 arcsec, coverage 0.65
- NSC J174442+734146 (program 1084, tier all): excess 81 counts, 1.02 sigma (offset scatter), f95 0.825, aperture 30-180 arcsec, coverage 0.61'
  dim: E95 = max(excess,0) + 1.64 x offset-scatter sigma, over aperture counts
- label: Tier blue — passing clusters
  value: '0 of 19 passing'
  dim: 'pass needs >3 sigma vs offset scatter, >=2 inner bins >2 sigma, >=3/4 quadrants positive, >2 sigma above offset mean; fractions claimed only where >=2 pass or Abell 3128 passes in that tier'
- label: Tier blue — excess fractions (passing, claimed only under frozen rule)
  value: '- (none)'
  dim: excess counts over primary-aperture point-source counts (usable area only)
- label: Tier blue — 95% limits (non-passing)
  value: '- [KLI2012] 1340 (program 1049, tier blue): excess -24 counts, -0.11 sigma (offset scatter), f95 0.844, aperture 30-180 arcsec, coverage 0.82
- [KLI2012] 490 (program 1049, tier blue): excess -319 counts, -1.39 sigma (offset scatter), f95 2.08, aperture 30-180 arcsec, coverage 0.85
- [KLI2012] 9 (program 1049, tier blue): excess -214 counts, -1.79 sigma (offset scatter), f95 1.46, aperture 30-180 arcsec, coverage 0.84
- XMMXCS J100012.3+021246.7 (program 1049, tier blue): excess 88 counts, 0.30 sigma (offset scatter), f95 1.18, aperture 30-180 arcsec, coverage 0.84
- AK3 J095940.32+023112 (program 1049, tier blue): excess 145 counts, 0.47 sigma (offset scatter), f95 1.23, aperture 30-180 arcsec, coverage 0.79
- [KLI2012] 935 (program 1049, tier blue): excess 2 counts, 0.01 sigma (offset scatter), f95 0.992, aperture 30-180 arcsec, coverage 0.84
- [KLI2012] 681 (program 1049, tier blue): excess -182 counts, -0.54 sigma (offset scatter), f95 4.46, aperture 30-180 arcsec, coverage 0.83
- [KLI2012] 123 (program 1049, tier blue): excess 673 counts, 2.57 sigma (offset scatter), f95 1.15, aperture 30-180 arcsec, coverage 0.87
- HIROCS J100103.2+024546 (program 1049, tier blue): excess -194 counts, -2.54 sigma (offset scatter), f95 0.469, aperture 30-180 arcsec, coverage 0.83
- [FGH2007] 84 (program 1049, tier blue): excess 198 counts, 0.67 sigma (offset scatter), f95 1.25, aperture 30-180 arcsec, coverage 0.84
- [KLI2012] 631 (program 1049, tier blue): excess 309 counts, 1.72 sigma (offset scatter), f95 0.79, aperture 30-180 arcsec, coverage 0.66 [COVERAGE-INVALID real centre: limit not valid, reported for provenance only]
- [KLI2012] 1216 (program 1049, tier blue): excess -192 counts, -0.61 sigma (offset scatter), f95 4.12, aperture 30-180 arcsec, coverage 0.86
- [KLI2012] 112 (program 1049, tier blue): excess -25 counts, -0.10 sigma (offset scatter), f95 2.29, aperture 30-180 arcsec, coverage 0.84
- [KLI2012] 176 (program 1049, tier blue): excess -52 counts, -0.21 sigma (offset scatter), f95 1.17, aperture 30-180 arcsec, coverage 0.83
- ACT-CL J0330.9-5228 (program 1061, tier blue): excess 29 counts, 0.82 sigma (offset scatter), f95 0.171, aperture 60-360 arcsec, coverage 0.51
- NAME RRB2014 RM J035250.8-492809.2 (program 1062, tier blue): excess -100 counts, -0.88 sigma (offset scatter), f95 0.372, aperture 30-180 arcsec, coverage 0.62 [COVERAGE-INVALID real centre: limit not valid, reported for provenance only]
- [SPD2011] 11001 (program 1084, tier blue): excess -6 counts, -0.22 sigma (offset scatter), f95 0.318, aperture 30-180 arcsec, coverage 0.59
- NSC J173609+723758 (program 1084, tier blue): excess 27 counts, 0.60 sigma (offset scatter), f95 0.832, aperture 30-180 arcsec, coverage 0.65
- NSC J174442+734146 (program 1084, tier blue): excess 57 counts, 1.44 sigma (offset scatter), f95 0.841, aperture 30-180 arcsec, coverage 0.61'
  dim: E95 = max(excess,0) + 1.64 x offset-scatter sigma, over aperture counts
- label: Tier mid — passing clusters
  value: '0 of 19 passing'
  dim: 'pass needs >3 sigma vs offset scatter, >=2 inner bins >2 sigma, >=3/4 quadrants positive, >2 sigma above offset mean; fractions claimed only where >=2 pass or Abell 3128 passes in that tier'
- label: Tier mid — excess fractions (passing, claimed only under frozen rule)
  value: '- (none)'
  dim: excess counts over primary-aperture point-source counts (usable area only)
- label: Tier mid — 95% limits (non-passing)
  value: '- [KLI2012] 1340 (program 1049, tier mid): excess 6 counts, 0.30 sigma (offset scatter), f95 0.452, aperture 30-180 arcsec, coverage 0.82
- [KLI2012] 490 (program 1049, tier mid): excess -38 counts, -1.24 sigma (offset scatter), f95 0.753, aperture 30-180 arcsec, coverage 0.85
- [KLI2012] 9 (program 1049, tier mid): excess -29 counts, -2.11 sigma (offset scatter), f95 0.401, aperture 30-180 arcsec, coverage 0.84
- XMMXCS J100012.3+021246.7 (program 1049, tier mid): excess 6 counts, 0.15 sigma (offset scatter), f95 0.805, aperture 30-180 arcsec, coverage 0.84
- AK3 J095940.32+023112 (program 1049, tier mid): excess 3 counts, 0.07 sigma (offset scatter), f95 0.822, aperture 30-180 arcsec, coverage 0.79
- [KLI2012] 935 (program 1049, tier mid): excess -3 counts, -0.15 sigma (offset scatter), f95 0.54, aperture 30-180 arcsec, coverage 0.84
- [KLI2012] 681 (program 1049, tier mid): excess -13 counts, -0.29 sigma (offset scatter), f95 1.39, aperture 30-180 arcsec, coverage 0.83
- [KLI2012] 123 (program 1049, tier mid): excess 52 counts, 1.53 sigma (offset scatter), f95 0.984, aperture 30-180 arcsec, coverage 0.87
- HIROCS J100103.2+024546 (program 1049, tier mid): excess -33 counts, -3.21 sigma (offset scatter), f95 0.248, aperture 30-180 arcsec, coverage 0.83
- [FGH2007] 84 (program 1049, tier mid): excess -2 counts, -0.05 sigma (offset scatter), f95 0.931, aperture 30-180 arcsec, coverage 0.84
- [KLI2012] 631 (program 1049, tier mid): excess 16 counts, 0.85 sigma (offset scatter), f95 0.472, aperture 30-180 arcsec, coverage 0.66 [COVERAGE-INVALID real centre: limit not valid, reported for provenance only]
- [KLI2012] 1216 (program 1049, tier mid): excess -11 counts, -0.34 sigma (offset scatter), f95 1.02, aperture 30-180 arcsec, coverage 0.86
- [KLI2012] 112 (program 1049, tier mid): excess 4 counts, 0.14 sigma (offset scatter), f95 0.803, aperture 30-180 arcsec, coverage 0.84
- [KLI2012] 176 (program 1049, tier mid): excess 7 counts, 0.36 sigma (offset scatter), f95 0.543, aperture 30-180 arcsec, coverage 0.83
- ACT-CL J0330.9-5228 (program 1061, tier mid): excess 80 counts, 0.87 sigma (offset scatter), f95 0.268, aperture 60-360 arcsec, coverage 0.51
- NAME RRB2014 RM J035250.8-492809.2 (program 1062, tier mid): excess -15 counts, -0.56 sigma (offset scatter), f95 0.372, aperture 30-180 arcsec, coverage 0.62 [COVERAGE-INVALID real centre: limit not valid, reported for provenance only]
- [SPD2011] 11001 (program 1084, tier mid): excess 28 counts, 1.45 sigma (offset scatter), f95 0.506, aperture 30-180 arcsec, coverage 0.59
- NSC J173609+723758 (program 1084, tier mid): excess 26 counts, 1.85 sigma (offset scatter), f95 0.707, aperture 30-180 arcsec, coverage 0.65
- NSC J174442+734146 (program 1084, tier mid): excess 17 counts, 0.52 sigma (offset scatter), f95 0.943, aperture 30-180 arcsec, coverage 0.61'
  dim: E95 = max(excess,0) + 1.64 x offset-scatter sigma, over aperture counts
- label: Tier red — passing clusters
  value: '0 of 19 passing'
  dim: 'pass needs >3 sigma vs offset scatter, >=2 inner bins >2 sigma, >=3/4 quadrants positive, >2 sigma above offset mean; fractions claimed only where >=2 pass or Abell 3128 passes in that tier'
- label: Tier red — excess fractions (passing, claimed only under frozen rule)
  value: '- (none)'
  dim: excess counts over primary-aperture point-source counts (usable area only)
- label: Tier red — 95% limits (non-passing)
  value: '- [KLI2012] 1340 (program 1049, tier red): excess 0 counts, 0.10 sigma (offset scatter), f95 0.385, aperture 30-180 arcsec, coverage 0.82
- [KLI2012] 490 (program 1049, tier red): excess -18 counts, -1.83 sigma (offset scatter), f95 0.914, aperture 30-180 arcsec, coverage 0.85
- [KLI2012] 9 (program 1049, tier red): excess -6 counts, -1.32 sigma (offset scatter), f95 0.335, aperture 30-180 arcsec, coverage 0.84
- XMMXCS J100012.3+021246.7 (program 1049, tier red): excess -3 counts, -0.25 sigma (offset scatter), f95 0.769, aperture 30-180 arcsec, coverage 0.84
- AK3 J095940.32+023112 (program 1049, tier red): excess -0 counts, -0.06 sigma (offset scatter), f95 0.429, aperture 30-180 arcsec, coverage 0.79
- [KLI2012] 935 (program 1049, tier red): excess 7 counts, 0.98 sigma (offset scatter), f95 0.803, aperture 30-180 arcsec, coverage 0.84
- [KLI2012] 681 (program 1049, tier red): excess -13 counts, -0.85 sigma (offset scatter), f95 1.7, aperture 30-180 arcsec, coverage 0.83
- [KLI2012] 123 (program 1049, tier red): excess 24 counts, 2.25 sigma (offset scatter), f95 0.848, aperture 30-180 arcsec, coverage 0.87
- HIROCS J100103.2+024546 (program 1049, tier red): excess -2 counts, -0.94 sigma (offset scatter), f95 0.156, aperture 30-180 arcsec, coverage 0.83
- [FGH2007] 84 (program 1049, tier red): excess 2 counts, 0.10 sigma (offset scatter), f95 0.896, aperture 30-180 arcsec, coverage 0.84
- [KLI2012] 631 (program 1049, tier red): excess -1 counts, -0.16 sigma (offset scatter), f95 0.284, aperture 30-180 arcsec, coverage 0.66 [COVERAGE-INVALID real centre: limit not valid, reported for provenance only]
- [KLI2012] 1216 (program 1049, tier red): excess -9 counts, -0.77 sigma (offset scatter), f95 0.938, aperture 30-180 arcsec, coverage 0.86
- [KLI2012] 112 (program 1049, tier red): excess -1 counts, -0.11 sigma (offset scatter), f95 0.562, aperture 30-180 arcsec, coverage 0.84
- [KLI2012] 176 (program 1049, tier red): excess 2 counts, 0.37 sigma (offset scatter), f95 0.439, aperture 30-180 arcsec, coverage 0.83
- ACT-CL J0330.9-5228 (program 1061, tier red): excess -6 counts, -0.29 sigma (offset scatter), f95 0.306, aperture 60-360 arcsec, coverage 0.51
- NAME RRB2014 RM J035250.8-492809.2 (program 1062, tier red): excess -2 counts, -0.95 sigma (offset scatter), f95 0.207, aperture 30-180 arcsec, coverage 0.62 [COVERAGE-INVALID real centre: limit not valid, reported for provenance only]
- [SPD2011] 11001 (program 1084, tier red): excess -7 counts, -0.74 sigma (offset scatter), f95 0.35, aperture 30-180 arcsec, coverage 0.59
- NSC J173609+723758 (program 1084, tier red): excess 8 counts, 0.82 sigma (offset scatter), f95 0.679, aperture 30-180 arcsec, coverage 0.65
- NSC J174442+734146 (program 1084, tier red): excess 6 counts, 0.45 sigma (offset scatter), f95 0.881, aperture 30-180 arcsec, coverage 0.61'
  dim: E95 = max(excess,0) + 1.64 x offset-scatter sigma, over aperture counts
- label: Injection recovery
  value: 'tier all, N=20: median recovery 0.70; tier all, N=50: median recovery 0.72; tier all, N=150: median recovery 0.74; tier blue, N=20: median recovery 0.50; tier blue, N=50: median recovery 0.52; tier blue, N=150: median recovery 0.53; tier mid, N=20: median recovery 0.15; tier mid, N=50: median recovery 0.14; tier mid, N=150: median recovery 0.15; tier red, N=20: median recovery 0.05; tier red, N=50: median recovery 0.06; tier red, N=150: median recovery 0.05'
  dim: exponential catalogue clumps (scale 60 arcsec, Abell 150) injected at valid offset centres; recovery = effective (usable, in-aperture) injected counts over total injected
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1061, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-cluster positions: SIMBAD via the wave-1 muse_clusters search, as frozen by the ICL search (PR 784).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1061, 1062, 1084 (L3/L4 catalogues)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: Resolved intragroup-star counts vs annulus/offset controls; fractions only where frozen criteria pass
  plot:
    mode: line
    x_label: Injected clump size (sources)
    y_label: Median recovered fraction
    y_ref: 1.0
    series:
    - label: "All-tier injections"
      color: "#257de0"
      points:
      - [20, 0.700, 0.0]
      - [50, 0.720, 0.0]
      - [150, 0.740, 0.0]
reproduce:
  command: 'See attached code bundle and run_all.sh; they rebuild every table from the cached public catalogues listed in RULES.md.'
  data_inputs: 'Wave-1 sample2/merged L4 catalogues (work/muse_clusters/cat), cached L3 morphology (work/highz/cat and work/muse_clusters/catraw/1061), ICL frozen cluster centres; all read-only reuse, locations in RULES.md.'
---

## What was measured

Resolved point-like sources BETWEEN galaxies around 19 known clusters:
Abell 3128 (program 1061, centre RA 52.7347, Dec -52.4720, z=0.060) as the
primary, plus the wave-1 matched set frozen by the intracluster-light search
(PR 784): 14 in program 1049 (COSMOS), 1 in 1062, 3 in 1084. This is distinct
from that search (diffuse light) and from the outer globular-cluster search
around nearby galaxies (PR 853, GC-box counts): here the signal is individual
catalogue point sources outside galaxy bodies. The rules were written to a
dated file before any cluster count was computed (calibration of morphology
match rates, point-cut pass fractions and colour loci only).

Sample: wave-1 deduped sample2 sources (sn158>=5, snshort>=3, 17<=m158<=26.5,
psf_flags=0), joined within 0.5 arcsec to cached F158 L3 morphology and cut to
point-like (is_extended False, fluxfrac_radius_50<=0.22 arcsec,
|sharpness|<=2, ellipticity<=0.5, nn_distance>=0.8 arcsec), then
sn158>=8, snshort>=5, 20<=m158<=26.5. Galaxy bodies are masked: every
is_extended source masks a disc of radius clamp(4*semimajor, 1.5, 12) arcsec
(catalogue semimajor in arcsec) and point sources inside any such disc are
excluded (masked-out fractions per program are in the tables; faint small
galaxies are masked only at their cores, a stated limitation bounded by the
controls). Colour tiers use C1 = m_short - m158 (F062 for 1049/1061/1062:
blue <0.7, mid 0.7-1.8, red >1.8; F106 for 1084: blue <0.25, mid 0.25-0.60,
red >0.60), edges frozen from the pre-count bright/faint point-like loci.

Counts are compared, per cluster and tier, with a same-centre annulus
background (320-450 arcsec; Abell 550-700) scaled by usable (covered and
unmasked) area from a 4-arcsec grid (covered = a merged-catalogue source
within 20 arcsec), and with eight offset control centres (360 arcsec, every
45 degrees; Abell 560). The primary aperture is 30-180 arcsec (Abell
60-360), i.e. between galaxies and outside the core. Errors are the scatter
of the valid offset excesses (at least 4 required), as in the ICL search —
field systematics, not photon noise alone; Poisson errors are tabulated
secondarily. Counts rest on L3 coadd catalogues aggregated over visits, so
no single-exposure source is claimed and the latent-image predecessor test
does not apply; diffraction spikes are not modelled (stated limitation).
Individual sources are not claimed and no pixel check is performed.

## Result per cluster and tier

Frozen pass: excess >3 sigma against offset scatter; at least two inner
bins (r_out<=180 arcsec, Abell <=360) >2 sigma; positive excess in at least
3 of 4 quadrants (at least 3 valid); excess >2 sigma above the offset mean.
Pass counts: tier all: 0 PASS — not claimed (fewer than 2, primary does not pass); tier blue: 0 PASS — not claimed (fewer than 2, primary does not pass); tier mid: 0 PASS — not claimed (fewer than 2, primary does not pass); tier red: 0 PASS — not claimed (fewer than 2, primary does not pass). Largest all-tier significances: [KLI2012] 123 2.49 sigma; NSC J173609+723758 1.10 sigma; NSC J174442+734146 1.02 sigma (valid real centres only).
Abell 3128 (all tier): 0.78 sigma, f95 0.217.

Passing clusters, excess fractions (claimed only in tiers meeting the frozen
>=2-or-primary rule; elsewhere a passer is a candidate excess, not a claimed
fraction):
- (none)
- (none)
- (none)
- (none)

Non-passing clusters, 95% excess-fraction limits within the primary aperture:
- [KLI2012] 1340 (program 1049, tier all): excess -17 counts, -0.07 sigma (offset scatter), f95 0.72, aperture 30-180 arcsec, coverage 0.82
- [KLI2012] 490 (program 1049, tier all): excess -375 counts, -1.41 sigma (offset scatter), f95 1.65, aperture 30-180 arcsec, coverage 0.85
- [KLI2012] 9 (program 1049, tier all): excess -250 counts, -1.94 sigma (offset scatter), f95 0.984, aperture 30-180 arcsec, coverage 0.84
- XMMXCS J100012.3+021246.7 (program 1049, tier all): excess 91 counts, 0.27 sigma (offset scatter), f95 1.09, aperture 30-180 arcsec, coverage 0.84
- AK3 J095940.32+023112 (program 1049, tier all): excess 147 counts, 0.42 sigma (offset scatter), f95 1.14, aperture 30-180 arcsec, coverage 0.79
- [KLI2012] 935 (program 1049, tier all): excess 6 counts, 0.05 sigma (offset scatter), f95 0.839, aperture 30-180 arcsec, coverage 0.84
- [KLI2012] 681 (program 1049, tier all): excess -208 counts, -0.53 sigma (offset scatter), f95 3.36, aperture 30-180 arcsec, coverage 0.83
- [KLI2012] 123 (program 1049, tier all): excess 749 counts, 2.49 sigma (offset scatter), f95 1.12, aperture 30-180 arcsec, coverage 0.87
- HIROCS J100103.2+024546 (program 1049, tier all): excess -229 counts, -2.68 sigma (offset scatter), f95 0.388, aperture 30-180 arcsec, coverage 0.83
- [FGH2007] 84 (program 1049, tier all): excess 197 counts, 0.57 sigma (offset scatter), f95 1.19, aperture 30-180 arcsec, coverage 0.84
- [KLI2012] 631 (program 1049, tier all): excess 325 counts, 1.60 sigma (offset scatter), f95 0.74, aperture 30-180 arcsec, coverage 0.66 [COVERAGE-INVALID real centre: limit not valid, reported for provenance only]
- [KLI2012] 1216 (program 1049, tier all): excess -212 counts, -0.60 sigma (offset scatter), f95 2.95, aperture 30-180 arcsec, coverage 0.86
- [KLI2012] 112 (program 1049, tier all): excess -21 counts, -0.07 sigma (offset scatter), f95 1.78, aperture 30-180 arcsec, coverage 0.84
- [KLI2012] 176 (program 1049, tier all): excess -43 counts, -0.16 sigma (offset scatter), f95 0.979, aperture 30-180 arcsec, coverage 0.83
- ACT-CL J0330.9-5228 (program 1061, tier all): excess 103 counts, 0.78 sigma (offset scatter), f95 0.217, aperture 60-360 arcsec, coverage 0.51
- NAME RRB2014 RM J035250.8-492809.2 (program 1062, tier all): excess -117 counts, -0.87 sigma (offset scatter), f95 0.349, aperture 30-180 arcsec, coverage 0.62 [COVERAGE-INVALID real centre: limit not valid, reported for provenance only]
- [SPD2011] 11001 (program 1084, tier all): excess 14 counts, 0.41 sigma (offset scatter), f95 0.225, aperture 30-180 arcsec, coverage 0.59
- NSC J173609+723758 (program 1084, tier all): excess 61 counts, 1.10 sigma (offset scatter), f95 0.671, aperture 30-180 arcsec, coverage 0.65
- NSC J174442+734146 (program 1084, tier all): excess 81 counts, 1.02 sigma (offset scatter), f95 0.825, aperture 30-180 arcsec, coverage 0.61
- [KLI2012] 1340 (program 1049, tier blue): excess -24 counts, -0.11 sigma (offset scatter), f95 0.844, aperture 30-180 arcsec, coverage 0.82
- [KLI2012] 490 (program 1049, tier blue): excess -319 counts, -1.39 sigma (offset scatter), f95 2.08, aperture 30-180 arcsec, coverage 0.85
- [KLI2012] 9 (program 1049, tier blue): excess -214 counts, -1.79 sigma (offset scatter), f95 1.46, aperture 30-180 arcsec, coverage 0.84
- XMMXCS J100012.3+021246.7 (program 1049, tier blue): excess 88 counts, 0.30 sigma (offset scatter), f95 1.18, aperture 30-180 arcsec, coverage 0.84
- AK3 J095940.32+023112 (program 1049, tier blue): excess 145 counts, 0.47 sigma (offset scatter), f95 1.23, aperture 30-180 arcsec, coverage 0.79
- [KLI2012] 935 (program 1049, tier blue): excess 2 counts, 0.01 sigma (offset scatter), f95 0.992, aperture 30-180 arcsec, coverage 0.84
- [KLI2012] 681 (program 1049, tier blue): excess -182 counts, -0.54 sigma (offset scatter), f95 4.46, aperture 30-180 arcsec, coverage 0.83
- [KLI2012] 123 (program 1049, tier blue): excess 673 counts, 2.57 sigma (offset scatter), f95 1.15, aperture 30-180 arcsec, coverage 0.87
- HIROCS J100103.2+024546 (program 1049, tier blue): excess -194 counts, -2.54 sigma (offset scatter), f95 0.469, aperture 30-180 arcsec, coverage 0.83
- [FGH2007] 84 (program 1049, tier blue): excess 198 counts, 0.67 sigma (offset scatter), f95 1.25, aperture 30-180 arcsec, coverage 0.84
- [KLI2012] 631 (program 1049, tier blue): excess 309 counts, 1.72 sigma (offset scatter), f95 0.79, aperture 30-180 arcsec, coverage 0.66 [COVERAGE-INVALID real centre: limit not valid, reported for provenance only]
- [KLI2012] 1216 (program 1049, tier blue): excess -192 counts, -0.61 sigma (offset scatter), f95 4.12, aperture 30-180 arcsec, coverage 0.86
- [KLI2012] 112 (program 1049, tier blue): excess -25 counts, -0.10 sigma (offset scatter), f95 2.29, aperture 30-180 arcsec, coverage 0.84
- [KLI2012] 176 (program 1049, tier blue): excess -52 counts, -0.21 sigma (offset scatter), f95 1.17, aperture 30-180 arcsec, coverage 0.83
- ACT-CL J0330.9-5228 (program 1061, tier blue): excess 29 counts, 0.82 sigma (offset scatter), f95 0.171, aperture 60-360 arcsec, coverage 0.51
- NAME RRB2014 RM J035250.8-492809.2 (program 1062, tier blue): excess -100 counts, -0.88 sigma (offset scatter), f95 0.372, aperture 30-180 arcsec, coverage 0.62 [COVERAGE-INVALID real centre: limit not valid, reported for provenance only]
- [SPD2011] 11001 (program 1084, tier blue): excess -6 counts, -0.22 sigma (offset scatter), f95 0.318, aperture 30-180 arcsec, coverage 0.59
- NSC J173609+723758 (program 1084, tier blue): excess 27 counts, 0.60 sigma (offset scatter), f95 0.832, aperture 30-180 arcsec, coverage 0.65
- NSC J174442+734146 (program 1084, tier blue): excess 57 counts, 1.44 sigma (offset scatter), f95 0.841, aperture 30-180 arcsec, coverage 0.61
- [KLI2012] 1340 (program 1049, tier mid): excess 6 counts, 0.30 sigma (offset scatter), f95 0.452, aperture 30-180 arcsec, coverage 0.82
- [KLI2012] 490 (program 1049, tier mid): excess -38 counts, -1.24 sigma (offset scatter), f95 0.753, aperture 30-180 arcsec, coverage 0.85
- [KLI2012] 9 (program 1049, tier mid): excess -29 counts, -2.11 sigma (offset scatter), f95 0.401, aperture 30-180 arcsec, coverage 0.84
- XMMXCS J100012.3+021246.7 (program 1049, tier mid): excess 6 counts, 0.15 sigma (offset scatter), f95 0.805, aperture 30-180 arcsec, coverage 0.84
- AK3 J095940.32+023112 (program 1049, tier mid): excess 3 counts, 0.07 sigma (offset scatter), f95 0.822, aperture 30-180 arcsec, coverage 0.79
- [KLI2012] 935 (program 1049, tier mid): excess -3 counts, -0.15 sigma (offset scatter), f95 0.54, aperture 30-180 arcsec, coverage 0.84
- [KLI2012] 681 (program 1049, tier mid): excess -13 counts, -0.29 sigma (offset scatter), f95 1.39, aperture 30-180 arcsec, coverage 0.83
- [KLI2012] 123 (program 1049, tier mid): excess 52 counts, 1.53 sigma (offset scatter), f95 0.984, aperture 30-180 arcsec, coverage 0.87
- HIROCS J100103.2+024546 (program 1049, tier mid): excess -33 counts, -3.21 sigma (offset scatter), f95 0.248, aperture 30-180 arcsec, coverage 0.83
- [FGH2007] 84 (program 1049, tier mid): excess -2 counts, -0.05 sigma (offset scatter), f95 0.931, aperture 30-180 arcsec, coverage 0.84
- [KLI2012] 631 (program 1049, tier mid): excess 16 counts, 0.85 sigma (offset scatter), f95 0.472, aperture 30-180 arcsec, coverage 0.66 [COVERAGE-INVALID real centre: limit not valid, reported for provenance only]
- [KLI2012] 1216 (program 1049, tier mid): excess -11 counts, -0.34 sigma (offset scatter), f95 1.02, aperture 30-180 arcsec, coverage 0.86
- [KLI2012] 112 (program 1049, tier mid): excess 4 counts, 0.14 sigma (offset scatter), f95 0.803, aperture 30-180 arcsec, coverage 0.84
- [KLI2012] 176 (program 1049, tier mid): excess 7 counts, 0.36 sigma (offset scatter), f95 0.543, aperture 30-180 arcsec, coverage 0.83
- ACT-CL J0330.9-5228 (program 1061, tier mid): excess 80 counts, 0.87 sigma (offset scatter), f95 0.268, aperture 60-360 arcsec, coverage 0.51
- NAME RRB2014 RM J035250.8-492809.2 (program 1062, tier mid): excess -15 counts, -0.56 sigma (offset scatter), f95 0.372, aperture 30-180 arcsec, coverage 0.62 [COVERAGE-INVALID real centre: limit not valid, reported for provenance only]
- [SPD2011] 11001 (program 1084, tier mid): excess 28 counts, 1.45 sigma (offset scatter), f95 0.506, aperture 30-180 arcsec, coverage 0.59
- NSC J173609+723758 (program 1084, tier mid): excess 26 counts, 1.85 sigma (offset scatter), f95 0.707, aperture 30-180 arcsec, coverage 0.65
- NSC J174442+734146 (program 1084, tier mid): excess 17 counts, 0.52 sigma (offset scatter), f95 0.943, aperture 30-180 arcsec, coverage 0.61
- [KLI2012] 1340 (program 1049, tier red): excess 0 counts, 0.10 sigma (offset scatter), f95 0.385, aperture 30-180 arcsec, coverage 0.82
- [KLI2012] 490 (program 1049, tier red): excess -18 counts, -1.83 sigma (offset scatter), f95 0.914, aperture 30-180 arcsec, coverage 0.85
- [KLI2012] 9 (program 1049, tier red): excess -6 counts, -1.32 sigma (offset scatter), f95 0.335, aperture 30-180 arcsec, coverage 0.84
- XMMXCS J100012.3+021246.7 (program 1049, tier red): excess -3 counts, -0.25 sigma (offset scatter), f95 0.769, aperture 30-180 arcsec, coverage 0.84
- AK3 J095940.32+023112 (program 1049, tier red): excess -0 counts, -0.06 sigma (offset scatter), f95 0.429, aperture 30-180 arcsec, coverage 0.79
- [KLI2012] 935 (program 1049, tier red): excess 7 counts, 0.98 sigma (offset scatter), f95 0.803, aperture 30-180 arcsec, coverage 0.84
- [KLI2012] 681 (program 1049, tier red): excess -13 counts, -0.85 sigma (offset scatter), f95 1.7, aperture 30-180 arcsec, coverage 0.83
- [KLI2012] 123 (program 1049, tier red): excess 24 counts, 2.25 sigma (offset scatter), f95 0.848, aperture 30-180 arcsec, coverage 0.87
- HIROCS J100103.2+024546 (program 1049, tier red): excess -2 counts, -0.94 sigma (offset scatter), f95 0.156, aperture 30-180 arcsec, coverage 0.83
- [FGH2007] 84 (program 1049, tier red): excess 2 counts, 0.10 sigma (offset scatter), f95 0.896, aperture 30-180 arcsec, coverage 0.84
- [KLI2012] 631 (program 1049, tier red): excess -1 counts, -0.16 sigma (offset scatter), f95 0.284, aperture 30-180 arcsec, coverage 0.66 [COVERAGE-INVALID real centre: limit not valid, reported for provenance only]
- [KLI2012] 1216 (program 1049, tier red): excess -9 counts, -0.77 sigma (offset scatter), f95 0.938, aperture 30-180 arcsec, coverage 0.86
- [KLI2012] 112 (program 1049, tier red): excess -1 counts, -0.11 sigma (offset scatter), f95 0.562, aperture 30-180 arcsec, coverage 0.84
- [KLI2012] 176 (program 1049, tier red): excess 2 counts, 0.37 sigma (offset scatter), f95 0.439, aperture 30-180 arcsec, coverage 0.83
- ACT-CL J0330.9-5228 (program 1061, tier red): excess -6 counts, -0.29 sigma (offset scatter), f95 0.306, aperture 60-360 arcsec, coverage 0.51
- NAME RRB2014 RM J035250.8-492809.2 (program 1062, tier red): excess -2 counts, -0.95 sigma (offset scatter), f95 0.207, aperture 30-180 arcsec, coverage 0.62 [COVERAGE-INVALID real centre: limit not valid, reported for provenance only]
- [SPD2011] 11001 (program 1084, tier red): excess -7 counts, -0.74 sigma (offset scatter), f95 0.35, aperture 30-180 arcsec, coverage 0.59
- NSC J173609+723758 (program 1084, tier red): excess 8 counts, 0.82 sigma (offset scatter), f95 0.679, aperture 30-180 arcsec, coverage 0.65
- NSC J174442+734146 (program 1084, tier red): excess 6 counts, 0.45 sigma (offset scatter), f95 0.881, aperture 30-180 arcsec, coverage 0.61

Cautions stated plainly. (i) The offset scatter is large in the dense COSMOS
field (offsets can land on neighbouring structure), so several 95% limits
exceed 1 and are uninformative as fractions; the Poisson significances, which
ignore that clustering, are far larger in both directions and are NOT used
for any pass. (ii) The largest all-tier excess, [KLI2012] 123 at 2.5 sigma
(offset scatter) with five inner bins above 2 sigma and 3 of 4 quadrants
positive, fails criterion 1 (3 sigma); its density excess is broad (roughly
flat to 140 arcsec, still positive in counts to 290 arcsec), and the offset
excesses for this cluster range from -426 to +364 counts, so neighbouring
large-scale structure cannot be excluded and it is not claimed. In the tables bundle,
rows marked COVERAGE-INVALID have a real centre failing the frozen coverage
cuts (annulus or aperture coverage <0.5, or fewer than 4 valid offsets) and
their limits are provenance only.

The aperture-excess and radial-profile figures and the tables bundle give,
per cluster/tier/bin: counts, usable areas, coverage fractions, annulus
densities, offset excess lists, quadrant excesses and nearest-extended-source
distances. Clusters failing coverage or offset validity are recorded as such
in the tables (real_valid, n_valid_off) and cannot pass.

## Injections and sensitivity floor

Exponential catalogue clumps (scale 60 arcsec; Abell 150) of 20, 50 and 150
sources, magnitudes/colours resampled from each program's real primary
sample, were injected at valid offset centres and passed through the identical
usable-area/aperture counting: tier all, N=20: median recovery 0.70; tier all, N=50: median recovery 0.72; tier all, N=150: median recovery 0.74; tier blue, N=20: median recovery 0.50; tier blue, N=50: median recovery 0.52; tier blue, N=150: median recovery 0.53; tier mid, N=20: median recovery 0.15; tier mid, N=50: median recovery 0.14; tier mid, N=150: median recovery 0.15; tier red, N=20: median recovery 0.05; tier red, N=50: median recovery 0.06; tier red, N=150: median recovery 0.05. Recovery here measures the fraction
of an injected clump landing in usable (covered, unmasked) aperture area
(per-tier values are denominated by the total injected, so they also reflect
each tier's share of the resampled colours; the all-tier recovery, about
0.70-0.74 median, is the acceptance); it
does not test catalogue completeness or point-cut losses for real faint stars,
which make the true sensitivity to a physical intragroup stellar population
worse by the unknown faint-end point-cut completeness (stated sensitivity
limit). The offset scatter is the effective error floor. Limits are scoped to
the primary aperture and usable area only; no total-cluster stellar fraction
is inferred (cluster redshifts are not measured here, except Abell 3128
z=0.060 from the literature via wave 1).

## Known-object, index and latent checks

Cluster identities/centres are the published wave-1 SIMBAD matches (repeats,
not new objects). The Skydex index (commit 718a119b, 2026-12-13) was queried
at all 19 centres within 60 arcsec (match.py --csv): matches are the prior
BCG-envelope, arc, ICL, jellyfish and cluster-limits entries at the same
known clusters; no prior resolved intragroup-star entry exists at these
centres. Measurements rest on multi-visit L3 coadd catalogues, not a single
exposure; the predecessor-exposure latent test is not applicable.

## What was not checked

- Pixel-level verification and pixel injections (catalogue-level only; no
  individual source is claimed).
- Point-cut completeness for real faint stars (m158>24); only the bright-star
  morphology calibration was measured. The point cuts use F158 morphology
  only (no short-filter morphology cut).
- Faint/small galaxy outskirts beyond the clamp(4*semimajor,1.5,12) arcsec
  masks (leakage bounded empirically by annulus/offset controls only).
- Diffraction spikes and bright-star halos (no spike model; m158>=20 cut).
- Redshifts/physical radii for the matched clusters (angular measurement;
  the 1084 clusters' centres are wave-1 peaks within ~160 arcsec of their
  SIMBAD names — see ICL rules).
- NED/redMaPPer/SPT/ACT re-queries (known centres by construction).

## Reproduce

`run_all.sh` in the attached code bundle lists the commands in order:
calibration, sample build (morphology join, point cuts, galaxy masking),
counts vs annulus/offset controls per colour tier with radial profiles,
catalogue-clump injections, figures/tables, and this entry. Inputs are the
cached public catalogues named in RULES.md (read-only reuse); nothing is
downloaded by these scripts.
