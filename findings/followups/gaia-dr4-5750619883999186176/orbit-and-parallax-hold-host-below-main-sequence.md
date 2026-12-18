---
parent: gaia-dr4-5750619883999186176
id: orbit-and-parallax-hold-host-below-main-sequence
title: "Orbit and parallax confirmed from the epoch data alone; the host lies 0.85 mag below field dwarfs of its colour"
kind: follow-up
author: Tharindu Jayasinghe (@tjayasinghe)
date: 2026-12-17
summary: "Epoch astrometry and RVs, fitted separately, give the same orbit; ϖ = 3.156 ± 0.010 mas and K matches a dark companion (ratio 1.01 ± 0.05). M2 = 1.24–1.39 M☉, ≤ 6.5% of the light. But the host is fainter than all 389 field stars of its colour, so its mass is uncertain."
coords:
  ra_deg: 131.98480
  dec_deg: -8.95058
evidence:
  - label: Orbit from astrometry alone
    value: "84 along-scan transits, every parameter free: P 328.89 ± 0.13 d, e 0.356 ± 0.008, ϖ 3.156 ± 0.010 mas, a0 2.301 mas; χ² 72.2 for 71 dof (154312 with no orbit)"
  - label: Parallax
    value: "Holding ϖ at the DR3 value (2.249) or at GSP-Phot's 421 pc (2.376) costs Δχ² 6627 / 5018. Single-star fits in the DR2 and DR3 time windows give 1.96 / 2.07 mas, as the orbit model alone does (1.96 / 2.07)"
  - label: Orbit from RVs alone
    value: "41 DR4 epoch RVs, no astrometry: P 322.2 ± 3.4 d, e 0.29 ± 0.07, ω 116 ± 15°. With the astrometric shape: K 17.95 ± 0.96 km/s (DR4), 17.03 ± 1.85 (albireo re-measured)"
  - label: Dark-companion test
    value: "K needed if the photocentre is the host: 17.72 km/s at the bias-corrected ϖ 3.2245 → observed/needed 1.013 ± 0.054; 24.04 at 421 pc (−6.3σ). Companion ≤ 6.5% of the G-band light (2σ)"
  - label: Companion mass
    value: "a1³/P² = 0.448 M☉ with the corrected parallax (0.474 without). M2 = 1.235 / 1.258 / 1.385 M☉ for M1 = 0.815 / 0.85 / 1.05; 1.262 (1.151–1.379) from K and i alone"
  - label: Host luminosity
    value: "M_G 5.18 at (BP−RP)₀ 0.738. 389 well-measured field stars of that colour: median 4.32, faintest 5.02. Those with GSP-Phot [M/H] −0.5 to −0.25: median 4.56"
  - label: Flags
    value: "RV scan-angle signal is the orbit: 12.3 km/s without it, 1.4 km/s (Δχ² 1.2) in the residuals. IPD harmonic 0.32 is exceeded by 12% of field stars with RUWE < 1.4 and 91% with RUWE > 8"
images:
  figure: findings/followups/gaia-dr4-5750619883999186176/assets/orbit-and-parallax-hold-host-below-main-sequence/audit.webp
  figure_caption: "(a) The 41 DR4 epoch velocities against the phase of the orbit fitted to the epoch astrometry alone, with the amplitude fitted to them (red) and the amplitudes an unseen companion requires at the bias-corrected DR4 parallax (blue dotted) and at GSP-Phot's 421 pc (grey dashed). (b) Δχ² of the astrometry-only orbit fit with the parallax held fixed; dashed lines: the published DR2 and DR3 parallaxes and GSP-Phot's 421 pc. (c) Single-star (5-parameter) parallaxes in the DR2 and DR3 time windows and for all DR4 data: as published (black), fitted to the DR4 epoch data in that window (red), and fitted to the orbit model alone (blue crosses); dotted: the full orbit fit. (d) The host at the bias-corrected orbit parallax (filled star) and at 421 pc (open star) among field stars within 6° with ϖ > 2 mas, ϖ/σ > 50 and RUWE < 1.2. (e) Broadening fitted to rest-frame stacks of RVS spectra by albireo, the same way for the host (red line, 1σ band) and four field dwarfs of similar colour at G_RVS 11.0, against their DR4 vbroad. (f) The image-shape statistic against RUWE for field stars of G 12–13.5 within 3° (grey) and the host (star); dotted: the 0.1 cut used in DR3 practice."
plot:
  mode: scatter
  x_label: "Parallax held fixed (mas)"
  y_label: "√Δχ² of the astrometry-only orbit fit (≈ σ from the best parallax)"
  legend_pos: top-right
  series:
    - label: "84 DR4 along-scan transits, P, e, Tp and orbit refitted at each parallax"
      color: "#c0392b"
      style: line+points
      points:
        - [2.2490, 81.4]
        - [2.3765, 70.8]
        - [2.6000, 51.5]
        - [2.8000, 33.4]
        - [3.0000, 14.8]
        - [3.1000, 5.3]
        - [3.1560, 0.0]
        - [3.2000, 4.2]
        - [3.3420, 17.8]
reproduce:
  command: python3 -I findings/followups/gaia-dr4-5750619883999186176/code/orbit-and-parallax-hold-host-below-main-sequence/audit.py
  files:
    - path: findings/followups/gaia-dr4-5750619883999186176/code/orbit-and-parallax-hold-host-below-main-sequence/audit.py
      label: Offline audit (numpy, scipy; seconds) printing every quoted number; --figure draws the diagnostic plot
    - path: findings/followups/gaia-dr4-5750619883999186176/code/orbit-and-parallax-hold-host-below-main-sequence/rebuild.py
      label: Rebuilds every table from the Gaia archive, MAST and albireo (about 5 minutes)
    - path: findings/followups/gaia-dr4-5750619883999186176/code/orbit-and-parallax-hold-host-below-main-sequence/catalog.csv
      label: Catalogue values of the target (DR4 orbit, masses, flags, astrophysical parameters; DR3 and DR2 astrometry)
    - path: findings/followups/gaia-dr4-5750619883999186176/code/orbit-and-parallax-hold-host-below-main-sequence/transits.csv
      label: 84 per-transit along-scan positions parsed from DR4 epoch astrometry
    - path: findings/followups/gaia-dr4-5750619883999186176/code/orbit-and-parallax-hold-host-below-main-sequence/rv_epochs.csv
      label: 41 DR4 epoch velocities with albireo's re-measured velocities
    - path: findings/followups/gaia-dr4-5750619883999186176/code/orbit-and-parallax-hold-host-below-main-sequence/field_cmd.csv
      label: Field stars for the colour-magnitude comparison
    - path: findings/followups/gaia-dr4-5750619883999186176/code/orbit-and-parallax-hold-host-below-main-sequence/field_ipd.csv
      label: Field stars for the image-shape statistic
    - path: findings/followups/gaia-dr4-5750619883999186176/code/orbit-and-parallax-hold-host-below-main-sequence/field_rverr.csv
      label: Field stars of the host's G_RVS and colour, with their DR4 velocity errors
    - path: findings/followups/gaia-dr4-5750619883999186176/code/orbit-and-parallax-hold-host-below-main-sequence/controls.csv
      label: The four line-width control dwarfs
    - path: findings/followups/gaia-dr4-5750619883999186176/code/orbit-and-parallax-hold-host-below-main-sequence/broadening.csv
      label: albireo stack fits against rotational broadening, host and controls
    - path: findings/followups/gaia-dr4-5750619883999186176/code/orbit-and-parallax-hold-host-below-main-sequence/rvs_stack.csv
      label: Rest-frame RVS stacks of the host and the controls
    - path: findings/followups/gaia-dr4-5750619883999186176/code/orbit-and-parallax-hold-host-below-main-sequence/gaia_phot.csv
      label: DR4 epoch G photometry
    - path: findings/followups/gaia-dr4-5750619883999186176/code/orbit-and-parallax-hold-host-below-main-sequence/tess_summary.csv
      label: Periodograms of the TESS QLP and TESS-SPOC light curves, by sector
  data_inputs: "ESA Gaia DR4 TAP (nss_two_body_orbit, nss_masses, gaia_source, all_source_astrometry, all_source_rvs, spurious_signal, ap_xp, ap_rvs; field cones) and DataLink EPOCH_ASTROMETRY, EPOCH_PARAMETERS_RVS_SINGLE, EPOCH_SPECTRUM_RVS and EPOCH_PHOTOMETRY; Gaia DR3 and DR2 gaia_source; TESS QLP and TESS-SPOC light curves (TIC 13432040) from MAST. Tools: albireo commit 02dd285 with BOSZ 2024 model spectra."
---

## Findings

**The orbit is real and the DR4 parallax is right.** The epoch astrometry and the epoch velocities, fitted separately, give the same orbit. The velocity amplitude is the one an unseen companion needs at the DR4 parallax. The companion has about 1.24–1.39 M☉ and gives at most 6.5% of the G-band light, as the parent says. **What the parent missed is the host.** At the confirmed distance it is fainter than every one of 389 well-measured field stars of its colour. So it is not an ordinary G dwarf, and the host mass, which sets the companion's, is less certain than either catalogue value suggests.

### What I did

- I parsed the DR4 epoch astrometry into 84 along-scan transits and fitted a single-star model plus a Keplerian orbit, with P, e and Tp free and no catalogue values used. I then held the parallax fixed on a grid and refitted everything else.
- I fitted single-star models to the same epochs in the DR2 and DR3 time windows, and to the orbit model sampled at the same times.
- I fitted a Keplerian orbit to the 41 DR4 epoch velocities alone. albireo re-measured the velocities from the epoch RVS spectra.
- I compared the velocity amplitude with the one a dark companion needs at a given parallax, and put the host on a colour–magnitude diagram of field stars.
- I also checked the catalogue flags, the RVS line widths against four control dwarfs, the TESS light curves and the Gaia epoch photometry.

### Measured

- **The orbit from the astrometry alone** has P = 328.89 ± 0.13 d, e = 0.356 ± 0.008, ϖ = 3.156 ± 0.010 mas, a0 = 2.301 mas, i = 135.4°. χ² is 72.2 for 71 degrees of freedom, against 154312 with no orbit. These match the catalogue (P 328.755 ± 0.149 d, e 0.3553). The parallax correlates with no other parameter by more than 0.35.
- **The parallax is pinned.** Holding it at the DR3 value (2.249 mas) or at GSP-Phot's 421 pc (2.376 mas) raises χ² by 6627 and 5018.
- **The orbit explains the parallax history.** P = 0.90 yr is close to a year, so a single-star fit absorbs part of the orbit into the parallax:

| Window | Transits | 5-parameter fit to DR4 epochs | Same fit to the orbit model alone | Published single-star |
|---|---|---|---|---|
| DR2 | 37 | 1.955 ± 0.442 | 1.963 | 1.548 ± 0.112 |
| DR3 | 52 | 2.074 ± 0.503 | 2.068 | 2.249 ± 0.172 |
| DR4 | 84 | 3.330 ± 0.319 | 3.329 | 3.342 ± 0.109 |

- **The velocities alone give the same orbit:** P = 322.2 ± 3.4 d, e = 0.29 ± 0.07, ω = 116 ± 15° (astrometry: 110.3°), K = 17.99 ± 1.24 km/s, reduced χ² 1.14. With the orbit's shape fixed to the astrometry, K = 17.95 ± 0.96 km/s. albireo's velocities give 17.03 ± 1.85 (17.22 ± 2.03 without the 7 deblended transits).
- **The amplitude is what a dark companion needs at the DR4 parallax.** The tentative parallax bias is −0.0606 mas, so the corrected parallax is 3.2245 mas (310.1 pc, not the parent's 316.1):

| Parallax used (mas) | K needed for a dark companion (km/s) | Observed / needed |
|---|---|---|
| 3.2245, orbit, bias-corrected | 17.72 | 1.013 ± 0.054 |
| 3.1639, orbit, as published | 18.06 | 0.994 |
| 2.3764, GSP-Phot's 421 pc | 24.04 | 0.747 (−6.3σ) |
| 2.2488, DR3 | 25.41 | 0.707 (−7.7σ) |

  A luminous companion would raise the needed K, never lower it. At 2σ, the companion gives at most 6.5% of the G-band light (L2/L1 ≤ 0.070).
- **Masses.** With the corrected parallax, a1³/P² = 0.448 M☉ (0.474 without the correction, which gives M2 = 1.274 for M1 = 0.815, close to nss_masses' 1.28). M2 is 1.235, 1.258 and 1.385 M☉ for M1 = 0.815, 0.85 and 1.05. From K and i alone, with no parallax, M2 = 1.262 (1.151–1.379 for K ± 1σ) for M1 = 0.815.

### The host

At the corrected orbit parallax the host has M_G = 5.178 at (BP−RP)₀ = 0.738. Among 3342 field stars within 6° with ϖ > 2 mas, ϖ/σ > 50 and RUWE < 1.2, 389 lie within 0.02 mag of its colour:

| | M_G |
|---|---|
| Host | 5.18 |
| Field, same colour: median (2.5–97.5%) | 4.32 (3.01–4.76) |
| Field, same colour: faintest of 389 | 5.02 |
| GSP-Phot [M/H] −0.50 to −0.25 (16 stars), median | 4.56 |
| GSP-Phot [M/H] −0.25 to 0.00 (239), median | 4.41 |
| GSP-Phot [M/H] 0.00 to +0.50 (132), median | 4.01 |

None of the 389 is fainter than the host, which lies 0.85 mag below their median. That makes it 0.63 L☉ and, at GSP-Phot's 5990 K, 0.73 R☉. The catalogue's own estimates disagree about the host:

- GSP-Phot (Teff 5990 K, logg 4.46, [M/H] +0.02) puts it at 421 pc, where it would sit on the main sequence (M_G 4.51). The orbit rules out that distance at 6σ.
- FLAME's 1.049 M☉ and 1.12 L☉ match that distance: at 421 pc the luminosity would be 1.15 L☉.
- The spectra (DR4 GSP-Spec calibrated: Teff 5500 K, logg 4.72, [M/H] −0.17, FLAME-spec 0.850 M☉) don't make it metal-poor enough. DR3 GSP-Spec gave −0.64, and DR4's velocity template −0.25. Even field stars with [M/H] −0.5 to −0.25 are much brighter than the host (median M_G 4.56).

Its motion is ordinary for the disc: 39.2 km/s across the sky and γ = 21.5 km/s.

### Inferred

- **The orbit and parallax are secure.** Two independent data sets give the same orbit, and the velocity amplitude agrees with the astrometric orbit size at the DR4 parallax (ratio 1.013 ± 0.054). The low DR2 and DR3 parallaxes are the orbit leaking into single-star fits, not a problem with DR4.
- **The companion is massive and faint, as the parent says.** It has 1.24 M☉ if the host has 0.815 M☉. A main-sequence star of that mass would outshine the host, so the ≤ 6.5% light limit rules it out. A massive white dwarf, a neutron star, or a white dwarf with a faint M-dwarf companion (the parent's caveat 2) all remain allowed.
- **The host mass is the open question.** A star this faint for its colour is most simply a metal-poor dwarf of about 0.8 M☉. In that case DR4's isochrone mass (0.815) is about right, and FLAME's 1.05 is not, because it uses the excluded 421 pc distance. But Gaia's spectroscopic metallicities don't support it. If the host is not an ordinary dwarf, M1 is unknown. Then M2 runs from about 1.24 M☉ (M1 = 0.815) to 1.39 M☉ (M1 = 1.05), and from that range alone the companion could be a white dwarf or a neutron star.

### Other checks

- **The velocity scan-angle flag is the orbit.** Without an orbit, the 39 velocities with a matched scan angle show a 12.3 km/s scan-angle sinusoid (Δχ² 120.1). This matches the all_source_rvs flag (significance 4.06, 11.7 km/s), which assumes a constant velocity. In the residuals from the orbit it falls to 1.4 km/s (Δχ² 1.2 for 2 parameters). This resolves the parent's caveat 5.
- **The image-shape flag is uninformative here.** ipd_gof_harmonic_amplitude is 0.322, above the 0.1 rule of thumb from DR3. But 21% of all field stars of G 12–13.5 within 3° exceed 0.322, and so do 12% of those with RUWE < 1.4. Among stars with large RUWE most do: 80% (RUWE 1.4–3), 76% (3–8) and 91% (> 8). In DR4 the statistic tracks the orbital wobble. ipd_frac_multi_peak is 0; the DR3 value was 0.038. The astrometric scan-angle test is clean (astro_scanangle_ampl35_over_error 1.82, flagged above 5).
- **Line widths are ambiguous.** albireo fitted rest-frame stacks of RVS spectra the same way for the host (34 non-deblended transits) and four field dwarfs of similar colour at G_RVS 11.0. The method overestimates the width and needs comparison stars:

| Star | DR4 vbroad (km/s) | Stack broadening (km/s) |
|---|---|---|
| Host | none (G_RVS 12.03) | 47.1 ± 1.9 |
| 3065219241764738304 | 5.3 | 18.6 ± 0.8 |
| 5761011299673913216 | 9.8 | 12.3 ± 1.1 |
| 5735206719546742400 | 26.4 | 45.3 ± 0.7 |
| 5754011877371021952 | 54.5 | 68.6 ± 1.0 |

  Read at face value, the host's lines are as broad as a 26 km/s rotator's. That would mean P_rot/sin i = 1.41 d at 0.73 R☉, or 0.99 d if the spin is aligned with the orbit. A star spinning that fast should be active and spotted, and nothing else shows it:
  - The DR4 per-transit velocity errors are ordinary. The host's mean is 5.23 km/s, and 34% of 560 field stars of its G_RVS and colour have larger errors.
  - TESS shows no consistent period. The strongest 0.3–3 d period changes from sector to sector (1.6–3.0 d in QLP sectors 8, 34, 61, 88 and 99 and TESS-SPOC 8 and 34), with semi-amplitudes of 0.41–1.37 ppt.
  - Gaia's 88 epoch G magnitudes scatter by 0.0090 mag (robust rms), and the source is classed SOLARLIKE.

  I don't count fast rotation as established.

### Caveats

- The per-transit positions are inverse-variance means of the AF CCDs used by the astrometric solution, with formal errors only. χ² ≈ degrees of freedom suggests that is enough here.
- The window fits use DR4's reprocessed epochs. DR2 and DR3 had their own data and calibrations, so their published parallaxes agree with the window fits only within the window fits' errors (about 0.4–0.5 mas).
- The amplitude test assumes the photocentre follows the host. Any light from the companion only strengthens the conclusions above.
- The line-width comparison rests on four control stars, one magnitude brighter in G_RVS. The calibration is not monotonic below 10 km/s.

**Best next test.** A high-resolution optical spectrum of the host would give [Fe/H], v sin i and lithium. That settles whether it is a metal-poor dwarf near 0.8 M☉ and pins M1, and with it M2. Ground-based velocities around periastron would tighten K independently of Gaia.

**Credit.** The system, the dark-companion reading and the parent analysis are by Wilson Ching Wai Fung (@wilsoncwfung). Analysis by Tharindu Jayasinghe with albireo, with Claude (Anthropic) as the analysis agent. Data: ESA Gaia DPAC; TESS (QLP, TESS-SPOC) via MAST; BOSZ 2024 model spectra.
