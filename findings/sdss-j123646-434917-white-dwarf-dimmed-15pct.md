---
id: sdss-j123646-434917-white-dwarf-dimmed-15pct
name: 'SDSS J123646.98+434917.8: a white dwarf dimmed 15% for weeks, caught independently by Gaia and ZTF'
short_description: White dwarf 840 light-years away dimmed 15% for at least six weeks in 2018, seen by Gaia and ZTF
subtitle: DA white dwarf · 258 pc · 2018 dimming to 0.845 of normal for ≥43 d (probably 105–133 d) · Gaia DR4 ~7σ per visit + ZTF 4.7–5.5σ
claim: 'In mid-2018 the DA white dwarf SDSS J123646.98+434917.8 (Gaia DR4 1540632634823343232, 258 pc) dimmed by about 15% for at least 43 d (a low later Gaia visit suggests 105–133 d in all), recorded independently by Gaia DR4 (two visits 7.8σ and 7.6σ below the baseline visits) and ZTF (4.7–5.5σ with formal errors) while comparison stars in the same exposures stayed flat; a new occultation candidate, with circumstellar material the most plausible but unproven cause.'
claim_type: new discovery (occultation candidate)
kind: white-dwarf-dimming
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
coords:
  ra_deg: 189.19559029
  dec_deg: 43.82151447
  epoch_mjd: 57936.375
identifiers:
- SDSS J123646.98+434917.8
- Gaia DR4 1540632634823343232
- doi:10.5281/zenodo.25104233
images:
  figure: findings/assets/sdss-j123646-434917-white-dwarf-dimmed-15pct/figure.webp
  figure_caption: 'Relative flux of Gaia DR4 1540632634823343232: Gaia G transits (circles) and nightly ZTF g (squares) and r (triangles) means. (a) 2014–2025. (b) The 2018 event; dashed line: mean of the 6 dimmed Gaia transits (0.845). Light grey: last normal to first recovered epoch; darker grey: demonstrated full depth.'
  fov_arcsec: 36
  survey: auto
summary_rows:
- label: depth
  value: 15 ± 1% (0.845 ± 0.014 of normal)
  dim: 6 Gaia transits in 2 visits 22 d apart
- label: duration
  value: ≥ 43 d at full depth
  dim: probably 105–133 d in all; ingress ≤ 10 d; egress unobserved
- label: Gaia DR4
  value: 7.8σ and 7.6σ per visit
  dim: against 43 baseline visits; both fields of view, two scan angles
- label: ZTF
  value: +0.148 ± 0.027 mag (15 of 15 epochs faint)
  dim: 5.5σ formal; g 4.9σ, r 2.8σ against empirical scatter
- label: controls
  value: 4 Gaia neighbours flat
  dim: same exposures, |z| < 1.2
- label: star
  value: DA white dwarf, 9.6–9.7 kK
  dim: G = 19.42 · 258 ± 11 pc (840 ly)
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch photometry (ESA Gaia archive); ZTF g and r light curves (IRSA); SDSS eBOSS spectrum; CatWISE2020; SPHEREx. Full method and numbers: doi:10.5281/zenodo.25104233.'
credit:
  observed_by: ESA Gaia (DPAC); Zwicky Transient Facility; SDSS eBOSS
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'Varun Mathur. The star is a known white dwarf (Gentile Fusillo et al. 2021); Gaia DR4 flags it as an unclassified variable. No prior report of the dimming was found.'
data:
  survey: Gaia DR4 + ZTF
  release: Gaia DR4 (Dec 2026); ZTF public light curves
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - ADS full text (all identifiers; positive controls recovered), SIMBAD, VSX, OpenAlex full text, Zenodo metadata
  - Gaia DR4 white-dwarf fading and dipper archives of Vander Galien (2026) and Devine (2026); the release of Ortiz Diez (2026)
  - Guidry et al. 2021; Bhattacharjee et al. 2025; van Roestel et al. 2026, arXiv:2609.08923
  - Skydex existing findings (including the white-dwarf dimming entries of H. Wasserbaech)
  - SIMBAD GALEX J123646.9+434917 (WD*, this star); NED WISEA J123646.93+434920.7 (object type *, SDSS position of this star); ALeRCE ZTF20abatybs (one alert on 2020-05-28, 3.4" away, not the 2018 event)
  result: 'No report of this star''s variability found as of 2026-12-11. Gaia DR4 flags it only as an unclassified variable. The event is shallower than the six one-off obscuration events of van Roestel et al. (2026) (25–100%), whose search required ≥5σ fades on three occasions. Comparable events on other white dwarfs: ZTF J0139+5245, SBSS 1232+563, GALEX J2352−5458 (Ortiz Diez 2026). Skydex entries tested: none.'
reported_to: Zenodo preprint doi:10.5281/zenodo.25104233 (2026-12-11).
---

## Evidence
- After normal flux on MJD 58279.3, six Gaia transits measured 0.81–0.88 of baseline (mean 0.845 ± 0.014) in two visits 22 d apart, 7.8σ and 7.6σ below the 43 baseline visit means, across 3 scans, both fields of view and two scan angles; the second visit spans 7.8 h at constant depth.
- In MJD 58286–58340 all 15 ZTF offsets are positive: Δg = +0.151 ± 0.037, Δr = +0.144 ± 0.040, combined +0.148 ± 0.027 mag. None of 10,000 baseline windows subsampled to the event's epoch counts reaches it.
- Four Gaia neighbours (G = 18.8–19.4, ≤4′) are flat in the same ZTF exposures; against their median the white dwarf is fainter in all 15.

## Measured
- Full depth MJD 58294–58337.5 (≥43 d); normal on MJD 58282–58284, so ingress took ≤10 d. On MJD 58398 Gaia measured 0.959 (2.2σ), so the event may have lasted 105–133 d; normal (0.989 ± 0.013) by MJD 58417.
- g/r depth ratio 1.05 ± 0.36, consistent with grey or ISM-like extinction. No repeat in 2018–2025.

## Inferred
- A blend is unlikely (RUWE 1.01, no multi-peak windows, nearest Gaia source 15″, clean pre-event DA spectrum); the star is cooler than the ZZ Ceti strip, and no intrinsic mechanism is known.
- Occultation by extended material is the simplest explanation (a solid body would cross the star in about 34 min even at 5 au): close-in debris near the tidal-disruption radius, or a cloud at 1.7–5 au, possibly a circumplanetary disc.

## Confidence
Computed: the event is detected independently by two instruments at the significances above. The cause is a judgment call: occultation by circumstellar material is the most plausible but unproven. AI agreement is not independent confirmation.

## Left out
Gaia BP/RP (too noisy for colour). The egress is unobserved (no Gaia or ZTF data between MJD 58337.5 and 58398).

## Open questions
- A high-S/N blue spectrum from an 8–10 m telescope (Ca II K, accreted metals); JWST/MIRI photometry (warm dust); continued photometry for a repeat; high-resolution imaging to exclude a blend.

## Skydex entries tested
None. No Skydex entry covers this star (internal dedup: 0 matches). Other Skydex white-dwarf dimming entries (for example kuv-21168-7338, phl-1494, mct-0413-4029) concern different stars and are not tested here.

## Reproduce
Full method and numbers in the Zenodo paper: https://doi.org/10.5281/zenodo.25104233.

## Corrections
