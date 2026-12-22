# Can thermal recoil supply the trial drifts?

**Yes, for some physical parameters.** The table uses forward time. Rates are in units of 10⁻⁴ au/Myr. Each row assumes geometric albedo 0.15, Bond albedo 0.05889, bulk density 2500 kg/m³, a 6 h period, emissivity 0.9 and thermal inertia 200 J m⁻² K⁻¹ s⁻¹ᐟ².

| Object | H | a (au) | e | Diameter (km) | Diurnal amplitude d | Seasonal amplitude s | Trial rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| 533837 | 18.21 | 2.31164 | 0.108 | 0.782 | 3.240 | 0.250 | −1.00 |
| 824553 | 18.33 | 2.31099 | 0.114 | 0.740 | 3.426 | 0.265 | +0.70 |

For spin obliquity γ, the drift is **d cos γ − s sin² γ**. Both trials lie between the rates at opposite poles. At these parameters 533837 needs retrograde rotation because prograde spin cannot give an inward rate larger in magnitude than s. But changing just its albedo to 0.25 (Bond 0.09815) and thermal inertia to 1000 gives s = 1.29, allowing the same inward rate with prograde rotation. A positive thermal drift for 824553 requires prograde rotation in this model. These tests determine neither spin nor drift.

**Observational test.** A secure retrograde pole for 824553 would contradict the positive trial under a steady spin assumption. For 533837 a prograde pole is decisive only if the seasonal contribution is also constrained. Measure size, albedo, spin and thermal inertia, bound bulk density, and recompute the allowed rates. For example, with albedo 0.05, bulk density 3300 kg/m³ and thermal inertia 1200, the most negative rate for 533837 is −0.592 and the most positive for 824553 is +0.411. Both trials would fail at those parameters.

## Calculation and scope

Run `python3 thermal.py ../six.csv > thermal.csv` from this directory. The CSV uses au/Myr directly. Only H_JPL, a_osc_au and ecc_osc for the two numbered objects are read as physical data. The calculation approximates each orbit as circular at a. Eccentricity is reported for context.

* [Kyrylenko et al. (2021), Eq. 4](https://arxiv.org/pdf/2107.10345#page=3) gives radius. Doubling gives D = 1329 × 10^(−H/5) / √pᵥ km. We assume A = 0.3926 pᵥ. For fixed thermal response and absorbed fraction, amplitudes scale as 1/(density × D).
* [Vokrouhlický et al. (2015), §2.1, Eqs. 1–3](https://arxiv.org/pdf/1502.01249#page=2) give the linearized spherical model for rotation about a fixed axis. For radii large compared with thermal penetration depth, use −W = 0.5Θ/(1 + Θ + 0.5Θ²), where Θ = Γ√ν/(εσT³) and εσT⁴ = (1−A)F. The frequency ν is the spin angular frequency for d and orbital mean motion for s. The response peaks at Θ = √2. Shape, roughness and nonlinear heat transport can shift these estimates by tens of percent (§§2.1–2.2). Spin evolution could also change a long-term average.
* [Delbo et al. (2007), §§2.1, 3–5 and Table 1](https://arxiv.org/pdf/0704.1915) provide physical scales and discuss the seasonal term. Their Γ ≈ 200 result pertains to near-Earth asteroids. All parameter sets here are illustrative. For the surface volumetric heat capacity 1.5 MJ m⁻³ K⁻¹ used in their §3, the seasonal penetration depth stays below 3.4 m in these tests, versus radii above 280 m.
