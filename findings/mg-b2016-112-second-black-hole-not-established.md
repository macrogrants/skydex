---
id: mg-b2016-112-second-black-hole-not-established
name: 'MG B2016+112: The "Two Black Holes 175 pc Apart" Rest on a Modelling Assumption, and the Second Black Hole Is Not Established'
short_description: The claimed black-hole pair in a distant lensed quasar rests on lens-model assumptions; the second is unproven
subtitle: z = 3.27 lensed quasar · published separation 175 pc (570 light-years) · models fit equally from about 25 pc to over 1 kpc
claim: 'The published 175 pc separation of the proposed supermassive black-hole pair in the z = 3.273 lensed quasar MG B2016+112 is set by lens-model assumptions, not by the data: lens models that reproduce all four VLBI radio components to the 3 mas positional floor fit the image positions equally well from about 25 pc to more than 1 kpc; and the X-ray absorption of the second source, taken as the mark of a second nucleus, does not require one. The second black hole is therefore not established.'
claim_type: independent test of a published claim
kind: dual-agn-claim-test
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
coords:
  ra_deg: 304.82583
  dec_deg: 11.45222
  epoch_mjd: 57388.0
identifiers:
- MG B2016+112
- doi:10.5281/zenodo.25104373
images:
  figure: findings/assets/mg-b2016-112-second-black-hole-not-established/figure.webp
  figure_caption: 'Source-plane separation of the radio core and the second component for lens models that reproduce all four radio components: the fit (solid: -2 ln P; dashed: image-position chi-square) is flat from about 25 pc to over 1 kpc. Bars: isothermal (SIE) and power-law (EPL) posteriors. Dash-dotted: the published 175 pc.'
  fov_arcsec: 20
  survey: auto
summary_rows:
- label: published separation
  value: 175 pc (570 light-years)
  dim: Spingola et al. 2019; used by Schwartz et al. 2026 and Huyan et al. 2026
- label: separations that fit equally
  value: about 25 pc to more than 1 kpc
  dim: image-position chi-square within 1.2 of its minimum, 25 pc to 1.4 kpc
- label: lens-family medians
  value: 91 pc (isothermal) vs 620 pc (power law)
  dim: 68% ranges 38-179 and 276-1038 pc
- label: X-ray absorption
  value: A+B absorbed at ≈ 3σ too
  dim: equal columns at a common photon index (0 ± 14 × 10²² cm⁻²)
- label: magnification of C
  value: above the adopted 350 in 88-98% of position-matched models
  dim: point-source magnification of the radio core in C
- label: Fe Kα in C
  value: EW < 0.67 keV (rest, 90%)
  dim: disfavours a reflection-dominated, Compton-thick nucleus
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Public Chandra ACIS observations (11 ObsIDs); ESO VLT/MUSE cube; ALMA archive project 2018.A.00003.S; published VLBI image positions (Spingola et al. 2019). Method and numbers: doi:10.5281/zenodo.25104373; code and result files are private and available on request.'
credit:
  observed_by: Chandra X-ray Observatory; ESO VLT/MUSE; ALMA; published VLBI astrometry
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'The dual radio-loud AGN and its 175 pc separation were proposed by Spingola et al. (2019) from multi-epoch VLBI. Schwartz et al. (2021) resolved the X-ray emission of image C and raised the single-AGN alternative; the 2026 dual-AGN case is by Schwartz, Sisk-Reynés & Barnacka (2026; Chandra) and Huyan et al. (2026; MUSE). Lens: Koopmans et al. (2002), More et al. (2009). An independent 2026 Bologna MSc thesis (Stella 2026) also disfavours the dual AGN from multi-frequency VLBI spectral indices. Independent re-analysis of the lens, X-ray, MUSE and ALMA data by Varun Mathur.'
data:
  survey: Chandra + MUSE + ALMA archives
  release: public archives (to 2026)
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - Spingola et al. 2019, A&A (VLBI lens model and dual-AGN proposal)
  - Schwartz et al. 2021 (Chandra; single-AGN alternative raised)
  - Schwartz, Sisk-Reynés & Barnacka 2026, ApJ 1013, 132 (arXiv:2609.38590)
  - Huyan et al. 2026, ApJL 1013, L8 (arXiv:2609.31826)
  - arXiv (full text, object name) and ADS (2025-2026, object name; ALMA project code) searches on 2026 Dec 10
  - Spingola, Schwartz & Barnacka 2022, ApJ (milliarcsecond X-ray astrometry of lensed AGN)
  - 'Stella 2026, MSc thesis, University of Bologna (amslaurea.unibo.it eprint 38911; cited in the paper): multi-frequency VLBI spectral indices show only one flat-spectrum component in the background source, which disfavours the dual AGN; full text not retrievable on Dec 11 (server unavailable), abstract read'
  - 'Skydex entries tested: none (no Skydex entry on MG B2016+112 by name or within 1 arcmin)'
  result: 'arXiv and ADS searches (Dec 10) found no re-analysis in journals or on arXiv and no publication of the ALMA data, only a 2025 conference abstract by the same team. A later search (Dec 11) found an independent 2026 Bologna MSc thesis (Stella 2026, now cited in the paper) whose multi-frequency VLBI spectral indices show only one flat-spectrum component and disfavour the dual AGN, consistent with this entry by a different route (radio spectra rather than lens geometry and X-ray absorption). This entry tests the published dual-AGN claim; it does not claim a discovery.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25104373
---

## Evidence
- Lens models (isothermal and power-law, 2002 and 2016 VLBI positions) that reproduce all four radio components to the 3 mas positional floor, with enforced arc multiplicity and image-plane checks, fit the image positions equally well from about 25 pc to more than 1 kpc; the power-law best fit lies at 166 pc, but models from 20 to 830 pc lie within Δ(-2 ln P) = 1.6 of it.
- Reproduction first: the published X-ray fits of the two emitters (C: Γ 2.34 vs 2.54, N_H 70 vs 72 × 10²² cm⁻²) and the He II/C III] difference in image C (about 4.4-5.2σ) are reproduced from the public data before any step is tested.
- The step from absorption to a second nucleus is tested directly: under a common photon index A+B carries the same column as C, and C's 3σ minimum column is what host gas supplies.

## Measured
- Two lens families fitted to the same data give median separations of 91 pc (isothermal; 68%: 38-179) and 620 pc (power law; 68%: 276-1038); reweighting to other priors moves them further.
- Archival ALMA 224 GHz data show steep spectra in all images and limit a uniform absorbing screen with the best-fit column to about 0.7 kpc for 40 K dust.
- Narrow Fe Kα in C: EW < 0.67 keV (rest, 90%).

## Inferred
- The 175 pc separation follows from the lens-model priors, not from the image positions.
- A single AGN with a compact absorber remains allowed; the second nucleus is not established, and not excluded.

## Confidence
The flat separation profile is computed from position-matched model samples (chains of 10-12 autocorrelation times; splitting the chains moves the medians by up to 14% and 22%). X-ray fits use Cycle 25/26 planning responses without CIAO reprocessing, and the positional floor is 3 mas; these limits are stated in the paper. AI agreement is not independent confirmation.

## Left out
No CIAO reprocessing of the Chandra data (planning responses, one combined response for all epochs).

## Open questions
- Multi-frequency VLBI spectra and core shifts of the image-C components (Stella 2026, a Bologna MSc thesis, reports only one flat-spectrum component from simultaneous multi-frequency VLBI); JWST NIRSpec IFU spectroscopy of image C (broad H-alpha would mark a second nucleus); a deep X-ray spectrum for Fe Kα (about 650 ks of Chandra in total for a 0.5 keV line).

## Skydex entries tested
None. No Skydex entry covers MG B2016+112 (searched by name and within 1 arcmin, Dec 11 2026).

## Reproduce
Method and numbers in the Zenodo paper: https://doi.org/10.5281/zenodo.25104373; code and result files are private and available on request.

## Corrections
