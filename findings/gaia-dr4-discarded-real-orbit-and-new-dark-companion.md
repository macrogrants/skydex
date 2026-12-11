---
id: gaia-dr4-discarded-real-orbit-and-new-dark-companion
name: Why Gaia threw away a real orbit, and the new 1.3-solar-mass dark companion in its raw data
short_description: Gaia's filter dropped a real neutron-star-candidate orbit; its raw data show why and reveal a new 1.3-Sun dark companion
subtitle: J0553-1349's orbit trips DR4's scan-angle veto · new dark 1.28 solar-mass companion to the G dwarf G1583 · 4.95-d orbit · 305 pc
claim: 'Gaia DPAC reported (Arenou et al. 2026) that DR4''s scan-angle filter dropped the orbit of the neutron-star candidate J0553-1349, which ground RVs had confirmed (El-Badry et al. 2024); raw DR4 epochs alone recover the orbit (Delta BIC = 438; RVS K = 24.6 +- 0.9 km/s vs 24.1 predicted for a dark companion) and show that the orbit itself trips the veto (reconstructed statistic 5.67, 0.33 once the orbit is modelled; threshold 5). The same raw data give a new dark-companion candidate of 1.28 [1.22, 1.34] solar masses around the G dwarf Gaia DR4 1583774486095457664 (305 pc, P = 4.95 d): a massive white dwarf or a neutron star.'
claim_type: new discovery (dark-companion candidate) and explanation of a reported catalogue removal
kind: neutron-star-or-massive-white-dwarf-candidate
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
coords:
  ra_deg: 189.33260949701608
  dec_deg: 63.422919385745594
  epoch_mjd: 57388.0
identifiers:
- Gaia DR4 1583774486095457664
- G1583
- Gaia DR4 2995961897685517312 (J0553-1349)
- doi:10.5281/zenodo.25104160
images:
  figure: findings/assets/gaia-dr4-discarded-real-orbit-and-new-dark-companion/figure.webp
  figure_caption: '(a) Dark-companion masses of G1583 (new; 0.80 solar-mass host) and of J0553-1349 from DR4 astrometry alone: 68% (thick) and 95% (thin) intervals and 3-sigma floors; shading is above the largest white-dwarf mass. (b) J0553-1349: our reconstruction of the DR4 veto statistic SA_ASTRO_3PSI for the real transits, simulations of the fitted orbit plus noise, noise alone, and the real transits with the orbit modelled; DR4 rejects orbits under 1 yr above 5.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: G1583 companion mass
  value: 1.28 [1.22, 1.34] M☉
  dim: 0.80 M☉ host; 1.24-1.42 over host-mass and K choices; 3σ floor 1.11
- label: G1583 orbit
  value: P = 4.9513 d · photocentre 158 ± 7 µas · i = 79.6°
  dim: blind periodogram of the transits alone peaks at the SB1 period (Δχ² = 467; next alias 293)
- label: G1583 distance
  value: 305 pc (~1,000 ly)
  dim: Gaia DR4 1583774486095457664
- label: J0553-1349 from DR4 alone
  value: ΔBIC = 438 · K = 24.6 ± 0.9 km/s
  dim: 24.1 predicted for a dark companion; candidate of El-Badry et al. 2024
- label: why DR4 dropped it
  value: veto statistic 5.67 (threshold 5)
  dim: 5.21-5.94 dropping any one transit; 0.33 with the orbit modelled
- label: P(neutron star), G1583
  value: 0.023-0.83
  dim: prior-dominated; P(M2 > 1.38) = 0.01-0.75 over host-mass and K choices
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch astrometry and RVS epoch velocities (ESA Gaia archive via DataLink; byte-range mirror of the bulk tiles; Flatiron Institute HDF5 mirror); TESS, GALEX, LAMOST, Pan-STARRS1, ZTF, SDSS. Full method, tables and numbers: doi:10.5281/zenodo.25104160.'
credit:
  observed_by: ESA Gaia (DPAC); TESS; GALEX; LAMOST; Pan-STARRS1; ZTF; SDSS
  measured_by: Varun Mathur (analysis with Claude via Claude Code and the Hyperspace agent platform)
  found_by: 'J0553-1349: neutron-star candidate and ground-RV orbit by El-Badry et al. (2024); its removal from DR4 reported by Arenou et al. (2026, Gaia DPAC). G1583: only its DR4 SB1 row was public; the photocentre orbit, inclination, darkness test and mass are new here (Varun Mathur). G1684 was listed as an accelerating white dwarf by N. Andrews (Skydex, 2026-12-10); its first orbit is given here.'
data:
  survey: Gaia DR4 + archival photometry and spectra
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - Full text of 15 compact-object e-prints (every DR4 NS/BH candidate paper found to 2026-12-10), a compilation of 10,445 published candidate rows from 22 papers, the Jindal (2026) cross-list, attachments of at least 329 Zenodo records, SIMBAD and GitHub
  - El-Badry et al. 2024, arXiv:2405.00089 (J0553-1349); Arenou et al. 2026, arXiv:2612.04623 (DR4 filter); Gaia Collaboration 2026, arXiv:2612.04279
  - 'Skydex gaia-dr4-30-accelerating-wd-binaries-250pc (N. Andrews, 2026-12-10): lists G1684 (Gaia DR4 1684128763493271040) as an accelerating white dwarf without an orbit'
  - 'Skydex gaia-dr4-45715567475322496 (N. V. Sharma): dark 1.27 solar-mass compact-remnant candidate around an M4 dwarf'
  - Skydex existing findings (latest main checked)
  result: 'G1583 is new: only its DR4 SB1 row is public. J0553-1349, its ground-RV orbit and mass are El-Badry et al.''s, and Arenou et al. (2026) reported the DR4 removal; new here are the DR4-only confirmation and the demonstration that the orbit itself triggers the veto. Two Skydex entries are among the objects tested (see "Skydex entries tested").'
reported_to: Zenodo preprint doi:10.5281/zenodo.25104160 (2026-12-11).
---

## Evidence
- G1583: its DR4 transits alone single out the independent 4.9513-d SB1 period in a blind periodogram (Δχ² = 467 against 293 for the strongest alias), and the photocentre orbit is as large as a dark companion requires. The mirror files used agree with ESA DataLink downloads (same transits; columns equal to float32 printing).
- J0553-1349: 91 DR4 transits prefer an orbit over DPAC's scan-angle model by ΔBIC = 438; the RVS epochs give K = 24.6 ± 0.9 km/s against 24.1 predicted for a dark companion, and the DR4 elements predict El-Badry et al.'s ground RVs.
- Veto test with controls: our reconstruction of SA_ASTRO_3PSI gives 5.67 on the real transits (5.21-5.94 dropping any one transit, under either weighting), 5.64 (95%: 5.47-5.81) for 20,000 simulations of the fitted orbit plus noise, 1.2 (97.5th percentile 2.8) for noise alone, and 0.33 once the orbit is modelled. The reconstruction was calibrated on 22 sources with archived values (median ratio 0.95, rms scatter 41%).
- On these transits an orbit of this size trips the veto at 59% of phases at its own period but 7% over 20-365 d.

## Measured
- G1583 (Gaia DR4 1583774486095457664): photocentre orbit 158 ± 7 µas, i = 79.6°, P = 4.9513 d, distance 305 pc.
- M2 = 1.28 [1.22, 1.34] Msun for a 0.80 Msun photometric host; 1.24-1.42 and P(M2 > 1.38) = 0.01-0.75 over host-mass and K choices; 3-sigma floor 1.11 Msun.
- Of 33 dark-companion candidates vetted automatically, no 3-sigma mass floor from the Gaia orbit exceeds 1.38 Msun, except two undercut by their own data. The SB1 candidate 3798169910636154368 has M2 = 1.33 [1.23, 1.44] Msun (68%) with its isochrone host mass, not >= 1.50.
- Two white dwarfs get new orbits (P about 6 yr, and a preliminary 7-14 yr).

## Inferred
- G1583's companion is a massive white dwarf or a neutron star; P(NS) = 0.023-0.83, dominated by the prior. A white dwarf is allowed, so it is a candidate.
- J0553-1349's orbit was removed by DR4 because the orbit itself produces the scan-angle signal the filter looks for.

## Confidence
G1583's orbit and darkness are measured; its mass depends on the host mass, which no spectrum yet fixes, and the neutron-star vs white-dwarf call is prior-dominated. The veto reconstruction is approximate (calibrated on 22 sources). Agreement between AI systems used in the analysis is not independent confirmation.

## Skydex entries tested
- gaia-dr4-30-accelerating-wd-binaries-250pc (N. Andrews): consistent and extended. One listed white dwarf, Gaia DR4 1684128763493271040 (G1684), has a DR4 Keplerian orbit (P about 6.3 yr) with a white-dwarf companion (0.6-0.9 Msun if dark); a dark companion of 1.2 Msun or more is excluded.
- gaia-dr4-45715567475322496 (N. V. Sharma): not a neutron star by mass on present data: automated vetting gives a 3-sigma dark-companion mass floor of 0.89 Msun (profile likelihood), below the 1.38 Msun white-dwarf limit, consistent with the entry's own white-dwarf alternatives.

## Left out
Transits flagged as blended or multi-peaked or with fewer than three AGIS-used CCDs (for G1583 and J0553-1349, all removed transits had too few CCDs); one RVS epoch of G1583 removed as a 6-sigma outlier.

## Open questions
- One spectrum of G1583's host fixes its mass and with it the companion's.
- RVs of the white-dwarf hosts, or a pulsar detection, would prove a neutron star.

## Reproduce
Full method, tables and numbers in the Zenodo paper: https://doi.org/10.5281/zenodo.25104160. All inputs are public.

## Corrections
