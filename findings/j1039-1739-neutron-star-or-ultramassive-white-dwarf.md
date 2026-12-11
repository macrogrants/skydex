---
id: j1039-1739-neutron-star-or-ultramassive-white-dwarf
name: 'J1039+1739: a white dwarf''s dark partner may be a neutron star, 8x closer than any known pulsar like it'
short_description: White dwarf 500 light-years away circles a dark 1.3-1.6 solar-mass partner, a neutron star or heavy white dwarf
subtitle: 0.39 M☉ helium white dwarf + dark 1.44 M☉ companion · 719-d orbit · 152 pc · first reported by W. Myung · orbit tested outside Gaia DR4
claim: 'Independent analysis of the Gaia DR4 orbit first reported by W. Myung: the 0.39 solar-mass helium-core white dwarf SDSS J103912.92+173913.4, 152 pc away, orbits a dark 1.44 (+0.18/-0.15) solar-mass companion every 719 d; Gaia DR2/DR3 offsets (ln likelihood ratio 20.4) and ground astrometry (no orbit disfavoured at 2.9 sigma) support the orbit outside DR4; the companion is a neutron star (P = 0.28 with a pulsar-birth-rate prior, 0.75-0.88 with a census prior) or an ultramassive white dwarf, and if a neutron star it is about eight times closer than any known radio pulsar orbiting a white dwarf for more than a year.'
claim_type: independent test of a published candidate
kind: neutron-star-candidate
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
coords:
  ra_deg: 159.80404
  dec_deg: 17.65377
  epoch_mjd: 57936.375
identifiers:
- SDSS J103912.92+173913.4
- Gaia DR4 3985781052856829440
- WDJ103912.88+173913.08
- J1039+1739
- doi:10.5281/zenodo.25104180
images:
  figure: findings/assets/j1039-1739-neutron-star-or-ultramassive-white-dwarf/figure.webp
  figure_caption: 'The companion of J1039 is heavier than most white dwarfs can be, but not securely above the maximum white-dwarf mass: medians, 68% and 95% intervals of the dark companion''s mass for our refit of the 75 Gaia DR4 transits (with and without the scan-angle harmonic prior, and circular), the DR4 catalogue orbit, and an orbit 15% smaller as the DR3 excess noise suggests. Dashed line: 1.38 solar masses; shading: measured neutron-star masses.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: companion mass
  value: 1.44 +0.18/-0.15 M☉
  dim: P(M2 > 1.38 M☉) = 0.64 (0.43-0.80 over model choices); catalogue orbit 1.63
- label: white dwarf
  value: 0.39 ± 0.04 M☉ helium core
  dim: from the parallax radius, 0.0174 ± 0.0011 R☉
- label: orbit
  value: P = 719 d
  dim: Gaia DR4, 75 transits refitted
- label: distance
  value: 152 pc (500 ly)
  dim: orbital parallax
- label: orbit tested outside DR4
  value: ln LR = 20.4 (DR2/DR3) · 2.9σ (ground)
  dim: Pan-STARRS1, DECam and ZTF amplitude 0.92 ± 0.32 of Gaia's
- label: P(neutron star)
  value: 0.28 to 0.88, set by the prior
  dim: neutron star favoured by a factor of 6 over an ultramassive white dwarf after the radio non-detection
- label: decisive test
  value: white-dwarf RV semi-amplitude 24 ± 2 km/s
  dim: 2027-28, 8-10 m telescope (G = 19.1); deep X-ray image
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch astrometry and orbit tables, Gaia DR2/DR3 astrometry (ESA archive); SDSS and SDSS-V spectra; Pan-STARRS1, DECam and ZTF positions; archival pulsar surveys, LoTSS-DR3, eROSITA, Fermi and ATNF. Full method and numbers: doi:10.5281/zenodo.25104180.'
credit:
  observed_by: ESA Gaia (DPAC); SDSS; SDSS-V; Pan-STARRS1; DECam (NOIRLab); ZTF; LOFAR (LoTSS-DR3); eROSITA; Fermi
  measured_by: Varun Mathur (analysis with Claude via Claude Code and the Hyperspace agent platform)
  found_by: 'Orbit catalogued by Gaia DPAC in DR4. First reported, with a neutron-star interpretation, by W. Myung (Zenodo 24770894 and 24807017, 2026 December 3-4). Also analysed or listed by Srivastava (2026), Stahl (2026), Pinho (2026), Rehwaldt (2026) and Russell (2026) on Zenodo; flagged as a possible binary from its DR3 astrometry by Crumpler et al. (2025). Tests outside DR4, scan-angle analysis, pulsar-survey limits and the neutron-star probability by Varun Mathur.'
data:
  survey: Gaia DR4 + archival astrometry, spectra and radio/X-ray archives
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - Myung 2026a, Zenodo record 24770894; Myung 2026b, Zenodo record 24807017 (first report, 2026 December 3-4)
  - Srivastava 2026 (Zenodo 24886963), Stahl 2026 (Zenodo 24883529), Pinho 2026 (Zenodo 24955314), Rehwaldt 2026 (Zenodo 24958648), Russell 2026 (Zenodo 25017612 and 25017614)
  - Gentile Fusillo et al. 2019, 2021 (white-dwarf catalogues, WDJ103912.88+173913.08); Crumpler et al. 2025
  - Juenemann 2026, Zenodo doi:10.5281/zenodo.24809958 (2026-12-04; lists this star as a literature benchmark, crediting Myung)
  - NED and SIMBAD (catalogued as the white dwarf SDSS J103912.91+173913.3, the same star)
  - Gaia DR4 compact-object papers (Gaia Collaboration 2026, arXiv:2612.04279; Zhao et al. 2026, arXiv:2612.09075), which do not list it
  - Skydex findings (no entry for this system; checked by Gaia source id, name and position)
  result: 'W. Myung reported this Gaia DR4 orbit first and proposed a neutron-star companion; several other public analyses and listings followed within a week (Srivastava, Stahl, Pinho, Rehwaldt, Russell; Juenemann listed it as a benchmark, crediting Myung). This entry is an independent analysis: none of those analyses tested the orbit with non-Gaia astrometry, predicted the earlier-release offsets, showed how scan-angle harmonics change its amplitude, computed the pulsar-survey sensitivity at the position, or combined the evidence into a probability.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25104180 (2026-12-11).
---

## Evidence
- The orbit is real outside DR4: the Gaia DR2 and DR3 proper motions and parallaxes carry the offsets the orbit predicts (ln likelihood ratio 20.4), and Pan-STARRS1, DECam and ZTF positions disfavour no orbit at 2.9 sigma (amplitude 0.92 ± 0.32 of Gaia's).
- Our refit of the 75 DR4 transits agrees with the catalogue orbit and with the earlier public refits.
- Archival pulsar surveys and a LoTSS-DR3 forced limit would have found an active pulsar beamed towards us with probability 0.91-0.99.

## Measured
- Parallax radius 0.0174 ± 0.0011 solar radii, implying a 0.39 ± 0.04 solar-mass helium-core white dwarf.
- M2 = 1.44 (+0.18/-0.15) solar masses (catalogue orbit: 1.63); P(M2 > 1.38) = 0.64 (0.43-0.80 over model choices).

## Inferred
- Mass, darkness, cooling age and kinematics favour a neutron star over an ultramassive white dwarf by a factor of about 10, or 6 after the radio non-detection, so the answer is set by the prior: P(NS) = 0.28 (68%: 0.06-0.46) with a prior from pulsar birth rates and 0.75-0.88 with a prior from our census.
- If it is a neutron star, it is about eight times closer than any known radio pulsar orbiting a white dwarf for more than a year.

## Confidence
Candidate. Half the scan-angle range is unsampled, so scan-angle harmonics can absorb the orbit amplitude, and the DR3 excess noise prefers an orbit 15% smaller, which would bring the companion below the maximum white-dwarf mass. The neutron-star probability is prior-dominated. AI agreement is not independent confirmation.

## Left out
All 75 DR4 transits are used; the ground-based astrometry and the pulsar-survey limits are listed in full in the paper.

## Open questions
- White-dwarf radial velocities in 2027-28 (semi-amplitude 24 ± 2 km/s; 8-10 m telescope, G = 19.1) measure the orbit size without Gaia.
- A deep X-ray image or a low-dispersion-measure pulsar search could detect a neutron star directly; Gaia DR5.

## Skydex entries tested
None: this system has no Skydex entry (checked by Gaia source id, name and position).

## Reproduce
Full method and numbers in the Zenodo paper: https://doi.org/10.5281/zenodo.25104180.

## Corrections
