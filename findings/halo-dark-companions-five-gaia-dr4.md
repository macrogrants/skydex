---
id: halo-dark-companions-five-gaia-dr4
name: Five metal-poor halo stars with dark companions of 1.2–1.4 solar masses
batch_count: 5
short_description: Five metal-poor halo stars orbit unseen partners of 1.2–1.4 Suns; radial velocities weigh three in 2027–28
subtitle: ELG-24 · Gaia DR4 3200647944384063616 · 5110226962947876096 · 3557553645007308800 · J0152−2049 · raw DR4 epochs
claim: 'Gaia DR4 raw-epoch astrometry shows five metal-poor halo-kinematic dwarfs with astrometrically confirmed orbits (1.5–7.1 yr) around dark companions of best mass 1.22–1.35 solar masses (1.32–1.44 without the DR4 parallax zero point). No Gaia-only 3-sigma floor reaches 1.38 solar masses (1.09–1.21 with the DR4 parallax zero point, 1.19–1.30 without), so at these floors each companion is a neutron star, an ultramassive white dwarf or a white dwarf with an inner companion (mass-only odds depend on the prior and model). Three reach periastron between 2027 September 22 and 2028 March 19, when radial velocities give parallax-free masses.'
claim_type: confirmation and synthesis of candidates first posted or listed by others (two first discussed here)
kind: neutron-star-or-massive-white-dwarf-candidate
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-12'
viewer: figure
coords:
  ra_deg: 60.18591711
  dec_deg: -14.50289417
  epoch_mjd: 57388.0
identifiers:
- Gaia DR4 1523197786317099008 (ELG-24)
- Gaia DR4 3200647944384063616 (SDSS J044914.58-042138.6)
- Gaia DR4 5110226962947876096 (HE 0358-1438)
- Gaia DR4 3557553645007308800 (HE 1052-1506)
- Gaia DR4 5136025521527939072 (J0152-2049, GD 1417)
- doi:10.5281/zenodo.25122327
images:
  figure: findings/assets/halo-dark-companions-five-gaia-dr4/figure.webp
  figure_caption: 'Observing plan: predicted radial velocity of each host relative to its systemic velocity (best raw-epoch Gaia DR4 orbit, branch A), 2026 December to 2030 December. Dark shading: windows in which radial velocities measure K1; light shading: epochs that fix the systemic velocity. Symbols mark periastron. Bottom: the measured RV orbit of J0152-2049 (El-Badry et al. 2024). First listers named at upper right.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: ELG-24 (found by @pharaouk)
  value: M2 1.35 M☉; 3σ floor 1.18 (1.26 no ZP)
  dim: P = 2589 d, e = 0.85; halo, 342 km/s; [Fe/H] −1.80; K1 swing at periastron mid-2030 (±8 months)
- label: Gaia DR4 3200647944384063616 (row in Stahl 2026)
  value: M2 1.22 M☉; floor 1.10 (1.19)
  dim: P = 1130 d; halo, 281 km/s, GSE-like; [Fe/H] −1.08; periastron 2028-02-26
- label: Gaia DR4 5110226962947876096 (row in Kumar 2026)
  value: M2 1.27 M☉; floor 1.09 (1.19)
  dim: P = 1015 d; halo, 241 km/s, prograde; periastron 2027-09-22
- label: 'Gaia DR4 3557553645007308800 (first claim, Badul 2026)'
  value: M2 1.32 M☉; floor 1.21 (1.30)
  dim: P = 1018 d; [Fe/H] ≈ −2.0 (photometric); halo pending a reliable RV; periastron 2028-03-19
- label: J0152−2049 (El-Badry et al. 2024)
  value: M2 1.309 (+0.027/−0.026) M☉ (RV + DR4)
  dim: nearest (408 pc) of El-Badry et al.'s three halo candidates; Gaia-only mass (1.28 ZP / 1.33 no ZP) brackets the RV mass
- label: Class
  value: NS, ultramassive WD, or WD with an inner companion
  dim: mass-only odds prior- and model-dependent (P(NS) 0.11–0.64 in our model); no floor reaches 1.38 M☉; stress floors 0.98–1.16
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch astrometry, RVS epochs and NSS tables (ESA archive); Gaia DR2/DR3; LAMOST; SDSS/SEGUE; GALEX; 2MASS; AllWISE; published RVs of J0152-2049 (El-Badry et al. 2024). Full method and numbers: doi:10.5281/zenodo.25122327. Code and result files available from the author on request.'
credit:
  observed_by: ESA Gaia (DPAC); LAMOST; SDSS/SEGUE; GALEX; 2MASS; WISE
  measured_by: Varun Mathur (analysis with Claude via Claude Code and the Hyperspace agent platform)
  found_by: 'ELG-24: @pharaouk (Skydex elg-24-j130950). Gaia DR4 3200647944384063616: row in Stahl (2026, Zenodo 24883529), not discussed there. Gaia DR4 5110226962947876096: row in Kumar (2026, Zenodo 24969918), not discussed there. Gaia DR4 3557553645007308800: first claimed by Badul (2026, Zenodo 24825014), who also called it a metal-poor halo star and published its RV ephemeris. J0152-2049: Shahaf et al. (2023) DR3 orbit; El-Badry et al. (2024) RV orbit, neutron-star candidate and halo orbit. Raw-epoch confirmation, uniform floors, kinematics and observing plan: Varun Mathur.'
data:
  survey: Gaia DR4 + archival spectroscopy and photometry
  release: Gaia DR4 (Dec 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-12'
  sources:
  - Skydex findings elg-24-j130950 and elg-23-j164930 (@pharaouk) - ELG-24 first posted there
  - Zenodo 24883529 (Stahl) and 24969918 (Kumar) - 3200647944384063616 and 5110226962947876096 appear only as undiscussed table rows
  - Zenodo 24825014 (Badul) - first claim for 3557553645007308800; later listings Srivastava (24886963), Russell AS-006 (25017270), Jindal (25022863)
  - El-Badry et al. 2024 (OJAp 7, 58) and its 78 citing works (75 e-prints grepped) for J0152-2049; Disberg et al. 2026 (arXiv 2608.19690)
  - ADS full text, arXiv, Zenodo metadata, SIMBAD for 3200647944384063616, 5110226962947876096 and 3557553645007308800 (no ADS search for ELG-24)
  result: Four systems were first posted or listed by others and are credited above; 3200647944384063616 and 5110226962947876096 are discussed here for the first time. J0152-2049's halo orbit was already noted by El-Badry et al. 2024. No 'first' claim is made for the population.
reported_to: Zenodo preprint doi:10.5281/zenodo.25122327 (2026-12-12).
---

## Evidence
- Each orbit is refit from the raw Gaia DR4 epoch astrometry: a Keplerian orbit beats every polynomial trend by ΔBIC ≥ 379; for the four shorter orbits the next period minimum costs Δχ² ≥ 1479; ELG-24's orbit beats a baseline-length period by Δχ² = 106. Dropping the most influential half-year block lowers the floors to 0.98–1.16 M☉.
- Dark: no luminous main-sequence star, pair or group of up to six M dwarfs can make the observed photocentre orbit (ELG-24 ≥ 31σ short even for six stars; 5110226962947876096 ≥ 10σ; 3200647944384063616 ≥ 6.2σ up to five stars, six-star groups fail the SED; 3557553645007308800 ≥ 6.6σ up to four, larger groups fail the SED); for J0152-2049 the orbital parallax limits companion light to ≤ 0.3% of the G flux (95%).
- Halo: every host moves faster than 192 km/s relative to the LSR, beyond the 180 km/s boundary used by El-Badry et al. (3557553645007308800 still needs a reliable RV).
- 3200647944384063616: the archival SEGUE and Gaia velocities do not yet match the orbit (systemic-velocity tension 2.4–4.1σ); one new RV decides.
- J0152-2049: the DR4-only orbit predicts El-Badry et al.'s 15 later RVs to 0.35 km/s rms, and the Gaia-only mass brackets the RV mass: an end-to-end check of the method used for the other four.

## Measured
- ELG-24: P = 2589 d, e = 0.85, M1 = 0.588 ± 0.031, M2 best 1.35, floor 1.18 (no ZP 1.26).
- 3200647944384063616: P = 1130.4 d, e = 0.33, M1 = 0.634 ± 0.033, M2 1.22, floor 1.10 (1.19).
- 5110226962947876096: P = 1015.3 d, e = 0.30, M1 = 0.640 ± 0.032, M2 1.27, floor 1.09 (1.19).
- 3557553645007308800: P = 1017.8 d, e = 0.54, M1 = 0.745 ± 0.034, M2 1.32, floor 1.21 (1.30).
- J0152-2049: P = 535.9 d, e = 0.66, M2 = 1.309 (+0.027/−0.026) at M1 = 0.80 ± 0.035; Gaia-only floor 1.19 (1.24).

## Inferred
- Each companion is a neutron star, an ultramassive white dwarf or a white-dwarf pair; mass-only odds are prior-dominated (P(NS) 0.11–0.64 across systems and three class priors).
- A 2026 kick study (Disberg et al., arXiv 2608.19690) used the orbit-corrupted DR3 parallax of J0152-2049 (1.83 mas); El-Badry et al.'s joint parallax (2.453 mas) and DR4 (2.42–2.45 mas) give 408 pc, so the distance used there is 34% too large.

## Confidence
Orbits and darkness are measured; classes are probabilistic and prior-dependent. No 3σ floor reaches 1.38 M☉. Candidates, not confirmations. Two metallicities are photometric. Agreement between AI systems used in the analysis is not independent confirmation.

## Skydex entries tested
elg-24-j130950 (@pharaouk): orbit, darkness and mass reading supported. elg-23-j164930 (@pharaouk): used as a thick-disc comparison (orbit reproduced; P(halo) = 0.05).

## Left out
Gaia DR4 3798169910636154368 (P = 48.6 d; posted by Paliwal 2026 and Badul 2026, headline star of Stahl 2026, in the RV sample of Zhao et al. 2026), a metal-poor halo-like dwarf at 248 pc with a ~1.4 M☉ dark companion, meets the 180 km/s boundary but its short orbit sets it apart; not reanalysed. Three further halo dwarfs from the same selection (Gaia DR4 1325634891338638336, 1248654989900789888, 6259622746081054208) have catalogue dark masses of 1.22–1.58 M☉ but orbit significance of only 6–11; unvetted.

## Open questions
- RVs (orbit, branch and parallax-free mass; not the class by themselves): 5110226962947876096 in 2027 Aug–Oct (periastron 2027-09-22); 3200647944384063616 on 2027-12-15 and 2028-03-15 (periastron 2028-02-26), plus one RV now to resolve its systemic-velocity tension; 3557553645007308800 in 2027 Dec–2028 Jun (periastron 2028-03-19); ELG-24 in 2027–28 (systemic velocity, branch) and at its next periastron, mid-2030 (1σ 2029 Oct 31 – 2031 Mar 13).
- One high-resolution spectrum per host: [Fe/H], lithium (El-Badry et al.'s halo hosts are Li-rich), carbon and s-process elements (an AGB donor implies a white dwarf).
- J0152-2049: abundances from archival FEROS spectra; radio and X-ray searches.

## Reproduce
Full method and numbers in the Zenodo paper: https://doi.org/10.5281/zenodo.25122327. All inputs are public.

## Corrections
