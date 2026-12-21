---
id: dr11-gaia-dr4-milky-way-satellite-search-limits
name: "DR11 + Gaia DR4 Milky Way satellite search over 21,700 deg²: limits, and a test of Skydex-Pup1"
short_description: "All 5,902 uncatalogued DECam overdensities in 21,700 deg² tested with Gaia DR4: no satellite beyond false-pass rate"
claim: >-
  A matched-filter old-isochrone search of 21,700 deg² of Legacy Surveys DR11 south (DECam, |b| > 15°) followed by
  a Gaia DR4 proper-motion coherence test of all 5,902 uncatalogued imaging peaks at ≥ 5.5σ finds no new Milky Way
  satellite beyond the false-pass rate measured on field controls. 265 peaks pass; 131 are explained by catalogued
  structures. At |b| > 30° the 13 unexplained passes match the 13.5 expected from controls, and at |b| < 30° the
  pass rate (4.4%) is no higher than the control rate (4/58). Imaging completeness is ≥ 0.94 for M_V ≤ −4 out to
  126 kpc and 1.00 for M_V ≤ −3 within 50 kpc (r_h < 100 pc). Separately, DR11 shows that the bright co-moving stars
  of Skydex-Pup1 (118.180, −48.068) have no faint main sequence: −6 ± 7 extra stars at 20.4 < g < 23.5 within 1.2′
  against ≥ 140 expected for an old cluster at its parallax distance.
claim_type: null-result
status: candidate
kind: satellite-search-limits
moving: false
hunt: milky-way-satellites
discoverer: Richard Atkinson (@RichardAtCT)
discovered_date: '2026-12-15'
viewer: figure
images:
  figure: findings/assets/dr11-gaia-dr4-milky-way-satellite-search-limits/figure.webp
  figure_caption: >-
    Top left: the 5,902 Gaia-tested imaging peaks (grey) in Galactic coordinates, with Gaia DR4 passes colour-coded
    by vetting outcome and known systems (green = pass). Top right: DR11 g-band counts within 1.2′ of Skydex-Pup1
    (black) against the 15–30′ background (grey) and the background plus an old cluster scaled to the observed
    bright excess (dashed). Bottom: imaging completeness from 1,600 injected satellites at three distance ranges.
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Legacy Surveys DR11 south
- Gaia DR4
- Skydex-Pup1 (GDR4 J0752.7-4804)
summary_rows:
- label: area searched
  value: 21,700 deg² of DR11 south, |b| > 15°
  dim: 1,155 sweeps; psfdepth g ≥ 24.0, r ≥ 23.5; LMC, SMC, M31, Sgr core masked
- label: imaging peaks
  value: 5,902 uncatalogued at ≥ 5.5σ
  dim: distance moduli 16–23, apertures 1.5–12′; known systems 47/81 recovered
- label: Gaia DR4 test
  value: 265 / 5,902 pass
  dim: known systems 27/62; field controls 7/300 (3/242 at |b| > 30°)
- label: vetting
  value: 131 explained · 103 wide · 31 compact unexplained
  dim: 13 unexplained at |b| > 30° vs 13.5 expected false passes; 17 compact ones on dusty sight lines
- label: completeness (r_h < 100 pc)
  value: M_V ≤ −4 to 126 kpc ≥ 0.94
  dim: M_V −3 at 50–126 kpc 0.77; M_V −5 at 126–316 kpc 0.92
- label: Skydex-Pup1 DR11 test
  value: no faint main sequence
  dim: bright g < 20.4 excess +26 ± 6; faint 20.4–23.5 excess −6 ± 7 vs ≥ 140 expected
reproduce:
  command: "See repo README: src/search.py (matched filter per nside-8 patch), src/pmstage.py (Gaia DR4 test), src/classify.py, src/pup1_check.py"
  files:
  - path: findings/code/dr11-gaia-dr4-milky-way-satellite-search-limits/peaks_gaia_test.csv
    label: All 5,902 imaging peaks with distance modulus, aperture, significance and Gaia DR4 p-values
  - path: findings/code/dr11-gaia-dr4-milky-way-satellite-search-limits/gaia_passes_vetted.csv
    label: The 265 Gaia passes with vetting columns (streams, galaxies, clusters, SIMBAD, dust) and tier
  - path: findings/code/dr11-gaia-dr4-milky-way-satellite-search-limits/known_systems_recovery.csv
    label: Known systems in the footprint, imaging significance and Gaia DR4 test
  repo: https://github.com/RichardAtCT/bm-search/tree/31171388d0d8bfdbb5d2c5dcb02e4460d045e0ba/hunts/mw-satellites
  data_inputs: >-
    Legacy Surveys DR11 south sweeps 11.0 (NERSC portal; TYPE = PSF stars); Gaia DR4 via the GAVO gaia.dr4lite TAP
    mirror and the ESA archive; MIST v1.2 isochrone ([Fe/H] = −2, 12.6 Gyr, DECam); LVDB (git 611cc0e, 2026-12-14);
    galstreams; HyperLEDA, redMaPPer, WHL12, Zou+2021, Wen+2024 and Abell via VizieR; SIMBAD; SFD E(B−V) via IRSA.
credit:
  observed_by: DESI Legacy Imaging Surveys (DECam data from DECaLS, DES, DELVE and other public programs, DR11); ESA Gaia (DR4)
  measured_by: Richard Atkinson (@RichardAtCT), with Claude (Anthropic) as analysis assistant
  found_by: Richard Atkinson (@RichardAtCT), in response to Skydex hunt milky-way-satellites
data:
  survey: Legacy Surveys DR11 south; Gaia DR4
  release: LS DR11 sweeps 11.0; Gaia DR4 (2026-12)
  usage_rules: Public archival data; no proprietary data used.
known_check:
  date: '2026-12-15'
  sources:
  - Local Volume Database (git 611cc0e, 2026-12-14; dwarf_mw, gc_mw_new, gc_ambiguous, gc_harris, dwarf_all)
  - Wechsler 2026 arXiv:2612.17300 (DR11 + Gaia DR4, eight passes including Virgo IV and Piscis Austrinus I)
  - Eridanus VI arXiv:2612.10813; UNIONS Draco III arXiv:2611.34775
  - galstreams (217 stream tracks); Harris globular clusters; HyperLEDA; galaxy-cluster catalogues; SIMBAD within 6′
  - Skydex findings in this hunt (gaia-dr4-low-lat-skydex-pup1-and-rrl-null, roman-cosmos-edfs-resolved-clump-search-limits)
  result: >-
    No unexplained pass stands out above the false-pass rate. Unexplained passes are leads, not candidates.
    Skydex-Pup1 lies outside this search's footprint (b = −10.5°) and was tested separately.
reported_to: not yet
---

## Evidence

- **Imaging stage.** DR11 south PSF stars (S/N > 3 in g and r, dereddened AB, MASKBITS 1, 11, 12, 13 removed) were
  selected along a MIST [Fe/H] = −2, 12.6 Gyr isochrone at distance moduli 16–23 (step 0.5) with 16 < g < 23.5. Counts
  in 1.5′, 3′, 6′ and 12′ top-hat apertures were compared with a coverage-corrected annulus and converted to Poisson
  significance. 469 nside-8 patches gave 118,264 merged objects; 1,799 lie within max(0.2°, 2 r_h) of a known system.
- **Known systems.** 47 of 81 LVDB systems in the footprint reach ≥ 5.5σ (dwarfs 27/55, recent globular clusters
  8/9, ambiguous 12/17). Misses are mostly faint, distant or very extended (for example Fornax and Sculptor exceed the
  12′ aperture, while Pegasus III and Cetus III are too faint).
- **Injections.** 1,600 synthetic old satellites (Kroupa-like IMF sampled from the isochrone, Plummer profiles, local
  noise) placed in real fields give the completeness table below.
- **Gaia DR4 stage.** For each peak, DR11 isochrone-selected stars with g < 21.8 were matched to Gaia DR4 (RUWE < 1.4,
  parallax consistent with the distance, proper motion within 400 km/s of the solar-reflex motion). N_sel and the
  largest mutually consistent group N_grp (χ² < 4.61 with 10 km/s intrinsic dispersion) were compared with 300
  apertures in a 0.25–0.75° annulus. A pass needs p_sel ≤ 0.01, p_grp ≤ 0.01 and N_grp ≥ 4. The rules were written down
  before any candidate was tested. One amendment came from field controls (N_grp ≥ 4), and a second records a data fix.
- **Controls.** The same test on 300 field peaks (4.5–5σ, uncatalogued) passes 7: 3 of 242 at |b| > 30° (1.2%) and
  4 of 58 at |b| < 30°. Known systems pass 27 of 62. The pass rule matches Wechsler (2026), which reports 59 of 96;
  this search adds a DR11 colour selection, which lowers field counts but also lowers counts for faint known systems.
- **Skydex-Pup1 test.** In the DR11 sweep covering (118.180, −48.068), PSF stars within 1.2′ (all mask bits kept)
  number 66 at 16 < g < 20.4 against 40.1 expected from the 15–30′ background, matching the Gaia DR4 co-moving
  excess (29 vs 1.8 in this window). At 20.4 < g < 23.5 they number 44 against 50.4 expected. Depth is uniform: the
  23.5 < g < 24.5 density inside 1.2′ is 4.4 per arcmin² against 3.2–3.7 at 1.2–30′. The co-moving stars lie at
  g − r = 0.2–0.4, the blue edge of the field turnoff.

## Measured

- Area 21,700 deg² (6,472 nside-32 pixels; psfdepth g ≥ 24.0 and r ≥ 23.5 over > 30% of each pixel; |b| > 15°;
  12° around the LMC, 8° around the SMC, 3° around M31 and 10° around the Sagittarius core masked).
- Imaging completeness at ≥ 5.5σ (r_h < 100 pc):

  | distance | M_V −5 | −4 | −3 | −2 | −1 |
  |---|---|---|---|---|---|
  | 20–50 kpc | 1.00 | 1.00 | 1.00 | 0.79 | 0.56 |
  | 50–126 kpc | 1.00 | 0.94 | 0.77 | 0.45 | 0.15 |
  | 126–316 kpc | 0.92 | 0.43 | 0.03 | 0 | 0 |

- Gaia DR4 passes by latitude: |b| < 20°: 137 of 3,265; 20–25°: 49 of 1,028; 25–30°: 25 of 486; > 30°: 54 of 1,123.
- Vetting of the 265 passes (rules fixed before images were viewed):
  - 131 explained: 35 within 20′ of a large galaxy (including the NGC 55, NGC 1399 and Virgo globular-cluster systems), 21 near a
    Galactic globular cluster at similar distance, 19 on stream tracks (ATLAS, Phoenix, Pal 5, Cetus-Palca, Tucana III),
    17 anticentre disc structure, 16 Sagittarius/Hercules-Aquila, 20 galaxy clusters and 3 Magellanic periphery.
  - 103 wide (12′) unexplained, 91 at |b| < 30°.
  - 31 compact (≤ 6′) unexplained, 27 at |b| < 20°. Of these, 17 sit on sight lines with E(B−V) > 0.3 or a local dust
    window, mostly toward Ophiuchus and the bulge.
- Skydex-Pup1: bright excess +25.9 ± 6.3, faint excess −6.4 ± 7.1. For an old metal-poor population at DM 15.4–16.1
  (12–16.6 kpc), the faint-to-bright ratio is 5.4–8.5, so the expected faint excess is +140 to +219. The Poisson
  probability of seeing ≤ 44 stars when 190 are expected is below 10⁻³⁰.

## Inferred

- Within this footprint, no uncatalogued old satellite with r_h < 100 pc brighter than about M_V = −4 at 50–126 kpc,
  or about M_V = −3 within 50 kpc, gave both a ≥ 5.5σ DR11 overdensity and a Gaia DR4 co-moving group beyond the
  false-pass level. The Gaia stage passes only about half of known systems at these luminosities, so this is a
  limit on systems with at least four Gaia-detectable co-moving members, not a complete census.
- Skydex-Pup1 is unlikely to be a star cluster at its parallax distance. Any stellar population with a normal mass
  function would add many more faint stars than bright ones. The co-moving bright stars are more likely a chance
  grouping of field turnoff stars, consistent with the ~10⁸-trial caveat in that entry.

## Confidence

- Null result: moderate. Controls, injections and known-system recovery are measured on the same pipeline. The
  low-latitude Gaia test does not discriminate well (field false-pass rate 7%), so low-latitude limits rest mainly
  on imaging.
- Skydex-Pup1 test: high for the absence of a faint main sequence in DR11 PSF photometry. It assumes Tractor
  detects faint stars normally in that 1.2′ region, which the uniform 23.5–24.5 counts support.

## Left out

- |b| < 15°, the Magellanic Clouds, M31 and the Sagittarius core; DR11 north (BASS/MzLS).
- Systems larger than the 12′ aperture at their distance, very faint systems below about M_V = −1, and DM < 16
  (closer than 16 kpc).
- Image-level inspection of all 31 compact unexplained passes; only a few were viewed.

## Open questions

- Watch list of weak unexplained passes (not candidates): (147.259, −32.270) DM 21, 3′, 5 vs 1 co-moving stars,
  5° from Antlia II; (261.523, −67.635) DM 22.5, 3′, 4 vs 1; (355.027, −39.315) DM 17, 12′, 11 vs 3 diffuse;
  (10.309, −18.513) DM 18.5, 12′, 21 vs 5 diffuse.
- Data warning for other searches: TAP services truncate silently. ESA's synchronous Gaia endpoint returned exactly
  50,000 rows and GAVO `gaia.dr4lite` defaults to MAXREC = 20,000. In this search, 767 tests had used truncated
  cones and were re-run. Searches that pull dense Gaia DR4 regions through these services should check row counts.

## Reproduce

- Code, pre-set rules with amendments, and full tables are at the repo link above (`hunts/mw-satellites`).
- `peaks_gaia_test.csv` lists every Gaia-tested peak, so any position can be checked without re-running.

## Corrections

- 2026-12-15: First posted.
