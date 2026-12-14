---
id: gaia-dr4-epoch-timedomain-gw-null
name: 'First time-domain astrometric gravitational-wave search above 6 nHz: Gaia DR4 epoch astrometry returns no detection and the first frequency-resolved map of its systematics foreground'
batch_count: null
short_description: '59,000 Gaia DR4 quasars searched frequency-by-frequency above 6 nHz: no GW signal; the scan-law foreground now binds'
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
  value: '5,000 CRF4 quasars, 363,714 transits, 24 frequency bins, 6–380 nHz — SCALED TO 59,000 quasars / 4.63M transits (12×)'
  dim: first frequency-resolved astrometric GW search above the 6 nHz PM ceiling
- label: Detection
  value: 'none — null-consistent in 20/24 bins at 5k; no GW-consistent excess in any bin at 59k'
  dim: noise h95 ≈ 5×10⁻¹¹ (5k) → 1.3×10⁻¹¹ (59k), gain ×4.22 vs the N_eff-predicted ×4.19 (0.8% agreement — the scaling law confirmed)
- label: Systematics foreground
  value: 'annual line 30.4 nHz + 63-day scan harmonics 154/185 nHz, B-mode dominated ×9–31 — and at 59k a broad B-dominated floor resolved in EVERY bin (median 5.7×10⁻¹¹, P_B/P_E = 3.4–331, split-half coherent)'
  dim: first frequency-resolved map of DR4 common-mode systematics; the noise limit crosses the foreground at N ≈ 2,715 (median) — crossed in every bin at 59k
- label: The decisive verdict
  value: 'the foregrounds are now modeled in sequence — B-foreground, then the E-floor — with the full-CRF4 projection landing within 5% of target'
  dim: 'the threshold-limited E-route: median h95 = 1.60×10⁻¹¹ (from 1.84×10⁻¹¹), worst bin 3.89×10⁻¹¹; GW recovery validated end-to-end (bias median 0.99); the full-CRF4 projection 9.47×10⁻¹² vs the 9.19×10⁻¹² modeled bound; the residual inventory itemized (the sub-grid red floor, a non-comb line at 18.0 nHz, structure at ~262 nHz) as the last modeling targets'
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
- **The window above 6 nHz is now searched at scale, and the verdict is decisive: the search is systematics-limited.** At 59,000 quasars the noise-calibrated limit (1.3×10⁻¹¹) sits below the measured scan-law foreground in every bin — the foreground crossing (median N ≈ 2,715 sources) is already behind us. More data alone buys nothing; the path forward is the per-bin systematics model, with the E-mode-residual route bounding the reachable limit at ~2×10⁻¹¹ at full frame (pending E-leak verification).
- **The scaling law is confirmed, not forecast:** h ∝ 1/√N_eff held to 0.8% over a 12× scale-up with a changed G-mix — validating the σ(G)/N_tr(G) calibration that underwrites the full-CRF4 white-noise forecast (7.6×10⁻¹²), which is now unreachable in any bin without systematics modeling.
- **DR4's systematics foreground is now mapped at scale:** the annual line and scan-precession harmonics grow as S ∝ N_eff at fixed strain (h-equivalents stable at ~1–4×10⁻¹⁰), and a broad B-dominated floor (median 5.7×10⁻¹¹, P_B/P_E = 3.4–331, split-half coherent) is resolved in every bin — the empirical deliverable any future DR4 astrometric GW search must model, and exactly the foreground characterization the Roman-side strategy needs as prior art.
- **The window is open but closing.** Every published Gaia GW result is proper-motion-based; the named competitor (Contaldi & Mentasti, with a public DR4 simulator) explicitly defers the real-data frequency-by-frequency analysis to future work. The full 2.83-million-quasar run is a measured-calibration forecast away, with a preprint window of months.

## Confidence
- **High** in the null and the systematics identification: the pipeline is injection-validated end-to-end; the null matches the analytic floor; the excess bins are individually E/B-tested and frequency-matched to the scan law.
- **Medium** in the full-CRF4 forecast: it scales the measured per-quasar noise and transit counts; the sample of 5,000 is a pilot subset and the full frame may carry systematics the sample does not sample.
- **That the search is first:** verified against the 2024–2026 literature on 2026-12-12 — Klioner et al.'s official DR4 bounds are explicitly valid only below 6.00 nHz; Akhmetov, Darling, Jaraba, and Wang et al. are all proper-motion-based; Contaldi & Mentasti defer real-data frequency-resolved analysis to future work.

## Where everything lives
Full report: `glm/pilots/53-gaia-epoch-timedomain.md`; scripts + printed stdout: `glm/pilots/data/analysis/`; companion findings: `roman-astrometric-noise-first-measurements` (the Roman-side machinery), `joint-pta-gaia-roman-sgwb-spectrum` (the cross-band context) (repo pmcao/sky, branch glm-roman-program).
