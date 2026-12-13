---
id: desi-dr1-laser-line-search
name: "Laser-line search in one million single DESI DR1 spectra"
batch_count: 80
short_description: "No compelling evidence of a technosignature; 81 unexplained narrow lines on 80 stars vs ~19 expected from sky fibers"
claim: A pre-registered search for unresolved narrow emission lines (what a continuous laser aimed at us would leave) in 249 random DESI DR1 main-survey exposures (1,001,833 target spectra, 236,840 stellar-selected) finds no compelling evidence of a technosignature. 81 unexplained lines on 80 stellar-selected targets survive, against a sky-fiber reference mean of 19.3 (10.3–32.9). 47 of the 49 bright-star (G < 15) candidates come from three backup-program exposures (an observed concentration of uncertain origin); stars with 15 ≤ G < 20 match the sky reference; the faintest stars carry an excess that background or misclassified galaxies could explain, which is not proven. Four faint lines repeat in a second exposure and are listed as unexplained narrow-line candidates for follow-up.
claim_type: null-result
kind: laser-technosignature-null-result
moving: false
discoverer: Ricardo Pinho (@rpinho)
discovered_date: "2026-12-13"
viewer: data-plot
images:
  cutout: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  figure: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
  - "DESI TARGETID 39627803049591059 (z camera, 8012.0 Å, repeats)"
  - "DESI TARGETID 39627794556128565 (z camera, 8378.4 Å, repeats)"
  - "DESI TARGETID 39628465707682391 (z camera, 7847.2 Å, repeats)"
  - "DESI TARGETID 39627907630369844 (b camera, 4323.2 Å, marginal repeat)"
summary_rows:
  - label: sample
    value: "249 exposures; 1,001,833 target spectra"
    dim: "236,840 stellar-selected; 159,819 sky-fiber spectra as a partial false-positive reference"
  - label: unexplained lines, stellar-selected
    value: "81 lines on 80 targets"
    dim: "sky-fiber reference mean 19.3 (10.3–32.9); 223 confirmatory exposures: 77 on 76 vs 18.3"
  - label: G < 15
    value: "49 candidates, 47 in three backup exposures"
    dim: "all five bright-candidate exposures are the five longest-EFFTIME backup exposures; 2 in the 2,813 single-visit bright spectra elsewhere"
  - label: 15 ≤ G < 20
    value: "16 candidates vs 15.6 expected"
    dim: "consistent with the sky reference"
  - label: G ≥ 20
    value: "10 candidates vs 0.50 expected"
    dim: "large equivalent widths, low continuum S/N; galaxies plausible, not proven"
  - label: repeats
    value: "4 persistent of 16 testable"
    dim: "12 failed persistence, all bright; the 4323 Å case passes the rule barely"
  - label: injection recovery
    value: "plateau b 0.96 / r 0.64 / z 0.50 through the detector vetoes"
    dim: "about a third of strong stellar lines survive the later labels that were tested; no full-chain completeness is claimed"
  - label: nominal 10σ line flux
    value: "3.5 / 1.7 / 1.4 × 10⁻¹⁶ erg s⁻¹ cm⁻²"
    dim: "per-camera medians b / r / z; illustrative, not an upper limit"
viewer_data:
  plot:
    mode: scatter
    x_label: "Gaia G (bin centre)"
    y_label: "unexplained lines per 10⁴ stellar-selected spectra (y_ref: sky-fiber reference rate)"
    y_ref: 0.814
    series: [{"label": "all 249 exposures", "points": [[12.5, 24.403, 8.134], [13.5, 25.156, 5.771], [14.5, 15.539, 3.391], [15.5, 2.162, 0.967], [16.5, 0.306, 0.306], [17.5, 0.512, 0.295], [18.5, 0.467, 0.27], [19.5, 3.092, 1.546], [20.5, 16.234, 5.411], [22.0, 18.018, 18.018]]}, {"label": "without the three backup exposures", "points": [[12.5, 6.408, 4.531], [13.5, 0.0, 1.576], [14.5, 0.0, 0.899], [15.5, 0.0, 0.527], [16.5, 0.315, 0.315], [17.5, 0.529, 0.306], [18.5, 0.474, 0.274], [19.5, 3.092, 1.546], [20.5, 16.234, 5.411], [22.0, 18.018, 18.018]]}]
reproduce:
  command: "git clone https://github.com/rpinho/desi-laser-line-search-2026 && cd desi-laser-line-search-2026 && git checkout 3bf43d0 && sh run_all.sh"
  files:
    - path: findings/code/desi-dr1-laser-line-search/FREEZE.md
      label: Pre-registered method, frozen before any target spectrum was read (amendments in the repo's FREEZE_AMENDMENTS.md)
    - path: findings/code/desi-dr1-laser-line-search/final_candidates_stellar_final.csv
      label: "The 81 unexplained lines on 80 stellar-selected targets, with veto flags, repeat status, Gaia G and position"
    - path: findings/code/desi-dr1-laser-line-search/final_stellar_repeats.csv
      label: Forced S/N in other exposures of the same targets (persistence test)
    - path: findings/code/desi-dr1-laser-line-search/final_summary.json
      label: Counts, sky-fiber reference and conditional tests
    - path: findings/code/desi-dr1-laser-line-search/rate_vs_G.csv
      label: Rate by Gaia G, with and without the three backup exposures (the plot)
    - path: findings/code/desi-dr1-laser-line-search/brightness_split.json
      label: Brightness split and exposure concentration
    - path: findings/code/desi-dr1-laser-line-search/bright_by_exposure.csv
      label: Bright candidates per backup exposure, with EFFTIME and sky brightness
    - path: findings/code/desi-dr1-laser-line-search/gaia_candidates.csv
      label: Gaia DR3 cross-match (1″) of the candidate hosts
    - path: findings/code/desi-dr1-laser-line-search/inj_fullchain.json
      label: Partial injection recovery through some of the later labels
    - path: findings/code/desi-dr1-laser-line-search/limits_all.json
      label: Nominal 10σ line-flux scales and illustrative powers
  repo: "https://github.com/rpinho/desi-laser-line-search-2026 (commit 3bf43d0); DOI 10.5281/zenodo.25151007"
  data_inputs: "DESI DR1 iron cframe, sky and fibermap files for the 249 exposures in data/sample_order.csv (public, CC BY 4.0); per-exposure derived products in the Zenodo record; Gaia DR3 via the ESA TAP service"
credit:
  observed_by: "DESI Collaboration (Mayall 4 m telescope, Kitt Peak)"
  measured_by: "DESI spectroscopic pipeline, iron reduction (Guy et al. 2023)"
  found_by: "Ricardo Pinho (@rpinho), with Claude agents (analysis) and a separate blind AI referee (three rounds; round 3 ACCEPT)"
data:
  survey: "DESI"
  release: "Data Release 1 (iron)"
  usage_rules: "CC BY 4.0; DESI acknowledgment and DR1 citation (DESI Collaboration et al. 2026, AJ 171, 285) in the repo's ACKNOWLEDGMENTS.md"
known_check:
  date: "2026-12-12"
  sources:
    - "Reines & Marcy 2002 (PASP 114, 416); Tellis & Marcy 2015 (PASP 127, 540), 2017 (AJ 153, 251)"
    - "Lipman et al. 2019 (PASP 131, 034202); Zuckerman et al. 2023 (AJ 165, 114); Marcy 2021/22 HARPS; Fields & Goodman 2025 (arXiv:2508.08628)"
    - "Wang et al. 2024 (PRD 110, 103007), stacked DESI sky fibers for dark-matter decay lines"
    - "C. C. Norton, seti-tools (DESI DR1 stars within 100 pc, coadd search; SDSS DR17 sky fibers)"
    - "trimcrae/Seti (agent-run SDSS DR17 / DESI DR1 narrow-line channel)"
    - "Skydex findings index (nirps-nir-laser-line-search covers NIRPS near-infrared, not DESI)"
  result: "Not found in our search: a search of single DESI exposures over a random sample of all main-survey targets, with a sky-fiber false-positive reference from the same exposures. The idea, matched filter, persistence and sky masking are not new (Reines & Marcy 2002; Zuckerman et al. 2023; Norton). Norton's DESI work covers nearby stars in coadds; we did not reproduce it."
reported_to: "Zenodo 10.5281/zenodo.25151007 (2026-12-13)"
---

## Evidence
- The sky-fiber spectra in the same 249 exposures went through the same pipeline and vetoes. They give the false-positive reference: 19.3 expected lines (10.3–32.9) against 81 observed in stellar-selected spectra.
- The excess is not spread evenly. 47 of the 49 bright (G < 15) candidates are in three backup-program exposures (126722, 118779, 139637). All five exposures with bright candidates are the five backup exposures with the longest effective times. In the 2,813 single-visit bright spectra outside them there are 2 candidates.
- Stars with 15 ≤ G < 20 give 16 candidates against 15.6 expected (conditional test p = 0.70).
- Injected lines are recovered through the detector-level vetoes with plateaus b 0.96, r 0.64, z 0.50. A bright-star injection run (38,496 trials in G < 15 stars) recovers 0.73 at S/N 20, so the detector does find lines in bright stars. That says nothing about where the false positives come from.
- Three rounds of blind clean-room AI review; round 3 reproduced the headline counts and accepted with no fatal issues. Reports and responses are in the repo's `referee/`.

## Measured
- Per line: exposure, camera, fiber, wavelength, matched-filter S/N, line flux, width relative to the fiber's resolution kernel, and every veto flag (`final_candidates_stellar_final.csv`).
- Persistent four (discovery S/N; forced S/N in deep repeats): 39627803049591059 at 8012.0 Å (7.96; 5.7, 6.2), 39627794556128565 at 8378.4 Å (8.93; 6.7, 9.9), 39628465707682391 at 7847.2 Å (8.70; 3.9/5.4 and 6.8/8.5), 39627907630369844 at 4323.2 Å (7.03; 3.4, 6.5, marginal).
- Gaia DR3 cross-match: 75 of 80 hosts within 1″. The 49 bright hosts are ordinary F, G and K stars by Gaia's ESP-HS type (median Teff 5,733 K); none has an emission-line class.

## Inferred
- Nominal 10σ line-flux scales (per-camera medians) 3.5, 1.7 and 1.4 × 10⁻¹⁶ erg s⁻¹ cm⁻². For STAR spectra with parallax > 1 mas (median 586 pc), the illustrative power in the Tellis–Marcy 10 m-launcher convention is 2.0–3.6 MW; within 100 pc, 21–120 kW. These are scales, not upper limits, because no full-chain completeness was measured.

## Confidence
- No compelling evidence of a technosignature: a judgment call, supported by the sky reference and by the bright excess being tied to a handful of exposures.
- The cause of the bright concentration is not established. An instrumental or observing-condition cause seems more likely than an astrophysical one, but we have not shown it.
- The faint excess (10 against 0.50) persists when restricted to SPECTYPE STAR (9 against 0.30). Galaxies are plausible and not proven.

## Left out
- The recurrence veto, fed by the dense population of real survivor lines, makes much of the spectrum unsearchable for a new isolated line. About a third of strong stellar injections survive the labels that were tested; persistence, host multiplicity and pair rejection were not simulated.
- SIMBAD types were not checked (the TAP service returned errors to our client).
- The implemented sky-rate mask departed from the frozen wording; a replay with the literal rule gives 84 lines on 82 targets and the same four repeats (FREEZE_AMENDMENTS.md, A4).

## Open questions
- Independent spectroscopy of the three red-wavelength repeating lines.
- Two-dimensional detector inspection of the three backup exposures.
- Imaging or deeper spectra of the faint hosts to test the galaxy explanation.

## Reproduce
`run_all.sh` at commit 3bf43d0 of https://github.com/rpinho/desi-laser-line-search-2026. Stage A reruns the analysis from the per-exposure products in the Zenodo record (DOI 10.5281/zenodo.25151007); stage B regenerates them from public DESI DR1 files. Made with AI agents (Claude) at the author's direction; not peer-reviewed, and no human astronomer has reviewed it.

## Corrections
- 2026-12-13: first posting.
