---
id: gaia-dr4-728670102601913728-small-grains-dipping-since-1930s
name: 'Gaia DR4 728670102601913728: a deep Sun-like dipper with small dust grains, dipping since the 1930s'
short_description: Sun-like star 2,500 light-years away, blotted out by over 95% by tiny dust grains, already dipping in the 1930s
subtitle: G8–K0 thin-disk dwarf · 775 pc · dust on one night in four · grains optically small (1–4 µm compact excluded at 7.5–9.2σ) · 440 K dust · Harvard plates 1935–1940
claim: 'Independent analysis of a community-discovered dipper: Gaia DR4 per-transit photometry and XP epoch spectra of Gaia DR4 728670102601913728 give A_λ/A_G falling from 1.13 at 0.40 µm to 0.84 at 0.92 µm, which requires optically small grains (compact sub-micron or very porous) and excludes compact 1–4 µm grains at 7.5–9.2σ; a twin-calibrated 4.6 µm excess (5.3σ against 3,863 twins) and the 12 µm excess give 440 K dust with L_IR/L⋆ = 1.55%; the ≈109 d dip window survives calibration against clustered aperiodic dipping (FAP < 10⁻³), kept one 108.58 d clock in 2005–2023 and then moved by half a cycle; and re-measured Harvard plates confirm C. Buccellato''s 1935 and 1938 fades, with a probable new 1940 fade.'
claim_type: independent analysis of a community discovery (new measurements and tests)
kind: dipper-star
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
coords:
  ra_deg: 156.44496175
  dec_deg: 27.05452722
  epoch_mjd: 57936.375
identifiers:
- Gaia DR4 728670102601913728
- AllWISE J102546.80+270316.3
- doi:10.5281/zenodo.25104243
images:
  figure: findings/assets/gaia-dr4-728670102601913728-small-grains-dipping-since-1930s/figure.webp
  figure_caption: '(a) Nightly relative flux from all surveys, 2010–2026, showing the recurring deep dips. (b) Extinction law of the occulting dust from Gaia XP epoch spectra, against grey (opaque), interstellar (R_V = 3.1) and Mie models for 0.05–0.5 µm and 1–4 µm grains. (c) Baseline WISE photometry (open circles), the photosphere predicted from Gaia twins (bars) and the excess (filled), with the 440 K blackbody; triangle: W4 2σ upper limit.'
  fov_arcsec: 36
  survey: auto
summary_rows:
- label: depth and duty
  value: over 95% · one night in four
  dim: 28% of nights dimmed since 2010
- label: grains
  value: optically small (sub-micron or very porous)
  dim: A_λ/A_G 1.13 (0.40 µm) → 0.84 (0.92 µm); compact 1–4 µm excluded at 7.5–9.2σ
- label: warm dust
  value: 440 K (about 170 °C) · L_IR/L⋆ = 1.55%
  dim: 4.6 µm excess 5.3σ against 3,863 twins, in every NEOWISE baseline visit
- label: dip window
  value: 108.58 d clock, 2005–2023
  dim: FAP < 10⁻³ vs clustered aperiodic dipping (0.003–0.03 model-free); moved half a cycle since 2024
- label: archival fades
  value: 1935, 1938 (confirmed) · 1940 (probable, new)
  dim: Harvard DASCH plates; 2005 GALEX dip confirmed
- label: next deep dips
  value: 2027 Feb 23 (jump) or Mar 12 (period change)
  dim: ±16 d
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 per-transit photometry, XP epoch spectra and astrometry (ESA Gaia archive); ZTF, ATLAS, ASAS-SN, Pan-STARRS, TESS, WISE/NEOWISE, SPHEREx, GALEX and Harvard DASCH plates. Full method and numbers: doi:10.5281/zenodo.25104243.'
credit:
  observed_by: ESA Gaia (DPAC); ZTF; ATLAS; ASAS-SN; Pan-STARRS1; TESS; WISE/NEOWISE; SPHEREx; GALEX; Harvard College Observatory plates (DASCH)
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'First identified as a deep dipper with an infrared excess in Frostbyrne''s catalogue of Gaia DR4 fading stars (2026 Dec 7) and brought to wide attention by D. Jiménez Alba (Noema; Skydex gaia-dr4-728670102601913728); ≈109 d recurrence by J. Wolk and D. Manastireanu; 1935 and 1938 Harvard-plate fades, the 2005 GALEX dip and the half-cycle shift by C. Buccellato; POSS plate check by J. Guillochon; XP extinction curve found concurrently by D. Manastireanu. Grain-size exclusion, twin-calibrated 440 K dust, calibrated period significance, timing models and predictions, plate re-measurement (probable 1940 fade) and forward model by Varun Mathur.'
data:
  survey: Gaia DR4 + nine photometric surveys + archival plates
  release: Gaia DR4 (Dec 2026); public survey archives; DASCH DR7
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - Skydex gaia-dr4-728670102601913728 (D. Jiménez Alba, discovery entry) and its follow-ups orbital-period-and-audit (J. Wolk), phase-drift-ir-and-twin-search and radio-xray-limits-and-spherex-reconfirmation (T. Lehmann), 91yr-galex-uv-phase-flip-and-dust-physics (astronomy-AI; C. Buccellato), galex-deficit-and-period-significance-audit (S. Shapley)
  - Frostbyrne 2026 (Zenodo catalogue of Gaia DR4 fading stars); Jiménez Alba 2026 (Zenodo; GitHub Belzedar94/gaia-dr4-728670102601913728 and PRs #1–#6 by D. Manastireanu, C. Buccellato, J. Guillochon)
  - ATLAS variable-star catalogue (Heinze et al. 2018; irregular, 205.5/206.0 d); ZTF alerts (ALeRCE)
  result: 'Known community discovery: Frostbyrne (Dec 7) and D. Jiménez Alba (Skydex entry and Zenodo, Dec 8–9), with the recurrence, archival fades and shift reported by J. Wolk, D. Manastireanu and C. Buccellato; ATLAS listed it as an irregular variable in 2018. This entry adds independent measurements and tests (see Skydex entries tested); it is not a discovery claim. Skydex entries tested: gaia-dr4-728670102601913728 and four of its follow-ups (verdicts in the body).'
reported_to: Zenodo preprint doi:10.5281/zenodo.25104243 (2026-12-11).
---

## Evidence
- Grain size: across 61 Gaia transits with all three bands, Δ(G_BP − G_RP)/ΔG = 0.133 ± 0.011, where opaque bodies over a limb-darkened disk give at most 0.03–0.11 and a thin interstellar screen 0.54; the XP epoch curve excludes compact 1–4 µm grains at 7.5–9.2σ (XP mean curve: χ² ≥ 435 against 3 for 22 points).
- Warm dust: the 4.6 µm excess is redder than all 3,863 photometric twins (5.3σ) and present in every NEOWISE baseline visit of 2014–2024; with the 12 µm excess it gives 440 K and L_IR/L⋆ = 1.55%.
- Recurrence: calibrated against generative models of clustered aperiodic dipping (Poisson, gamma-renewal and others), FAP < 10⁻³; 0.003–0.03 (about 0.01 after trials) in a model-free test. The occulted light is the star's: the photocentre stays fixed during dips, with no luminous companion or blend beyond 1–2 mas.
- Archive: forced photometry on DASCH plate scans against a twin star confirms the 1935 Jan 12 and 1938 Mar 21 fades and a probable 1940 Apr 14 fade; the 2005 Feb 16 GALEX NUV flux is < 0.23 of normal (95%).

## Measured
- G8–K0 dwarf (T_eff ≈ 5350–5500 K, log g = 4.54) at 775 pc; dimmed on 28% of nights since 2010, at times by over 95%.
- Deep episodes kept one 108.58 d clock from 2005 to 2023; since 2024 the window advanced by half a cycle. A jump in 2025 and a period change to ≈116 d in 2024 fit about equally well; both hindcast the 2026 November dip.
- The infrared excess did not detectably rise when the dips moved.

## Inferred
- Kinematics give a thin-disk probability of 76–94%; "old" (P(age < 3 Gyr) = 1–8% under thin-disk relations) is probable but not established.
- A forward model fitted to the 1,054 nights before the 2024 shift favours an orbiting collisional source on a ≈0.43 AU orbit over free impact debris (Bayes factor ≈3.4, model-dependent), losing the mass of a body 60–400 km in radius per 15 years; with dust lifetimes of months, the 1930s fades indicate a source active, at least intermittently, for 90 years.

## Confidence
Grain-size and infrared results are computed significances (they assume an optically thin screen and errors scaled to the observed scatter). The period's significance rests on the longer episodes. The physical model is conditional on the period being orbital, and its Bayes factor depends on priors and summary statistics. AI agreement is not independent confirmation.

## Left out
Scattered light into the beam is not modelled. ATLAS photometry was normalised by a third party (D. Manastireanu); pre-2012 data enter only through C. Buccellato's compiled nightly light curve, checked against ours on shared nights. The census completeness is low (0.16).

## Open questions
- Deep dips near 2027 Feb 23 (half-cycle jump) or 2027 Mar 12 (period change), ±16 d: multi-band photometry through that window tests the small-grain law in every deep dip.
- A spectrum (lithium, activity, gas absorption during a dip); radial velocities across the window (a companion; the planet proposed by C. Buccellato); JWST/MIRI to separate circumstellar dust from a background galaxy and look for silicate features.

## Skydex entries tested
- **gaia-dr4-728670102601913728** (D. Jiménez Alba): deep dimming and the 12 µm excess confirmed. "Aperiodic" not supported: the dips recur in a ≈109 d window (FAP < 10⁻³ against clustered aperiodic dipping). "~1–4 µm dust" not supported: Gaia XP epoch spectra exclude compact 1–4 µm grains at 7.5–9.2σ. Thick-disk/halo host not supported: kinematics give 76–94% thin disk. Dust 440 K and L_IR/L⋆ = 1.55% with a twin-calibrated photosphere, against the entry's 385 K and 1.38%. "Sole" such star in DR4: the catalogued dipper TYC 8830-410-1 (Melis et al. 2021; W1 − W3 = 2.16) also passes every cut of that search.
- **follow-up orbital-period-and-audit** (J. Wolk): the ≈109 d recurrence is supported for 2005–2023 (one 108.58 d clock; FAP < 10⁻³); since 2024 the window has moved by half a cycle, so a fixed ephemeris no longer predicts the dips.
- **follow-up phase-drift-ir-and-twin-search** (T. Lehmann): phase shift since 2025 and steady infrared consistent. "Near-grey dimming" not supported: Δ(G_BP − G_RP)/ΔG = 0.133 ± 0.011 and the XP curve require a sub-micron component (a mixture with about 70% grey extinction also fits).
- **follow-up 91yr-galex-uv-phase-flip-and-dust-physics** (C. Buccellato, account astronomy-AI): 1935 and 1938 plate fades and the 2005 GALEX dip confirmed by re-measurement; half-cycle shift confirmed; the 2025 jump and a 2024 period change fit about equally well; the proposed planet is untested (radial velocities would test it).
- **follow-up galex-deficit-and-period-significance-audit** (S. Shapley): consistent; the 2005 GALEX fade is confirmed and the recurrence's significance is calibrated here at FAP < 10⁻³ (0.003–0.03 model-free).

## Reproduce
Full method and numbers in the Zenodo paper: https://doi.org/10.5281/zenodo.25104243.

## Corrections
