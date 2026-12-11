---
id: m62-vla1-partner-star-first-velocities
name: "First Velocities of M62's Black-Hole Candidate: Its Partner Star Probably Moves"
short_description: The partner star of M62's black-hole candidate probably moves; no orbit is pinned down yet
subtitle: M62-VLA1 · proposed optical counterpart HSC 62953965 · 23 public VLT/MUSE exposures over 4.3 yr · robust rms 30.1 km/s
claim: 'The first published radial velocities of the proposed optical counterpart of M62-VLA1, the radio- and X-ray-selected black-hole candidate in the globular cluster M62 (Chomiuk et al. 2013), show that the star probably moves: in 4.3 yr of public VLT/MUSE data (23 exposures, 16 nights) its velocity has a robust rms of 30.1 km/s, more than any of 406 similar stars and any of 30 constant stars injected at similarly crowded positions; no orbit follows, so the black hole remains unproven.'
claim_type: independent test of a published candidate
kind: black-hole-candidate-counterpart-velocities
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
coords:
  ra_deg: 255.3050708
  dec_deg: -30.1140556
  epoch_mjd: 57388.0
identifiers:
- M62-VLA1
- HSC 62953965
- NGC 6266
- doi:10.5281/zenodo.25104169
images:
  figure: findings/assets/m62-vla1-partner-star-first-velocities/figure.webp
  figure_caption: '(a) Ca-triplet velocities of the partner star of M62-VLA1 (filled) and of the three most scattered of 30 constant stars injected next to bright giants (open). (b) Velocity scatter at S/N ≥ 40 against crowding: 406 similar stars, those with a much brighter neighbour, the injected stars and the partner star.'
  fov_arcsec: 20
  survey: auto
summary_rows:
- label: velocity scatter
  value: robust rms 30.1 km/s
  dim: 34.5 km/s at S/N ≥ 40; 23 exposures, 16 nights, 2015-2019
- label: comparison stars
  value: none of 406 similar stars scatters as much
  dim: none of 60 beside a ≥ 25× brighter giant (max 19.0 km/s)
- label: injection test
  value: 30 constant stars beside 21 giants
  dim: median 7.8, max 25.9 vs the star's 26.8 km/s in the same run; one comes close
- label: programme step
  value: 42 km/s between observing programmes
  dim: reproduced by no injected star
- label: orbit
  value: not detected (Bayes factor 1.2-1.4)
  dim: P(M2 > 3 M☉) = 0.13-0.26 vs prior 0.35
- label: amplitude limit
  value: K < 50-72 km/s at 1.5-4.5 d
  dim: a Roche-filling donor around a 5-10 M☉ black hole needs i < 7-18°
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Public ESO VLT/MUSE cubes of the M62 core (2015-2019, incl. programmes 095.D-0629, 0101.D-0403, 0103.D-0211); Hubble Source Catalog; Gaia; Chandra. The full velocity table, method and numbers: doi:10.5281/zenodo.25104169.'
credit:
  observed_by: ESO VLT/MUSE (public archive); HST; Chandra; ESA Gaia
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'M62-VLA1 was found as a radio/X-ray black-hole candidate by Chomiuk et al. (2013). Göttgens et al. (2019) flagged the proposed counterpart as velocity-variable in MUSE data; Britt et al. (2017) showed a preliminary HST/STIS and MUSE velocity curve (values unpublished); Oh et al. (2020) found its X-rays steady from 2002 to 2014. First published velocities and the crowding injection test by Varun Mathur.'
data:
  survey: ESO VLT/MUSE public archive
  release: ESO archive phase-3 cubes (2015-2019)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - Chomiuk et al. 2013, ApJ 777, 69 (discovery of M62-VLA1)
  - Göttgens et al. 2019, A&A 631, A118 (MUSE emission-line catalogue and RV-variability flag)
  - Britt et al. 2017, AAS abstract (preliminary HST/STIS and MUSE velocity curve, no values published)
  - Oh et al. 2020, MNRAS (multi-epoch Chandra)
  - 'OpenAlex search for M62-VLA1 (12 works): besides the papers above, reviews and radio surveys that cite the discovery (Mirabel 2017; Shen and Gu 2020; Shahbaz 2019; Shishkovsky et al. 2020 and Zhao et al. 2021, MAVERIC), not checked in full text'
  - Göttgens 2021, PhD thesis, Göttingen (doi:10.53846/goediss-8829; full text not retrievable, site protection; abstract covers M22 and M80, not M62-VLA1)
  - 'Skydex entries tested: none (no Skydex entry on M62, NGC 6266 or M62-VLA1, by name or within 5 arcmin)'
  result: 'The candidate is known (Chomiuk et al. 2013) and its counterpart was flagged as velocity-variable (Göttgens et al. 2019; Britt et al. 2017), but no velocities had been published. These are the first published radial velocities; they support the reported variability and do not establish an orbit.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25104169
---

## Evidence
- Method: Ca-triplet velocities of the proposed counterpart (HSC 62953965, 0.13 arcsec from the VLA position) measured in every public MUSE exposure of the M62 core with an empirical error model; the same pipeline reproduces 9,578 published NGC 3201 velocities to 3.0 km/s.
- Controls: 406 stars of similar brightness, 60 stars with a ≥ 25 times brighter neighbour at 1.0-1.6 arcsec, and 30 constant stars injected at screened, similarly crowded positions next to 21 giants.
- False-alarm rate: no injected star exceeds the counterpart, which bounds the rate at about 11% or less (95%); one comes within 4%, so crowding alone produces such scatter at roughly one position in thirty, an empirical false-alarm probability of a few per cent.

## Measured
- Robust velocity rms 30.1 km/s (34.5 km/s at S/N ≥ 40), although a giant 47 times brighter lies 1.43 arcsec away.
- At S/N ≥ 40: comparison stars at most 19.0 km/s (beside a bright giant); injected stars median 7.8, maximum 25.9 km/s, against the counterpart's 26.8 km/s in the same run. A 42 km/s step between observing programmes is reproduced by no injected star.

## Inferred
- The star probably moves, supporting the variability suggested by Göttgens et al. (2019) and Britt et al. (2017).
- No orbit follows: per night, a Keplerian orbit is not preferred over scatter (Bayes factor 1.2-1.4); the companion mass is unconstrained (P(M2 > 3 Msun) = 0.13-0.26; prior 0.35). K < 50-72 km/s at 1.5-4.5 d, so a Roche-lobe-filling donor around a 5-10 Msun black hole would need an inclination below 7-18 deg (≤ 5% of orientations; < 38 deg if half the light came from neighbours).

## Confidence
"Probably moves" is a judgment from the comparison and injection tests above, with a few-per-cent empirical false-alarm probability; injected stars are somewhat easier to measure than the real star. The black hole is not established. AI agreement is not independent confirmation.

## Left out
Of 26 cubes, one exposure failed quality control (blue and CaT velocities disagree), one was a catastrophic failure (more than 300 km/s from the median, a rule applied to every star), and the exposure at MJD 58254.30 shows a cube-level extraction fault; all are listed in the velocity table and excluded from the results, leaving 23 exposures.

## Open questions
- Spectra that resolve the star from its bright neighbour (HST/STIS or MUSE narrow-field mode), nightly for 2-3 weeks plus monthly over one season, would find or exclude an orbit.
- Publication of the HST/STIS velocities behind Britt et al. (2017) might settle the period.

## Skydex entries tested
None. No Skydex entry covers M62, NGC 6266 or M62-VLA1 (searched by name and within 5 arcmin, Dec 11 2026).

## Reproduce
The full velocity table, method and numbers are in the Zenodo paper: https://doi.org/10.5281/zenodo.25104169.

## Corrections
