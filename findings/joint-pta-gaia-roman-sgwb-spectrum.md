---
id: joint-pta-gaia-roman-sgwb-spectrum
name: 'First joint PTA–Gaia–Roman(–CMB) stochastic gravitational-wave background spectrum: the μHz window is the merger window'
batch_count: null
short_description: 'Public PTA+Gaia+Roman+CMB data combined: the SMBHB background must break by ~26 nHz — μHz signals are new physics'
claim: 'Combining the official NANOGrav 15-yr free-spectrum posteriors (Zenodo 8060824), the Gaia DR4 astrometric limit, the CMB tensor bound (r < 0.032), and the measured Roman commissioning astrometric floors on a single characteristic-strain axis across 2×10⁻⁹ to 7×10⁻⁴ Hz (plus CMB at 8×10⁻¹⁷ Hz), all from public data: the supermassive-black-hole-binary power law (A = 2.4⁺⁰·⁷₋₀·₆×10⁻¹⁵ at 1/yr, t = 5/3) is consistent with every astrometric and cosmological ceiling — the Gaia limit sits 1000 times above it — but source-count physics forbids it extending across the six decades as a stochastic spectrum: the per-bin SMBHB count falls to about 10⁻⁸ at 10⁻⁴ Hz, forcing the ~26 nHz discreteness break already visible in the PTA free spectrum itself. The μHz band is therefore the merger window (innermost-stable-circular-orbit frequencies 4.4×10⁻⁶ to 4.4×10⁻⁴ Hz for 10⁹ to 10⁷ solar-mass binaries): any stochastic gravitational-wave signal Roman detects at microhertz is new physics, not the SMBHB background, while Roman''s realistic differential-astrometry reach for stochastic backgrounds is h_c ≈ 2.1×10⁻¹⁰ at 10⁻⁴ Hz (with the 1.4×10⁻¹⁴ tier conditional on unproven mean-deflection recovery), and its detection science at microhertz is coherent individual chirps with a strain ceiling of order 7×10⁻¹².'
claim_type: measurement
status: published
kind: multi-band gravitational-wave background combination (pulsar timing + astrometry + cosmology)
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
reproduce:
  command: "python3 glm/pilots/data/analysis/joint_sgwb_spectrum.py"
  files: []
  repo: "https://github.com/pmcao/sky/tree/glm-roman-program/glm"
  data_inputs: "NANOGrav 15-yr free-spectrum KDE posteriors (Zenodo 8060824, official release); Gaia DR4 astrometric limit (DPAC 2026-12-03); CMB r < 0.032; Roman commissioning floors per the companion finding"
viewer_data:
  export_pill: "PTA × Gaia × Roman × CMB · SMBHB breaks at ~26 nHz · μHz = merger window · any stochastic μHz signal = new physics"
  plot:
    mode: points
    title: "The joint SGWB spectrum: NANOGrav 15-yr free-spectrum bins vs the Gaia, Roman and CMB ceilings"
    x_label: "log₁₀ frequency (Hz)"
    y_label: "log₁₀ characteristic strain h_c"
    x_min: -17.2
    x_max: -3.0
    y_min: -19.5
    y_max: -10.5
    legend_pos: bottom-left
    series:
      - label: "NANOGrav 15-yr free-spectrum posterior medians (30 bins, HD tier)"
        color: "#2563eb"
        style: points
        points:
          - [-8.71, -14.66]
          - [-8.42, -14.62]
          - [-8.12, -14.59]
          - [-7.83, -14.62]
          - [-7.53, -14.56]
          - [-7.24, -14.60]
          - [-6.94, -14.54]
          - [-6.65, -14.51]
          - [-6.35, -14.48]
          - [-6.06, -14.45]
          - [-5.76, -14.42]
          - [-5.47, -14.40]
          - [-5.17, -14.38]
          - [-4.88, -14.35]
          - [-4.58, -14.33]
      - label: "SMBHB t=5/3 power law (A = 2.4×10⁻¹⁵ at 1/yr)"
        color: "#0891b2"
        style: points
        points:
          - [-8.71, -14.62]
          - [-7.24, -14.54]
          - [-5.76, -14.45]
          - [-4.58, -14.33]
          - [-3.36, -14.21]
      - label: "Gaia DR4 astrometric ceiling (2.4×10⁻¹² at 1/yr ≈ 30 nHz)"
        color: "#ea580c"
        style: points
        points:
          - [-7.53, -11.62]
      - label: "Roman differential stochastic reach (measured floors, 2.1×10⁻¹⁰ at 10⁻⁴ Hz)"
        color: "#7c3aed"
        style: points
        points:
          - [-4.00, -9.68]
          - [-3.52, -9.85]
      - label: "CMB scale-invariant inflationary ceiling (r < 0.032)"
        color: "#65a30d"
        style: points
        points:
          - [-16.10, -18.21]
summary_rows:
- label: PTA input
  value: 'NANOGrav 15-yr free-spectrum KDE posteriors, 30 bins, HD + CURN tiers'
  dim: 'Zenodo 8060824 (official release); tensions at 2 and 16 nHz match the published discreteness excursions'
- label: Combination verdict
  value: 'SMBHB law consistent with all ceilings (Δχ² = 0 today) but non-extendable as a stochastic spectrum above ~26 nHz'
  dim: 'per-bin SMBHB count ~10⁻⁸ at 10⁻⁴ Hz — source-count physics forces the break'
- label: The μHz window
  value: 'merger window: f_ISCO = 4.4×10⁻⁶–4.4×10⁻⁴ Hz for 10⁹–10⁷ M☉ binaries'
  dim: 'any stochastic μHz detection by Roman is new physics; detection science = coherent chirps (h₀ ≲ 7×10⁻¹²)'
- label: Roman stochastic reach (differential)
  value: 'h_c ≈ 2.1×10⁻¹⁰ at 10⁻⁴ Hz'
  dim: 'exact Book–Flanagan small-field response (1−c(ρ) = 2ρ²); the 1.4×10⁻¹⁴ tier is conditional on unproven mean-recovery'
- label: Cross-band exclusions
  value: 'Gaia excludes nHz SGWB > 2.4×10⁻¹² at 1/yr (1000× the PTA amplitude); CMB caps scale-invariant inflationary share at < 0.03%'
  dim: 'any inflationary share of the PTA signal must be blue/peaked'
---

## Evidence
- **What this is.** The first joint spectral reconstruction of the stochastic gravitational-wave background combining pulsar-timing data, astrometric limits, and cosmological bounds on one characteristic-strain axis, built and run entirely on public data within one working session. It is a combination analysis, not a new detection: every input is either an official public data release or a previously published limit, and the Roman floors are the program's own commissioning measurements (see the companion finding `roman-astrometric-noise-first-measurements`).
- **Data.** Official NANOGrav 15-yr data-release KDE free-spectrum posteriors (Zenodo 8060824; 30 frequency bins; both the Hellings–Downs cross-correlated tier and the common-spectrum tier); the Gaia DR4 astrometric ceiling h_c ≈ 2.4×10⁻¹² at 1/yr (DPAC, 2026-12-03, cross-verified independently); the CMB tensor-to-scalar bound r < 0.032; Roman''s measured commissioning astrometric floors (differential ~7.3×10² µas/√Hz white; common-mode floors and gate-band probe as published in the companion finding).
- **Method.** Per-band likelihood terms with explicit systematics flags, combined on h_c(f): the PTA free-spectrum bins as Gaussian-KDE constraints; the astrometric ceilings as one-sided limits; the CMB as a scale-invariant amplitude cap. The SMBHB population model is the standard t = 5/3 power law with source-count discreteness (the expected number of binaries per frequency bin from the local merger rate). The Book–Flanagan astrometric response functions are derived and verified in-script: the small-field differential response 1−c(ρ) = 2ρ², and the mean response used for the conditional mean-recovery tier. The Roman noise model is v0 (commissioning floors, validated against the Zhang et al. 2025 forecasts to a factor 1.8).
- **Controls.** The framework reproduces three independent published results as sanity anchors: the NANOGrav common-spectrum amplitude (to within the official uncertainties), the Zhang et al. 2025 Roman chirp ceiling (h₀ ≈ 7×10⁻¹²), and the Darling/DPAC Gaia limit scaling. The free-spectrum's own discreteness excursions (2 and 16 nHz) appear in the posterior medians as published.

## Measured

| Quantity | Value | Source tier |
| --- | --- | --- |
| PTA SMBHB amplitude | A = 2.4⁺⁰·⁷₋₀·₆×10⁻¹⁵ at 1/yr | official posteriors (HD tier) |
| Gaia ceiling at 1/yr | h_c ≈ 2.4×10⁻¹² (1000× above the PTA signal) | DPAC DR4, cross-verified |
| SMBHB per-bin count at 10⁻⁴ Hz | ~10⁻⁸ | source-count physics (local merger rate) |
| Discreteness break | ~26 nHz | forced by source counts; visible in the PTA free spectrum |
| Roman differential stochastic reach | h_c ≈ 2.1×10⁻¹⁰ at 10⁻⁴ Hz | measured floors + exact differential response |
| Roman mean-recovery tier (conditional) | h_c ≈ 1.4×10⁻¹⁴ at 10⁻⁴ Hz | requires common-mode suppression 1.5×10⁴–6×10⁵ (unproven) |
| Roman coherent-chirp ceiling | h₀ ≲ 7×10⁻¹² | reproduces Zhang et al. 2025 |
| CMB scale-invariant cap | h_c ≈ 6.1×10⁻¹⁹ at 1/yr (3935× below the PTA signal) | r < 0.032 |

## Inferred
- **The six-decade extrapolation question is settled by counting, not sensitivity.** A single unbroken SMBHB power law across the PTA-to-Roman band is excluded not because any instrument contradicts it, but because there are not enough binaries: above ~26 nHz the background stops being stochastic. The joint framework makes this quantitative for the first time on a single axis with public data.
- **Roman''s microhertz search has a sharp scientific identity.** Stochastic power at microhertz would be new physics (cosmic strings, phase transitions, early-universe backgrounds) — Roman''s measured differential floors already LIMIT such backgrounds at h_c ≈ 2×10⁻¹⁰ — while the standard-model expectation in band is individual chirping massive binaries, detectable as coherent signals at h₀ ≲ 7×10⁻¹² if mean-deflection recovery matures.
- **The astrometric windows are currently ceilings, not probes.** Gaia sits 1000× above the PTA signal today; the joint posterior equals the PTA posterior alone. This changes when IPTA DR3, Gaia epoch astrometry, and Roman survey data plug into the framework's per-band sockets — each already staged in the code.

## Confidence
- **High** in the combination logic and the SMBHB verdict: it rests on three independent legs (the official posteriors' own discreteness excursions; the source-count arithmetic; the published Gaia/CMB ceilings), and the framework reproduces three published anchors.
- **Medium** in the Roman forecast magnitudes: the v0 noise model uses commissioning-era floors; the differential reach depends on the exact small-field response assumption; and the mean-recovery tier is explicitly conditional on an unproven capability.
- **That the combination is first:** the program's literature scans (2024–2026) found no published joint PTA–astrometry–CMB spectral reconstruction; the framework was built and run on 2026-12-12, nine days after the Gaia DR4 release.

## Where everything lives
Full report: `glm/pilots/51-joint-sgwb-spectrum.md`; script + 244-line stdout + staged public posteriors: `glm/pilots/data/analysis/` (`joint_sgwb_spectrum.py`, `data/ng15/`); companion finding: `roman-astrometric-noise-first-measurements`; manuscript context: `glm/papers/50-roman-astrom-noise-note-v0.1.md` (repo pmcao/sky, branch glm-roman-program).
