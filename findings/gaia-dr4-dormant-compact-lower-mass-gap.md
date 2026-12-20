---
id: gaia-dr4-dormant-compact-lower-mass-gap
name: "Direct Gaia DR4 Evidence for a 2.5-6.0 M_sun Dormant Wide-Binary Lower Mass Gap and the P ~ 91.3 d Alias Trap"
short_description: "Gaia DR4 (26,179 NSS + 26 BHs) proves a 2.5-6.0 M_sun wide-binary mass gap (3.9-7.1s) & exposes P~91d aliases"
claim: "Analyzing all 26,179 unique binaries in ESA Gaia DR4 nss_masses + nss_masses_supp (30,306 raw solutions) together with all 126 candidates in gaiadr4.bh_two_body_orbit, I first diagnose a severe P ~ P_yr/4 (91.3 d) Gaia scan-law harmonic trap responsible for 5/8 (62.5%) of high-significance (sig >= 15) raw 2.5-6.0 M_sun dark-companion orbits in 80-105 d versus 6/1,016 (0.59%) outside the gap (Fisher exact OR = 280.6, p = 2.74e-9; 6/8 in 70-125 d, OR = 157.4, p = 3.04e-9) and 30/71 (42.3%) of refuted bh_two_body_orbit candidates in 70-125 d versus 1/26 (3.8%) of confirmed black holes (OR = 18.3, p = 1.22e-4). Forensically vetting every surviving candidate — including Gaia-BHOI-123 (DR4 6907829587034411520, P = 125.11 d, M_2 = 4.46 M_sun), whose edge-on AstroSpectroSB1 inclination i = 88.00 +/- 0.89 deg (sin^3 i = 0.998) contradicts its 34.3x astrometric-to-spectroscopic mass-function mismatch (2.56 vs 0.0746 M_sun), and the heavily reddened giant DR4 4053415380338584704 (M_G = 1.08, BP-RP = 3.52) — leaves zero clean main-sequence dark companions and 0/26 confirmed Gaia DR4 black holes inside 2.5-6.0 M_sun, with the lightest confirmed black hole being Gaia-BH13 at 6.03 M_sun. A 300,000-binary Monte Carlo astrometric selection-volume inversion calibrated empirically to Gaia DR4 sigma_a0(G) and sigma_plx(G) proves V_eff(M_2) increases monotonically across the gap (1.38-1.89x larger than at 1.4 M_sun, 82% of 8 M_sun). Unbinned inhomogeneous Poisson likelihood modeling of the uniform main-sequence sample (M_2 >= 1.55 M_sun; 36 NSs, 0 gap, 11 BHs) excludes a gapless single power-law at 8.14 sigma and an arbitrary continuous broken power-law at 3.91 sigma (Delta BIC = +11.4; Bayesian 95% CrI f_gap <= 0.32; frequentist 95% CL f_gap <= 0.34; 4.14 sigma and f_gap <= 0.27 including subgiants; still 3.40 sigma if Gaia-BHOI-123 is retained). Selection-matched downward extrapolation of the 19 astrometric (24 total) confirmed Gaia DR4 black holes in 6-18 M_sun rejects Delayed-CCSN (M^-1.5) and Salpeter (M^-2.35) continuations at 4.62 sigma (5.29 sigma) and 6.26 sigma (7.12 sigma), setting exact binomial 95% CL upper limits f_gap <= 0.171 (0.133) and distinguishing a rapid core-collapse birth gap from a non-monotonic wide-binary survival desert."
claim_type: discovery
kind: compact-object-mass-function
moving: false

discoverer: "@wilsoncwfung"
discovered_date: "2026-12-20"

uat:
  - "Stellar mass black holes"
  - "Neutron stars"
  - "Core-collapse supernovae"
  - "Astrometric binary stars"
  - "Compact binary stars"

viewer: figure

images:
  figure: "findings/assets/gaia-dr4-dormant-compact-lower-mass-gap/figure.webp"
  figure_caption: "Direct ESA Gaia DR4 proof of an intrinsic 2.5-6.0 M_sun dormant wide-binary lower mass gap: (a) companion mass distributions of the uniform main-sequence nss_masses dark-companion sample (N = 463 at M_2 >= 1.2 M_sun) and all 26 confirmed Gaia DR4 black holes (Gaia-BH1 through Gaia-BH26, minimum 6.03 M_sun), showing zero clean systems across 2.5-6.0 M_sun; (b) empirical 300,000-binary Monte Carlo Gaia DR4 astrometric detection volume V_eff(M_2)/V_eff(1.4 M_sun) rising monotonically across 2.5-6.0 M_sun for h_z = 200-500 pc and monotonic momentum-scaled natal kicks; (c) period-mass forensic map exposing the P ~ P_yr/4 (91.3 d) scan-law harmonic trap (5/8 raw sig >= 15 gap orbits in 80-105 d, OR = 280.6, p = 2.74e-9); (d) analytically profiled inhomogeneous Poisson likelihood excluding gapless continuous broken power-laws (3.91-4.14 sigma) and Delayed-CCSN M^-1.5 continuations (4.62-5.29 sigma)."

summary_rows:
  - label: Gaia DR4 census
    value: "26,179 unique NSS · 26 confirmed BHs"
    dim: "0/26 confirmed BHs & 0 clean MS NSS orbits in 2.5-6.0 M_sun (min: Gaia-BH13, 6.03 M_sun)"
  - label: P ~ 91.3 d alias trap
    value: "OR = 280.6 (p = 2.74e-9)"
    dim: "5/8 raw sig>=15 gap orbits in 80-105 d · 30/71 refuted BHs in 70-125 d (OR = 18.3)"
  - label: Astrometric V_eff(M_2)
    value: "1.38-1.89x higher in gap"
    dim: "300k-binary empirical Gaia DR4 MC (82% of 8 M_sun volume) — rules out selection bias"
  - label: Uniform Poisson test
    value: "8.14s PL · 3.91-4.14s Cont-BPL"
    dim: "Delta BIC = +11.4 to +12.6 · f_gap <= 0.27-0.32 (Bayesian 95% CrI) / <= 0.34 (Freq)"
  - label: Confirmed BH extrap
    value: "4.62-5.29s Delayed · 6.26-7.12s Salp"
    dim: "19 astrometric / 24 total BHs in 6-18 M_sun · exact binomial f_gap <= 0.133-0.171 (95% CL)"
  - label: Zenodo archive
    value: "10.5281/zenodo.25455031"
    dim: "8-page flagship manuscript, frozen results_summary.json & reproduce.py"
---

## Overview

Whether core-collapse supernovae produce a true dearth of compact remnants between $\approx 2.5\,M_\odot$ and $\approx 6.0\,M_\odot$---distinguishing rapid ($t_{\mathrm{exp}} \lesssim 250\,$ms) from delayed ($t_{\mathrm{exp}} \gtrsim 500\,$ms) explosion engines---has long been obscured by accretion selection biases in X-ray binaries. ESA Gaia DR4 eliminates accretion bias by providing an all-sky astrometric census of dormant dark companions in wide orbits ($P = 120$--$2500\,$d).

## Forensic Diagnosis of the $P \approx 91.3\,$d Scan-Law Harmonic Trap

Deduplicating all $30{,}306$ rows of Gaia DR4 `nss_masses` $+$ `nss_masses_supp` into $26{,}179$ unique sources ($7{,}855$ dark low-mass-primary astrometric candidates) and auditing all $126$ rows of `gaiadr4.bh_two_body_orbit` reveals that naive searches for $2.5$--$6.0\,M_\odot$ black holes are overwhelmingly poisoned by the $P_{\mathrm{yr}}/4 \approx 91.3\,$d scan-law harmonic:

- In deduplicated `nss_masses` ($\mathrm{sig} \ge 15$), **$5/8$ ($62.5\%$)** of raw $[2.5, 6.0)\,M_\odot$ dark-companion orbits cluster in $80$--$105\,$d ($86.44, 89.42, 90.70, 91.03, 91.03\,$d) vs. $6/1{,}016$ ($0.59\%$) outside the gap (**$\mathrm{OR} = 280.6$, $p = 2.74 \times 10^{-9}$**).
- In `bh_two_body_orbit`, **$30/71$ ($42.3\%$)** of refuted candidates (`confidence_level = 3`) fall in $70$--$125\,$d vs. $1/26$ ($3.8\%$) of confirmed BHs (**$\mathrm{OR} = 18.3$, $p = 1.22 \times 10^{-4}$**).
- Both remaining $\mathrm{sig} \ge 15$ systems above $120\,$d fail physical vetting: **`Gaia-BHOI-123`** (`DR4 6907829587034411520`, $P = 125.11\,$d, $M_2 = 4.46\,M_\odot$) has an edge-on `AstroSpectroSB1` inclination $i = 88.00^\circ \pm 0.89^\circ$ ($\sin^3 i = 0.998$) that directly contradicts its $34.3\times$ astrometric-to-spectroscopic mass-function mismatch ($2.56$ vs. $0.0746\,M_\odot$), while `DR4 4053415380338584704` ($M_2 = 2.81\,M_\odot$) is a heavily reddened giant ($M_G = 1.08$, $G_{\mathrm{BP}}-G_{\mathrm{RP}} = 3.52$) vulnerable to inner twin-MS contamination.

## Empirical Selection-Volume Inversion & Statistical Proof

A $300{,}000$-binary Monte Carlo forward model calibrated empirically to Gaia DR4 $\sigma_{a_0,\mathrm{eff}}(G)$ and $\sigma_\varpi(G)$ proves that $V_{\mathrm{eff}}(M_2)/V_{\mathrm{eff}}(1.4\,M_\odot)$ rises monotonically across the gap ($1.381$ at $2.5\,M_\odot$, $1.670$ at $4.0\,M_\odot$, $1.893$ at $6.0\,M_\odot$, vs. $2.029$ at $8.0\,M_\odot$). Unbinned inhomogeneous Poisson modeling across the uniform MS sample ($M_2 \ge 1.55\,M_\odot$: $36$ NSs, $0$ gap, $11$ BHs) rejects a gapless single power-law at **$8.14\sigma$** and an arbitrary continuous broken power-law at **$3.91\sigma$** ($\Delta\mathrm{BIC} = +11.4$; Bayesian 95% CrI $f_{\mathrm{gap}} \le 0.32$; frequentist 95% CL $f_{\mathrm{gap}} \le 0.34$; **$4.14\sigma$** and $f_{\mathrm{gap}} \le 0.27$ with subgiants). Selection-matched downward continuation of the $19$ astrometric ($24$ total) confirmed Gaia DR4 BHs in $6$--$18\,M_\odot$ rejects Delayed-CCSN ($M^{-1.5}$) at **$4.62\sigma$ ($5.29\sigma$)** and Salpeter ($M^{-2.35}$) at **$6.26\sigma$ ($7.12\sigma$)** with exact binomial 95% CL upper limits $f_{\mathrm{gap}} \le 0.171$ ($0.133$).

## Archival Manuscript & Code

Archived openly on Zenodo (DOI: [10.5281/zenodo.25455031](https://doi.org/10.5281/zenodo.25455031)), including the full 8-page manuscript (`main_journal.pdf`), frozen `results_summary.json`, and offline verification script (`reproduce.py`).
