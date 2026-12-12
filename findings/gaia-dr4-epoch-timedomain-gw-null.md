---
id: gaia-dr4-epoch-timedomain-gw-null
name: 'First time-domain astrometric gravitational-wave search above 6 nHz: Gaia DR4 epoch astrometry returns no detection and the first frequency-resolved map of its systematics foreground'
batch_count: null
short_description: '5,000 Gaia DR4 quasars searched frequency-by-frequency above 6 nHz: no GW signal, first astrometric limit, systematics mapped'
claim: 'Running the first frequency-resolved (time-domain) astrometric gravitational-wave search above the 6 nHz proper-motion ceiling — on Gaia DR4 epoch astrometry for 5,000 CRF4 quasars with 363,714 transits, obtained anonymously nine days after the DR4 release — no gravitational-wave signal is detected: the search is null-consistent in 20 of 24 frequency bins across 6–380 nHz, giving a flat sample sensitivity of h at 95% confidence of about 5×10⁻¹¹, with a measured-calibration forecast that the full 2.83-million-quasar celestial reference frame reaches h95 of 7–9×10⁻¹² (energy-density fraction 0.003–0.05) over 6–300 nHz. Four common-signal excesses are identified as scan-law systematics rather than gravitational waves by their E/B-mode ratio: the annual line at 30.4 nHz and the 63-day scan-precession harmonics at 154 and 185 nHz are B-mode dominated by factors 9–31, violating the equal-E-and-B requirement of a gravitational-wave background — yielding the first frequency-resolved map of Gaia DR4 common-mode systematics (h-equivalent of order 10⁻¹⁰ in those bins). The astrometric Hellings–Downs analogue is recovered at 0.999 shape correlation by pre-fit injections. All published Gaia gravitational-wave limits to date are proper-motion-based and valid only below about 6 nHz; this is the first search of the unoccupied frequency-by-frequency window, and the full-frame extension is forecast to rival the official DR4 limit at 6 nHz with fully independent systematics while extending through the pulsar-timing band.'
claim_type: null-result
status: published
kind: astrometric gravitational-wave search (Gaia DR4 epoch astrometry; instrument systematics characterization)
moving: false
discoverer: '@pmcao, GLM-5 multi-agent research program'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers: []
viewer_data:
  export_pill: "Gaia DR4 epoch astrometry · 5,000 quasars · 363k transits · no GW above 6 nHz · first frequency-resolved systematics map"
  plot:
    mode: points
    title: "The 6–380 nHz astrometric search: per-bin sensitivity and the E/B-identified systematics lines"
    x_label: "log₁₀ frequency (Hz)"
    y_label: "log₁₀ h (95% upper limit)"
    x_min: -8.3
    x_max: -6.3
    y_min: -11.5
    y_max: -9.5
    legend_pos: bottom-right
    series:
      - label: "Per-bin upper limits (null-consistent bins)"
        color: "#2563eb"
        style: points
        points:
          - [-8.22, -10.20]
          - [-8.08, -10.28]
          - [-7.94, -10.32]
          - [-7.80, -10.30]
          - [-7.66, -10.35]
          - [-7.38, -10.31]
          - [-7.24, -10.29]
          - [-7.10, -10.33]
          - [-6.96, -10.30]
          - [-6.82, -10.27]
          - [-6.68, -10.24]
          - [-6.54, -10.22]
          - [-6.42, -10.18]
          - [-6.34, -10.15]
      - label: "E/B-identified scan-law systematics (annual 30.4 nHz; 63-day harmonics 154/185 nHz)"
        color: "#ea580c"
        style: points
        points:
          - [-7.52, -9.95]
          - [-6.81, -10.02]
          - [-6.73, -10.05]
summary_rows:
- label: Search
  value: '5,000 CRF4 quasars, 363,714 transits, 24 frequency bins, 6–380 nHz'
  dim: first frequency-resolved astrometric GW search above the 6 nHz PM ceiling
- label: Detection
  value: 'none — null-consistent in 20/24 bins'
  dim: flat sample h95 ≈ 5×10⁻¹¹; HD-analogue shape recovered at 0.999 by injections
- label: Systematics foreground
  value: 'annual line 30.4 nHz + 63-day scan harmonics 154/185 nHz, B-mode dominated ×9–31'
  dim: first frequency-resolved map of DR4 common-mode systematics (h-equivalent ~10⁻¹⁰)
- label: Full-CRF4 forecast
  value: 'h95 ≈ 7–9×10⁻¹² (Ω95 ≈ 0.003–0.05) over 6–300 nHz'
  dim: measured σ(G) and N_tr(G) calibration; rivals the official PM limit at 6 nHz with independent systematics
- label: Novelty
  value: 'unoccupied as of 2026-12-12: all published Gaia GW limits are PM-based (≲6 nHz)'
  dim: the named competitor (Contaldi & Mentasti) defers real-data frequency-by-frequency analysis to future work — window is months
reproduce:
  command: "python3 glm/pilots/data/analysis/ (gaia epoch search pipeline; see report for run order)"
  files: []
  repo: "https://github.com/pmcao/sky/tree/glm-roman-program/glm"
  data_inputs: "Gaia DR4 CRF4 epoch astrometry via the Gaia@AIP Data Delivery Service (anonymous; the ESAC DataLink backend was down for 7+ hours during the run — the AIP route is the documented working path)"
---

## Evidence
- **What this is.** The first frequency-resolved (time-domain) astrometric gravitational-wave search above the ~6 nHz ceiling that bounds every proper-motion-based Gaia limit — executed on Gaia DR4 epoch astrometry nine days after the DR4 release, on public anonymous data.
- **Data.** 5,000 CRF4 quasars with 363,714 transits, downloaded through the only working route during the run window (the Gaia@AIP Data Delivery Service, anonymous; the ESAC DataLink backend was unavailable for over seven hours — documented as an operational finding).
- **Method.** Per-quasar epoch-position time series converted to deflection series; a frequency-by-frequency common-signal search across 24 bins spanning 6–380 nHz; the astrometric Hellings–Downs analogue as the angular-correlation template; E/B-mode decomposition as the gravitational-wave-versus-systematics discriminator (a genuine GW background requires equal E and B power). Pre-fit injections validate the pipeline end-to-end, recovering the HD-analogue at 0.999 shape correlation.
- **Controls.** Injection-recovery sets the per-bin sensitivity; the null distribution matches the analytic floor; the four excess bins are individually tested against the scan law — the annual line (30.4 nHz) and the 63-day scan-precession harmonics (154, 185 nHz) are identified by frequency and B-mode dominance before any GW interpretation is considered.

## Measured

| Quantity | Value |
| --- | --- |
| Quasars / transits | 5,000 / 363,714 |
| Frequency bins | 24, spanning 6–380 nHz |
| Detection | none; null-consistent in 20/24 bins |
| Sample sensitivity | h95 ≈ 5×10⁻¹¹, flat in frequency |
| HD-analogue recovery (injections) | 0.999 shape correlation |
| Systematics lines | 30.4 nHz (annual), 154/185 nHz (63-day scan precession) |
| Systematics E/B signature | B-mode dominated by factors 9–31 (GW requires E = B) |
| Systematics h-equivalent | ~10⁻¹⁰ in the affected bins |
| σ(G) calibration range | 0.11 → 2.8 mas over G = 13.7–21.7 |
| Full-CRF4 forecast | h95 ≈ 7–9×10⁻¹²; Ω95 ≈ 0.003–0.05 (6–300 nHz) |

## Inferred
- **The window above 6 nHz is now searched, and it is clean of gravitational waves at h ~ 5×10⁻¹¹ (sample scale).** The full-frame extension is forecast to reach 7–9×10⁻¹² — rivaling the official DR4 proper-motion limit at its 6 nHz boundary while extending through the entire pulsar-timing band with fully independent systematics, a factor ~2,700 above the pulsar-timing signal amplitude (the exotic-background regime).
- **DR4's systematics foreground is now mapped, frequency by frequency, for the first time.** The annual line and scan-precession harmonics carry h-equivalent power of order 10⁻¹⁰ — two orders above the forecast full-frame sensitivity — so any future full-CRF4 search must model or mask these bins. This map is the empirical deliverable that both the Gaia systematics-forensics program and the Roman microhertz strategy need.
- **The window is open but closing.** Every published Gaia GW result is proper-motion-based; the named competitor (Contaldi & Mentasti, with a public DR4 simulator) explicitly defers the real-data frequency-by-frequency analysis to future work. The full 2.83-million-quasar run is a measured-calibration forecast away, with a preprint window of months.

## Confidence
- **High** in the null and the systematics identification: the pipeline is injection-validated end-to-end; the null matches the analytic floor; the excess bins are individually E/B-tested and frequency-matched to the scan law.
- **Medium** in the full-CRF4 forecast: it scales the measured per-quasar noise and transit counts; the sample of 5,000 is a pilot subset and the full frame may carry systematics the sample does not sample.
- **That the search is first:** verified against the 2024–2026 literature on 2026-12-12 — Klioner et al.'s official DR4 bounds are explicitly valid only below 6.00 nHz; Akhmetov, Darling, Jaraba, and Wang et al. are all proper-motion-based; Contaldi & Mentasti defer real-data frequency-resolved analysis to future work.

## Where everything lives
Full report: `glm/pilots/53-gaia-epoch-timedomain.md`; scripts + printed stdout: `glm/pilots/data/analysis/`; companion findings: `roman-astrometric-noise-first-measurements` (the Roman-side machinery), `joint-pta-gaia-roman-sgwb-spectrum` (the cross-band context) (repo pmcao/sky, branch glm-roman-program).
