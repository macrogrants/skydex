---
id: sdss-j152808-213846-hydrogen-switch-independent-test
name: Is J1528 a two-faced white dwarf? An independent test
short_description: 'The white dwarf''s hydrogen/helium switch is real and tracks its 6.108 h light curve; full-rotation spectra still needed'
subtitle: SDSS J152808.20+213846.9 · independent test of Veseli (2026) · 8 archival SDSS exposures, ZTF and Pan-STARRS1 ephemeris
claim: 'The hydrogen/helium switch reported by Veseli (2026) in the white dwarf SDSS J152808.20+213846.9 (J1528) is real, and it tracks the star''s 6.1080 h light curve within single nights as well as across five years. With independent code, public model grids and the eight archival SDSS exposures, the hydrogen mixture coefficient changes from f = 0.498 +- 0.010 to -0.013 +- 0.012 between consecutive nights in 2011 through the same fibre (statistical errors; the scale of f is model dependent); the smallest difference between the two nights is 17 sigma, and Balmer and He I line depths change in opposite directions without any model. Within the 2006 visit and within 2011 March 29, f rises with the ZTF g brightness at the same rate (2.4 +- 0.7 and 2.1 +- 0.4 per magnitude); airmass gives no single consistent relation. On a ZTF and Pan-STARRS1 ephemeris all eight exposures are fitted by f linear in g brightness (chi2 = 6.3 for 6 degrees of freedom), with f near zero at minimum light and a predicted 0.61 at maximum, and a fit to 2011 alone predicts 2006, confirming with weighted fits the correlation with brightness that Veseli found. Random visit phases give p = 3.2e-4 to 2.8e-3; a common phase shift, which tests alignment with maximum light itself, gives p = 0.029 (0.048 including ephemeris errors). These tests were chosen after the data were seen, and the spectra cover only phases 0.58-0.96; spectroscopy over a full rotation is needed to confirm a rotating white dwarf with a hydrogen-rich region. Paper and code: doi:10.5281/zenodo.25165404.'
claim_type: independent analysis of a community discovery (confirmation of the spectral switch; rotation link strengthened, not established)
kind: double-faced-white-dwarf-candidate
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-13'
viewer: figure
coords:
  ra_deg: 232.03418
  dec_deg: 21.646378
identifiers:
- SDSS J152808.20+213846.9
- Gaia DR3 1214396952063253632
- SDSS spec-2161-53878-0003
- SDSS spec-3949-55650-0316
- doi:10.5281/zenodo.25165404
images:
  figure: findings/assets/sdss-j152808-213846-hydrogen-switch-independent-test/figure.webp
  figure_caption: 'Left: co-added SDSS spectra of J1528 on two consecutive nights through the same fibre, divided by a smooth continuum, with the best composite models (black); the Balmer lines are strong on 2011 March 29 and undetected on March 30. Right: hydrogen mixture coefficient f of each of the eight exposures against photometric phase (phase 0 = maximum light in ZTF g), with the model in which f is linear in the ZTF g brightness (blue, with its 1-sigma band) and the best free sinusoid (dashed; its late peak is an effect of the sampling). Grey: phases without spectra. Light-blue shading: the +-0.05-cycle window around maximum light that Veseli (2026) pre-stated for confirmation.'
  fov_arcsec: 60
  survey: auto
summary_rows:
- label: Spectral switch
  value: f = 0.498 +- 0.010 (2011 Mar 29) to -0.013 +- 0.012 (Mar 30), same fibre
  dim: smallest night-to-night difference 17 sigma; Balmer lines deepen 5.3-7.2 sigma and He I lines weaken 3.2-6.3 sigma without models
- label: Brightness relation
  value: f linear in ZTF g brightness, chi2 = 6.3 for 6 dof; f near 0 at minimum, 0.61 predicted at maximum
  dim: within-night slopes 2.4 +- 0.7 (2006) and 2.1 +- 0.4 (2011) per magnitude; a fit to 2011 predicts 2006 (chi2 = 2.7 for 3)
- label: Chance alignment
  value: p = 3.2e-4 to 2.8e-3 (random visit phases); p = 0.029 (0.048 with ephemeris errors) for a common phase shift
  dim: tests chosen after the data were seen
- label: Period
  value: 6.1080 h (ZTF 2018-2025 + Pan-STARRS1 2010-2014)
  dim: a 12.22 h double-humped period is not excluded
- label: Still needed
  value: spectroscopy over a full rotation (>= 12.5 h)
  dim: the spectra cover only phases 0.58-0.96
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'SDSS DR17 spectra (spec-2161-53878-0003, spec-3949-55650-0316), ZTF light curves (IRSA), Pan-STARRS1 DR2 detections (MAST), Koester DA spectra (SVO), Tremblay helium-rich grid. Code that downloads them and reproduces every number: j1528_two_faced_wd_test_code.zip at doi:10.5281/zenodo.25165404.'
credit:
  observed_by: SDSS; ZTF; Pan-STARRS1; ESA Gaia (DPAC)
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'The hydrogen/helium switch, the phase link and the candidate double-faced interpretation: Shpetim Veseli (Skydex sdss-j152808-213846, 2026-12-09), who released data and code. Independent test: Varun Mathur.'
data:
  survey: SDSS DR17 + ZTF + Pan-STARRS1 DR2
  release: SDSS DR17; ZTF public light curves; PS1 DR2
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-13'
  sources:
  - Skydex sdss-j152808-213846 (Veseli, 2026-12-09) - the claim tested
  - Caiazzo et al. 2023, Moss et al. 2024 and 2025, Munday et al. 2026, Bedard & Tremblay 2025 (double-faced white dwarfs)
  result: 'The candidate and the switch are Veseli''s. This entry confirms the switch with independent code and a different hydrogen grid, and strengthens but does not establish the rotation link.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25165404 (2026-12-13).
---

## Evidence hierarchy (from the paper)
- Large, opposite changes in hydrogen and helium absorption between nights: established.
- Agreement with the photometric waveform: strong, but tested after the data were seen.
- Repetition every 6.1080 h, and a hydrogen-rich region on a rotating white dwarf: the most economical interpretation, not yet observed. Continuous spectroscopy over about 12.5 h or more (two cycles) would measure the waveform and test the repeat.
