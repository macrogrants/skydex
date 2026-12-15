---
id: rsg-m33-lmc-great-dimmings-2026
name: "2MASS J01340055+3029508"
batch_count: 2
short_description: "Two unreported Betelgeuse-like Great Dimmings in confirmed M33 and LMC red supergiants (ZTF DR24 & Gaia DR3)"
claim: "Archival screening of 5,277 confirmed red supergiants across Gaia DR3 and single-OID ZTF DR24 identifies two unreported Tier-1 Betelgeuse-like episodic Great Dimming candidates with simultaneous color reddening and zero overlap with existing Skydex findings: non-periodic M33 K/MI RSG 2MASS J01340055+3029508 (Δr = +1.03 mag, 173 d, Δ(r-i) = +0.262 mag, p = 3.63e-7) and LMC M-type RSG SV* HV 5961 (Gaia DR3 4660280176112064512; ΔG = +1.00 mag, 157 d, +0.38 mag 30-day-binned sinusoid residual, Δ(BP-RP) = +0.338 mag, p = 3.53e-4)."
claim_type: new discovery
kind: red-supergiant-episodic-dimming
moving: false
hunt: episodic-mass-ejections-massive-stars
discoverer: "Ricardo Pinho (@rpinho)"
discovered_date: "2026-12-15"

viewer: figure
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 30
  survey: auto
  blink_surveys: ["dss2", "unwise"]
  scale_label: "10\" (~41 pc at M33 840 kpc)"
  figure: "findings/assets/rsg-m33-lmc-great-dimmings-2026/figure.webp"
  figure_caption: "Left: ZTF DR24 zr/zi light curve, simultaneous r-i reddening (p = 3.63e-7), and flat Lomb-Scargle periodogram (LS = 0.152) for M33 RSG 2MASS J01340055+3029508. Right: Gaia DR3 G/BP/RP light curve, 30-day binned BP-RP reddening, and CMD trajectory for LMC RSG SV* HV 5961."

coords:
  ra_deg: 23.502188
  dec_deg: 30.497525
  epoch_mjd: null

identifiers:
  - "2MASS J01340055+3029508"
  - "ZTF20achlhbk"
  - "SV* HV 5961"
  - "Gaia DR3 4660280176112064512"

summary_rows:
  - label: lead event (M33)
    value: "2MASS J01340055+3029508"
    dim: "Δr = +1.03 mag, 173 d, LS = 0.152"
  - label: M33 reddening
    value: "Δ(r - i) = +0.262 mag"
    dim: "Mann-Whitney p = 3.63e-7 (2nd ZTF zi OID confirms)"
  - label: LMC event
    value: "SV* HV 5961"
    dim: "ΔG = +1.00 mag, 157 d, +0.38 mag binned resid"
  - label: LMC reddening
    value: "Δ(BP - RP) = +0.338 mag"
    dim: "30-d binned p = 3.53e-4 (5 clean core/egress bins)"
  - label: sample screened
    value: "5,277 confirmed RSGs"
    dim: "4,213 LMC/SMC (Gaia DR3) + 1,064 Dec>-30° (ZTF)"
  - label: archive & DOI
    value: "10.5281/zenodo.25243217"
    dim: "Independently checked (CLEAN_ROOM referee)"

reproduce:
  command: "pytest -v tests/test_great_dimming_pipeline.py && python src/vet_candidates.py"
  files:
    - path: "findings/code/rsg-m33-lmc-great-dimmings-2026/vetted_candidates.json"
      label: "Quantitative vetting metrics for Tier-1 candidates, Tier-2 candidate, and vetoed LPV controls"
    - path: "findings/code/rsg-m33-lmc-great-dimmings-2026/vet_candidates.py"
      label: "Lomb-Scargle, sinusoid-residual, and Mann-Whitney color-reddening vetting script"
  repo: "https://github.com/rpinho/rsg-great-dimmings-2026"
  data_inputs: "VizieR Gaia DR3 I/358/varisum & I/355/epphot; Yang et al. (2021) LMC RSGs (J/A+A/646/A141); Yang et al. (2020) SMC RSGs (J/A+A/639/A116); Messineo & Brown (2019) MW RSGs (J/AJ/158/20); SIMBAD confirmed s*r RSGs; IRSA ZTF DR24 Lightcurve API."

credit:
  observed_by: "Zwicky Transient Facility (ZTF DR24) and ESA Gaia mission (DR3)."
  measured_by: "Ricardo Pinho (@rpinho); directed by Ricardo Pinho with AI agents (Gemini / Antigravity)"
  found_by: "Ricardo Pinho (@rpinho)"

data:
  survey: "ZTF DR24 + Gaia DR3"
  release: "ZTF DR24; Gaia DR3 (I/358/varisum, I/355/epphot)"
  usage_rules: "Public open-access IRSA ZTF DR24 and CDS VizieR Gaia DR3 archives."

known_check:
  date: "2026-12-15"
  sources:
    - "SIMBAD confirmed RSG catalog snapshot (otype, spectral type, reference counts; live CDS SIMBAD returned HTTP 404 on 2026-12-15)"
    - "arXiv API full-text search (0 entries for J01340055+3029508, HV 5961, and 4660280176112064512)"
    - "Skydex existing findings catalog including rsg-five-galaxy-episodic-dimmings (PR #1693, 14 RSGs)"
  result: "Both Tier-1 targets are catalogued red supergiants with zero prior reports of Betelgeuse-like episodic Great Dimmings in arXiv/literature and zero target overlap with rsg-five-galaxy-episodic-dimmings (PR #1693) or any other Skydex finding."

reported_to: "not yet"
---

## Evidence

- **Systematic multi-survey screening of 5,277 confirmed RSGs.** We screened 4,213 confirmed LMC/SMC RSGs (Yang et al. 2021 `J/A+A/646/A141` + Yang et al. 2020 `J/A+A/639/A116`) via VizieR Gaia DR3 `I/358/varisum` and `I/355/epphot` (211 variable RSGs with `dGmag >= 0.5 mag`) and 1,064 confirmed SIMBAD `s*r` RSGs at `Dec > -30°` via the IRSA ZTF DR24 Lightcurve API (strictly single-OID per filter, `catflags == 0`, `magerr < 0.25`, `med_mag >= 12.2`; 95 clean unsaturated light curves).
- **`2MASS J01340055+3029508` (M33 confirmed `K/MI` RSG, `RA = 23.502188°`, `Dec = +30.497525°`):**
  - Exhibits a completely non-periodic (`LS max power = 0.152` across `50–1200 d`), 172.8-day Great Dimming in Aug 2023 – Feb 2024 (`MJD 60149–60322`; `N = 43` clean `zr` epochs in `MJD 60120–60350`, all `catflags == 0`, `magerr <= 0.191`, `limitmag = 20.06–20.92` fainter than all detections) reaching `Δr = +1.03 mag` (`max zr = 19.994` vs median `18.965`, `resid_dip_max = +0.961 mag`).
  - PSF shape is stable between baseline (`sharp = -0.045`, `chi = 0.744`) and in-dip (`sharp = -0.061`, `chi = 0.758`), with lower median airmass in-dip (`1.182` vs `1.832`).
  - Highly significant simultaneous color reddening: `Δ(r - i) = +0.262 mag` median (`+0.48 mag` peak; Mann-Whitney `p = 3.63e-7` for `dt <= 5 d`; `Δ(r - i) = +0.289 mag`, `p = 2.68e-4` even at strict `dt <= 1.0 d`).
  - **Independent ZTF field confirmation:** A separate ZTF `zi` field/CCD (`OID 1648311400029419`, `N = 40`, `4` in-dip) independently detects the exact same 2023–2024 fade (`med_out = 18.140` to `med_in = 18.509`, `max_in = 18.805`), ruling out single-CCD or reference-image artifacts.
- **`SV* HV 5961` (`Gaia DR3 4660280176112064512`, `Yang21_LMC_142832`, LMC confirmed `M`-type RSG, `RA = 83.920176°`, `Dec = -66.689114°`, `Ks = 8.179`, `M_Ks ≈ -10.32`):**
  - Exhibits a 157.2-day Great Dimming in May – Oct 2016 (`Gaia TimeG = 2272.0–2429.2`, `7` high-S/N transits with `RFG = 305–759`) reaching `ΔG = +1.00 mag` below median (`12.644` vs `11.646`; `+1.39 mag` peak-to-trough), deepening a single pulsation minimum by `+0.50 mag` beyond the prior cycle (`t = 1846`) before returning to a flat post-dimming plateau (`t = 2464–2677`).
  - **EPSL-debiased 30-day binned audit:** Removing the 123-transit 2014 Ecliptic Pole Scanning Law (EPSL) cluster via 30-day binning (`31` independent bins) yields `LS = 0.794` at `P = 508.2 d` with `resid_dip_max = +0.381 mag` (`+0.482 mag` unbinned at `537 d`) and simultaneous reddening `Δ(BP - RP) = +0.300 mag` (`p = 0.0177`, all 6 dimming bins) / `+0.338 mag` (`p = 3.53e-4`, 5 clean core/egress bins excluding the single noisy `RP` ingress point at `t = 2272.0`; unbinned `Δ(BP - RP) = +0.363 mag`, `p = 5.41e-4`).
- **Synthetic & live controls (`pytest`, 5/5 passing):** 100% recovery of an injected asymmetric 1.15-mag, 155-day Betelgeuse dip with reddening (`ls_peak < 0.45`, `resid_dip_max >= 0.90`, `p < 1e-4`), clean veto of a synthetic 380 d Mira (`ls_peak > 0.85`, `resid_dip_max < 0.25`), and clean veto of periodic LMC RSG `LHA 120-S 26` (`LS = 0.839`, `resid_dip_max = 0.178 mag`, `Δ(BP - RP) = -0.041`).

## Measured

| Target | Galaxy | Survey | Coordinates (ICRS deg) | Med Mag | Max Dip (mag) | Dur (d) | LS Peak (Period) | Resid Dip (mag) | Reddening (`p`-value) |
|---|---|---|---|---:|---:|---:|---|---:|---|
| **`2MASS J01340055+3029508`** | M33 (`K/MI`) | ZTF DR24 | `23.502188, +30.497525` | `zr = 18.965` | **+1.029** | **172.8** | **0.152** (non-per) | **+0.961** | `Δ(r-i) = +0.262` (`3.63e-7`, `dt<=5d`; `2.68e-4`, `dt<=1d`) |
| **`SV* HV 5961`** (`Gaia DR3 4660280176112064512`) | LMC (`M`, `M_Ks ≈ -10.32`) | Gaia DR3 | `83.920176, -66.689114` | `G = 11.646` | **+0.998** | **157.2** | 0.669 (537 d) / 0.794 (508 d binned) | **+0.482** / **+0.381** (binned) | `Δ(BP-RP) = +0.363` (`5.41e-4` unbinned; `3.53e-4` 5 clean 30-d bins) |

## Inferred

- Both events exhibit the defining photometric signatures of Betelgeuse-like episodic surface mass ejections: 150–175 day asymmetric optical fading (`~1.0 mag` below baseline) accompanied by statistically significant simultaneous reddening consistent with photospheric cooling (TiO deepening) and/or newly condensed circumstellar silicate dust.
- `SV* HV 5961` closely mirrors Betelgeuse's 2019–2020 Great Dimming geometry, where an episodic dust/cooling event deepened a single fundamental pulsation minimum (`~508–537 d` cycle) by `+0.50 mag` beyond the preceding cycle before recovering.

## Confidence

High confidence that both Tier-1 candidates are real, non-artefactual, strongly reddened episodic dimming events in confirmed red supergiants (`independently checked` via blind `CLEAN_ROOM` referee audit; not peer-reviewed). Because contemporaneous spectroscopy or high-resolution mid-IR dust imaging has not yet been obtained, we classify both as high-confidence **episodic Great Dimming candidates**.

## Left out

- **Tier-2 candidate `2MASS J01331427+3029527`** (M33, `RA = 23.309463°`, `Dec = +30.497980°`): Excluded from the Tier-1 batch count due to moderate long-period power (`LS = 0.614`, `P = 804 d`) and a single isolated `MJD 60930.44` outlier (`sharp = 0.437`), though it shows a coherent `Δr = +1.16 mag` dimming in `MJD 60100–60400` (`Δ(r - i) = +0.184 mag`, `p = 0.027`). Preserved in `vetted_candidates.json` and the GitHub/Zenodo archive.
- **Vetoed controls** (`LHA 120-S 26`, regular LPV; `SV* HV 1001`, no reddening + 1 bad-G/normal-RP glitch transit; `2MASS J01332139+3040453`, periodic `LS = 0.618` with no simultaneous color coverage) are excluded from the discovery count and documented in `REPORT.md`.

## Open questions

- Near-IR / mid-IR spectroscopy or archival JWST/Spitzer/HST imaging of M33 at `2MASS J01340055+3029508` would constrain newly condensed silicate dust mass and rule out a long-period dusty eclipsing companion.
- Full Gaia DR4 66-month epoch photometry and OGLE/ASAS-SN long-term monitoring of `SV* HV 5961` will test whether the May–Oct 2016 deepening was a singular episodic ejection and check for post-dimming pulsation mode switching.

## Reproduce

Full code, bundled archival light curves, `REPORT.md`, independent blind referee audit (`REFEREE.md`), and `pytest` regression/injection-recovery suite (5/5 passing) are archived at:
- GitHub: [https://github.com/rpinho/rsg-great-dimmings-2026](https://github.com/rpinho/rsg-great-dimmings-2026)
- Zenodo DOI: [https://doi.org/10.5281/zenodo.25243217](https://doi.org/10.5281/zenodo.25243217) (Concept DOI: `10.5281/zenodo.25243216`)

*Disclosure: Directed by Ricardo Pinho; analysis and blind referee check conducted with AI agents (Gemini / Antigravity). Not peer-reviewed.*

## Corrections

- 2026-12-15: Initial Skydex submission (incorporating blind `CLEAN_ROOM` referee audit edits: 30-day EPSL-debiased metrics for `SV* HV 5961`, secondary ZTF `zi` field confirmation for `2MASS J01340055+3029508`, and zero-overlap verification against `rsg-five-galaxy-episodic-dimmings`).
