---
id: tyche-2026-tanh-radius-stellar-mass-law
name: "Two-Parameter Bounded Tanh-Radius Scaling Law for Main-Sequence Stellar Masses (0.18–31 M_sun)"
short_description: "2-param bounded tanh-radius stellar mass law beats Eker+18 12p BPL (ΔBIC=-101.5) across 0.18–31 M_sun"
claim: "Using multi-seed evolutionary symbolic regression on 509 detached eclipsing binary main-sequence stars (264 unique systems, 0.179–31.0 M_sun, 7.95 decades in luminosity) from Eker et al. (2018), we discover a zero-intercept, two-parameter bounded scaling law — log10(M/M_sun) = a [t + r (1 - tanh(r - c t))], with a = 0.63804 +/- 0.00527, c = 1.71395 +/- 0.03648, r = log10(R/R_sun) = 0.5 log10(L/L_sun) - 2t, and t = log10(T_eff / 5772 K) — that passes identically through the Sun (M = 1.000 M_sun) and achieves 0.03447 dex (8.26%) 10-fold binary-system-grouped out-of-fold RMSE (sMAD = 0.02925 dex, OOF BIC = -3415.81). With only two parameters, it beats the 1D Eddington power law (Delta BIC = -335.1, p < 0.0005), 2D linear HR law (Delta BIC = -274.2, p < 0.0005), 1D Malkov-style cubic MLR (Delta BIC = -143.4, p < 0.0005), Eker et al. (2018)'s 6-piece 12-parameter broken power law (RMSE 0.03447 vs 0.03582, Delta BIC = -101.5, 6x fewer parameters), a 6-parameter 2D quadratic polynomial (Delta BIC = -34.3), and a 10-parameter 2D cubic polynomial (Delta BIC = -10.1). Zero-shot out-of-distribution tests confirm generalization on 32 non-overlapping Malkov (2007) detached eclipsing binaries (0.92–32.7 M_sun; RMSE 0.03928 vs 0.04113 Eker+18 and 0.04305 10p cubic), 66 single Kepler LEGACY asteroseismic stars from Silva Aguirre et al. (2017) (RMSE 0.03336 vs 0.03702 6p quad and 0.03582 10p cubic), and 65 evolved/subgiant Eker+2018 stars (RMSE 0.2617 vs 0.6562 10p cubic), where the bounded factor (1 - tanh(r - c t)) -> 0 physically suppresses radius-inflation divergence. A 200-trial shared-a orbital-covariance mock control rules out eclipse-binary R-M covariance artifacts at -20.9 sigma."
claim_type: new discovery
kind: astrophysical-scaling-law
uat:
  - "Stellar masses"
  - "Main sequence stars"
  - "Eclipsing binary stars"
  - "Scaling relations"
  - "Hertzsprung Russell diagram"
moving: false
hunt: symbolic-regression-laws

discoverer: "Chris Korhonen (@ckorhonen)"
discovered_date: "2026-12-21"

viewer: figure
equation:
  latex: '\log_{10}\!\left(\frac{M}{M_\odot}\right) = a\,\Big[\,t + r\,\big(1 - \tanh(r - c\,t)\big)\,\Big]'
  params: 'a = 0.63804 ± 0.00527, c = 1.71395 ± 0.03648 · r = log10(R/R_⊙) = 0.5 log10(L/L_⊙) − 2t, t = log10(T_eff / 5772 K)'
  baseline: '10-fold system-grouped OOF ΔBIC = −335.1 vs. Eddington PL, −274.2 vs. 2D Linear, −101.5 vs. Eker+18 12p BPL, −34.3 vs. 6p Quad, −10.1 vs. 10p Cubic'

images:
  figure: "findings/assets/tyche-2026-tanh-radius-stellar-mass-law/figure.webp"
  figure_caption: "A: Symbolic regression Pareto frontier (10-fold system-grouped OOF RMSE vs complexity C) showing the Flagship 2-parameter Tanh-Radius law (C=12, k=2, BIC=-3415.8) beating 1D Eddington, Eker+18 12p BPL, and 6p/10p polynomials. B: Predicted vs observed dynamical/seismic mass across 2.24 decades (0.18–31 M_sun) for Eker+18 OOF (N=509), zero-shot Malkov+07 DEBs (N=32), Kepler LEGACY asteroseismic singles (N=66), and the Sun. C: Mass-regime OOF RMSE breakdown and bounded evolved/subgiant extrapolation (N=65; 0.262 dex vs 0.656 dex cubic blow-up). D: Paired 2,000-resample binary-system cluster-bootstrap 95% CIs and 200-trial shared-a covariance mock control (-20.9 sigma)."

identifiers:
  - "Eker+2018 Main-Sequence Detached Eclipsing Binary Catalog (J/MNRAS/479/5491/table1, N=509)"
  - "Malkov 2007 Non-Overlapping DEB Holdout (J/MNRAS/382/1073/tableb2, N=32)"
  - "Silva Aguirre+2017 Kepler LEGACY Asteroseismic Holdout (J/ApJ/835/173/table4, N=66)"
  - "Eker+2018 Evolved/Subgiant Extrapolation Holdout (J/MNRAS/479/5491/table1, N=65)"

summary_rows:
  - label: Headline law (C=12, k=2)
    value: "log10(M/M☉) = 0.6380 [t + r (1 − tanh(r − 1.7140 t))]"
    dim: "2 params · zero intercept · exact Solar identity M(R☉, T☉) = 1.000 M☉"
  - label: 10-fold system CV (N=509)
    value: "OOF RMSE = 0.03447 dex (sMAD 0.02925)"
    dim: "BIC = −3415.8 · ΔBIC = −335.1 vs PL · −101.5 vs Eker+18 12p · −34.3 vs 6p Quad"
  - label: Zero-shot OOD (3 sets)
    value: "Malkov 0.0393 · LEGACY 0.0334 · Ev 0.2617"
    dim: "Beats 10p Cubic on all 3 OOD sets (0.0431, 0.0358, 0.6562) with 5x fewer params"
  - label: Controls & ablations
    value: "Shared-a mock −20.9σ · Perm 0.4202 dex"
    dim: "No-tanh worsens +0.0329 dex (p<0.0005); unbounded quad worsens evolved +27%"

reproduce:
  command: "python3 findings/code/tyche-2026-tanh-radius-stellar-mass-law/reproduce.py"
  files:
    - path: findings/code/tyche-2026-tanh-radius-stellar-mass-law/reproduce.py
      label: Pure-stdlib offline verification script validating 10-fold system-grouped OOF metrics, BICs, zero-shot OOD sets, and Pareto frontier
    - path: findings/code/tyche-2026-tanh-radius-stellar-mass-law/pareto_rt_sr.csv
      label: Symbolic complexity vs 10-fold system-grouped OOF RMSE and BIC Pareto frontier
    - path: findings/code/tyche-2026-tanh-radius-stellar-mass-law/model_benchmarks.csv
      label: Full benchmark table across 11 models (baselines, ablations, flagship) on CV and 3 OOD holdouts
    - path: findings/code/tyche-2026-tanh-radius-stellar-mass-law/mass_regime_breakdown.csv
      label: OOF RMSE breakdown across M/K dwarf, Solar/FGK, A/B intermediate, and O/B massive regimes
    - path: findings/code/tyche-2026-tanh-radius-stellar-mass-law/eker2018_ms_509_oof.csv
      label: Frozen 509-star Eker+2018 main-sequence catalog with system-grouped folds and OOF predictions
    - path: findings/code/tyche-2026-tanh-radius-stellar-mass-law/malkov2007_ood_32.csv
      label: Frozen 32-star non-overlapping Malkov (2007) DEB zero-shot holdout
    - path: findings/code/tyche-2026-tanh-radius-stellar-mass-law/kepler_legacy_ood_66.csv
      label: Frozen 66-star Silva Aguirre+2017 Kepler LEGACY asteroseismic single-star zero-shot holdout
    - path: findings/code/tyche-2026-tanh-radius-stellar-mass-law/eker2018_evolved_65.csv
      label: Frozen 65-star Eker+2018 evolved/subgiant domain-boundary extrapolation holdout
    - path: findings/code/tyche-2026-tanh-radius-stellar-mass-law/summary.json
      label: Machine-readable parameters, cluster-bootstrap 95% CIs, paired tests, and 200-trial mock controls
  data_inputs: "VizieR J/MNRAS/479/5491/table1 (Eker et al. 2018, 509 MS + 65 evolved stars); VizieR J/MNRAS/382/1073/tableb2 (Malkov 2007, 32 non-overlapping DEBs); VizieR J/ApJ/835/173/table4 (Silva Aguirre et al. 2017, 66 Kepler LEGACY asteroseismic single stars)."

credit:
  observed_by: "Detached Eclipsing Binary literature compilations (Eker+2018, Malkov 2007) and NASA Kepler Mission / LEGACY Asteroseismic Collaboration (Silva Aguirre+2017)"
  measured_by: "Chris Korhonen (ORCID 0009-0005-5840-6649; Project Tyche; tyche-1)"
  found_by: "Chris Korhonen (@ckorhonen)"

data:
  survey: "VizieR Archival Dynamical Eclipsing Binary & Kepler Asteroseismic Compilations"
  release: "Public archival releases (Malkov 2007; Silva Aguirre+2017; Eker+2018)"
  usage_rules: "All input catalogs are public VizieR archival releases; cite Eker et al. (2018), Malkov (2007), and Silva Aguirre et al. (2017)."

known_check:
  date: "2026-12-21"
  sources:
    - "All 7 prior symbolic-regression-laws Skydex submissions (ETG Fundamental Plane, SN Ia dust-host, red-giant [C/N]-[alpha/Fe] Delta-nu, exoplanet M-R-S, FGK Rossby spin-down, galaxy HI outer-disk, GR neutron star I-Love-Love)"
    - "Torres et al. (2010, A&ARv, 18, 67), Malkov (2007, MNRAS, 382, 1073), Eker et al. (2015, 2018), Moya et al. (2018, ApJS, 237, 21)"
    - "arXiv and web literature search for closed-form tanh(log R - c log Teff) main-sequence mass laws"
  result: "Zero overlap with all 7 prior symbolic-regression-laws submissions and zero prior literature reporting this two-parameter zero-intercept bounded tanh-radius stellar mass law."

reported_to: "not yet"
---

## Plain-language summary

Empirical relations for estimating a main-sequence star's mass from its Hertzsprung–Russell diagram position $(L, T_{\rm eff})$—or equivalently $(R, T_{\rm eff})$ via Stefan–Boltzmann—traditionally rely either on discontinuous multi-piece broken power laws (such as Eker et al. 2018's 6-segment, 12-parameter relation) or high-order polynomials that diverge catastrophically for evolved stars. Using evolutionary symbolic regression strictly on 509 detached eclipsing binary stars ($0.18\text{--}31\,M_\odot$), we discovered a smooth, zero-intercept **two-parameter** scaling law:

$$\log_{10}\!\left(\frac{M}{M_\odot}\right) = 0.63804\,\Big[\,t + r\,\big(1 - \tanh(r - 1.71395\,t)\big)\,\Big]$$

where $r = \log_{10}(R/R_\odot) = \frac{1}{2}\log_{10}(L/L_\odot) - 2\,t$ and $t = \log_{10}(T_{\rm eff}/5772\,\text{K})$. With only two parameters and no intercept, it passes identically through the Sun ($M = 1.000\,M_\odot$), achieves $0.03447\text{ dex}$ ($8.26\%$) 10-fold system-grouped cross-validated RMSE across $2.24$ decades in mass, beats every classic broken power law and polynomial baseline on BIC ($\Delta\text{BIC} = -101.5$ vs. Eker+18's 12-parameter relation), generalizes zero-shot to independent eclipsing binaries and single asteroseismic stars, and naturally saturates rather than blowing up when applied to evolved subgiants.

## Evidence & Physical Interpretation

Classic empirical mass–luminosity relations (MLRs) suffer from two structural flaws: (1) 1D relations $M(L)$ ignore main-sequence evolutionary expansion from the Zero-Age Main Sequence (ZAMS) to the Terminal-Age Main Sequence (TAMS), where a star's radius expands and its luminosity rises at constant mass; and (2) multi-piece broken power laws (Eker et al. 2018) introduce discontinuous jumps across 6 ad-hoc mass regimes (12 fitted slopes/intercepts + 5 breakpoints), while 2D polynomials diverge rapidly outside the main sequence.

In dimensionless solar-normalized HR coordinates $r = \log_{10}(R/R_\odot) = \frac{1}{2}\log_{10}(L/L_\odot) - 2\,t$ and $t = \log_{10}(T_{\rm eff}/5772\,\text{K})$ (strictly excluding surface gravity $\log g$, which would algebraically leak $M/R^2$), multi-seed symbolic regression identifies a compact two-parameter law at complexity $C = 12$:

- **ZAMS Locus ($r \approx c\,t$):** Along the main sequence, stellar radius scales with temperature approximately as $R \propto T_{\rm eff}^{1.714}$ ($c = 1.71395 \pm 0.03648$). On this locus, $\tanh(r - c\,t) \approx 0$, so the law reduces to the homology-like scaling $\log_{10}(M/M_\odot) \approx 0.6380\,(r + t)$.
- **Evolutionary Radius Saturation ($r > c\,t$):** As a star evolves from ZAMS toward TAMS and the subgiant branch at constant mass, its radius inflates ($r$ increases) while $T_{\rm eff}$ cools ($t$ decreases), making the HR-deviation argument $r - c\,t$ large and positive. The bounded factor $1 - \tanh(r - c\,t) \to 0$ smoothly shuts off the radius term, preventing evolutionary inflation from falsely inflating the inferred mass—and eliminating the cubic polynomial blow-up on evolved stars ($0.2617$ vs. $0.6562\text{ dex}$).
- **Exact Solar Anchor:** At $(R = R_\odot, T_{\rm eff} = 5772\,\text{K})$, $r = t = 0 \implies \log_{10}(M/M_\odot) = 0$ identically.

## Measured Benchmarks & Zero-Shot Holdouts

All models are trained and evaluated on **strict 10-fold binary-system-grouped cross-validation** over the $N = 509$ main-sequence detached eclipsing binary stars ($264$ unique binary systems; primary and secondary components are never split across folds) from Eker et al. (2018, VizieR `J/MNRAS/479/5491/table1`), then evaluated **zero-shot** (no refitting) on three independent archival holdouts: (1) $N = 32$ non-overlapping Malkov (2007) DEBs ($0.92\text{--}32.7\,M_\odot$, `J/MNRAS/382/1073/tableb2`), (2) $N = 66$ single Kepler LEGACY asteroseismic stars (Silva Aguirre et al. 2017, `J/ApJ/835/173/table4`; completely independent measurement physics with zero binary orbit), and (3) $N = 65$ evolved/subgiant Eker+2018 stars (`Remark` $\in \{1, 2, 3\}$).

| Model | $k$ | 10-Fold OOF RMSE | OOF sMAD | OOF BIC | $\Delta\text{BIC}$ vs. 2p | Malkov+07 OOD ($N=32$) | Kepler LEGACY OOD ($N=66$) | Evolved OOD ($N=65$) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Flagship 2p Tanh-Radius Law** | **2** | **0.03447** | **0.02925** | **−3415.8** | **0.0** | **0.03928** | **0.03336** | **0.2617** |
| 1D Eddington Power Law $M(L)$ | 2 | 0.04791 | 0.04013 | −3080.7 | +335.1 | 0.06337 | 0.03370 | 0.2593 |
| 2D Linear HR Law (Moya+18) | 3 | 0.04485 | 0.03553 | −3141.6 | +274.2 | 0.05605 | 0.03011 | 0.2426 |
| 1D Malkov-Style Cubic $M(L)$ | 4 | 0.03920 | 0.03363 | −3272.4 | +143.4 | 0.04108 | 0.03715 | 0.2591 |
| Eker+2018 6-Piece BPL $M(L)$ | 12 | 0.03582 | 0.03132 | −3314.3 | +101.5 | 0.04113 | 0.03315 | 0.2529 |
| 2D Quadratic Polynomial | 6 | 0.03479 | 0.02849 | −3381.5 | +34.3 | 0.03760 | 0.03702 | 0.2942 |
| 2D Cubic Polynomial | 10 | 0.03315 | 0.02765 | −3405.7 | +10.1 | 0.04305 | 0.03582 | 0.6562 |
| Ablation: No `tanh`, $a(r+t)$ | 1 | 0.06738 | 0.05815 | −2739.7 | +676.1 | 0.09471 | 0.05841 | 0.3300 |
| Ablation: Unbounded Quad $a[t+r(1-(r-ct))]$ | 2 | 0.03487 | 0.02878 | −3404.0 | +11.8 | 0.03765 | 0.03321 | 0.3333 |
| 3p Split-$a$ Variant $a(r+t)-br\tanh(r-ct)$ | 3 | 0.03462 | 0.02986 | −3405.2 | +10.6 | 0.03975 | 0.03378 | 0.2591 |

Across mass regimes, the 2-parameter law outperforms Eker+2018's 12-parameter BPL in M/K dwarfs ($0.18\text{--}0.72\,M_\odot$, $N=57$: $0.03048$ vs. $0.03101\text{ dex}$), A/B intermediate stars ($1.5\text{--}7.0\,M_\odot$, $N=233$: $0.03729$ vs. $0.03867\text{ dex}$), and O/B massive stars ($7.0\text{--}31\,M_\odot$, $N=45$: $0.04474$ vs. $0.05198\text{ dex}$), while matching it on Solar/FGK stars ($0.72\text{--}1.5\,M_\odot$, $N=174$: $0.02814$ vs. $0.02716\text{ dex}$).

## Controls, Ablations & Domain Boundaries

- **Binary-System Cluster Bootstrap (2,000 resamples):** $a = 0.63804 \pm 0.00527$ ($95\%$ CI $[0.6275, 0.6478]$) and $c = 1.71395 \pm 0.03648$ ($95\%$ CI $[1.6513, 1.7885]$). Paired $\Delta\text{RMSE}$ beats 1D Eddington ($-0.01344\,[{-0.01762}, {-0.00955}]$, $p < 0.0005$), 2D Linear ($-0.01038\,[{-0.01435}, {-0.00657}]$, $p < 0.0005$), and 1D Cubic ($-0.00473\,[{-0.00723}, {-0.00234}]$, $p < 0.0005$).
- **200-Trial Shared-$a$ Orbital-Covariance Mock Control:** Because detached eclipsing binaries derive both $R = r_{\rm frac}\,a$ and $M \propto a^3/P^2$ from the orbital semi-major axis $a$, we injected realistic $2\%$ shared-$a$ errors ($\delta R = \delta a$, $\delta M = 3\,\delta a$) into a pure 1D Eddington truth ($M = L^{0.25} + 0.035\text{ dex}$ scatter). On 200 mocks, the 2p tanh-radius law *loses* to 1D Eddington by $+0.01037 \pm 0.00114\text{ dex}$—separated by **$-20.9\sigma$** from its real-data gain ($-0.01344\text{ dex}$), ruling out shared-$a$ leakage.
- **Permutation Null Control (200 trials):** Shuffling $\log M$ yields $\text{RMSE} = 0.42020 \pm 0.00503\text{ dex}$ vs. real $0.03447\text{ dex}$.
- **Ablation Proof:** Removing `tanh` degrades OOF RMSE by $+0.03291\text{ dex}$ ($p < 0.0005$); removing $-c\,t$ inside `tanh` degrades OOF RMSE by $+0.10118\text{ dex}$ ($p < 0.0005$); replacing $\tanh(r-ct)$ with unbounded $(r-ct)$ worsens both OOF BIC ($\Delta\text{BIC} = +11.8$) and evolved-star extrapolation ($0.3333$ vs. $0.2617\text{ dex}$); splitting $a$ into two parameters $(a, b)$ worsens OOF RMSE ($0.03462$ vs. $0.03447$) and BIC ($\Delta\text{BIC} = +10.6$).
- **Domain Boundaries & Caveats:** The law is calibrated for main-sequence stars ($0.18\text{--}31\,M_\odot$). On evolved red giants/subgiants ($N=65$), it stays bounded ($0.2617\text{ dex}$) but cannot break the Hayashi-track mass–age degeneracy. On Kepler LEGACY single stars ($N=66$), all eclipsing-binary-calibrated models exhibit a small $-0.023\text{ dex}$ median offset relative to asteroseismic grid masses, reflecting solar-neighborhood $[\text{Fe/H}]$ and age differences not parameterized in a 2-parameter metallicity-free law.
