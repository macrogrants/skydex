---
id: ztf-j0328-1219-jwst-warm-silicate-dust
name: 'ZTF J0328−1219: JWST finds warm silicate dust around a white dwarf with transiting debris'
short_description: JWST sees a dead star's debris glowing at 12 times the star's own brightness in warm silicate dust
subtitle: Debris-transiting white dwarf · 43.4 pc · JWST MIRI LRS + NIRSpec, 2026 Feb 7 · 10 µm silicate emission · 4.6 µm glow up since WISE
claim: 'Public JWST spectra (DDT program 12507, PI S. Xu) of the debris-transiting white dwarf ZTF J0328−1219, taken on 2026 February 7 during an active transit phase, show its first reported mid-infrared excess (as far as I can find), including 10 µm silicate emission: at 9.5–11.5 µm the system is 11.8–13.2 times the photosphere, and at 4.6 µm it is 1.6–1.7 times its 2010–2024 WISE level (>4.3σ), so its 4.6 µm dust emission at least doubled (2σ).'
claim_type: new discovery (first reported mid-infrared excess of a known debris-transiting white dwarf)
kind: white-dwarf-debris-disk
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
coords:
  ra_deg: 52.14015070
  dec_deg: -12.32930322
  epoch_mjd: 57388.0
identifiers:
- ZTF J0328-1219
- Gaia DR3 5161807767825277184
- doi:10.5281/zenodo.25104176
images:
  figure: findings/assets/ztf-j0328-1219-jwst-warm-silicate-dust/figure.webp
  figure_caption: '(a) JWST MIRI LRS (black) and NIRSpec (grey) of ZTF J0328−1219 on 2026 Feb 7 against the pure-He white-dwarf photosphere (dashed blue), with a warm olivine-grain model (orange), the 700 K continuum (dotted), the MIRI F560W image (star) and WISE (green). (b) Ratio to the photosphere: up to 11.8–13.2 at 9.5–11.5 µm.'
  fov_arcsec: 36
  survey: auto
summary_rows:
- label: mid-IR excess
  value: 11.8–13.2× the photosphere
  dim: at 9.5–11.5 µm (MIRI LRS); 2.3–2.5× at 5–6 µm
- label: silicate feature
  value: peak 9.94–10.03 µm
  dim: 1.86–1.93× the ≈700 K continuum
- label: 4.6 µm brightening
  value: 1.6–1.7× the 2010–2024 WISE level
  dim: '>4.3σ; dust emission at least doubled (2σ), best estimate 5–9×'
- label: dust luminosity
  value: L_IR/L⋆ ≈ 1%
  dim: 0.57% within 5–12.9 µm
- label: grains
  value: olivine-like preferred (tentative)
  dim: preference depends on the assumed grain temperature
- label: distance
  value: 43.4 pc (140 ly)
  dim: Gaia DR3 parallax
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'JWST DDT program 12507 MIRI LRS level-3 spectrum, MIRI F560W acquisition image and NIRSpec PRISM series (MAST); CatWISE2020, AllWISE and NEOWISE (IRSA); Gaia DR3; 2MASS. Full method and numbers: doi:10.5281/zenodo.25104176.'
credit:
  observed_by: JWST (DDT program 12507, PI S. Xu); WISE/NEOWISE; Gaia; 2MASS
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'System and its transiting debris discovered by Vanderbosch et al. (2021). JWST data from DDT program 12507 (PI S. Xu); Guidry et al. (2026) suggested olivine-rich debris, proposed an infrared brightening as a collisional-cascade signature and announced the program team''s own JWST study. Mid-infrared excess, silicate feature and 4.6 µm brightening measured by Varun Mathur from the public data.'
data:
  survey: JWST DDT 12507 + WISE
  release: JWST public data (MAST, 2026); CatWISE2020; NEOWISE
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - Vanderbosch et al. 2021 (discovery; WISE W1/W2 photospheric)
  - Xu et al. 2020; Bhattacharjee 2025 (listed as a transiting system without an excess)
  - Guidry et al. 2026, arXiv:2611.13136 (program team; own JWST study announced)
  - Korth et al. 2026, RNAAS, doi:10.3847/2515-5172/ae9e29 (i-band photometry 2023-24)
  - ADS full text and arXiv API (Dec 11); OpenAlex (31 works naming ZTF J0328-1219)
  - ALeRCE/ZTF alert objects ZTF18abycutn, ZTF19acyodrd (this star); NED WISEA J032833.57-121945.4 (this star's AllWISE detection, no object type)
  - Skydex existing findings
  result: 'Known debris-transiting white dwarf (Vanderbosch et al. 2021); WISE W1/W2 were found photospheric and AllWISE W3/W4 are non-detections. No published analysis of the JWST 12507 data was found; the program team has announced its own study (Guidry et al. 2026). Later optical work (Gary & Kaye 2024; Korth et al. 2026) and the ZTF alert streams concern the transits only. The mid-infrared excess and silicate emission are, as far as I can find, the first reported for this star. Skydex entries tested: none.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25104176 (2026-12-11).
---

## Evidence
- MIRI LRS (19 min, 2026 Feb 7) rises from 2.3–2.5 times the photosphere at 5–6 µm to 11.8–13.2 at 9.5–11.5 µm; the silicate feature peaks at 9.94–10.03 µm in the combined spectrum and in each nod.
- The F560W acquisition image gives 109–119 µJy against the LRS 113 µJy; even its lowest value is 2.0 times the photosphere, an independent detection of the excess.
- At 4.6 µm the 2026 system (MIRI continuum 119–120 µJy; sky-corrected NIRSpec 127 µJy) is 1.6–1.7 times CatWISE2020 (74 ± 4 µJy) and the constant 2014–2024 NEOWISE mean (75 ± 5 µJy): >4.3σ for both instruments with 11% calibration terms.

## Measured
- Feature 1.86–1.93 times a 700 K (690–720 K) continuum, carrying 9.0 × 10⁻¹⁵ erg s⁻¹ cm⁻²; L_IR/L⋆ ≈ 1% (0.57% within 5–12.9 µm).
- Dust excess at 4.6 µm rose from 7 ± 4 to 52 µJy (baseline photosphere); at least 1.9–2.9-fold across photospheres (2σ), most likely 5–9-fold.
- Same-visit NIRSpec dips are 0.7 times as deep at 1.5–2.4 µm as grey occultation predicts (23 bins), suggesting micron-sized grains.

## Inferred
- Optically thin or vertically extended dust (a flat, opaque, edge-on disk emits little). Blackbody grains at 700 K would orbit at 0.6 R☉, inside the 2.0–2.2 R☉ transit orbits.
- The brightening is consistent with the collisional-cascade signature suggested by Guidry et al. (2026). Warm amorphous olivine-composition grains fit better than pyroxene, but with a free grain temperature the advantage drops and reverses for some sizes, so the composition is tentative.

## Confidence
The excess and the feature are measured at high significance; the 4.6 µm brightening is >4.3σ with stated calibration terms (2.7σ against AllWISE alone). The mineralogy is a judgment call. AI agreement is not independent confirmation.

## Left out
MIRI LRS beyond 12.9 µm (flux collapses; uncertain by ±30–48% beyond 11.5 µm). The transit analysis is left to the program team.

## Open questions
- A second 19-min MIRI LRS epoch ≳1 yr later: a change above ≈20% at 10 µm means a transient cascade, no change a long-lived disk.
- SPHEREx 2025–2026 4–5 µm photometry binned to ≈100 µJy can date the onset; a spectrum with a dedicated background exposure can test the 11.3 µm forsterite band.

## Skydex entries tested
None. No Skydex entry covers ZTF J0328−1219 (internal dedup: 0 matches); the paper tests no Skydex claim.

## Reproduce
Full method and numbers in the Zenodo paper: https://doi.org/10.5281/zenodo.25104176.

## Corrections
