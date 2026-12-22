---
id: gw240602-001317-imbh-candidate
name: "GW240602_001317 (S240602d): Independent Bayesian Reanalysis & IMBH Candidate"
claim_type: recovery
status: candidate
kind: gravitational-wave-candidate
hunt: public-igwn-missed-bbh-mergers
short_description: "Candidate LIGO O4b black hole merger with 58.4% local p_astro and 153–176 M_sun IMBH remnant"
claim: "An independently calibrated Bayesian reanalysis of public LIGO O4b subthreshold candidate GW240602_001317 (S240602d; GPS 1401322415.1771; cWB/LVK p_astro = 29.1%) against 300 real O4b time-slide controls and 100 real-strain cosmological BBH injections yields a preferred standalone local p_astro = 58.4% (90% bootstrap CI 41.0%–77.0%; alternative naive 2D KDE 34.5%; balanced-Joint cumulative purity 90.9%, 3/300 controls), with four BBH waveform models confirming balanced H1+L1 coherence (ln B_coh = +4.25 to +4.92 under baseline m1 <= 180 M_sun priors; +3.94 and +4.11 under diagnostic m1 <= 250 M_sun runs) and favoring an intermediate-mass black hole remnant (M_f,src = 153–176 M_sun across model medians, P(M_f,src > 100 M_sun) = 99.6%–100%) if astrophysical."
discovered_date: "2026-12-22"
discoverer: "Alexander Vawter (@avwtr)"
uat:
  - "Gravitational wave sources"
  - "Gravitational wave astronomy"
  - "Intermediate-mass black holes"
  - "Compact binary stars"
identifiers:
  - "GW240602_001317"
  - "S240602d"
reported_to: "Heterodox Research Society (https://heterodoxresearch.org, https://x.com/heterodoxlabs), public GitHub reproducibility archive (https://github.com/avwtr/gw240602-001317-reanalysis), and Astrodoxy open lab; external LVK/arXiv outreach pending"
viewer: figure
images:
  figure: findings/assets/gw240602-001317-imbh-candidate/figure.webp
  figure_caption: "LIGO Hanford (H1) and Livingston (L1) whitened strain (20–300 Hz), IMRPhenomXPHM best-fit reconstruction, phase-aligned Q-transform spectrograms, and H1+L1 inferred sky localization for GW240602_001317 (GPS 1401322415.1771)."
summary_rows:
  - label: "GPS / run"
    value: "1401322415.1771"
    dim: "LIGO O4b (H1+L1; S240602d)"
  - label: "LVK baseline"
    value: "p_astro = 29.1%"
    dim: "cWB subthreshold (arXiv:2607.07272)"
  - label: "local p_astro"
    value: "58.4%"
    dim: "90% boot CI 41.0%–77.0% (2D KDE: 34.5%)"
  - label: "cumulative purity"
    value: "90.9%"
    dim: "3/300 O4b controls (FAR_PE = 8.37 yr^-1)"
  - label: "coherence"
    value: "ln B_coh = +3.94 to +4.92"
    dim: "+4.25 to +4.92 (m1<=180); +3.94/+4.11 (m1<=250)"
  - label: "remnant mass"
    value: "153–176 M_sun"
    dim: "model medians; P(>100 M_sun) = 99.6%–100% if BBH"
credit:
  observed_by: "LIGO Scientific, Virgo, and KAGRA Collaborations (GWOSC O4b_4KHZ_R1 public strain release)"
  measured_by: "Alexander Vawter (@avwtr, https://x.com/alexvawter), Heterodox Research Society (https://heterodoxresearch.org, https://x.com/heterodoxlabs) — with computational research assistance from Venice-powered AI agents"
  found_by: "Subthreshold trigger S240602d originally reported by LVK cWB; independent Bayesian elevation and IMBH analysis by Alexander Vawter (@avwtr, https://x.com/alexvawter) at Heterodox Research Society (https://heterodoxresearch.org, https://x.com/heterodoxlabs)"
data:
  survey: "Gravitational Wave Open Science Center (GWOSC)"
  release: "LIGO O4b_4KHZ_R1 public 4 kHz strain (H1, L1; 300 real O4b time-slide controls across 11 epochs + 100 cosmological BBH injections)"
  usage_rules: "Public GWOSC open gravitational-wave strain data (CC-BY-4.0); derived summaries, figures, and verification scripts only."
known_check:
  date: "2026-12-22"
  sources:
    - "GWTC-5.0 catalog (arXiv:2605.27225) and GWOSC Event Portal"
    - "Malz et al. O4b subthreshold catalog (arXiv:2607.07272)"
    - "GraceDB public O4b superevent S240602d and TNS alert record"
    - "All 11 prior Skydex submissions to public-igwn-missed-bbh-mergers"
  result: "GW240602_001317 (S240602d) is an uncataloged subthreshold O4b cWB trigger (LVK p_astro = 29.1%, excluded from confident GWTC-5.0) not previously analyzed in any Skydex hunt entry."
reproduce:
  command: "python3 findings/code/gw240602-001317-imbh-candidate/verify_summary.py"
  files:
    - path: findings/code/gw240602-001317-imbh-candidate/verify_summary.py
      label: "Stdlib verification of locked calibration, glitch test, and NR IMBH remnant summaries"
    - path: findings/code/gw240602-001317-imbh-candidate/GW240602_V2_ASTRA_LOCKED_CALIBRATION.json
      label: "Locked 300-control / 100-injection local p_astro and cumulative purity summary"
    - path: findings/code/gw240602-001317-imbh-candidate/V3_1_IMBH_REMNANT_SUMMARY.json
      label: "NR remnant mass and spin posteriors across all four BBH waveform/prior runs"
    - path: findings/code/gw240602-001317-imbh-candidate/V2_FINAL_VERIFICATION_SUMMARY.json
      label: "Single-component sine-Gaussian blip-glitch Bayesian evidence summary"
  repo: "https://github.com/avwtr/gw240602-001317-reanalysis"
  data_inputs: "GWOSC O4b_4KHZ_R1 public 4096-Hz HDF5 strain for H1 and L1 around GPS 1401322415.1771 and 11 O4b calibration epochs (full 300-control, 100-injection, and 5-posterior archive in linked GitHub repo)."
---

## Plain-language summary

We reanalyzed a faint gravitational-wave alert from LIGO's O4b observing run (`GW240602_001317` / `S240602d`) that fell below the official 50% catalog threshold (29.1%) in an initial unmodeled burst search. Calibrating full two-detector Bayesian waveform modeling against 300 real LIGO noise time-slides and 100 simulated cosmic mergers raises our preferred astrophysical probability to 58.4% (with genuine statistical uncertainty spanning 41%–77%), and if real, the merger likely forged an intermediate-mass black hole of 153–176 solar masses roughly 7.5 billion years ago.

## Introduction

Heavy binary black hole mergers above ~100 solar masses enter LIGO's sensitive band for only a few cycles, where unmodeled burst searches (`cWB`) struggle to distinguish short chirps from terrestrial noise. Prior entries in the `public-igwn-missed-bbh-mergers` hunt established tight null upper limits across O3–O4 blind windows; here we target a specific subthreshold O4b candidate (`GW240602_001317`, `SNR = 7.81`, `p_astro = 29.1%` per Malz et al., `arXiv:2607.07272`) using empirically calibrated coherent Bayesian parameter estimation.

## Methods

We ran identical `IMRPhenomXAS` (`m1 <= 180 M_sun`) coherent (`H1+L1`) and single-detector (`H1`, `L1`) Bilby/dynesty parameter estimation on `GW240602_001317`, on **300 disjoint real O4b time-slide noise controls** (30 `v1` + 270 `v2` controls spanning 11 epochs, importance-weighted to the Stage-1 network-SNR distribution, `R_bg(W) = 1,121.5 yr^-1`, Kish `ESS = 248.1`), and on **100 real-strain cosmological BBH injections** drawn from LVK's GWTC-3 Power-Law + Peak mass distribution (`35,179` draws, `V_W = 8.33 Gpc^3`). We cross-checked the candidate across four BBH waveform models (`IMRPhenomXAS`, `IMRPhenomXPHM`, `IMRPhenomTPHM`, `NRSur7dq4`), tested widened `m1 <= 250 M_sun` priors to check mass-ceiling truncation, and compared all BBH runs against an independent per-detector sine-Gaussian blip-glitch model.

## Results

Using a local exponential-tail background density (`u_0 = 7`) and Silverman robust IQR signal density yields a standalone **local differential `p_astro = 58.4%`** (`50.7%–64.0%` across `u_0 in [6, 8]`, `46.3%–69.0%` across LVK `R_0` 90% CI, `41.0%–77.0%` under a 5,000-resample fixed-`R_0` bootstrap, and `56.7%` using the 270 matched-epoch `v2` controls alone), while an alternative naive 2D Scott-bandwidth KDE returns `34.5%` (`23.4%–57.1%`). Reported separately, cumulative balanced-Joint threshold purity is **`90.9%`** (`3/300` noise beats, weighted `FPR = 0.75%`, `FAR_PE = 8.37 yr^-1`; all three beats yield negative blip-glitch evidence `-1.49` to `-3.34`). All four BBH waveform models confirm balanced two-detector coherence and beat the single-component sine-Gaussian glitch model (`ln B = +0.44 ± 0.18`) by `2,300×` to `63,000×`; conditional on a BBH origin at `z ≈ 0.90`, numerical-relativity remnant fits (`EOBPrec` / `PhenomX2017`) place the final black hole cleanly above `100 M_sun`.

| Waveform / Prior | `ln B_SN` | `ln B_coh` | `M_f,src` Median (`M_sun`) | `P(M_f,src > 100 M_sun)` |
| --- | :---: | :---: | :---: | :---: |
| `IMRPhenomXAS` (`m1 <= 180`, primary) | `+10.67` | `+4.61` | `153.2` | `99.9%` |
| `IMRPhenomTPHM` (`m1 <= 180`) | `+10.98` | `+4.92` | `152.7` | `99.6%` |
| `NRSur7dq4` (`m1 <= 180`) | `+11.49` | `+4.25` | `152.7` | `99.8%` |
| `IMRPhenomXPHM` (`m1 <= 250`, diag.) | `+13.29` | `+4.11` | `174.5` | `100.0%` |
| `IMRPhenomXAS` (`m1 <= 250`, diag.) | `+13.42` | `+3.94` | `176.2` | `100.0%` |

## Discussion

Crossing LIGO's nominal `50%` catalog threshold remains statistically uncertain: the `58.4%` preferred local estimate carries a `41.0%–77.0%` bootstrap interval and depends on density-estimator choice (`34.5%` under naive 2D KDE), and our sine-Gaussian test does not cover multi-component or chirping glitch families (e.g., `BayesWave`). In addition, `IMRPhenomXAS` (`m1 <= 180`) shows upper prior-wall pressure that detaches under the diagnostic `m1 <= 250` runs, shifting remnant medians from `153` to `175–176 M_sun`, and all single-IFO/auxiliary PEM channels remain private to LVK. The decisive next checks are multi-wavelet glitch modeling (`BayesWave` on public strain) and LVK internal data-quality / PEM channel vetting at GPS `1401322415.1771`.

## Corrections

- 2026-12-22: Added author and research-group links — [Alexander Vawter](https://x.com/alexvawter), [Heterodox Research Society](https://heterodoxresearch.org), and [@heterodoxlabs](https://x.com/heterodoxlabs). No measurements changed.
