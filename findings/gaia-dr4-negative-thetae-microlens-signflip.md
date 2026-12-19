---
id: gaia-dr4-negative-thetae-microlens-signflip
name: "Sign-Flip Recovery of Negative-θ_E Gaia DR4 Astrometric Microlenses via 2D Free-Angle Fitting"
short_description: "Fixed Level-2 parallax directions flip real Gaia DR4 microlenses to negative θ_E; 2D refits rescue ULENS-0007"
subtitle: "6/6 controls (3.6°–12.5°) · 18/18 1D signs · ULENS-0007 F=5.98σ (χ²₂=7.19σ) + 144 ZTF peak epochs · 0/2,000 null"
claim: "A reanalysis of ESA Gaia DR4 vari_microlensing (1,360 events; 1,276 valid astrometric fits, of which 298 or 23.4% report negative paczynski3_einstein_radius) shows that holding the poorly constrained photometric Level-2 microlensing parallax vector fixed during the Level-3 astrometric fit causes genuine positive-mass lenses to flip into negative theta_E whenever the assumed direction lies in the opposite hemisphere or defaults to North when pi_E = (0, 0). Pegged Level-2 pi_E errors (< 1e-6) affect both negative (86.2%, 257/298; 59 at pi_E = 0) and positive (86.9%, 850/978; 148 at pi_E = 0) fits, while Gaia's preference for a positive-theta_E branch whenever either u0 sign yields theta_E > 0 (Wyrzykowski et al. 2026, Sec. 3.4) explains why roughly one quarter flip negative. Benchmarking 6 high-SNR positive-theta_E controls directly against raw Gaia DR4 EpochAstrometry confirms the sign convention to 3.6-12.5 deg (median 6.8 deg), and 1D projection onto Gaia's fixed Level-2 direction (or North when pi_E = 0) reproduces all 18/18 catalog signs (6/6 controls and all 12/12 clean physical-regime negative-theta_E events with 0.1 < |theta_E| < 5 mas, chi2/dof < 2.0, and SNR <= -3.0). Releasing the motion angle in a gap-clustered daily 2D positive-mass fit rescues one isolated multi-day flagship lens—GaiaDR4-ULENS-0007 (Gaia DR4 4288641363257025664, G = 14.27, sea_env_flag = 0, 0 neighbors < 6 arcsec; ESA -0.442 +/- 0.061 mas -> rescued +0.444 +/- 0.059 mas, Delta-chi2 = 56.2, exact 2-dof chi2_2 = 7.19 sigma, finite-sample F = 5.98 sigma, daily rchi2 = 0.636; retains F = 5.32 sigma with 2,3,5psi harmonics, Delta-chi2 = 30.1 with 2-7psi, LODO +37.0 [66%], 0/2,000 permutation null, blind t0 +1.5 d = +0.05 tE, Delta-phi = 151.9 deg), independently confirmed by 144 in-event ZTF DR24 epochs showing an achromatic peak (Delta-g = -0.561, Delta-r = -0.535 mag; u0 = 0.65-0.75 yields theta_E = 0.417-0.422 mas, F = 6.00 sigma)—plus one unblended zero-pi_E North-fallback test case (4096727999615998592, sea_env_flag = 0, +1.857 +/- 0.441 mas, F = 3.04 sigma / H6 F = 3.40 sigma, 0/2,000 null, phi_L = -164.8 deg; explicitly caveated for only 2 days within +/-6 tE, 57% wing-dominated Delta-chi2, and mu_rel = 30.6 mas/yr), 3 caveated Tier-B blended or prior-listed events (including 4064847449411005440, flagged sea_env_flag = 1), and 7 rejected or marginal events."
claim_type: reanalysis
status: verified
kind: astrometric-microlensing-systematics
uat:
- Gravitational microlensing
- Astrometric microlensing effect
- Microlensing parallax
- Space astrometry
moving: false
discoverer: '@pharaouk'
discovered_date: '2026-12-19'
viewer: figure
identifiers:
- Gaia DR4 vari_microlensing
- arXiv:2612.04044
- Gaia DR4 4288641363257025664
- GaiaDR4-ULENS-0007
- Gaia DR4 4096727999615998592
images:
  figure: findings/assets/gaia-dr4-negative-thetae-microlens-signflip/figure.webp
  figure_caption: "Four-panel validation of the Gaia DR4 vari_microlensing negative-theta_E sign-flip mechanism. (a) Motion-angle mismatch |Delta-phi| between free 2D astrometric fits and Gaia DR4 Level-2 pi_E: 6/6 positive-theta_E controls align within 3.6-12.5 deg, whereas 4/4 non-zero-pi_E Tier-A/B negative-theta_E events lie in the opposite hemisphere (112-152 deg). (b) Exact 1D locked projection reproduces all 18/18 catalog signs, while 2D free-angle fitting restores positive theta_E. (c) Flagship rescue GaiaDR4-ULENS-0007 (4288641363257025664): 5p-subtracted daily AL deflections follow the 1:1 positive-mass GR model at F = 5.98 sigma (chi2_2 = 7.19 sigma; H6 F = 5.32 sigma; 0/2,000 null; blind t0 +1.5 d; ZTF DR24 peak Delta-g = -0.56, Delta-r = -0.53 mag). (d) Daily, harmonic-controlled, and leave-one-day-out Delta-chi2 across all 12 clean negative-theta_E events."
summary_rows:
- label: sign-convention benchmark
  value: "6/6 controls (3.6°–12.5°) · 18/18 1D signs"
  dim: "1D locked projection onto Gaia Level-2 pi_E (or North if pi_E=0) reproduces 6/6 positive and 12/12 negative catalog signs"
- label: mechanism across 1,360 events
  value: "298/1,276 (23.4%) neg · 86–87% pegged π_E"
  dim: "9/10 nonzero-pi_E neg events have |Delta-phi|=112°–169°; 2/2 zero-pi_E point South; positive-branch rule yields ~23% negative"
- label: flagship rescue (ULENS-0007)
  value: "+0.444 ± 0.059 mas · F=5.98σ (χ²₂=7.19σ)"
  dim: "4288641363257025664 (G=14.27, sea=0, rχ²=0.64): H6 F=5.32σ, 2–7ψ +30.1, LODO 66%, 0/2k null, blind t0 +1.5 d, 144 ZTF peak epochs"
- label: vetting tiers (12 clean neg)
  value: "1 flagship (A1) · 1 sparse-peak (A2) · 3 Tier-B · 7 rej"
  dim: "A2: 4096727999615998592 (pi_E=0 South, F=3.04σ/H6 3.40σ, 2 peak days/57% wing); Tier-B includes sea=1 blend 4064847449411005440"
reproduce:
  command: "python3 -I findings/code/gaia-dr4-negative-thetae-microlens-signflip/verify_negative_thetae_signflip.py"
  files:
  - path: findings/code/gaia-dr4-negative-thetae-microlens-signflip/verify_negative_thetae_signflip.py
    label: Pure-NumPy offline verifier (gap-clustered daily 1D/2D fits, exact chi2_2 & F(2,N-p), 2-7psi harmonics, LODO, 2,000-trial null, blind t0, ZTF peak check)
  - path: findings/code/gaia-dr4-negative-thetae-microlens-signflip/data_bundle.json
    label: Frozen global vari_microlensing counts, AGIS transits & environment flags for 6 controls + 12 neg events, and 144 ULENS-0007 ZTF DR24 peak epochs (82 KB)
  - path: findings/code/gaia-dr4-negative-thetae-microlens-signflip/results.json
    label: Full verified numerical output table for all 18 events and ZTF u0 sensitivity
  repo: null
  data_inputs: "ESA Gaia DR4 gaiadr4.vari_microlensing (1,360 events), gaiadr4.all_source_astrometry, gaiadr4.spurious_signal, ESA Gaia DataLink raw EPOCH_ASTROMETRY (18 events), and IRSA ZTF DR24 light curve for Gaia DR4 4288641363257025664 (1,623 clean epochs)."
credit:
  observed_by: "ESA Gaia (DPAC), Zwicky Transient Facility (ZTF)"
  measured_by: "Farouk Elghamry (@pharaouk)"
  found_by: "Farouk Elghamry (@pharaouk), building on Wyrzykowski et al. (2026, arXiv:2612.04044)"
data:
  survey: "Gaia DR4, ZTF DR24"
  release: "Gaia DR4 (Dec 2026), ZTF DR24"
  usage_rules: "Public ESA Gaia Archive TAP/DataLink and IRSA ZTF DR24 data."
known_check:
  date: '2026-12-20'
  sources:
  - Wyrzykowski et al. (2026, arXiv:2612.04044, Sec. 3.4 & 4.2 read verbatim)
  - Kaczmarek et al. (2026, arXiv:2612.06217, full text read)
  - Zenodo API, OpenAlex API, and macrogrants/skydex (all 1,819 merged findings and code tables)
  result: "Wyrzykowski et al. (2026) held Level-2 pi_E fixed in Level 3, preferred any positive-theta_E u0 branch irrespective of chi2, and filtered out all 298 'unphysical negative theta_E' fits without diagnosing the directional sign-flip mechanism or recovering the positive-mass lenses. Gaia DR4 4288641363257025664 appears only in their Table A.1 brightness index (GaiaDR4-ULENS-0007) with no recovered astrometric lens fit. Disclosed overlaps in Tier-B / rejected events: 4056581080471475456 was PSF-checked in Roman F158 in roman-gaia-dr4-microlensing-deblend (fwhm_ratio = 1.52), and mp = 1 Tier-B events 4093461453632265600 and 4049241707294231424 appear in Dec 2026 Zenodo preprints 24904710 and 25110907."
reported_to: "not yet"
---

## Evidence
- **Mechanism in `gaiadr4.vari_microlensing`:** Of `1,360` catalog events, `84` fail (`θ_E = 0`) and `298 / 1,276` (`23.4%`) valid fits report negative `paczynski3_einstein_radius` (`105` at `|SNR| ≥ 3`). Gaia's Level-3 astrometric fit holds the photometric Level-2 $\boldsymbol{\pi}_E$ vector fixed (Wyrzykowski et al. 2026, `arXiv:2612.04044`, §3.4). Pegged Level-2 errors (`< 10⁻⁶`) occur at nearly identical rates in negative (`257/298 = 86.2%`; `59` at `π_E = (0, 0)`) and positive (`850/978 = 86.9%`; `148` at `π_E = (0, 0)`) fits. Because Level 3 adopts a positive-$\theta_E$ branch whenever either $\pm u_0$ branch yields $\theta_E > 0$, roughly a quarter (rather than half) end up negative—when $\hat{\boldsymbol{\pi}}_E$ points into the opposite hemisphere (`90° < |Δφ| ≤ 180°`) or defaults to North for a southward-moving zero-$\boldsymbol{\pi}_E$ lens, flipping $\cos\Delta\phi < 0$. Note that pegged *positive* fits also suffer $\cos\Delta\phi$ downward bias.
- **Sign-convention benchmark (`6/6` controls, `18/18` signs):** On `6` high-SNR positive-$\theta_E$ controls (`F = 4.1–8.2σ`), free 2D positive-mass fits on gap-clustered daily `EpochAstrometry` (`Δt < 0.5 d`) match Gaia's Level-2 $\boldsymbol{\pi}_E$ angle within **`3.6°–12.5°` (`median 6.8°`)**. Locking a 1D projection onto Gaia's fixed Level-2 direction (or North when `π_E = 0`) reproduces **`18 / 18` catalog signs** (`6/6` controls and all `12/12` clean physical-regime negative events: `0.1 < |θ_E| < 5 mas`, `χ²/dof < 2.0`, `SNR ≤ -3.0`). Nine of ten non-zero-$\boldsymbol{\pi}_E$ negative events lie in `111.8°–168.9°`, and both zero-$\boldsymbol{\pi}_E$ events move southward (`φ_L = -164.8°`, `-140.4°`).

## Measured
- **Tier-A1 isolated flagship — `Gaia DR4 4288641363257025664` (`GaiaDR4-ULENS-0007`, `G = 14.27`):** `sea_env_flag = 0`, `ruwe = 1.033`, `ipd_gof = 0.0185`, `0` multipeak/blended transits, `0` neighbors `< 6″`. ESA `-0.442 ± 0.061 mas` → locked 1D `-0.430` → rescued **`+0.444 ± 0.059 mas` (`Δχ² = 56.2`, exact 2-dof `χ²_2 = 7.19σ`, finite-sample `F = 5.98σ`, `rχ² = 0.636` daily / `0.746` transit / `1.063` ESA)** across `8` in-event days (`|τ| ≤ 6`). Survives `2,3,5ψ` (`χ²_2 = 7.04σ`, `F = 5.32σ`), full `2–7ψ` (`Δχ² = 30.1`), LODO (`+37.0`, `66%`), `0/2,000` permutation null (`max null 7.89`), and blind `t_0` recovery (`+1.5 d = +0.05 t_E`; `Δφ = 151.9°`).
  - **Independent ZTF DR24 peak confirmation (`1,623` clean epochs; `144` within `±90 d`):** Captures the achromatic peak Gaia missed (`Δg = -0.561`, `Δr = -0.535 mag`, `0` other outbursts in `7.6 yr`), implying `u_0 ≈ 0.65–0.75` vs. Gaia's `0.918`; refitting Gaia astrometry across `u_0 = 0.65–0.70` yields `θ_E = 0.417–0.422 ± 0.056 mas` (`Δχ² = 56.3`, `F = 6.00σ`, `φ_L = -170.8°`).
- **Tier-A2 unblended zero-$\boldsymbol{\pi}_E$ test case — `4096727999615998592` (`G = 16.42`, `sea_env_flag = 0`, `ruwe = 1.032`):** ESA `-2.018 ± 0.459` → North-1D `-1.785` → rescued **`+1.857 ± 0.441 mas` (`Δχ² = 20.1`, `χ²_2 = 4.09σ`, `F = 3.04σ`, `rχ² = 1.265`; H6 `χ²_2 = 4.60σ`, `F = 3.40σ`; LODO `61%`; `0/2,000` null; `φ_L = -164.8°`)**. **Caveats:** Only `2` days fall within `±6 t_E` (one null, one single-transit peak), so `57%` (`11.5 / 20.1`) of `Δχ²` comes from `|τ| > 4 t_E` wings (`OOT 5p rχ² = 1.765`), and `μ_rel = 30.6 mas/yr` requires a nearby lens.
- **Tier-B caveated (`3` events) & Rejected (`7` events):** `4064847449411005440` (`Δχ² = 19.3`, `H6 χ²_2 = 2.79σ`, `blind t_0 = +44.7 d`, flagged `sea_env_flag = 1`, `ipd_gof = 0.236`, `sig35 = 3.88σ`), `4093461453632265600` (`mp = 1`, `ipd_gof = 0.865`, Zenodo `24904710`), and `4049241707294231424` (`mp = 1`, `ipd_gof = 0.508`, Zenodo `25110907`). Seven events—including `4056581080471475456` (`LODO 45%`, `H6 F = 2.11σ`, `sig35 = 5.16σ`, Roman `F158` `fwhm_ratio = 1.52`)—fail strict vetting (full table in `results.json`).

## Inferred
Discarding negative-$\theta_E$ entries in `gaiadr4.vari_microlensing` removes genuine high-significance astrometric microlenses such as `GaiaDR4-ULENS-0007` solely due to fixed, unconstrained Level-2 $\boldsymbol{\pi}_E$ directions. Fitting a free 2D vector $(\theta_E \cos\phi_L, \theta_E \sin\phi_L)$ recovers both magnitude and direction directly from astrometry.

## Confidence
High confidence in the sign-flip mechanism (`6/6` positive controls, `18/18` locked-1D signs) and in `GaiaDR4-ULENS-0007` (`F = 5.98σ`, `H6 F = 5.32σ`, `0/2,000` null, `144` ZTF DR24 peak epochs). `4096727999615998592` confirms the zero-$\boldsymbol{\pi}_E$ North-fallback branch but remains caveated by sparse peak coverage.

## Left out
- Raw per-CCD CSVs (`~3.1 MB`) are collapsed to transit-level inverse-variance rows (`82 KB` in `data_bundle.json`); annual parallax curvature $\delta\mathbf{u}_{\pi_E}(t)$ is omitted from the linear kernel, and only the `12` cleanest negative events of `298` were refitted.

## Open questions
- Joint Gaia + ZTF DR24 nonlinear parallax+blending fit for `GaiaDR4-ULENS-0007` (`4288641363257025664`) to derive the lens mass and distance.
- Full 2D free-angle reprocessing of all `298` negative-$\theta_E$ (and pegged positive-$\theta_E$) Gaia DR4 events.

## Reproduce
```bash
python3 -I findings/code/gaia-dr4-negative-thetae-microlens-signflip/verify_negative_thetae_signflip.py
```
Reads `data_bundle.json` and regenerates `results.json` offline in `< 2 s` (pure `numpy`).

## Corrections
- Initial posting (2026-12-19; patched post-audit for gap-clustered daily binning, exact 2-dof/F-test significances, `sea_env_flag` demotion of `4064847449411005440`, `4096727999615998592` wing-dominance disclosure, and `ULENS-0007` ZTF DR24 peak confirmation).
