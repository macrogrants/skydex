---
id: three-gaia-white-dwarf-dipper-lookalikes-are-eclipsing-binaries
name: Three white dwarfs that mimic dust "dippers" in Gaia data are known eclipsing binaries
short_description: Three white dwarfs that look like dust-dimmed dippers in Gaia DR4 are known eclipsing binaries
subtitle: ZTF J0720+6439 (45.2 min) · ZTF J1027+6726 (94.9 min) · ZTF J0045+5034 (6.88 h) · Gaia DR4 + ZTF ephemerides · check eclipse catalogues first
batch_count: 3
claim: 'Three white dwarfs that mimic dippers in Gaia DR4 epoch photometry (flagged by my own first-pass DR4 search) are known eclipsing binaries, folded here on joint Gaia DR4 + ZTF ephemerides with period errors of 0.6–19 × 10⁻⁹ d: the published double white dwarf ZTF J0720+6439, ZTF J1027+6726 from the ZTF eclipsing white-dwarf catalogue, and the published ZTF J0045+5034; at least 4 of the 23 survivors with ZTF coverage of a public DR4 fading search are known eclipsing binaries.'
claim_type: correction (known eclipsing binaries mimicking dipper candidates)
kind: white-dwarf-eclipsing-binary
moving: false
discoverer: Varun Mathur (@twobitapps)
discovered_date: '2026-12-11'
viewer: figure
coords:
  ra_deg: 110.01241280
  dec_deg: 64.66319326
  epoch_mjd: 57388.0
identifiers:
- Gaia DR4 1101298609049180672
- Gaia DR4 1072145131254497920
- Gaia DR4 414813439007636352
- ZTF J0720+6439
- ZTF J1027+6726
- ZTF J0045+5034
- MGAB-V3362
- doi:10.5281/zenodo.25104258
images:
  figure: findings/assets/three-gaia-white-dwarf-dipper-lookalikes-are-eclipsing-binaries/figure.webp
  figure_caption: 'Gaia DR4 G (black squares) and ZTF g (green) and r (orange triangles) light curves of the three white dwarfs, folded on joint Gaia + ZTF ephemerides. Top: full orbit; the isolated deep Gaia "dips" all fall in eclipse. Bottom: primary eclipse in minutes from mid-eclipse, with the fitted model for ZTF g.'
  fov_arcsec: 36
  survey: auto
summary_rows:
- label: ZTF J0720+6439
  value: P = 0.0314116871(6) d (45.23 min)
  dim: published double white dwarf (van Roestel et al. 2025); 6 Gaia transits in the 97-s eclipse
- label: ZTF J1027+6726
  value: P = 0.065899352(4) d (94.90 min)
  dim: in the ZTF eclipsing white-dwarf catalogue; late-M companion favoured over a brown dwarf
- label: ZTF J0045+5034
  value: P = 0.286580892(19) d (6.878 h)
  dim: known (MGAB-V3362; Ren et al. 2023; Steen et al. 2024); DR4 EB table lists 2.0000 P
- label: fading-search check
  value: ≥ 4 of 23 ZTF-covered survivors are known EBs
  dim: 11 of 148 vetted sources match the catalogue explorer (2″); none of the 6 final candidates
- label: eclipse timing
  value: ±13 s departures (ZTF J0045+5034)
  dim: 1.9–3.2σ in ZTF alone, by error model
reproduce:
  command: null
  files: []
  repo: null
  data_inputs: 'Gaia DR4 epoch photometry (ESA Gaia archive); ZTF light curves (IRSA); ZTF eclipsing white-dwarf catalogue explorer (van Roestel 2026); public DR4 fading search (Vander Galien 2026, Zenodo 24878053). Full method and numbers: doi:10.5281/zenodo.25104258.'
credit:
  observed_by: ESA Gaia (DPAC); Zwicky Transient Facility
  measured_by: Varun Mathur (analysis with Claude via Claude Code)
  found_by: 'All three eclipsing binaries were already known: ZTF J0720+6439 (van Roestel et al. 2025), ZTF J1027+6726 (ZTF eclipsing white-dwarf catalogue, van Roestel 2026) and ZTF J0045+5034 (Ren et al. 2023; Steen et al. 2024; van Roestel 2026; VSX MGAB-V3362). A public DR4 fading search (Vander Galien 2026) flagged the first two as "Likely unlisted narrow eclipsing binaries". Gaia-anchored ephemerides, the period alias in the DR4 eclipsing-binary table, the companion analysis of ZTF J1027+6726 and the fading-search cross-match by Varun Mathur.'
data:
  survey: Gaia DR4 + ZTF
  release: Gaia DR4 (Dec 2026); ZTF public light curves
  usage_rules: Public data; acknowledgements in the Zenodo paper
known_check:
  date: '2026-12-11'
  sources:
  - van Roestel et al. 2025, arXiv:2505.15580; van Roestel 2026, ZTF eclipsing white-dwarf catalogue (Zenodo 15007293) and public explorer
  - Ren et al. 2023; Steen et al. 2024; AAVSO VSX (MGAB-V3362)
  - Vander Galien 2026 (Zenodo 24878053; github.com/CraigVG/wd-fading-gaia-dr4), its 148 vetted sources and 42 survivors
  - Skydex existing findings, searched by Gaia DR4 ID, ZTF name and position for the three white dwarfs and the 11 catalogue-matched fading-search sources
  - 'OpenAlex (ZTF J0720+6439: van Roestel et al. 2025 and population papers; ZTF J0045+5034: Ren et al. 2023); ALeRCE ZTF18acaocmi and NED GALEXASC J072002.92+643947.3 (ZTF J0720+6439''s own alerts and catalogue entry, no NED object type)'
  result: 'All three are known eclipsing binaries; none of the three dipper candidates is new. The fading search labels two of them as probable unlisted eclipsing binaries, but they are listed. Skydex entries tested: none (no Skydex entry covers these objects).'
reported_to: Zenodo preprint doi:10.5281/zenodo.25104258 (2026-12-11).
---

## Evidence
- Folded on joint Gaia DR4 (from 2014.8) + ZTF ephemerides, every isolated deep Gaia transit falls inside an eclipse (6 for ZTF J0720+6439, 4 for ZTF J1027+6726, 3 for ZTF J0045+5034).
- Model: trapezoidal primary and secondary eclipses plus two or three orbital harmonics, integrated over each exposure, with per-dataset depths, harmonics and white-noise jitter; period errors are the largest of the full-fit Δχ² = 1 interval and line fits to seasonal eclipse times.
- The ephemerides agree with the published ones: ZTF J0720+6439 at 0.9σ; ZTF J1027+6726 catalogued period 5.7 × 10⁻⁹ d longer (1.4σ); for ZTF J0045+5034 the catalogued period is 77 × 10⁻⁹ d longer, and the 2018–2023 ZTF seasons alone give 41 ± 8 × 10⁻⁹ d longer.

## Measured
- ZTF J0720+6439: G depth 0.41 ± 0.02, secondary 0.076 ± 0.009; 8 seasonal eclipse times scatter by 3 s rms, so the Gaia and ZTF clocks agree.
- ZTF J1027+6726: 2.6-min eclipse (2.5–3.1) removing 0.43 of the flux in G and 0.42 in g; no secondary (S < 0.035 in G, 2σ); reflection semi-amplitude 4.5 ± 0.2% in G and 1.8 ± 0.4% in g.
- ZTF J0045+5034: eclipse removes 0.66 of the flux in G; seasonal eclipse times depart by up to ±13 s (ZTF alone χ²/ν = 18/4; 1.9–3.2σ by error model); the Gaia DR4 eclipsing-binary table gives 2.0000 P because Gaia's 3 deep in-eclipse transits all fall in odd cycles, while the short-timescale table has the true period.

## Inferred
- ZTF J1027+6726: a blackbody irradiation model gives ≤1.0% (G) for a ≤0.10 R☉ brown dwarf but 3.4–4.9% for a 0.15–0.18 R☉, 2800–3000 K M dwarf, so a late-M companion near the Roche limit (≲0.18 R☉) is favoured over a brown dwarf (best case still 1.7σ low in g).
- Sparse Gaia sampling turns short eclipses into isolated dips that mimic debris transits; dipper candidates should be folded on strict periods and cross-matched with eclipsing white-dwarf catalogues before any debris interpretation.

## Confidence
The identifications are certain (positional matches to published and catalogued eclipsing binaries, with the Gaia dips falling in eclipse). The ZTF J0045+5034 timing variation is marginal (1.9–3.2σ); the ZTF J1027+6726 companion type is a model-dependent preference. AI agreement is not independent confirmation.

## Left out
The DESI DR1 spectrum of ZTF J1027+6726 (TARGETID 39633467478116955) was not examined. 19 of the 23 ZTF-covered fading-search survivors lie south of the catalogue explorer's −28° limit, so the count of known eclipsing binaries is a lower limit.

## Open questions
- The DESI DR1 spectrum or phase-resolved red spectroscopy of ZTF J1027+6726 over one 95-min orbit: M-dwarf bands confirm a late-M companion; their absence at high S/N favours a brown dwarf.
- Continued eclipse timing of ZTF J0045+5034.

## Skydex entries tested
None. No Skydex entry covers these three white dwarfs or the 11 catalogue-matched sources of the fading search (searched by Gaia DR4 ID, ZTF name and position).

## Reproduce
Full method and numbers in the Zenodo paper: https://doi.org/10.5281/zenodo.25104258.

## Corrections
